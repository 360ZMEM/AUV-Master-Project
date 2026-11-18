"""Independent numeric oracles, rejected provenance and complete spatial plans."""
import copy
import csv
import math

import numpy as np
import pytest

from tools.auv_evidence import core, pipeline, spatial_reference as s
from common.sensor_extrinsics import rpy_deg_to_matrix


def test_known_3d_origins_covariance_and_separate_error_definitions():
    raw,c=s.fixture();rows,m=s.analyze(raw,c)
    for i,r in enumerate(rows):
        assert [r['reference_body_east'],r['reference_body_north'],r['reference_body_up']]==pytest.approx([i,.5*i,-2.-.2*i],abs=1e-12)
        assert r['position_error_m']==pytest.approx(.5)
        assert r['vertical_error_m']==pytest.approx(-.2)
        assert r['position_error_3d_m']==pytest.approx(math.sqrt(.29))
        assert r['orientation_error_rad']==pytest.approx(.02,abs=1e-12)
        assert r['heading_error_rad']==pytest.approx(.02,abs=1e-12)
        assert np.array(r['reference_covariance_enu_m2'])==pytest.approx(np.diag([.04,.09,.01]))
        expected=.1+.02+.003+math.sqrt(1.13)*2*math.sin((.015+.5e-9)/2)+2e-9
        assert r['reference_comparison_bound_m']==pytest.approx(expected)
    assert m['M03']['value']==pytest.approx(.5)  # Existing horizontal meaning preserved.
    assert m['M08']['value']==pytest.approx(math.sqrt(.29)) and m['M09']['value']==pytest.approx(.2)
    assert m['M11']['value']==pytest.approx(.02)
    assert raw[0].get('eligible') is None


@pytest.mark.parametrize('value',[0.,1e-12,math.pi-1e-8,math.pi])
def test_orientation_angle_stays_resolved_near_zero_and_pi(value):
    r=rpy_deg_to_matrix([0.,0.,math.degrees(value)])
    assert s.angle(r,np.eye(3))==pytest.approx(value,abs=1e-14)


def test_registry_variant_preserves_planar_fields_assets_and_old_ids():
    e=copy.deepcopy(core.experiment('AE-S4-03'));assets=copy.deepcopy(e['assets']);fields=copy.deepcopy(e['field_contract'])
    old_ids=list(e['metric_ids']);s.register_contract(e)
    assert e['assets']==assets and e['field_contract']==fields
    assert set(old_ids)<=set(e['metric_ids']) and len(e['metric_ids'])==16
    assert e['scope_variants'][s.ADAPTER]['field_contract']['nav_R_nb']=='matrix_body_FLU_to_ENU'


def test_hand_written_vertical_lever_case_does_not_use_navigation_attitude():
    raw,c=s.fixture();r=raw[0];t=c['transform']
    t.update(world_from_reference_R=np.eye(3).tolist(),sensor_from_body_R=np.eye(3).tolist(),translation_m=[0.,0.,0.],lever_body_m=[1.,2.,3.])
    ry=[[0.,0.,1.],[0.,1.,0.],[-1.,0.,0.]]
    r.update(reference_x=13.,reference_y=22.,reference_z=-6.,reference_R_ls=ry,
             nav_east=10.,nav_north=20.,nav_up=-5.,nav_R_nb=ry)
    s.validate_config(c);out=s.evaluate(r,c,t)
    assert [out['reference_body_east'],out['reference_body_north'],out['reference_body_up']]==[10.,20.,-5.]
    assert out['eligible'] and out['orientation_eligible'] and not out['heading_eligible']
    assert out['position_error_3d_m']==0 and out['orientation_error_rad']==0
    assert out['heading_error_rad'] is None
    r['nav_R_nb']=np.eye(3).tolist();changed=s.evaluate(r,c,t)
    assert changed['reference_body_up']==-5. and changed['position_error_3d_m']==0
    assert changed['orientation_error_rad']==pytest.approx(math.pi/2)


@pytest.mark.parametrize('scenario,p,o,h',[
    ('spatial_default',7,7,7),('spatial_dropout',4,4,4),('spatial_missing_navigation',6,6,6),
    ('spatial_missing_nav_attitude',7,0,0),('spatial_missing_nav_position',0,7,7),('spatial_vertical',7,7,0),
    ('spatial_no_reference',0,0,0),('spatial_wrong_lever',0,0,0),('spatial_estimate_as_reference',0,0,0),
    ('spatial_fitted_alignment',0,0,0),('spatial_unverified_clock',0,0,0),
    ('spatial_bad_rotation',0,0,0),('spatial_bad_covariance',0,7,7),('spatial_outside_clock_map',0,0,0),
])
def test_quantity_eligibility_keeps_full_plan_and_unknown_yaw(scenario,p,o,h):
    raw,c=s.fixture(scenario);rows,m=s.analyze(raw,c)
    assert len(rows)==7 and m['M01']['denominator']==7 and m['M02']['denominator']==6
    assert m['M01']['value']==p/7 and m['M14']['value']==o/7 and m['M13']['value']==h/7
    if not p:assert m['M08']['value'] is None
    if not o:assert m['M11']['value'] is None
    if not h:assert m['M04']['value'] is None and m['M07']['value'] is None
    if scenario=='spatial_dropout':assert m['M02']['value']==2/6 and m['M15']['value']==2/6
    if scenario=='spatial_missing_navigation':
        assert m['M02']['value']==4/6 and rows[3]['timestamp_kind']=='PLANNED_GRID_NOT_OBSERVATION'
        assert rows[3]['reference_body_up'] is None and rows[3].get('source_file') is None


@pytest.mark.parametrize('change,reason',[
    ({'reference_used_by_navigation':True},'REFERENCE_NOT_INDEPENDENT'),
    ({'reference_independent':False},'REFERENCE_NOT_INDEPENDENT'),
    ({'nav_frame':'NED'},'NAVIGATION_FRAME_OR_ORIGIN_MISMATCH'),
    ({'nav_origin_id':'other'},'NAVIGATION_FRAME_OR_ORIGIN_MISMATCH'),
    ({'reference_sensor_frame':'other'},'REFERENCE_FRAME_MISMATCH'),
    ({'reference_native_stamp_ns':1800000000000000001.0},'NATIVE_REFERENCE_CLOCK_MAP_INVALID_OR_OUTSIDE_CALIBRATION'),
    ({'reference_native_stamp_ns':'1800000000001000001'},'NATIVE_CLOCK_AND_ANALYSIS_COORDINATE_MISMATCH'),
    ({'clock_mapping_bound_s':0},'REFERENCE_CLOCK_BOUND_UNDERSTATED'),
    ({'reference_position_bound_m':None},'REFERENCE_BOUND_MISSING_OR_TOO_LARGE'),
    ({'reference_orientation_bound_rad':-.1},'REFERENCE_BOUND_MISSING_OR_TOO_LARGE'),
    ({'reference_covariance_local_m2':[[1.,.1,0.],[0.,1.,0.],[0.,0.,1.]]},'REFERENCE_COVARIANCE_NOT_POSITIVE_SEMIDEFINITE'),
    ({'reference_covariance_local_m2':[[True,0.,0.],[0.,1.,0.],[0.,0.,1.]]},'REFERENCE_COVARIANCE_NOT_POSITIVE_SEMIDEFINITE'),
    ({'reference_R_ls':[[1.,0.,0.],[0.,1.,0.],[0.,0.,-1.]]},'REFERENCE_ROTATION_INVALID'),
])
def test_semantic_gates_keep_invalid_values_out_of_metrics(change,reason):
    raw,c=s.fixture()
    for r in raw:r.update(copy.deepcopy(change))
    rows,m=s.analyze(raw,c)
    assert m['M01']['value']==0 and m['M08']['value'] is None
    assert all(any(reason in v for v in r['reference_exclusion_reasons']) for r in rows)
    assert all(r['reference_body_up'] is None for r in rows)


@pytest.mark.parametrize('mutate',[
    lambda c:c.update(scope='PLANAR_HORIZONTAL_BODY_ORIGIN_ENU_ONLY'),
    lambda c:c.update(minimum_yaw_projection=0),lambda c:c.update(speed_bound_mps=True),
    lambda c:c['transform'].update(world_from_reference_R=[[1.,0.,0.],[0.,1.,0.],[0.,0.,-1.]]),
    lambda c:c['transform'].update(sensor_from_body_R=[[2.,0.,0.],[0.,1.,0.],[0.,0.,1.]]),
    lambda c:c['transform'].update(lever_body_m=[1.,2.]),lambda c:c['transform'].update(lever_bound_m=-.1),
    lambda c:c['planned_samples'][1].update(sample_id='0'),lambda c:c['planned_samples'][1].update(time_s=0),
    lambda c:c.update(transform=None),lambda c:c.update(reference_clock_map=None),
    lambda c:c['reference_clock_map'].update(observed_interval_ns=None),lambda c:c.pop('navigation_origin_ns'),
])
def test_bad_profile_is_rejected_instead_of_guessed_or_projected(mutate):
    raw,c=s.fixture();mutate(c)
    with pytest.raises(ValueError):s.analyze(raw,c)


def test_complete_reference_bound_not_observable_yaw_remains_null():
    raw,c=s.fixture();r=raw[0];t=c['transform']
    rnb=rpy_deg_to_matrix([0.,85.,0.]);r['reference_R_ls']=(s.rotation(t['world_from_reference_R']).T@rnb@s.rotation(t['sensor_from_body_R']).T).tolist()
    r.update(nav_R_nb=rnb.tolist(),reference_orientation_bound_rad=.19)
    out=s.evaluate(r,c,t)
    assert out['eligible'] and out['orientation_eligible'] and not out['heading_eligible']
    assert 'REFERENCE_YAW_BOUND_UNRESOLVED' in out['heading_exclusion_reasons']


def test_separate_epoch_mapping_no_extrapolation_and_interval_gaps():
    raw,c=s.fixture();raw=[raw[i] for i in (0,1,4,5)]
    c['planned_samples']=[{'sample_id':str(i),'time_s':float(i)} for i in (0,1,4,5)];c['evaluation_window_s']=[0.,5.]
    rows,m=s.analyze(raw,c)
    assert m['M01']['value']==1 and m['M02']['value']==2/5
    c['reference_clock_map']['observed_interval_ns'][1]='1800000004000000001'
    rows,m=s.analyze(raw,c)
    assert m['M01']['value']==3/4 and not rows[-1]['eligible']


def test_source_domains_duplicates_and_evaluated_alignment_cannot_merge():
    raw,c=s.fixture()
    with pytest.raises(ValueError,match='duplicate'):s.analyze(raw+[copy.deepcopy(raw[0])],c)
    raw[0]['reference_native_boot_id']='other'
    with pytest.raises(ValueError,match='mixed'):s.analyze(raw,c)
    raw,c=s.fixture();c['transform']['calibration_window_s']=[-2.,0.]
    _,m=s.analyze(raw,c);assert m['M08']['value'] is None


@pytest.mark.parametrize('identity',[None,'','UNKNOWN','UNVERIFIED'])
def test_unknown_native_reference_identity_cannot_match_equal_unknown(identity):
    raw,c=s.fixture()
    c['reference_clock_map'].update(clock_id=identity,boot_id=identity)
    for r in raw:r.update(reference_native_clock_id=identity,reference_native_boot_id=identity)
    with pytest.raises(ValueError,match='known native reference'):s.analyze(raw,c)


@pytest.mark.parametrize('change',[
    {'navigation_native_clock_id':None},{'navigation_native_boot_id':'UNKNOWN'},
    {'native_clock_binding_version':True},
])
def test_explicit_native_navigation_profile_is_required(change):
    raw,c=s.fixture();c.update(change)
    with pytest.raises(ValueError):s.analyze(raw,c)


def test_reference_map_target_boot_and_native_navigation_rows_are_bound():
    raw,c=s.fixture();c['reference_clock_map']['reference_boot_id']='other'
    with pytest.raises(ValueError,match='map target'):s.analyze(raw,c)
    raw,c=s.fixture()
    for r in raw:r['navigation_native_boot_id']=None
    rows,m=s.analyze(raw,c)
    assert m['M08']['value'] is None and all('NAVIGATION_NATIVE_CLOCK_OR_BOOT_MISMATCH' in r['reference_exclusion_reasons'] for r in rows)


def test_receipt_clock_is_separate_from_native_and_evaluation_domains():
    raw,c=s.fixture()
    for r in raw:r.update(host_id='receipt_host',boot_id='receipt_boot',clock_id='receipt_monotonic')
    _,m=s.analyze(raw,c)
    assert m['M08']['value']==pytest.approx(math.sqrt(.29)) and m['M14']['value']==1
    raw,c=s.fixture()
    for r in raw:r['source_kind']='REAL';r['reference_kind']='EXTERNAL_REFERENCE'
    _,m=s.analyze(raw,c);assert m['M08']['value'] is None


def test_false_calibration_is_not_fitted_away_and_zero_covariance_is_not_missing():
    raw,c=s.fixture();c['transform']['lever_body_m']=[0.,0.,0.]
    for r in raw:r['reference_covariance_local_m2']=np.zeros((3,3)).tolist()
    rows,m=s.analyze(raw,c)
    assert m['M08']['value']>.7 and all(r['eligible'] for r in rows)
    assert rows[0]['reference_covariance_enu_m2']==np.zeros((3,3)).tolist()


def test_missing_reference_position_keeps_independent_attitude_only():
    raw,c=s.fixture()
    for r in raw:r.update(reference_x=None,reference_y=None,reference_z=None,reference_covariance_local_m2=None)
    rows,m=s.analyze(raw,c)
    assert m['M08']['value'] is None and m['M01']['value']==0
    assert m['M11']['value']==pytest.approx(.02) and m['M14']['value']==1 and m['M13']['value']==1
    assert all(r['reference_body_up'] is None and r['orientation_eligible'] for r in rows)


def test_actual_run_reuse_preserves_raw_and_freezes_original_helper(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path))
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    run=pipeline.create_fixture('AE-S4-03','spatial_default',42)
    protected={str(p):core.digest(p) for p in run.rglob('*') if p.is_file()}
    a=pipeline.analyze(run);b=pipeline.analyze(run)
    assert (a/'metrics.json').read_bytes()==(b/'metrics.json').read_bytes()
    assert all(core.digest(p)==sha for p,sha in protected.items()) and not core.verify(run)
    env=core.read_json(run/'config_snapshot/environment.json')
    assert env['source_hashes']['common/sensor_extrinsics.py']==core.digest(core.ROOT/'common/sensor_extrinsics.py')
    assert core.read_json(b/'reference_summary.json')['scope']==s.SCOPE
    report=pipeline.report(run)
    assert 'Spatial body-origin ENU' in (report/'paper.md').read_text()


def test_actual_vertical_figure_keeps_empty_yaw_and_full_window(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path))
    run=pipeline.create_fixture('AE-S4-03','spatial_vertical',42);a=pipeline.analyze(run)
    with (a/'association.csv').open(encoding='utf-8') as stream:associations=list(csv.DictReader(stream))
    assert all(r['reference_heading_association']=='EXCLUDED' and r['reference_orientation_association']=='ELIGIBLE_CONDITIONAL' for r in associations)
    out=pipeline.stage_plot(run,'AE-S4-03-F02',a)
    meta=core.read_json(out/'AE-S4-03-F02.json')
    assert meta['export_formats']==['pdf','png'] and meta['export_dpi']==600
    assert not meta['render_check']['text_outside_canvas']
    assert meta['selection_and_exclusions']['recipe_sha256']==core.digest(core.ROOT/'tools/auv_evidence/spatial_reference.py')
    assert (out/'thesis_plot_style.py').is_file() and (out/'AE-S4-03-F02.pdf').is_file()


@pytest.mark.parametrize('change',[
    {'nav_frame':'NED'}, {'nav_valid':False}, {'nav_origin_id':'OTHER_ORIGIN'},
    {'nav_body_frame':'BODY_FRD'}, {'nav_source_id':'UNKNOWN'},
    {'navigation_native_clock_id':'OTHER_NATIVE_CLOCK'},
    {'navigation_native_boot_id':'OTHER_NATIVE_BOOT'},
    {'navigation_clock_id':'UNKNOWN'}, {'navigation_native_stamp_ns':None},
    {'navigation_native_stamp_ns':'1700000100000000001'},  # Outside every 0–6 s planned point.
    {'nav_up':None}, {'nav_north':float('nan')},
])
def test_navigation_plot_rejects_unqualified_numeric_positions(change):
    import matplotlib.pyplot as plt
    raw,c=s.fixture()
    for r in raw:r.update(change)
    rows,_=s.analyze(raw,c)
    fig,side=s.render(rows,c,'AE-S4-03-F01','SYNTHETIC')
    assert np.isnan(fig.axes[0].lines[0].get_xdata()).all()
    assert np.isnan(fig.axes[0].lines[0].get_ydata()).all()
    assert np.isnan(fig.axes[1].lines[0].get_ydata()).all()
    assert len(side['navigation_position_qualification'])==7
    assert all(r['exclusion_reasons'] for r in side['navigation_position_qualification'])
    plt.close(fig)


@pytest.mark.parametrize('scenario',[
    'spatial_no_reference','spatial_unverified_clock','spatial_missing_nav_attitude','spatial_bad_covariance',
])
def test_navigation_plot_is_independent_of_reference_and_attitude_eligibility(scenario):
    import matplotlib.pyplot as plt
    raw,c=s.fixture(scenario)
    # The recorder's receive clock/boot does not identify the navigation clock.
    for r in raw:r.update(clock_id='separate_receipt_clock',boot_id='separate_receipt_boot')
    rows,_=s.analyze(raw,c)
    fig,side=s.render(rows,c,'AE-S4-03-F01','SYNTHETIC')
    assert np.isfinite(fig.axes[0].lines[0].get_xdata()).sum()==7
    assert np.isfinite(fig.axes[1].lines[0].get_ydata()).sum()==7
    assert all(not r['exclusion_reasons'] for r in side['navigation_position_qualification'])
    plt.close(fig)


def test_navigation_plot_keeps_invalid_middle_gap_and_independent_reference():
    import matplotlib.pyplot as plt
    from matplotlib.path import Path
    raw,c=s.fixture();raw[3]['nav_valid']=False
    rows,m=s.analyze(raw,c)
    fig,_=s.render(rows,c,'AE-S4-03-F01','SYNTHETIC')
    for line in (fig.axes[0].lines[0],fig.axes[1].lines[0]):
        assert np.isnan(line.get_ydata()[3])
        assert np.isfinite(line.get_ydata()).sum()==6
        assert sum(code==Path.MOVETO for _,code in line.get_path().iter_segments())==2
    assert np.isfinite(fig.axes[0].lines[1].get_ydata()).sum()==7
    assert m['M01']['value']==6/7 and m['M02']['value']==4/6
    plt.close(fig)


def test_navigation_plot_refuses_unbound_historical_spatial_config():
    raw,c=s.fixture();rows,_=s.analyze(raw,c)
    del c['native_clock_binding_version']
    with pytest.raises(ValueError,match='native navigation clock binding'):
        s.render(rows,c,'AE-S4-03-F01','SYNTHETIC')
