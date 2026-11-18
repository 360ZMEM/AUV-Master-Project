import copy

import pytest

from tools.auv_evidence import core, external_reference as ref, pipeline


@pytest.mark.parametrize('identity',[None,'unknown'])
def test_unknown_reference_native_domain_with_equal_unknown_map_is_not_truth(identity):
    raw,c=ref.fixture();c['reference_clock_map'].update(clock_id=identity,boot_id=identity)
    for r in raw:r.update(reference_native_clock_id=identity,reference_native_boot_id=identity)
    rows,m=ref.analyze(raw,c)
    assert m['M03']['value'] is None and m['M01']['value']==0
    assert all('NATIVE_REFERENCE_CLOCK_MAP_INVALID_OR_OUTSIDE_CALIBRATION' in r['reference_exclusion_reasons'] for r in rows)


def test_known_planar_transform_independent_lever_wrapped_heading_and_bounds():
    raw,c=ref.fixture()
    rows,m=ref.analyze(raw,c)
    # Expected body path known independently of sensor coordinate transform.
    for i,r in enumerate(rows):
        assert r['reference_body_east']==pytest.approx(i,abs=1e-12)
        assert r['reference_body_north']==pytest.approx(.5*i,abs=1e-12)
        assert r['position_error_m']==pytest.approx(.5)
        assert r['heading_error_rad']==pytest.approx(.02)
        assert r['reference_cov_enu_xx']==pytest.approx(.04)
        assert r['reference_cov_enu_yy']==pytest.approx(.01)
        assert r['reference_comparison_bound_m']==pytest.approx(.1+.02+(.01+.005+.5e-9)+2e-9)
    assert m['M01']['value']==1 and m['M02']['value']==1
    assert m['M03']['value']==pytest.approx(.5) and m['M04']['value']==pytest.approx(.02)
    assert raw[0].get('eligible') is None  # Analysis must not rewrite the raw.


@pytest.mark.parametrize('scenario,eligible,duration',[
    ('reference_dropout',4/7,2/6),('missing_navigation',6/7,4/6),('no_reference',0,0),
])
def test_complete_planned_denominators_and_no_bridge_over_missing_points(scenario,eligible,duration):
    raw,c=ref.fixture(scenario);rows,m=ref.analyze(raw,c)
    assert len(rows)==7 and m['M01']['denominator']==7 and m['M02']['denominator']==6
    assert m['M01']['value']==pytest.approx(eligible)
    assert m['M02']['value']==pytest.approx(duration)
    if not eligible:assert all(m[f'M{i:02}']['value'] is None for i in range(3,8))
    else:assert m['M03']['value']==pytest.approx(.5)
    if scenario=='missing_navigation':
        assert rows[3]['timestamp_kind']=='PLANNED_GRID_NOT_OBSERVATION'
        assert rows[3]['position_error_m'] is None


@pytest.mark.parametrize('scenario,reason',[
    ('wrong_lever','FRAME_OR_LEVER_CALIBRATION_UNVERIFIED'),
    ('estimate_as_reference','REFERENCE_NOT_INDEPENDENT'),
    ('fitted_alignment','ALIGNMENT_LEAKAGE_OR_UNKNOWN_CALIBRATION_WINDOW'),
    ('unverified_clock','REFERENCE_CLOCK_MAPPING_UNVERIFIED'),
])
def test_rejects_nonindependent_or_leaked_or_unverified_reference(scenario,reason):
    raw,c=ref.fixture(scenario);rows,m=ref.analyze(raw,c)
    assert all(reason in r['reference_exclusion_reasons'] for r in rows)
    assert all(r['reference_body_east'] is None for r in rows)
    assert m['M01']['value']==0 and all(m[f'M{i:02}']['value'] is None for i in range(3,8))


def test_wrong_but_falsely_asserted_calibration_does_not_get_fitted_away():
    raw,c=ref.fixture();c['transform']['lever_body_m']=[0.,0.]
    rows,m=ref.analyze(raw,c)
    assert m['M03']['value']>1  # No automatic alignment minimizes this error.
    assert rows[0]['reference_body_east']!=pytest.approx(0)
    # Boolean provenance cannot independently prove physical calibration.


@pytest.mark.parametrize('change,reason',[
    ({'reference_used_by_navigation':True},'REFERENCE_NOT_INDEPENDENT'),
    ({'reference_independent':False},'REFERENCE_NOT_INDEPENDENT'),
    ({'reference_source_id':'fixture_internal_estimator'},'REFERENCE_NOT_INDEPENDENT'),
    ({'reference_frame':'NED'},'REFERENCE_FRAME_MISMATCH'),
    ({'reference_time_s':.2},'REFERENCE_TOO_OLD_OR_UNASSOCIATED'),
    ({'reference_mapped_clock_id':'other_clock'},'REFERENCE_CLOCK_MAPPING_UNVERIFIED'),
    ({'clock_mapping_bound_s':-.1},'REFERENCE_CLOCK_MAPPING_UNVERIFIED'),
    ({'clock_mapping_bound_s':.02},'REFERENCE_CLOCK_MAPPING_UNVERIFIED'),
    ({'reference_position_bound_m':None},'REFERENCE_BOUND_MISSING_OR_TOO_LARGE'),
    ({'reference_heading_bound_rad':-1},'REFERENCE_BOUND_MISSING_OR_TOO_LARGE'),
    ({'reference_cov_xy':1},'REFERENCE_COVARIANCE_NOT_POSITIVE_SEMIDEFINITE'),
    ({'reference_cov_xx':float('nan')},'REFERENCE_COVARIANCE_NOT_POSITIVE_SEMIDEFINITE'),
    ({'nav_east':None},'NO_VALID_ENU_NAVIGATION'),
    ({'reference_quality':'LOW_QUALITY'},'REFERENCE_MISSING_OR_BAD_QUALITY'),
])
def test_per_point_gates_do_not_fill_zero_or_drop_denominator(change,reason):
    raw,c=ref.fixture();raw[0].update(change)
    # For mapping/source changes, keep a single declared domain across the run.
    for key in ('reference_source_id','reference_mapped_clock_id'):
        if key in change:
            for r in raw:r[key]=change[key]
    rows,m=ref.analyze(raw,c)
    assert any(reason in v for v in rows[0]['reference_exclusion_reasons'])
    assert rows[0]['position_error_m'] is None and rows[0]['reference_comparison_bound_m'] is None
    assert m['M01']['denominator']==7


def test_time_association_bound_includes_translation_and_rotated_lever():
    raw,c=ref.fixture()
    raw[0].update(reference_time_s=.04,reference_native_stamp_ns='1800000000040000001',clock_mapping_bound_s=.002)
    rows,m=ref.analyze(raw,c)
    assert rows[0]['association_time_bound_s']==pytest.approx(.042)
    assert rows[0]['heading_comparison_bound_rad']==pytest.approx(.015+.5*.042)
    assert rows[0]['reference_comparison_bound_m']==pytest.approx(.12+(.015+.5*.042)+2*.042)
    assert m['M06']['value']==pytest.approx(.24)


def test_nonzero_sensor_yaw_offset_uses_reference_heading_and_not_estimator_heading():
    raw,c=ref.fixture();c['transform']['sensor_yaw_in_body_rad']=.4
    for r in raw:r['reference_heading']+=.4;r['nav_heading']+=1.
    rows,m=ref.analyze(raw,c)
    assert rows[0]['reference_body_east']==pytest.approx(0,abs=1e-12)
    assert m['M03']['value']==pytest.approx(.5)
    assert m['M04']['value']==pytest.approx(1.02)


@pytest.mark.parametrize('field',['session_id','host_id','boot_id','clock_id','clock_mapping_id'])
def test_mixed_measurement_domains_never_aggregate(field):
    raw,c=ref.fixture();raw[0][field]='other'
    with pytest.raises(ValueError,match='mixed'):ref.analyze(raw,c)


def test_no_synthetic_calibration_can_become_real_evidence():
    raw,c=ref.fixture()
    for r in raw:r['source_kind']='REAL';r['reference_kind']='EXTERNAL_REFERENCE'
    rows,m=ref.analyze(raw,c)
    assert m['M03']['value'] is None
    assert 'NUMERIC_FIXTURE_CANNOT_BE_REAL_REFERENCE' in rows[0]['reference_exclusion_reasons']


@pytest.mark.parametrize('change,reason',[
    ({'reference_native_stamp_ns':'1800000010000000001'},'NATIVE_REFERENCE_CLOCK_MAP_INVALID_OR_OUTSIDE_CALIBRATION'),
    ({'reference_native_stamp_ns':1800000000000000001.0},'NATIVE_REFERENCE_CLOCK_MAP_INVALID_OR_OUTSIDE_CALIBRATION'),
    ({'reference_native_stamp_ns':'1800000000001000001'},'NATIVE_CLOCK_AND_ANALYSIS_COORDINATE_MISMATCH'),
    ({'navigation_native_stamp_ns':'1700000000001000001'},'NATIVE_CLOCK_AND_ANALYSIS_COORDINATE_MISMATCH'),
    ({'clock_mapping_bound_s':0.},'REFERENCE_CLOCK_BOUND_UNDERSTATED'),
])
def test_exact_native_epoch_arithmetic_no_float_timestamps_no_map_extrapolation(change,reason):
    raw,c=ref.fixture();raw[0].update(change)
    rows,m=ref.analyze(raw,c)
    assert reason in rows[0]['reference_exclusion_reasons'] and rows[0]['position_error_m'] is None
    assert m['M01']['denominator']==7


def test_duplicate_unplanned_or_shifted_sample_refused_and_calibration_overlap_excluded():
    raw,c=ref.fixture()
    with pytest.raises(ValueError,match='duplicate'):ref.analyze(raw+[copy.deepcopy(raw[0])],c)
    bad=copy.deepcopy(raw);bad[0]['sample_id']='unplanned'
    with pytest.raises(ValueError,match='unplanned'):ref.analyze(bad,c)
    bad=copy.deepcopy(raw);bad[0]['time_s']=.1
    with pytest.raises(ValueError,match='grid'):ref.analyze(bad,c)
    c['transform']['calibration_window_s']=[-1.,0.]
    _,m=ref.analyze(raw,c)
    assert m['M03']['value'] is None


def test_no_large_gap_coverage_extrapolation_or_negative_covariance():
    raw,c=ref.fixture();c['maximum_adjacent_gap_s']=.5
    _,m=ref.analyze(raw,c)
    assert m['M01']['value']==1 and m['M02']['value']==0
    raw[0].update(reference_cov_xx=-1.)
    rows,_=ref.analyze(raw,c)
    assert not rows[0]['eligible']


def test_large_gap_not_connected_in_figure_and_export_labels_fit():
    import matplotlib.pyplot as plt
    import numpy as np
    from tools.auv_evidence.rendering import text_bounds
    raw,c=ref.fixture();c['maximum_adjacent_gap_s']=.5
    rows,_=ref.analyze(raw,c)
    for figure in ('AE-S4-03-F01','AE-S4-03-F02'):
        fig,side=ref.render(rows,c,figure,'SYNTHETIC; field acceptance NOT_RUN')
        assert side['valid_adjacent_intervals_s']==[]
        assert np.isnan(fig.axes[0].lines[0].get_ydata()).sum()==6
        fig.set_dpi(150)
        assert not text_bounds(fig)['text_outside_canvas']
        plt.close(fig)


def test_no_reference_error_panels_keep_full_window_and_message_outside_data():
    import matplotlib.pyplot as plt
    from tools.auv_evidence.rendering import text_bounds
    raw,c=ref.fixture('no_reference');rows,_=ref.analyze(raw,c)
    fig,side=ref.render(rows,c,'AE-S4-03-F02','SYNTHETIC; field acceptance NOT_RUN')
    limits=[ax.get_xlim() for ax in fig.axes]
    assert all(v==limits[0] for v in limits)
    assert limits[0][0]<=0 and limits[0][1]>=6
    assert not any('NOT_EVALUABLE' in t.get_text() for ax in fig.axes for t in ax.texts)
    assert any('NOT_EVALUABLE' in t.get_text() for t in fig.texts)
    fig.set_dpi(150);assert not text_bounds(fig)['text_outside_canvas']
    assert 'reference_comparison_bound_m' in side['input_columns']
    plt.close(fig)


@pytest.mark.parametrize('scenario',['default','reference_dropout','missing_navigation','no_reference'])
def test_actual_sealed_raw_analysis_figures_and_report(scenario,tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{},'test_fixture':True})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    run=pipeline.create_fixture('AE-S4-03',scenario,42)
    rawhash=core.digest(run/'raw/records.jsonl')
    rev=pipeline.analyze(run)
    assert core.read_json(rev/'quality.json')['status']=='PASS'
    s=core.read_json(rev/'reference_summary.json');assert s['planned_samples']==7
    assert s['alignment_estimated_from_evaluation'] is False
    for figure in ('AE-S4-03-F01','AE-S4-03-F02'):
        dest=pipeline.plot(run,figure);side=core.read_json(dest/(figure+'.json'))
        assert not side['render_check']['text_outside_canvas']
        assert side['selection_and_exclusions']['recipe_script'].endswith('external_reference.py')
        assert side['artifact_status']=='NEEDS_REVIEW'
        if figure.endswith('F01'):
            assert 'reference_body_east' in side['columns']
            assert side['units']['reference_body_east']=='m'
            assert side['selection_and_exclusions']['series_columns'][1]['x']=='reference_body_east'
        else:
            assert side['units']['reference_comparison_bound_m']=='m' and side['units']['heading_error_rad']=='rad'
    report=pipeline.report(run);text=(report/'paper.md').read_text()
    assert 'no fit to evaluated navigation' in text
    assert core.digest(run/'raw/records.jsonl')==rawhash and not core.verify(run)
    if scenario=='missing_navigation':
        rows=core.read_records(rev/'normalized.jsonl');assert len(rows)==7
        assert len(core.read_records(run/'raw/records.jsonl'))==6
        import csv
        with (rev/'association.csv').open() as stream:
            associations=list(csv.DictReader(stream))
        assert associations[3]['association']=='PLANNED_POINT_NOT_OBSERVED'


@pytest.mark.parametrize('change',[
    {'nav_frame':'NED'}, {'nav_valid':False}, {'nav_source_id':'UNKNOWN'},
    {'navigation_clock_id':'UNKNOWN'}, {'navigation_native_stamp_ns':None},
    {'navigation_native_stamp_ns':'1700000100000000001'},  # Outside every 0–6 s planned point.
])
def test_navigation_plot_masks_unqualified_legacy_positions(change):
    import matplotlib.pyplot as plt
    import numpy as np
    raw,c=ref.fixture()
    for r in raw:r.update(change)
    rows,_=ref.analyze(raw,c)
    fig,side=ref.render(rows,c,'AE-S4-03-F01','SYNTHETIC')
    assert np.isnan(fig.axes[0].lines[0].get_xdata()).all()
    assert np.isnan(fig.axes[0].lines[0].get_ydata()).all()
    assert all(r['exclusion_reasons'] for r in side['navigation_position_qualification'])
    plt.close(fig)


def test_navigation_plot_legacy_no_reference_retains_valid_position_without_attitude():
    import matplotlib.pyplot as plt
    import numpy as np
    raw,c=ref.fixture('no_reference')
    for r in raw:r['nav_heading']=None
    rows,_=ref.analyze(raw,c)
    fig,side=ref.render(rows,c,'AE-S4-03-F01','SYNTHETIC')
    assert np.isfinite(fig.axes[0].lines[0].get_ydata()).sum()==7
    assert np.isnan(fig.axes[0].lines[1].get_ydata()).all()
    assert all(not r['exclusion_reasons'] for r in side['navigation_position_qualification'])
    plt.close(fig)


def test_navigation_plot_legacy_invalid_middle_point_is_a_real_path_break():
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.path import Path
    raw,c=ref.fixture();raw[3]['nav_valid']=False
    rows,_=ref.analyze(raw,c)
    fig,_=ref.render(rows,c,'AE-S4-03-F01','SYNTHETIC')
    line=fig.axes[0].lines[0]
    assert np.isnan(line.get_ydata()[3]) and np.isfinite(line.get_ydata()).sum()==6
    assert sum(code==Path.MOVETO for _,code in line.get_path().iter_segments())==2
    plt.close(fig)
