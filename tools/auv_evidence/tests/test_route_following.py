"""Independent geometry oracles, no label leakage, missing/negative task evidence."""
import copy
import math

import numpy as np
import pytest

from tools.auv_evidence import core,pipeline,route_following as route


@pytest.fixture(scope='module')
def cases():
    return {name:route.analyze(*route.fixture(name)) for name in route.SCENARIOS if name not in {
        'polyline_bad_geometry','polyline_bad_source_version','polyline_bad_units'}}


def test_native_segment_projection_independent_closed_form_and_input_protection():
    p=np.array([2.,3.]);vertices=np.array([[0.,0.],[4.,0.]])
    before=p.copy(),vertices.copy()
    q,tangent,d,s,i=route.native.nearest_point_on_polyline(p,vertices)
    assert q.tolist()==[2.,0.] and d==3 and s==2 and i==0 and tangent.tolist()==[1.,0.]
    q,_,d,s,_=route.native.nearest_point_on_polyline_within_progress(p,vertices,0.,1.)
    assert q.tolist()==[1.,0.] and d==pytest.approx(math.sqrt(10)) and s==1
    np.testing.assert_array_equal(p,before[0]);np.testing.assert_array_equal(vertices,before[1])
    # Original native fallback exists; evaluator must never call it as a valid window.
    assert route.native.nearest_point_on_polyline_within_progress(p,vertices,9.,10.)[3]==2


def test_rotated_routes_and_signed_cross_track_follow_exact_geometry():
    rows,c=route.fixture();c['route_vertices_enu_m']=[[0.,0.],[0.,20.]];c['route_sha256']=route.fingerprint(c['route_vertices_enu_m'])
    for i,r in enumerate(rows):r.update(nav_east=-.2,nav_north=i*.25,nav_heading=math.pi/2,heading_command=math.pi/2)
    actual,m=route.analyze(rows,c)
    assert m['M04']['value']==pytest.approx(.2) and m['M05']['value']==pytest.approx(0)
    assert all(r['route_cross_track_m']==pytest.approx(.2) for r in actual)


@pytest.mark.parametrize('name',['polyline_turns','polyline_crossing','polyline_revisit'])
def test_finite_arbitrary_turns_crossing_and_repeat_have_bounded_native_progress(cases,name):
    rows,m=cases[name]
    assert m['M06']['value']==1 and m['M08']['value']==1
    assert all(r['allowed_progress_min_m']-1e-9<=r['route_progress_m']<=r['allowed_progress_max_m']+1e-9 for r in rows)
    assert m['M11']['value'] is None and m['M01']['value'] is None
    if name=='polyline_revisit':assert any(abs(r['global_progress_m']-r['route_progress_m'])>5 for r in rows)


def test_close_parallel_branch_remains_a_conservative_ambiguity_not_fabricated_success(cases):
    rows,m=cases['polyline_near_parallel']
    assert any(r['global_progress_m']>10 and r['route_progress_m'] is not None and r['route_progress_m']<2 for r in rows)
    assert any(r['association_reason']=='AMBIGUOUS_DIRECTED_BRANCH' for r in rows)
    assert m['M04']['value'] is None and m['M03']['value'] is None


@pytest.mark.parametrize('name',['polyline_missing_point','polyline_gap','polyline_invalid_navigation','polyline_teleport'])
def test_missing_invalid_or_teleport_withholds_full_grid_rmse_and_does_not_auto_recover(cases,name):
    rows,m=cases[name]
    assert len(rows)==m['M04']['denominator']
    assert m['M04']['value'] is None and m['M06']['value']<1
    first_bad=next(i for i,r in enumerate(rows) if not r['association_valid'])
    assert all(not r['association_valid'] for r in rows[first_bad:])
    if name in {'polyline_missing_point','polyline_gap'}:
        assert m['M08']['value']<1 and m['M09']['value'] is None


def test_explicit_predeclared_reanchor_resumes_but_retains_missing_denominator(cases):
    rows,m=cases['polyline_reanchor']
    assert any(r.get('missing_planned_observation') for r in rows) and rows[-1]['association_valid']
    assert m['M04']['value'] is None and m['M08']['value']<1 and m['M03']['value'] is None


@pytest.mark.parametrize('name',['polyline_unknown_anchor','polyline_unknown_clock'])
def test_unknown_anchor_or_clock_never_becomes_route_evidence(cases,name):
    rows,m=cases[name];assert m['M06']['value']==0 and m['M04']['value'] is None


def test_self_crossing_broad_window_ambiguity_stays_explicit(cases):
    rows,m=cases['polyline_ambiguous_window']
    assert any(r['association_reason']=='AMBIGUOUS_DIRECTED_BRANCH' for r in rows) and m['M04']['value'] is None


def test_manual_and_abort_keep_complete_plan_and_never_become_autonomous_success(cases):
    rows,m=cases['polyline_manual_intervention'];assert m['M02']['value']==3 and m['M03']['value'] is False
    assert m['M04']['value'] is not None and m['M04']['denominator']==len(rows)
    rows,m=cases['polyline_early_abort'];assert m['M03']['value'] is False and m['M08']['value']<1
    assert m['M10']['value']<rows[-1]['time_s'] and m['M04']['value'] is None


def test_progress_can_move_backwards_without_monotonic_max_completion_cheat(cases):
    rows,m=cases['polyline_backtrack'];p=[r['route_progress_m'] for r in rows]
    assert all(x is not None for x in p) and any(b<a for a,b in zip(p,p[1:]))
    assert m['M07']['value']<1 and m['M03']['value'] is False


def test_generator_labels_cannot_change_any_runtime_association_or_metric():
    rows,c=route.fixture('polyline_crossing');a,m=route.analyze(rows,c)
    for r in rows:r.update(fixture_declared_progress_m=99999.,fixture_declared_segment=999)
    b,n=route.analyze(rows,c)
    remove=lambda output:[{k:v for k,v in r.items() if not k.startswith('fixture_declared_')} for r in output]
    assert remove(a)==remove(b) and m==n


def test_native_window_return_actually_controls_metric_and_escape_is_rejected(monkeypatch):
    rows,c=route.fixture();original=route.native.nearest_point_on_polyline_within_progress
    calls=[]
    def altered(point,cache,lo,hi):
        calls.append((point.copy(),lo,hi));q,t,d,s,i=original(point,cache,lo,hi)
        return q,t,d+.05,s,i
    monkeypatch.setattr(route.native,'nearest_point_on_polyline_within_progress',altered)
    _,changed=route.analyze(rows,c);assert len(calls)==len(rows)
    monkeypatch.setattr(route.native,'nearest_point_on_polyline_within_progress',original)
    _,baseline=route.analyze(rows,c);assert changed['M04']['value']>baseline['M04']['value']
    def escaped(point,cache,lo,hi):
        q,t,d,s,i=original(point,cache,lo,hi);return q,t,d,hi+1,i
    monkeypatch.setattr(route.native,'nearest_point_on_polyline_within_progress',escaped)
    with pytest.raises(ValueError,match='escaped'):route.analyze(rows,c)


@pytest.mark.parametrize('field',['autonomy_allowed','intervention'])
def test_unrecorded_authority_or_intervention_is_unknown_not_false(field):
    rows,c=route.fixture();rows[2][field]=None;_,m=route.analyze(rows,c)
    assert m['M03']['value'] is None and m['M04']['value'] is not None
    if field=='intervention':assert m['M02']['value'] is None


@pytest.mark.parametrize('change',['huge_route','huge_navigation','negative_mapping','future_sample','stale_sample'])
def test_numeric_bounds_and_native_time_limits_are_explicit(change):
    rows,c=route.fixture()
    if change=='huge_route':c['route_vertices_enu_m'][0]=[1e308,0.]
    if change=='huge_navigation':rows[1]['nav_east']=1e308
    if change=='negative_mapping':rows[1]['nav_mapping_error_ns']=-1
    if change=='future_sample':rows[1]['nav_mapped_t_ns']=str(int(rows[1]['t_ns'])+1)
    if change=='stale_sample':rows[1]['nav_mapped_t_ns']='0'
    if change in {'huge_route','negative_mapping'}:assert route.issues(rows,c)
    else:
        actual,m=route.analyze(rows,c);assert not actual[1]['association_valid'] and m['M04']['value'] is None


@pytest.mark.parametrize('change',['geometry','source','duplicate','extra','frame','clock_domain','time','anchor','negative_gate'])
def test_invalid_source_identity_schedule_geometry_or_gates_rejected(change):
    rows,c=route.fixture()
    if change=='geometry':c['route_vertices_enu_m'][1]=c['route_vertices_enu_m'][0]
    if change=='source':c['source_hashes'][route.SOURCE_FILES[0]]='0'*64
    if change=='duplicate':rows.append(copy.deepcopy(rows[0]))
    if change=='extra':rows[0]['sample_id']='unplanned'
    if change=='frame':rows[0]['frame']='NED'
    if change=='clock_domain':rows[0]['clock_id']='other'
    if change=='time':rows[0]['t_ns']='1'
    if change=='anchor':rows[0]['anchor_event_id']='invented'
    if change=='negative_gate':c['maximum_speed_mps']=-1
    assert route.issues(rows,c)
    with pytest.raises(ValueError):route.analyze(rows,c)


@pytest.mark.parametrize('scenario',['polyline_turns','polyline_missing_point','polyline_early_abort','polyline_bad_source_version','polyline_bad_units'])
def test_pipeline_adapter_binding_full_denominators_and_legacy_preservation(tmp_path,monkeypatch,scenario):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path))
    # Actual production lifecycle, with small tooling snapshot in this focused test.
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{},'test_fixture':True})
    run=pipeline.create_fixture('AE-S5-01',scenario,42);derived=pipeline.analyze(run)
    assert not core.verify(run) and (run/'raw/route_source_contract.json').exists()
    quality=core.read_json(derived/'quality.json');metrics=core.read_json(derived/'metrics.json')
    if scenario in {'polyline_bad_source_version','polyline_bad_units'}:assert quality['status']=='FAIL' and metrics=={}
    else:
        assert quality['status']=='PASS' and len(core.read_records(derived/'normalized.jsonl'))==len(core.read_json(run/'config_snapshot/config.json')['planned_samples'])
        assert metrics['AE-S5-01-M11']['value'] is None


def test_legacy_declared_axis_recipe_keeps_original_numerics():
    from tools.auv_evidence import stages
    rows,_,c=stages.fixtures('AE-S5-01');_,m=stages.analyze('AE-S5-01',rows,c)
    assert m['M01']['value']==pytest.approx(.2) and m['M01']['denominator']==7


@pytest.mark.parametrize('field',['host_id','boot_id','clock_id','source_id'])
@pytest.mark.parametrize('value',[None,'','  ','UNKNOWN','UNVERIFIED','none'])
def test_unknown_common_domain_cannot_qualify_file_route_observations(field,value):
    rows,c=route.fixture()
    for row in rows:
        row.update(session_id='AES__test_session',host_id='host',boot_id='boot',clock_id='clock',source_id='source')
        row[field]=value
    assert 'UNVERIFIED_OBSERVATION_DOMAIN:'+field in route.issues(rows,c)
    with pytest.raises(ValueError,match='UNVERIFIED_OBSERVATION_DOMAIN'):route.analyze(rows,c)


def test_file_identity_boundary_reaches_pipeline_quality_gate(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path));monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    original=pipeline.create_fixture('AE-S5-01','polyline_turns',42)
    c=core.read_json(original/'config_snapshot/config.json');run=core.new_run('AE-S5-01',config=c)
    route.freeze_sources(run,c);manifest=core.read_json(run/'manifest.initial.yaml')
    rows=core.read_records(original/'raw/records.jsonl')
    for row in rows:row.update(run_id=run.name,session_id=manifest['session_id'],clock_id=None)
    pipeline.jsonl(run/'raw/records.jsonl',rows);pipeline.jsonl(run/'events.jsonl',[]);core.finish_run(run)
    derived=pipeline.analyze(run)
    assert core.read_json(derived/'quality.json')['status']=='FAIL'
    assert core.read_json(derived/'metrics.json')=={} and not core.verify(run)


@pytest.mark.parametrize('scenario',['polyline_unknown_anchor','polyline_unknown_clock'])
def test_empty_scientific_panels_have_no_fictitious_numeric_value_ticks(scenario):
    import matplotlib.pyplot as plt
    import matplotlib as mpl
    with mpl.rc_context():
        raw,c=route.fixture(scenario);rows,_=route.analyze(raw,c)
        fig,_=route.render(rows,c,'AE-S5-01-F02','SYNTHETIC')
        assert len(fig.axes[1].get_yticks())==0
        if scenario=='polyline_unknown_clock':assert len(fig.axes[0].get_yticks())==0
        plt.close(fig)
        fig,_=route.render(rows,c,'AE-S5-01-F01','SYNTHETIC')
        assert any('无合格关联' in t.get_text() for t in fig.axes[1].texts)
        if scenario=='polyline_unknown_clock':assert len(fig.axes[1].get_yticks())==0
        plt.close(fig)


def test_large_coordinate_roundoff_is_not_misreported_as_progress_escape():
    # Frozen witness 472 from the independent seed-20261108 boundary probe.
    rows,c=route.fixture();vertices=[[0.,0.],[9e7,0.],[9e7,9e7],[0.,9e7],[0.,0.]]
    lo,hi=51750965.74485256,51750965.85007709
    c.update(route_vertices_enu_m=vertices,route_sha256=route.fingerprint(vertices),
             backtrack_slack_m=(hi-lo)/2,forward_slack_m=(hi-lo)/2)
    c['anchors'][0]['progress_m']=(lo+hi)/2
    rows[0].update(nav_east=16821722.813957572,nav_north=-28465493.615907557)
    actual,m=route.analyze(rows,c)
    assert actual[0]['association_reason']=='OUTSIDE_ASSOCIATION_CORRIDOR'
    assert m['M04']['value'] is None and m['M06']['value']==0
    assert not route._progress_in_window(lo-1.,lo,hi)
    assert not route._progress_in_window(hi+1.,lo,hi)
    assert not route._progress_in_window(float('inf'),lo,hi)
