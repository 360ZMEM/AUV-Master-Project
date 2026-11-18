import copy
import csv

import pytest

from tools.auv_evidence import attribution as a,core,pipeline,stages


@pytest.fixture(scope='module')
def captured():
    return {scenario:a.fixture(scenario) for scenario in a.SCENARIOS}


def example(captured,scenario='default'):
    rows,c=captured[scenario]
    return copy.deepcopy(rows),copy.deepcopy(c)


def test_existing_fits_recover_known_affine_mapping_and_final_plan_is_complete(captured):
    rows,c=example(captured);s,m=a.summarize(rows,c)
    assert len(rows)==33 and len(s['test_cases'])==9 and len(s['groups'])==3
    fit=c['executed_calibrations']['g1']['fits']['affine']
    assert fit['slope']==pytest.approx(.5,abs=.015)
    assert fit['intercept_m']==pytest.approx(-.35,abs=.08)
    assert m['M01']['value']<0 and m['M01']['denominator']==3
    assert all(m[k]['value']==1 for k in ('M02','M03','M04','M05','M06','M09'))
    assert m['M07']['value'] is None and m['M08']['value'] is None
    assert s['independent_physical_trials']==0


def test_metric_sign_and_equal_group_weight_from_hand_constructed_output_values(captured):
    # These are explicit unit-level metric stubs, not captured algorithm output
    # and never exported as an experimental run.
    rows,c=example(captured)
    for row in rows:
        if row['split']!='TEST':continue
        reference=row['reference_m']
        row['method_results']['constant']['payload']['vertical_separation_m']=reference+2
        row['method_results']['affine']['payload']['vertical_separation_m']=reference+(5 if row['group_id']=='g2' else 1)
        row['result_sha256']=a.sha(row['method_results'])
    summary,metrics=a.summarize(rows,c)
    assert [g['primary_mae_delta_m'] for g in summary['groups']]==[-1,-1,3]
    assert metrics['M01']['value']==pytest.approx(1/3)


def test_test_annotations_cannot_change_fit_parameters_or_runtime_outputs(captured):
    base,bc=example(captured);unknown,uc=example(captured,'unknown_reference')
    assert bc['executed_calibrations']==uc['executed_calibrations']
    assert [r['input_sha256'] for r in base]==[r['input_sha256'] for r in unknown]
    assert [r['result_sha256'] for r in base]==[r['result_sha256'] for r in unknown]
    _,m=a.summarize(unknown,uc)
    assert m['M01']['value'] is None and m['M09']['value']==0
    assert m['M02']['value']==m['M03']['value']==1


def test_runtime_original_apis_receive_no_final_test_truth(monkeypatch):
    modules,_=a.vendor();v=modules['shape_calibration'];counts={'constant':0,'affine':0}
    for arm,name in [('constant','estimate_with_calibrated_models'),('affine','estimate_with_affine_calibration')]:
        original=getattr(v,name)
        def observed(*args,_arm=arm,_original=original,**kwargs):
            counts[_arm]+=1
            assert set(kwargs)=={'baseline_nt','noise_nt','altitude_m','allow_simulation_calibration'}
            assert kwargs['allow_simulation_calibration'] is True
            return _original(*args,**kwargs)
        monkeypatch.setattr(v,name,observed)
    rows,c=a.fixture()
    assert counts=={'constant':9,'affine':9}
    assert c['executed_calibrations']['g0']['fits']['constant']['source']=='simulation'


@pytest.mark.parametrize('scenario',['leaked_test_label','split_alias','duplicate_content','wrong_version','mismatched_input','mixed_session'])
def test_leakage_alias_versions_inputs_and_sessions_are_rejected(captured,scenario):
    rows,c=example(captured,scenario)
    with pytest.raises(ValueError):a.summarize(rows,c)


def test_missing_whole_test_acquisition_withholds_primary_and_keeps_all_denominators(captured):
    rows,c=example(captured,'missing_test_record');s,m=a.summarize(rows,c)
    assert m['M01']['value'] is None and m['M01']['denominator']==3
    assert m['M02']['value']==m['M03']['value']==m['M04']['value']==8/9
    assert m['M05']['value']==2/3 and m['M06']['value']==32/33
    assert m['M02']['unrecorded']==1
    assert len(s['test_cases'])==9 and not s['primary_full_plan_evaluable']


def test_deleting_native_failures_cannot_improve_documented_coverage(captured):
    full,c=example(captured,'partial_native_failure');missing,mc=example(captured,'missing_failed_test')
    _,fm=a.summarize(full,c);s,mm=a.summarize(missing,mc)
    assert fm['M02']['value']==mm['M02']['value']==6/9
    assert fm['M03']['value']==mm['M03']['value']==6/9
    assert fm['M02']['observed_rejections']==3 and fm['M02']['unrecorded']==0
    assert mm['M02']['observed_rejections']==0 and mm['M02']['unrecorded']==3
    assert fm['M01']['value'] is None and mm['M01']['value'] is None
    assert len(s['test_cases'])==9 and mm['M06']['value']==30/33


def test_original_affine_range_rejection_and_common_wrong_shape_failure_are_preserved(captured):
    rows,c=example(captured,'out_of_range');s,m=a.summarize(rows,c)
    assert m['M02']['value']==1 and m['M03']['value']==0 and m['M01']['value'] is None
    assert all('width_outside_calibrated_range' in x['affine_reason_codes'] for x in s['test_cases'])
    rows,c=example(captured,'wrong_shape');_,m=a.summarize(rows,c)
    assert m['M02']['value']==m['M03']['value']==0


@pytest.mark.parametrize('change',['source','clock','output_hash','fit_binding','row_reference','unknown_plan','duplicate_record'])
def test_corrupt_provenance_clock_or_payload_never_reaches_metrics(captured,change):
    rows,c=example(captured)
    if change=='source':rows[0]['source_kind']='REAL'
    if change=='clock':rows[0]['t_ns']=0.0
    if change=='output_hash':rows[-1]['method_results']['affine']['payload']['valid']=False
    if change=='fit_binding':c['executed_calibrations']['g0']['train_input_digest']='0'*64
    if change=='row_reference':rows[-1]['reference_m']=999
    if change=='unknown_plan':rows[-1]['acquisition_id']='unplanned'
    if change=='duplicate_record':rows.append(copy.deepcopy(rows[-1]))
    with pytest.raises(ValueError):a.summarize(rows,c)


def test_direct_stage_recipe_does_not_need_cli_metadata_repair():
    rows,_,c=stages.fixtures('AE-S6-06');_,metrics=stages.analyze('AE-S6-06',rows,c)
    assert metrics['M06']['value']==1


def test_unknown_reference_plot_has_no_fictitious_error_ticks(captured):
    import matplotlib.pyplot as plt
    rows,c=example(captured,'unknown_reference');fig,meta=a.render(rows,c,'AE-S6-06-F01','SYNTHETIC / DIRECT')
    assert len(fig.axes[0].get_yticks())==0 and len(fig.axes[2].get_yticks())==0
    assert list(fig.axes[1].get_yticks())==[0,1]
    assert meta['analysis_time_window_ns']==['0','32000000000']
    plt.close(fig)


def test_all_rejected_group_annotations_remain_inside_actual_canvas(captured):
    import matplotlib.pyplot as plt
    from tools.auv_evidence.rendering import text_bounds
    rows,c=example(captured,'out_of_range');fig,_=a.render(rows,c,'AE-S6-06-F01','SYNTHETIC / DIRECT')
    assert not text_bounds(fig)['text_outside_canvas']
    assert list(fig.axes[2].get_xlim())==[-.6,2.6]
    plt.close(fig)


@pytest.mark.parametrize('scenario',['default','leaked_test_label'])
def test_actual_sealed_stage_semantic_table_and_quality_failure(tmp_path,monkeypatch,scenario):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    run=pipeline.create_fixture('AE-S6-06',scenario,42);revision=pipeline.analyze(run)
    assert not core.verify(run)
    quality=core.read_json(revision/'quality.json');metrics=core.read_json(revision/'metrics.json')
    if scenario=='default':
        assert quality['status']=='PASS' and metrics['AE-S6-06-M04']['value']==1
        with (revision/'AE-S6-06-T01.csv').open() as f:table=list(csv.DictReader(f))
        assert len(table)==3 and sum(int(r['planned_test_scans']) for r in table)==9
        assert all(r['physical_trials']=='0' and r['latency_delta_ms']=='' for r in table)
        contract=core.read_json(run/'raw/attribution_source_contract.json')
        assert len(contract['sources'])==4 and contract['runtime_test_truth_supplied'] is False
        assert contract['executed_sources']==contract['sources']
    else:
        assert quality['status']=='FAIL' and metrics=={}
        assert not (revision/'AE-S6-06-T01.csv').exists()
