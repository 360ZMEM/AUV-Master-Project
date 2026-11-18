import copy
import math

import pytest

from tools.auv_evidence import core,inspection_route as ir,pipeline


def sample(scenario='default'):
    rows,c=ir.fixture(scenario);ir.bind_session(rows,'AES__TEST')
    return rows,c


def test_complete_numeric_trace_with_hand_computed_core_error_and_full_denominators():
    rows,c=sample();out,m=ir.analyze(rows,c)
    # Four clipped 0.08 m steps, then y *= 0.84 down to the vendor 0.02 m deadband.
    q=.84;n=math.ceil(math.log(.02/.4032)/math.log(q))
    expected=math.sqrt((.4032**2*(1-q**(2*n))/(1-q*q)+(.4032*q**n)**2*(96-n))/96)
    assert m['M04']['value']==pytest.approx(expected)
    assert m['M04']['denominator']==96 and m['M08']['denominator']==960
    assert m['M01']['value']==pytest.approx(1.8) and m['M02']['value']==pytest.approx(.2)
    assert m['M03']['value']==0 and m['M07']['value']==1
    assert [m[k]['value'] for k in ('M05','M06','M08','M09')]==[1,1,1,1]
    assert m['M11']['value'] is None and all(r['chain_complete'] for r in out)
    assert out[0]['chain']['observation']['stamp_ns']=='1800000000000000001'


@pytest.mark.parametrize('layer',ir.LAYERS)
def test_each_missing_execution_or_input_layer_remains_in_its_planned_denominator(layer):
    rows,c=sample()
    for r in rows:r['chain'][layer]=None
    out,m=ir.analyze(rows,c)
    assert m['M07']['value']==0 and m['M05']['value']==0
    assert ir.summary(out,c)['layers'][layer]=={'eligible':0,'denominator':120}
    assert m['M08']['denominator']==960 and m['M11']['value'] is None


@pytest.mark.parametrize('field,value',[
    ('parent_id','ANOTHER_REQUEST'),('stamp_ns',1800000000000000001.0),
    ('stamp_ns','1'),('stamp_ns','9999999999999999999'),('clock_id','UNMAPPED'),
    ('recorded',False),('payload',{'surge_mps':100,'lateral_mps':0}),
])
def test_clock_parent_native_type_or_payload_failure_withdraws_complete_trace(field,value):
    rows,c=sample();rows[30]['chain']['pc104'][field]=value
    out,m=ir.analyze(rows,c)
    assert not out[30]['chain_complete'] and m['M07']['value']==0
    assert m['M08']['value']<1 and m['M08']['denominator']==960


@pytest.mark.parametrize('field,value',[('session_id','AES__OTHER'),('source_kind','REAL')])
def test_never_combine_other_capture_or_source_grade(field,value):
    rows,c=sample();rows[30]['chain']['pc104'][field]=value
    with pytest.raises(ValueError,match='mixed layer'):ir.analyze(rows,c)


def test_missing_core_sample_cannot_improve_conditional_error_or_coverage_denominator():
    rows,c=sample('missing_core_sample');out,m=ir.analyze(rows,c)
    assert m['M04']['value'] is None and m['M04']['denominator']==96
    assert m['M05']['value']==94/96 and m['M09']['value']==119/120
    assert m['M08']['value']==952/960 and m['M07']['value']==0
    assert out[30]['model_motion_consistent'] is None


def test_perfect_predefined_path_cannot_be_claimed_as_observation_driven_inspection():
    rows,c=sample('preset_route');c['initial_pose_m'][1]=0.
    for r in rows:
        r['pose_north_m']=0.;r['chain']['motion']['payload']['north_m']=0.
    out,m=ir.analyze(rows,c)
    assert m['M04']['value']==0 and m['M06']['value']==.9  # First two cells were traversed before Track.
    assert m['M07']['value']==0 and m['M05']['value']==0
    assert all('OBSERVATION_DEPENDENCE_NOT_ESTABLISHED' in r['inspection_exclusions'] for r in out)


def test_reference_withdrawal_does_not_erase_valid_record_association():
    rows,c=sample('no_reference');out,m=ir.analyze(rows,c)
    assert m['M08']['value']==1 and m['M05']['value']==1
    assert m['M04']['value'] is None and m['M06']['value'] is None and m['M07']['value']==0


@pytest.mark.parametrize('scenario',['unverified_clock','human_intervention','wrong_parent','altered_motion'])
def test_other_negative_cases_never_certify_model_task_or_physical_mission(scenario):
    rows,c=sample(scenario);out,m=ir.analyze(rows,c)
    assert m['M07']['value']==0 and m['M11']['value'] is None
    if scenario=='human_intervention':assert m['M10']['value']==1


def test_nonzero_command_without_admission_is_not_hidden_outside_core_track_window():
    rows,c=sample();rows[-1]['surge_setpoint_mps']=.1
    for layer in ('setpoint','bridge','pc104','stm32'):
        rows[-1]['chain'][layer]['payload']['surge_mps']=.1
    rows[-1]['pose_east_m']+=.02;rows[-1]['chain']['motion']['payload']['east_m']+=.02
    out,m=ir.analyze(rows,c)
    assert m['M05']['value']==1 and m['M07']['value']==0
    assert 'SETPOINT_WITHOUT_DECLARED_ADMISSION' in out[-1]['inspection_exclusions']


def test_existing_components_respond_to_actual_input_perturbation_in_software():
    modules,_=ir.vendor();cfg=modules['config'].DetectionConfig(min_ready_samples=5)
    detector=modules['detection'].MagneticDetector(cfg);machine=modules['state_machine'].V2StateMachine()
    for i in range(120):
        detection=detector.update(i/5,0.)
        decision=machine.update(detected=detection.detected,scan_complete=detection.detected,lateral_valid=detection.detected)
        assert decision.phase.name=='SEARCH'
    correction=modules['tracking'].compute_tracking_correction
    tracking=modules['config'].TrackingConfig()
    assert correction(1.,.9,tracking).lateral_correction_m==-correction(-1.,.9,tracking).lateral_correction_m
    assert correction(0.,.9,tracking).lateral_correction_m==0


@pytest.mark.parametrize('change',['duplicate_plan','empty_core','time_grid','duplicate_row','row_order','null_pose'])
def test_malformed_full_plan_or_required_values_fail_before_metric_computation(change):
    rows,c=sample()
    if change=='duplicate_plan':c['planned_samples'][1]['sample_id']='0'
    if change=='empty_core':c['core_track_window_s']=[3.01,3.02]
    if change=='time_grid':c['dt_s']=.1
    if change=='duplicate_row':rows.append(copy.deepcopy(rows[-1]))
    if change=='row_order':rows[0],rows[1]=rows[1],rows[0]
    if change=='null_pose':rows[0]['pose_north_m']=None
    with pytest.raises(ValueError):ir.analyze(rows,c)


def test_render_preserves_missing_planned_sample_as_gap_and_native_units():
    import matplotlib.pyplot as plt
    rows,c=sample('missing_core_sample');out,_=ir.analyze(rows,c)
    fig,details=ir.render(out,c,'AE-S6-03-F02','SYNTHETIC / DIRECT')
    line=fig.axes[0].lines[0]
    assert len(line.get_xdata())==120 and math.isnan(line.get_ydata()[30])
    assert details['analysis_time_window_ns']==['200000000','24000000000']
    assert details['derived_units']['cross_track_m']=='m'
    plt.close(fig)


def test_missing_motion_never_amplifies_target_roundoff_or_places_unassociated_estimates():
    import matplotlib.pyplot as plt
    rows,c=sample('missing_pc104');out,_=ir.analyze(rows,c)
    fig,_=ir.render(out,c,'AE-S6-03-F01','SYNTHETIC / DIRECT')
    ax=fig.axes[0];lo,hi=ax.get_ylim()
    assert hi-lo>=2*c['corridor_half_width_m']
    assert any('No associated motion' in text.get_text() for text in ax.texts)
    assert len(ax.collections[0].get_offsets())==0
    plt.close(fig)


def test_absent_reference_panel_has_no_fictitious_value_ticks():
    import matplotlib.pyplot as plt
    rows,c=sample('no_reference');out,_=ir.analyze(rows,c)
    fig,_=ir.render(out,c,'AE-S6-03-F02','SYNTHETIC / DIRECT')
    assert len(fig.axes[3].get_yticks())==0
    plt.close(fig)


@pytest.mark.parametrize('scenario',['default','mixed_session'])
def test_cli_pipeline_contract_quality_frozen_sources_and_unknown_physical_result(tmp_path,monkeypatch,scenario):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    run=pipeline.create_fixture('AE-S6-03',scenario,42);rev=pipeline.analyze(run)
    quality=core.read_json(rev/'quality.json');m=core.read_json(rev/'metrics.json')
    assert not core.verify(run)
    assert len(list((run/'raw/reused_sources').rglob('*.py')))==5
    if scenario=='mixed_session':
        assert quality['status']=='FAIL' and m=={}
        with pytest.raises(ValueError):pipeline.plot(run,'AE-S6-03-F01')
    else:
        assert quality['status']=='PASS' and m['AE-S6-03-M11']['value'] is None
        assert core.read_json(rev/'inspection_summary.json')['planned_samples']==120
