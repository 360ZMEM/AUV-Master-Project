import copy

import numpy as np
import pytest

from tools.auv_evidence import core,magnetic_calibration as m,pipeline,stages
from tools.auv_evidence.rendering import text_bounds


def values(case='default'):
    rows,c=m.fixture(case)
    result,metrics,summary=m.analyze(rows,c)
    return result,{key:value['value'] for key,value in metrics.items()},summary,c


def test_active_decoder_independent_halfscale_golden_bytes():
    decoder=m.vendor('adc_decoder').ActiveChannelDecoder([0,1,2],voltage_range=10.)
    decoded=decoder.decode(bytes.fromhex('40000000c000000100000002'))
    assert decoded.raw24.tolist()==[[4194304,-4194304,0]]
    assert decoded.voltages.tolist()==[[5.,-5.,0.]]


def test_default_known_inverse_and_independent_holdout():
    rows,metrics,s,c=values()
    assert len(rows)==912 and len(s['sessions'])==5
    assert metrics['M01']==metrics['M06']==metrics['M07']==metrics['M09']==1
    assert metrics['M02']==0 and metrics['M03']<.0001
    assert metrics['M04']<.0001 and metrics['M05']<.0001
    np.testing.assert_allclose(s['profile']['bias_ut'],c['fixture_bias_ut'],atol=.0001)
    np.testing.assert_allclose(s['profile']['matrix'],c['fixture_forward_matrix'],atol=.00001)
    assert s['selected_for_device']=='NOT_SELECTED' and s['field_release_authorized'] is False
    assert metrics['M08'] is None and s['total_uncertainty_ut'] is None
    assert s['adc_rounding_component_bound_ut']>0
    assert rows[0]['sample_native_ns']=='1800000000000000001'


def test_reflection_cannot_be_validated_by_small_norm_residual():
    _,metrics,_,_=values('axis_reversed')
    assert metrics['M03']<.0001 and metrics['M04']<.0001
    assert metrics['M05']>50 and metrics['M07']==0


@pytest.mark.parametrize('case',['unknown_scale','wrong_version'])
def test_unknown_transfer_cannot_produce_microtesla_calibration(case):
    rows,metrics,s,_=values(case)
    assert metrics['M01']==1 and metrics['M02']==0
    assert metrics['M03'] is metrics['M04'] is metrics['M05'] is None
    assert metrics['M06']==metrics['M09']==0
    assert s['profile'] is None and s['calibration_id'] is None
    assert all(r['raw_x_ut'] is None and r['calibrated_x_ut'] is None for r in rows)


@pytest.mark.parametrize('case',['point_random_split','session_alias'])
def test_session_leakage_rejected_before_loading_fitter(case,monkeypatch):
    rows,c=m.fixture(case)
    monkeypatch.setattr(m,'vendor',lambda *args:pytest.fail('must reject leakage before fitter'))
    with pytest.raises(ValueError):m.analyze(rows,c)


def test_file_alias_and_repeated_source_sample_rejected():
    rows,c=m.fixture()
    c['sessions'][2]['data_identity']=c['sessions'][0]['data_identity']
    with pytest.raises(ValueError,match='same original'):m.analyze(rows,c)
    rows,c=m.fixture()
    with pytest.raises(ValueError,match='duplicate'):m.analyze(rows+[rows[0]],c)


def test_holdout_changes_never_change_training_hash_or_coefficients():
    rows,c=m.fixture()
    _,_,original=m.analyze(rows,c)
    for r in rows:
        if r['split']=='HOLDOUT':
            r['counts_x']+=10000
            r['voltage_x']=r['counts_x']*10/(1<<23)
            r['reference_y_ut']+=100
    c['fixture_forward_matrix']=[[2.,0,0],[0,2.,0],[0,0,2.]]
    _,_,changed=m.analyze(rows,c)
    assert original['training_input_sha256']==changed['training_input_sha256']
    assert original['calibration_id']==changed['calibration_id']
    assert original['profile']['matrix']==changed['profile']['matrix']
    assert original['profile']['bias_ut']==changed['profile']['bias_ut']


def test_missing_session_and_rail_samples_keep_full_plan_denominators():
    _,metrics,s,c=values('missing_holdout')
    assert metrics['M01']==784/912 and metrics['M06']==528/656
    assert metrics['M09']==2/3 and metrics['M07']==1  # Conditional pass fraction, not 3/3 coverage.
    assert s['sessions'][3]['missing_samples']==128
    _,metrics,s,c=values('saturated_samples')
    assert metrics['M02']==2/912 and metrics['M06']==655/656
    assert metrics['M09']==2/3
    assert s['sessions'][0]['eligible_magnetic_samples']==127


@pytest.mark.parametrize('field,value',[
    ('reference_valid',False),('reference_independent',False),('reference_used_for_fit',True),
    ('reference_source_id','fixture_adc_observation'),('magnetic_source_id',None),
    ('reference_frame_verified',False),('reference_clock_verified',False),
    ('geometry_verified',False),('reference_bound_ut',None),('reference_delay_s',None)])
def test_missing_reference_conditions_do_not_become_zero_error(field,value):
    rows,c=m.fixture()
    for r in rows:
        if r['split']=='HOLDOUT':r[field]=value
    _,metrics,s=m.analyze(rows,c)
    assert s['profile'] is not None
    assert metrics['M05']['value'] is None and metrics['M06']['value']==0
    assert metrics['M09']['value']==0


def test_native_voltage_only_does_not_reconstruct_counts_or_zero_saturation():
    rows,c=m.fixture()
    for r in rows:
        r.update(sample_native_ns=None,acquisition_clock_id=None,sample_time_role='STORED_UNIFORM_GRID_ORIGINAL_CLOCK_UNRECORDED')
        for a in 'xyz':r['counts_'+a]=None
    result,metrics,summary=m.analyze(rows,c)
    assert metrics['M02']['value'] is None
    assert metrics['M02']['missing_reason']=='NATIVE_ADC_COUNTS_NOT_RECORDED'
    assert all(r['adc_rounding_component_bound_ut'] is None for r in result)
    assert summary['adc_rounding_component_bound_ut'] is None


def test_four_directions_do_not_identify_nine_parameter_ellipsoid():
    rows,c=m.fixture()
    directions=[{k:rows[i][k] for k in ['counts_x','counts_y','counts_z','voltage_x','voltage_y','voltage_z']} for i in range(4)]
    for i,r in enumerate(rows):
        if r['split']=='TRAIN':r.update(directions[i%4])
    _,_,s=m.analyze(rows,c)
    assert s['profile'] is None and s['fit_reasons']==['TRAINING_GEOMETRY_RANK_DEFICIENT']


@pytest.mark.parametrize('change',['counts_voltage','native_float','native_reset','negative_error_bound','source_hash'])
def test_native_transfer_clock_and_frozen_source_conflicts_fail(change):
    rows,c=m.fixture()
    if change=='counts_voltage':rows[0]['voltage_x']+=.1
    if change=='native_float':rows[0]['sample_native_ns']=float(rows[0]['sample_native_ns'])
    if change=='native_reset':rows[1]['sample_native_ns']=rows[0]['sample_native_ns']
    if change=='negative_error_bound':c['sessions'][0]['maximum_native_grid_error_ns']=-1
    if change=='source_hash':c['vendor_hashes']['calibration']='0'*64
    with pytest.raises(ValueError):m.analyze(rows,c)


@pytest.mark.parametrize('case',['default','axis_reversed','unknown_scale','missing_holdout'])
def test_two_scientific_figures_have_explicit_missing_and_uncertainty_scope(case):
    import matplotlib.pyplot as plt
    rows,_,s,c=values(case)
    for figure in ['AE-S6-01-F01','AE-S6-01-F02']:
        fig,details=m.render(rows,c,figure,s,'SYNTHETIC; field NOT_RUN')
        assert not text_bounds(fig)['text_outside_canvas']
        assert details['total_uncertainty_ut'] is None
        assert details['representative_acquisition_id']=='holdout_ac'
        assert fig.axes[0].get_xlim()==(0,(127 if figure.endswith('F02') else 399)/2000)
        if figure.endswith('F02'):assert fig.axes[1].get_xlim()==(0,399/2000)
        if case=='unknown_scale' and figure.endswith('F02'):
            assert all(len(ax.get_yticks())==0 for ax in fig.axes)
        plt.close(fig)


def test_pipeline_contract_source_freeze_and_failed_leakage(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path))
    for case in ['default','session_alias']:
        run=pipeline.create_fixture('AE-S6-01',case,42)
        protected=core.read_json(run/'manifest.final.yaml')['raw_hashes']
        revision=pipeline.analyze(run)
        assert core.read_json(revision/'quality.json')['status']==('PASS' if case=='default' else 'FAIL')
        if case=='default':
            assert core.read_json(revision/'magnetic_summary.json')['profile']
            assert core.read_json(revision/'calibration_profile.json')['selected_for_device']=='NOT_SELECTED'
        else:
            assert core.read_json(revision/'metrics.json')=={}
            assert not (revision/'magnetic_summary.json').exists()
            with pytest.raises(ValueError):pipeline.plot(run,'AE-S6-01-F01')
        assert all(core.digest(run/name)==sha for name,sha in protected.items())
        assert not core.verify(run)
