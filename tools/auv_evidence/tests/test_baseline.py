import copy
import math

import pytest

from tools.auv_evidence import baseline as b,core,pipeline


def rehash(rows,c):
    for r in rows:r['profile_sha256']=b.fingerprint(c['attempt_profiles'][r['attempt_id']])


def test_hand_computed_signed_pair_results_keep_full_window_failure():
    raw,c=b.fixture();s,m=b.summarize(raw,c)
    assert [m[f'M{i:02}']['value'] for i in (1,2,3,4,5,7,8,9)]==[1,1,2/3,-1/3,-.5,1,1,1]
    assert m['M06']['value']==pytest.approx(-.05)
    assert s['pairs'][2]['candidate']['outcome']=='failure'
    assert s['pairs'][2]['performance_eligible'] and s['pairs'][2]['error_delta_m']==1
    assert m['M05']['denominator']==3 and m['M03']['outcome_counts']=={'success':2,'failure':1}
    assert all(m[k]['threshold_status']=='UNSET' for k in m)


def test_missing_failed_attempt_never_improves_documented_success_denominator():
    raw,c=b.fixture('missing_failed_run');s,m=b.summarize(raw,c)
    assert m['M03']['value']==2/3 and m['M03']['denominator']==3
    assert m['M08']['value']==2/3 and m['M09']['value']==5/6
    missing=next(a for a in s['attempts'] if a['attempt_id']=='p2_candidate')
    assert missing['outcome']=='not_recorded' and missing['recorded_cycles']==0
    assert 'MISSING_PLANNED_ATTEMPT' in missing['reasons'] and not missing['unassisted_documented_success']
    assert m['M05']['all_matched_pairs']==3 and m['M05']['denominator']==2


@pytest.mark.parametrize('scenario,reason',[
    ('manual_baseline','NOT_AUTONOMOUS'),('unsafe_baseline','SAFETY_PROFILE_UNVERIFIED_OR_DISABLED'),
])
def test_manual_or_unsafe_is_capability_context_never_algorithm_performance(scenario,reason):
    raw,c=b.fixture(scenario);s,m=b.summarize(raw,c)
    assert m['M01']['value']==0 and m['M09']['value']==1
    assert all(m[f'M{i:02}']['value'] is None for i in range(2,9))
    assert all(any(reason in r for r in p['condition_exclusions']) for p in s['pairs'])


@pytest.mark.parametrize('key,value',[
    ('low_level_sha256','0'*64),('plant_parameters',{'different':'plant'}),('route_sha256','1'*64),
    ('environment_sha256','2'*64),('initial_state_sha256','3'*64),('target_speed_mps',2.),
    ('speed_authority','VARIABLE_THRUST'),('safety_profile_sha256','4'*64),('input_realization_sha256','5'*64),
    ('measurement_host_id','other_host'),('error_definition','other_error'),('latency_scope','other_scope'),
    ('outcome_scope','other_scope'),
])
def test_each_frozen_condition_excludes_mismatch_with_full_plan(key,value):
    raw,c=b.fixture();c['attempt_profiles']['p1_candidate'][key]=value;rehash(raw,c)
    s,m=b.summarize(raw,c)
    assert m['M01']['value']==2/3 and m['M01']['denominator']==3
    assert 'MISMATCH:'+key in s['pairs'][1]['condition_exclusions']
    assert m['M05']['value']==.25  # Both favorable and unfavorable remaining differences retained.


def test_period_or_cycle_plan_mismatch_never_hidden_by_retiming():
    raw,c=b.fixture();p=c['attempt_profiles']['p1_candidate'];p['period_s']=2.;p['evaluation_window_s']=[0.,6.]
    for r in raw:
        if r['attempt_id']=='p1_candidate':r['cycle_elapsed_s']*=2
    rehash(raw,c);s,m=b.summarize(raw,c)
    assert 'MISMATCH:period_s' in s['pairs'][1]['condition_exclusions'] and m['M01']['value']==2/3


def test_duplicate_copies_retained_and_conflicting_copies_refused():
    raw,c=b.fixture('duplicate_copy');out,m=b.analyze(raw,c);s,_=b.summarize(out,c)
    assert len(out)==28 and sum(r['duplicate_import_copy'] for r in out)==4
    assert len(s['attempts'])==6 and s['duplicate_copy_records']==4 and m['M03']['value']==2/3
    raw,c=b.fixture('conflicting_duplicate')
    with pytest.raises(ValueError,match='conflicting duplicate'):b.summarize(raw,c)


def test_intervention_withdraws_autonomous_success_and_performance_but_keeps_attempt():
    raw,c=b.fixture('intervened_run');s,m=b.summarize(raw,c)
    assert m['M03']['value']==1/3 and m['M04']['value']==-2/3 and m['M08']['value']==2/3
    assert m['M05']['value']==.25
    assert s['pairs'][1]['candidate']['interventions']==1 and 'HUMAN_INTERVENTION' in s['pairs'][1]['candidate']['reasons']


def test_unknown_latency_does_not_withdraw_valid_error_or_control():
    raw,c=b.fixture()
    for r in raw:r['solve_clock_verified']=False
    s,m=b.summarize(raw,c)
    assert m['M05']['value']==-.5 and m['M06']['value']==pytest.approx(-.05)
    assert m['M07']['value'] is None and m['M08']['value']==0
    assert all(not a['latency_eligible'] and a['error_eligible'] for a in s['attempts'])


@pytest.mark.parametrize('change',[
    {'solve_start_ns':1700000000000000001.0}, {'solve_end_ns':'1'},
    {'solve_start_ns':-1},{'solve_clock_verified':False}, {'latency_kind':'UNKNOWN'},
])
def test_bad_native_timing_retains_other_metric_denominators(change):
    raw,c=b.fixture();raw[0].update(change);s,m=b.summarize(raw,c)
    assert m['M05']['denominator']==3 and m['M07']['denominator']==2
    assert m['M08']['value']==2/3


def test_wrapped_heading_rate_not_angle_variance_or_discontinuity():
    raw,c=b.fixture()
    for r in raw:r['heading_command_rad']=math.pi-.1 if r['cycle_id']%2==0 else -math.pi+.1
    s,m=b.summarize(raw,c)
    assert all(a['command_rate_rms_radps']==pytest.approx(.2) for a in s['attempts'])
    assert m['M06']['value']==pytest.approx(0)


@pytest.mark.parametrize('key,value,reason',[
    ('attempt_id','unplanned','unplanned'),('pair_id','other','identity'),
    ('canonical_attempt_id','copied_wrong','identity'),('profile_sha256','0'*64,'profile'),
    ('cycle_id',99,'unplanned cycle'),('cycle_elapsed_s',.5,'time grid'),
    ('source_kind','REAL','source grades'),
])
def test_source_identity_and_plan_changes_rejected(key,value,reason):
    raw,c=b.fixture();raw[0][key]=value
    with pytest.raises(ValueError,match=reason):b.summarize(raw,c)


def test_real_rows_cannot_use_numeric_low_level_identity():
    raw,c=b.fixture()
    for r in raw:r['source_kind']='REAL'
    with pytest.raises(ValueError,match='real firmware'):b.summarize(raw,c)


def test_same_underlying_attempt_cannot_inflate_independent_plan():
    raw,c=b.fixture();c['attempt_profiles']['p1_baseline']['canonical_attempt_id']='p0_baseline'
    with pytest.raises(ValueError,match='canonical attempt'):b.summarize(raw,c)


@pytest.mark.parametrize('scenario',['default','manual_baseline','missing_failed_run','duplicate_copy'])
def test_actual_sealed_pipeline_semantic_capability_table_and_figure(scenario,tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path));monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    r=pipeline.create_fixture('AE-S5-02',scenario,42);rawhash=core.digest(r/'raw/records.jsonl')
    d=pipeline.analyze(r);m=core.read_json(d/'metrics.json')
    assert core.read_json(d/'quality.json')['status']=='PASS' and m
    table=core.read_records(d/'AE-S5-02-T01.csv')
    assert len(table)==5 and 'capability' in table[0] and 'cycle_id' not in table[0]
    assert all(row['original_system_status']=='UNVERIFIED_DEVICE_OR_FIRMWARE' for row in table)
    assert core.read_json(d/'AE-S5-02-T01.json')['table_evidence_kind']=='REPOSITORY_SOURCE_AUDIT_NOT_HARDWARE'
    fig=pipeline.plot(r,'AE-S5-02-F01');meta=core.read_json(fig/'AE-S5-02-F01.json')
    assert not meta['render_check']['text_outside_canvas']
    assert meta['selection_and_exclusions']['recipe_sha256']==core.digest(b.__file__)
    rep=pipeline.report(r);assert 'firmware/PID/allocation placement remains UNVERIFIED' in (rep/'paper.md').read_text()
    assert core.digest(r/'raw/records.jsonl')==rawhash and not core.verify(r)


def test_conflicting_copy_cannot_generate_metrics_table_or_plot(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path));monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    r=pipeline.create_fixture('AE-S5-02','conflicting_duplicate',42);d=pipeline.analyze(r)
    assert core.read_json(d/'quality.json')['status']=='FAIL' and core.read_json(d/'metrics.json')=={}
    assert not (d/'AE-S5-02-T01.csv').exists()
    with pytest.raises(ValueError,match='BLOCKED_DATA'):pipeline.plot(r,'AE-S5-02-F01')
    assert core.read_json(pipeline.report(r)/'claim_links.json')['status']=='NOT_EVALUABLE'


def test_unproven_capability_input_is_explicit_failure_not_fabricated_table(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path));monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(b,'freeze_capabilities',lambda run:None)
    r=pipeline.create_fixture('AE-S5-02','default',42);d=pipeline.analyze(r)
    q=core.read_json(d/'quality.json')
    assert q['status']=='FAIL' and 'MISSING_FROZEN_CAPABILITY_SOURCE_INVENTORY' in q['comparison_issues']
    assert core.read_json(d/'metrics.json')=={} and not (d/'AE-S5-02-T01.csv').exists()


def test_capability_uses_frozen_source_bytes_and_detects_tamper(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path));monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    r=pipeline.create_fixture('AE-S5-02','default',42);table=b.capability_table(r)
    assert all(x['new_system_status']=='SOURCE_PRESENT_NOT_DEPLOYMENT_PROOF' for x in table[:-1])
    p=r/table[0]['frozen_path'];p.write_bytes(p.read_bytes()+b'\n# tamper\n')
    assert core.verify(r)
    with pytest.raises(ValueError,match='changed'):b.capability_table(r)


def test_real_bounded_existing_model_capture_separates_simulation_and_host_timing(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path));monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    r=b.capture(pairs=2,cycles=4);rows=core.read_records(r/'raw/records.jsonl');c=core.read_json(r/'config_snapshot/config.json')
    initial=core.read_json(r/'manifest.initial.yaml')
    assert len(rows)==16 and initial['source_kind']=='SIMULATION' and initial['actuation_state']=='NONE'
    assert initial['field_release_authorized'] is False and all(x['source_stamp_ns'] is None for x in rows)
    assert all(x['latency_kind']=='REAL_HOST_COUNTERS_ON_SIMULATION' for x in rows)
    for arm in ('baseline','candidate'):
        first=next(x for x in rows if x['pair_id']=='p0' and x['arm']==arm and x['cycle_id']==0)
        assert first['route_sample_distance_m']==pytest.approx(.4)
    assert all(x['state_speed']==pytest.approx(1.35) and x['thrust_command']==pytest.approx(12*1.35**2) for x in rows)
    assert c['execution_order'][0]['arms']!=c['execution_order'][1]['arms']
    assert all(p['route_sha256']==core.digest(r/'raw/path.json') for p in c['attempt_profiles'].values())
    d=pipeline.analyze(r);m=core.read_json(d/'metrics.json')
    assert core.read_json(d/'quality.json')['status']=='PASS'
    assert 'executed existing offline guidance/plant' in core.read_json(d/'analysis_manifest.json')['claim_scope']
    assert all(m['AE-S5-02-'+k]['value']==1 for k in ('M01','M02','M03','M08','M09'))
    assert all(m['AE-S5-02-'+k]['value'] is not None for k in ('M05','M06','M07'))
    fig=pipeline.plot(r,'AE-S5-02-F01');meta=core.read_json(fig/'AE-S5-02-F01.json')
    assert meta['coordinate_frame']=='SCRIPT_LOCAL_XY; ENU/NED not established'
    assert 'executed existing tangent/LOS' in meta['allowed_claim']
    rep=pipeline.report(r);assert 'executed existing offline tangent/LOS' in core.read_json(rep/'report_manifest.json')['software_scope']
    assert not core.verify(r)


def test_model_failure_preserves_partial_records_and_aborted_scope(tmp_path,monkeypatch):
    old=b.existing_benchmark()
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path));monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    original=old.plant_step;calls=[]
    def fail(*args,**kwargs):
        calls.append(1)
        if len(calls)==3:raise RuntimeError('injected model failure')
        return original(*args,**kwargs)
    monkeypatch.setattr(old,'plant_step',fail)
    with pytest.raises(RuntimeError,match='injected'):b.capture(pairs=1,cycles=4)
    r=next((tmp_path/'simulation').iterdir())
    assert core.read_json(r/'manifest.final.yaml')['status']=='ABORTED'
    rows=core.read_records(r/'raw/records.jsonl');assert len(rows)==2
    s,m=b.summarize(rows,core.read_json(r/'config_snapshot/config.json'))
    assert m['M02']['value']==0 and s['attempts'][0]['recorded_cycles']==2
    assert not core.verify(r)


def test_legacy_benchmark_import_does_not_change_plot_style():
    import matplotlib
    before=matplotlib.rcParams.copy()
    b.existing_benchmark()
    assert matplotlib.rcParams['font.size']==before['font.size']
    assert matplotlib.rcParams['font.family']==before['font.family']


def test_missing_entire_representative_pair_retains_planned_denominator_and_display_window():
    import matplotlib.pyplot as plt
    raw,c=b.fixture();raw=[r for r in raw if r['pair_id']!='p0']
    s,m=b.summarize(raw,c)
    assert m['M01']['value']==1 and m['M09']['value']==4/6
    assert m['M02']['value']==2/3 and m['M03']['value']==1/3
    fig,details=b.render(raw,c,'AE-S5-02-F01','SYNTHETIC; target NOT_RUN')
    for ax in fig.axes[-2:]:
        lo,hi=ax.get_xlim();assert lo<=0 and hi>=3
    plt.close(fig)


def test_plot_exposes_failure_and_unobserved_counts_without_relabeling():
    import matplotlib.pyplot as plt
    for scenario,fragment in [('default','unobserved 0, observed non-success 1'),('missing_failed_run','unobserved 1, observed non-success 0')]:
        raw,c=b.fixture(scenario);rows,_=b.analyze(raw,c)
        fig,meta=b.render(rows,c,'AE-S5-02-F01','SYNTHETIC; target NOT_RUN')
        assert fragment in fig._suptitle.get_text() and 'C 2/3' in fig._suptitle.get_text()
        assert len(meta['observed_outcomes'])==6
        plt.close(fig)
