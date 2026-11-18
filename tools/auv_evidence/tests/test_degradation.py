import copy
import csv
import math

import pytest

from tools.auv_evidence import core,degradation as d,pipeline


@pytest.fixture(scope='module')
def captures():
    result={}
    for scenario in d.SCENARIOS:
        rows,c=d.fixture(scenario);d.bind_session(rows,'AES_TEST')
        result[scenario]=(rows,c)
    return result


def sample(captures,scenario='default'):
    return copy.deepcopy(captures[scenario])


def test_complete_actual_pipeline_retains_cached_acceptance_negative_and_hand_counted_recovery(captures):
    rows,c=sample(captures);s,m=d.summarize(rows,c)
    fault=[r for r in rows if r['window_id']=='degradation']
    assert len(fault)==20 and sum(r['output_mode']=='track' and r['lateral_valid'] for r in fault)==7
    assert sum(r['safe_lock'] and r['guidance_speed_mps']==0 for r in fault)==13
    assert m['M02']['value']==7/20 and m['M02']['denominator']==20
    assert m['M09']['value']==13/20 and m['M04']['value']==pytest.approx(74.2-41.4)
    assert m['M05']['value']==1 and m['M05']['denominator']==1
    assert m['M06']['denominator']==382 and m['M08']['denominator']==40
    assert m['M07']['value'] is None
    assert s['recovery']['first_recovered_sample']=='371'
    assert all(r['physical_feedback'] is None for r in rows)


def test_actual_full_public_step_called_for_every_planned_tick(monkeypatch):
    modules,_=d.vendor();klass=modules['v2.pipeline'].AuvMagTrackingPipelineV2
    original=klass.step_with_guidance;calls=[]
    def observed(self,*args,**kwargs):
        calls.append(tuple(type(a).__name__ for a in args))
        return original(self,*args,**kwargs)
    monkeypatch.setattr(klass,'step_with_guidance',observed)
    rows,c=d.fixture('default')
    assert len(calls)==len(rows)==382
    assert all(c==('NavigationInput','MagneticInput') for c in calls)
    assert any(r['output_mode']=='hold' for r in rows)


def test_target_absence_and_false_peak_are_different_actual_input_results(captures):
    absent,ca=sample(captures,'source_absent');peak,cp=sample(captures,'false_peak')
    _,ma=d.summarize(absent,ca);_,mp=d.summarize(peak,cp)
    assert ma['M01']['value']==ma['M02']['value']==0
    assert mp['M01']['value']==39/40 and mp['M02']['value']==1
    assert not any(r['lateral_valid'] for r in absent)
    assert any(r['lateral_valid'] for r in peak)
    # Geometric acceptance of a non-target peak is a retained limitation,
    # never a fabricated named-source classifier or field success.
    assert mp['M07']['value'] is None and cp['labels']['kind'].startswith('SYNTHETIC')


@pytest.mark.parametrize('scenario',['unknown_labels','labels_from_estimate'])
def test_unknown_or_algorithm_derived_labels_never_yield_error_rates_or_change_algorithm(captures,scenario):
    rows,c=sample(captures,scenario);base,_=sample(captures)
    s,m=d.summarize(rows,c)
    assert all(m[k]['value'] is None for k in ('M01','M02','M03','M04','M05'))
    assert m['M08']['value']==0 and m['M08']['denominator']==40
    assert [r['input_sha256'] for r in rows]==[r['input_sha256'] for r in base]
    assert [r['output_sha256'] for r in rows]==[r['output_sha256'] for r in base]
    assert c['labels']['used_by_algorithm'] is False


def test_missing_recovery_keeps_full_plan_and_withholds_timing_and_success(captures):
    rows,c=sample(captures,'missing_recovery_sample');s,m=d.summarize(rows,c)
    assert m['M04']['value'] is None and m['M05']['value'] is None
    assert m['M05']['denominator']==1 and m['M06']['value']==381/382
    window=next(w for w in s['windows'] if w['window_id']=='restoration')
    assert window['planned']==165 and window['recorded']==164 and window['missing']==1
    assert s['recovery']['reason']=='INCOMPLETE_PLANNED_RECOVERY_WINDOW'


def test_missing_bad_sample_cannot_improve_false_acceptance_point_estimate(captures):
    rows,c=sample(captures);rows=[r for r in rows if r['sample_id']!='190']
    _,m=d.summarize(rows,c)
    assert m['M02']['value'] is None and m['M02']['denominator']==20
    assert m['M02']['lower_bound']==6/20 and m['M02']['upper_bound']==7/20
    assert m['M02']['unobserved']==1


@pytest.mark.parametrize('scenario',['short_loss','background_change'])
def test_unwithdrawn_cached_geometry_cannot_be_relabelled_as_successful_recovery(captures,scenario):
    rows,c=sample(captures,scenario);s,m=d.summarize(rows,c)
    assert m['M02']['value']==1
    assert m['M04']['value'] is None and m['M05']['value'] is None
    assert s['recovery']['reason']=='NO_OBSERVED_WITHDRAWAL_DURING_DEGRADATION'


def test_low_navigation_quality_zero_guidance_and_multi_source_rejection_are_native_results(captures):
    rows,c=sample(captures,'low_quality');s,m=d.summarize(rows,c)
    assert m['M02']['value']==0 and m['M09']['value']==1
    assert all(r['continuity_reason']=='navigation_uncertain' for r in rows if r['window_id']=='degradation')
    rows,c=sample(captures,'multiple_sources');_,m=d.summarize(rows,c)
    assert m['M02']['value']==0 and not any(r['lateral_valid'] for r in rows)


def test_sustained_degradation_withholds_recovery_without_inventing_restored_inputs(captures):
    rows,c=sample(captures,'no_recovery');s,m=d.summarize(rows,c)
    assert m['M04']['value'] is None and m['M05']['value'] is None
    assert s['recovery']['independently_labelled_restoration'] is False
    assert m['M02']['denominator']==30 and m['M02']['value']==7/30
    assert all(r['guidance_speed_mps']==0 for r in rows if r['window_id']=='post_recovery')


@pytest.mark.parametrize('change',['mixed_session','source_grade','row_label','output','input','clock',
                                   'duplicate','unplanned','order','plan_group','plan_missing','physical_feedback'])
def test_invalid_origin_payload_or_plan_is_rejected_before_metrics(captures,change):
    rows,c=sample(captures)
    if change=='mixed_session':rows[190]['capture_session_id']='OTHER'
    if change=='source_grade':rows[190]['source_kind']='REAL'
    if change=='row_label':rows[190]['target_trackable']=True
    if change=='output':rows[190]['guidance_speed_mps']=100
    if change=='input':rows[190]['input_payload']['magnetic']['time_s']=0
    if change=='clock':rows[190]['t_ns']=38_000_000_000.0
    if change=='duplicate':rows.append(copy.deepcopy(rows[-1]))
    if change=='unplanned':rows[-1]['sample_id']='UNKNOWN'
    if change=='order':rows[180],rows[181]=rows[181],rows[180]
    if change=='plan_group':c['planned_samples'][190]['window_id']='baseline'
    if change=='plan_missing':del c['planned_samples'][250]
    if change=='physical_feedback':rows[190]['physical_feedback']=0.
    with pytest.raises(ValueError):d.summarize(rows,c)


def test_native_nonfinite_values_are_preserved_as_explicit_repr_not_zero():
    assert d.native(float('inf'))=={'nonfinite_repr':'inf'}
    assert d.native(float('nan'))=={'nonfinite_repr':'nan'}


def test_plot_missing_tick_break_and_unknown_labels_no_fictitious_axis(captures):
    import matplotlib.pyplot as plt
    rows,c=sample(captures,'missing_recovery_sample');out,_=d.analyze(rows,c)
    fig,details=d.render(out,c,'AE-S6-04-F01','SYNTHETIC / DIRECT')
    assert len(fig.axes[0].lines[0].get_xdata())==382
    assert math.isnan(fig.axes[0].lines[0].get_ydata()[250])
    assert details['analysis_time_window_ns']==['0','76200000000']
    plt.close(fig)
    rows,c=sample(captures,'unknown_labels');out,_=d.analyze(rows,c)
    fig,_=d.render(out,c,'AE-S6-04-F01','SYNTHETIC / DIRECT')
    assert len(fig.axes[2].get_yticks())==0
    plt.close(fig)


@pytest.mark.parametrize('scenario',['default','mixed_session'])
def test_actual_sealed_pipeline_semantic_table_frozen_vendor_and_failure(tmp_path,monkeypatch,scenario):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    run=pipeline.create_fixture('AE-S6-04',scenario,42);rev=pipeline.analyze(run)
    assert not core.verify(run)
    contract=core.read_json(run/'raw/degradation_source_contract.json')
    assert contract['sources'] and contract['label_inputs_consumed'] is False
    quality=core.read_json(rev/'quality.json');metrics=core.read_json(rev/'metrics.json')
    if scenario=='default':
        assert quality['status']=='PASS' and metrics['AE-S6-04-M02']['value']==7/20
        with (rev/'AE-S6-04-T01.csv').open() as handle:table=list(csv.DictReader(handle))
        assert len(table)==5 and sum(int(r['planned']) for r in table)==382
        assert next(r for r in table if r['window_id']=='degradation')['accepts_when_untrackable']=='7'
        assert len(core.read_json(rev/'degradation_summary.json')['windows'])==5
        frozen=next((run/'raw/reused_sources').rglob('pipeline.py'));frozen.write_text('tamper')
        assert core.verify(run)
    else:
        assert quality['status']=='FAIL' and metrics=={}
        assert not (rev/'AE-S6-04-T01.csv').exists()


def test_boolean_axes_are_categorical_and_guidance_has_zero_origin(captures):
    import matplotlib.pyplot as plt
    rows,c=sample(captures,'false_peak');out,_=d.analyze(rows,c)
    fig,_=d.render(out,c,'AE-S6-04-F01','SYNTHETIC / DIRECT')
    assert list(fig.axes[2].get_yticks())==[0,1]
    assert list(fig.axes[3].get_yticks())==[0,1]
    assert fig.axes[5].get_ylim()[0]==0
    assert len(fig.axes[6].get_yticks())==0
    plt.close(fig)


def test_quality_panel_preserves_original_api_age_and_navigation_uncertainty(captures):
    import matplotlib.pyplot as plt
    rows,c=sample(captures);out,_=d.analyze(rows,c)
    fig,meta=d.render(out,c,'AE-S6-04-F01','SYNTHETIC / DIRECT')
    assert fig.axes[1].lines[0].get_ydata()[190]==pytest.approx(.8)
    assert meta['derived_units']['input_age_s']=='s'
    plt.close(fig)
    rows,c=sample(captures,'low_quality');out,_=d.analyze(rows,c)
    fig,_=d.render(out,c,'AE-S6-04-F01','SYNTHETIC / DIRECT')
    assert fig.axes[-1].lines[0].get_ydata()[190]==10.
    assert fig.axes[-1].get_ylabel()=='Sigma (m)'
    plt.close(fig)
