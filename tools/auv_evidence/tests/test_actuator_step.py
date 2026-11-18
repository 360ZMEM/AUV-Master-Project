import copy
import math

import pytest

from tools.auv_evidence import actuator_step as step
from tools.auv_evidence import core, pipeline


def primary(rows, config):
    trial = next(t for t in config['planned_trials'] if t['trial_id'] == 'cmd+20_r1')
    return [r for r in rows if r['trial_id'] == trial['trial_id']], trial


def test_known_first_order_delay_rise_settling_deadzone_saturation_and_asymmetry():
    rows, config = step.fixture()
    summaries, metrics = step.summarize(rows, config)
    s = next(s for s in summaries if s['trial_id'] == 'cmd+20_r1')
    # Independent closed-form expectations, not the analyzer's threshold finder.
    expected10 = .2-.5*math.log(.9)
    expected90 = .2-.5*math.log(.1)
    assert s['threshold10_bracket_s'][0] <= expected10 <= s['threshold10_bracket_s'][1]
    assert s['threshold90_bracket_s'][0] <= expected90 <= s['threshold90_bracket_s'][1]
    assert s['delay10_s'] == pytest.approx(.3)
    assert s['rise10_90_s'] == pytest.approx(1.1)
    assert s['rise10_90_s'] == pytest.approx(.5*math.log(9), abs=.05)
    assert s['settling_s'] == pytest.approx(2.2)
    assert 0 <= s['settling_s']-(.2+.5*math.log(50)) <= .05
    assert 449 < s['steady_feedback'] < 450
    assert all(metrics[k]['value'] == 6 for k in ('M05', 'M06'))
    assert all(metrics[k]['lower_exclusive_percent'] == 4 for k in ('M05', 'M06'))
    saturated = next(s for s in summaries if s['trial_id'] == 'cmd+40_r1')
    assert 899 < saturated['steady_feedback'] < 900  # Not the unsaturated 1050 rpm.
    assert metrics['M07']['value'] == pytest.approx((3*(30-24)/27+(900-840)/870)/4)
    assert metrics['M08']['value'] == 1 and metrics['M08']['denominator'] == 26


@pytest.mark.parametrize('scenario', ['no_feedback', 'current_only', 'clock_unverified'])
def test_unusable_feedback_never_creates_response_times_or_force(scenario):
    original, config = step.fixture(scenario)
    rows, metrics = step.analyze(original, config)
    assert metrics['M01']['value'] == 1
    assert all(metrics[f'M{i:02d}']['value'] is None for i in range(2, 8))
    assert metrics['M08']['value'] == 0
    assert all(r['feedback_for_analysis'] is None for r in rows)
    assert rows[0]['feedback'] == original[0]['feedback']
    if scenario == 'current_only':
        assert rows[0]['feedback_unit'] == 'A'
        assert 'CURRENT_IS_NOT_MOTION_OR_FORCE' in rows[0]['trial_analysis_reasons']


def test_no_stable_platform_does_not_estimate_a_final_value_or_timing():
    rows, config = step.fixture('no_plateau')
    summaries, metrics = step.summarize(rows, config)
    s = next(s for s in summaries if s['trial_id'] == 'cmd+20_r1')
    assert 'NO_STABLE_PLATEAU' in s['reasons'] and s['steady_feedback'] is None
    assert all(s[k] is None for k in ('delay10_s', 'rise10_90_s', 'settling_s'))
    assert metrics['M08']['value'] == pytest.approx(10/26)  # Quiet trials remain eligible, never success-imputed.
    assert metrics['M05']['value'] is None and metrics['M07']['value'] is None


def test_missing_attempt_keeps_full_denominator_and_excludes_incomplete_asymmetry_pair():
    rows, config = step.fixture('missing_trial')
    summaries, metrics = step.summarize(rows, config)
    missing = next(s for s in summaries if s['trial_id'] == 'cmd+20_r2')
    assert missing['reasons'] == ['MISSING_PLANNED_TRIAL']
    assert metrics['M08']['denominator'] == 26 and metrics['M08']['value'] == pytest.approx(25/26)
    assert 20 not in [p['amplitude_percent'] for p in metrics['M07']['pairs']]
    assert metrics['M07']['excluded_pairs'] == [{'amplitude_percent': 20, 'reason': 'INELIGIBLE_OR_MISSING_PLANNED_TRIAL'}]


@pytest.mark.parametrize('change,reason', [
    ({'feedback_kind': 'COMMAND_ECHO'}, 'NO_INDEPENDENT_FEEDBACK'),
    ({'feedback_independent': False}, 'FEEDBACK_NOT_INDEPENDENT'),
    ({'feedback_source_id': 'fixture_command'}, 'FEEDBACK_NOT_INDEPENDENT'),
    ({'feedback_unit': 'N'}, 'FEEDBACK_KIND_UNIT_MISMATCH'),
    ({'feedback_clock_id': 'another_clock'}, 'CROSS_CLOCK_FEEDBACK_NOT_NORMALIZED'),
    ({'clock_id': 'different_common_clock'}, 'COMMON_CLOCK_DOMAIN_MISMATCH'),
    ({'mapping_error_s': .02}, 'FEEDBACK_CLOCK_MAP_UNVERIFIED'),
    ({'mapping_error_s': -1}, 'FEEDBACK_CLOCK_MAP_UNVERIFIED'),
    ({'calibration_id': 'UNVERIFIED'}, 'NO_FEEDBACK_SOURCE_OR_CALIBRATION'),
    ({'feedback': float('nan')}, 'NO_FINITE_FEEDBACK'),
    ({'source_kind': 'REAL'}, 'SYNTHETIC_FEEDBACK_IN_NONSYNTHETIC_SOURCE'),
    ({'source_kind': 'REAL', 'feedback_kind': 'MEASURED_RPM'}, 'NUMERIC_FIXTURE_IS_NOT_REAL_CALIBRATION'),
])
def test_feedback_role_source_unit_clock_and_calibration_gates(change, reason):
    rows, config = step.fixture()
    row = {**rows[0], **change}
    assert reason in step.feedback_reason(row, config)


@pytest.mark.parametrize('case,reason', [('gap', 'GAP_IN_DECLARED_TRIAL'), ('truncated', 'TRUNCATED_DECLARED_WINDOW'),
                                      ('wrong_step', 'COMMAND_NOT_DECLARED_STEP'), ('clock_reset', 'TRIAL_TIME_NOT_INCREASING')])
def test_full_declared_window_and_command_step_are_required(case, reason):
    rows, config = step.fixture()
    subset, trial = primary(rows, config)
    if case == 'gap':
        subset.pop(40)
    if case == 'truncated':
        subset = subset[:-5]
    if case == 'wrong_step':
        subset[25]['command'] = 0
    if case == 'clock_reset':
        subset[40]['time_s'] = subset[20]['time_s']
    s = step.trial_summary(subset, trial, config)
    assert reason in s['reasons'] and s['delay10_s'] is None and s['steady_feedback'] is None


def test_short_postwindow_cannot_claim_settling_even_with_valid_plateau():
    rows, config = step.fixture()
    config['settling_dwell_s'] = 6
    subset, trial = primary(rows, config)
    s = step.trial_summary(subset, trial, config)
    assert s['delay10_s'] is not None and s['rise10_90_s'] is not None
    assert s['settling_s'] is None and s['timing_reason'] == 'NO_OBSERVED_SETTLING_WITH_DWELL'


def test_no_quiet_lower_amplitude_means_no_exact_deadzone_guess():
    rows, config = step.fixture()
    config['planned_trials'] = [t for t in config['planned_trials'] if abs(t['command_percent']) >= 6]
    allowed = {t['trial_id'] for t in config['planned_trials']}
    rows = [r for r in rows if r['trial_id'] in allowed]
    _, metrics = step.summarize(rows, config)
    assert metrics['M05']['value'] is None and metrics['M05']['missing_reason'] == 'NO_QUIET_LOWER_BRACKET'


def test_missing_quiet_replica_cannot_improve_deadzone_bracket_by_survivor_selection():
    rows, config = step.fixture()
    rows = [r for r in rows if r['trial_id'] != 'cmd+4_r2']
    _, metrics = step.summarize(rows, config)
    assert metrics['M05']['lower_exclusive_percent'] == 2
    assert metrics['M08']['value'] == pytest.approx(25/26)


def test_explicit_force_feedback_uses_newtons_and_does_not_derive_it_from_current():
    rows, config = step.fixture()
    for r in rows:
        r.update(feedback=r['feedback']/100, feedback_kind='SYNTHETIC_MEASURED_FORCE', feedback_unit='N')
    config['noise_floor'] = .01
    summaries, metrics = step.summarize(rows, config)
    s = next(s for s in summaries if s['trial_id'] == 'cmd+20_r1')
    assert s['unit'] == 'N' and 4.49 < s['steady_feedback'] < 4.5
    assert s['delay10_s'] == pytest.approx(.3) and metrics['M05']['value'] == 6
    rows[-1]['load_medium'] = 'another_medium'
    with pytest.raises(ValueError, match='never aggregate'):
        step.summarize(rows, config)


@pytest.mark.parametrize('case', ['duplicate', 'bad_window', 'bad_fraction', 'no_trials', 'too_few_samples', 'unregistered'])
def test_invalid_plans_and_unregistered_attempts_reject(case):
    rows, config = step.fixture()
    if case == 'duplicate':config['planned_trials'].append(copy.deepcopy(config['planned_trials'][0]))
    if case == 'bad_window':config['baseline_relative_s'] = [0, 1]
    if case == 'bad_fraction':config['settling_fraction'] = -1
    if case == 'no_trials':config['planned_trials'] = []
    if case == 'too_few_samples':config['minimum_baseline_samples'] = 1
    if case == 'unregistered':rows[0]['trial_id'] = 'unknown_attempt'
    with pytest.raises(ValueError):step.summarize(rows, config)


def test_actual_pipeline_freezes_roles_events_attempts_and_report(tmp_path, monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT', str(tmp_path/'evidence'))
    monkeypatch.setattr(core, 'snapshot', lambda: {'source_hashes': {}, 'test_fixture': True})
    monkeypatch.setattr(pipeline, 'sync_ledgers', lambda: None)
    run = pipeline.create_fixture('AE-S1-02', 'missing_trial', 42)
    assert core.read_json(run/'manifest.initial.yaml')['feedback_kind'] == 'SYNTHETIC_MEASURED_RPM'
    assert len(core.read_records(run/'events.jsonl')) == 26
    analysis = pipeline.analyze(run)
    assert core.read_json(analysis/'quality.json')['status'] == 'PASS'
    assert len(core.read_json(analysis/'trial_results.json')) == 26
    metrics = core.read_json(analysis/'metrics.json')
    assert metrics['AE-S1-02-M08']['denominator'] == 26
    figure=pipeline.plot(run,'AE-S1-02-F01')
    meta=core.read_json(figure/'AE-S1-02-F01.json')
    assert meta['units']['feedback']=='rpm' and meta['units']['feedback_for_analysis']=='rpm'
    assert 'environment' in meta
    assert meta['selection_and_exclusions']['selected_rows']==121
    assert meta['time_window_ns']==['40000000000','46000000000']
    assert meta['selection_and_exclusions']['analysis_time_window_ns']==meta['time_window_ns']
    assert meta['time_window_coordinate'].startswith('normalized t_ns')
    report = pipeline.report(run)
    assert 'SYNTHETIC' in (report/'paper.md').read_text()
    assert '25' in (report/'paper.md').read_text()
    assert not core.verify(run)


def test_common_validation_checks_actual_feedback_unit_and_nonfinite_value(tmp_path, monkeypatch):
    from tools.auv_evidence.metrics import validate
    from tools.auv_evidence import stages
    monkeypatch.setenv('AUV_EVIDENCE_ROOT', str(tmp_path/'evidence'))
    monkeypatch.setattr(core, 'snapshot', lambda: {'source_hashes': {}})
    run=pipeline.create_fixture('AE-S1-02','default',42)
    manifest=core.read_json(run/'manifest.initial.yaml')
    rows=core.read_records(run/'raw/records.jsonl')
    assert rows[0]['units']['feedback']=='rpm'
    rows[0]['feedback']=float('nan')
    _,quality=validate(rows,manifest,stages.CONTRACTS['AE-S1-02'])
    assert quality['status']=='FAIL' and 'INVALID_NUMERIC:feedback' in quality['issues'][0]['reasons']
    rows[0]['feedback']=0;rows[0]['units']['feedback']='N'
    _,quality=validate(rows,manifest,stages.CONTRACTS['AE-S1-02'])
    assert 'UNIT_MISMATCH:feedback' in quality['issues'][0]['reasons']


@pytest.mark.parametrize('coordinate', ['bad', None, True, float('nan'), .5])
def test_invalid_or_conflicting_analysis_coordinate_blocks_before_metrics(tmp_path,monkeypatch,coordinate):
    from tools.auv_evidence.metrics import validate
    from tools.auv_evidence import stages
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    run=pipeline.create_fixture('AE-S1-02','default',42)
    rows=core.read_records(run/'raw/records.jsonl');rows[0]['time_s']=coordinate
    _,quality=validate(rows,core.read_json(run/'manifest.initial.yaml'),stages.CONTRACTS['AE-S1-02'])
    assert quality['status']=='FAIL' and quality['valid_rows']==len(rows)-1
    assert any('ANALYSIS_TIME' in reason for reason in quality['issues'][0]['reasons'])
    if coordinate!=.5:
        subset,trial=primary(rows,core.read_json(run/'config_snapshot/config.json'))
        subset[0]['time_s']=coordinate
        assert 'TRIAL_TIME_NOT_FINITE' in step.trial_summary(subset,trial,core.read_json(run/'config_snapshot/config.json'))['reasons']


def test_csv_feedback_requires_explicit_physical_unit_and_same_unit_column_constant(tmp_path,monkeypatch):
    from tools.auv_evidence import csv_input,stages
    source,config=step.fixture()
    fields={}
    for field,unit in stages.CONTRACTS['AE-S1-02'].items():
        value=source[0][field]
        actual_unit=source[0]['feedback_unit'] if unit=='explicit_feedback_unit' else unit
        kind='boolean' if unit=='bool' else 'number' if actual_unit in {'s','rpm','N','V','A','percent'} else 'string'
        fields[field]={'constant':value,'type':kind,'unit':actual_unit}
        if kind=='number':fields[field]['native_unit']=actual_unit
    profile={'schema_version':1,'experiment_id':'AE-S1-02','allowed_source_kinds':['SYNTHETIC'],
             'source_id':'numeric_csv','csv':{'encoding':'utf-8','delimiter':',','quotechar':'"'},
             'clock':{'column':'time','unit':'s','role':'RELATIVE_COORDINATE','clock_id':'fixture_monotonic'},
             'fields':fields,'parameters':config}
    assert csv_input.validate_profile(profile)=='AE-S1-02'
    # Exercise actual CSV decoding and ingestion of the dynamic physical unit.
    import csv
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    for field,spec in fields.items():
        if field=='feedback_unit':continue
        spec['column']=field;spec.pop('constant')
        if spec['type']=='boolean':spec.update(true_values=['1'],false_values=['0'])
    original=tmp_path/'step.csv'
    with original.open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['sample_ns',*fields])
        for row in source:
            writer.writerow([row['t_ns'],*[int(row[f]) if type(row[f]) is bool else row[f] for f in fields]])
    profile['clock']['column']='sample_ns';profile['clock']['unit']='ns'
    mapped=tmp_path/'profile.json';core.write_json(mapped,profile)
    witness=tmp_path/'origin.json';core.write_json(witness,{'source_kind':'SYNTHETIC','model':config['fixture_model']})
    proof=tmp_path/'proof.json';core.write_json(proof,{'source_kind':'SYNTHETIC','original_run_id':'numeric-step-export',
                'session_id':'AES__step_csv','source_hashes':{str(original):core.digest(original)},
                'origin_evidence':[{'path':str(witness),'sha256':core.digest(witness)}]})
    run=csv_input.ingest('AE-S1-02',original,mapped,proof)
    raw=core.read_records(run/'raw/records.jsonl')
    assert raw[0]['units']['feedback']=='rpm' and raw[0]['feedback_unit']=='rpm'
    assert raw[0]['receive_monotonic_ns'] is None and raw[0]['feedback_native_unit']=='rpm'
    analysis=pipeline.analyze(run)
    assert core.read_json(analysis/'quality.json')['status']=='PASS'
    assert core.read_json(analysis/'metrics.json')['AE-S1-02-M05']['value']==6
    assert not core.verify(run)
    profile['fields']['feedback_unit']['constant']='N'
    with pytest.raises(ValueError,match='dynamic feedback'):csv_input.validate_profile(profile)
