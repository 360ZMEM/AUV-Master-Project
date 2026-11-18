import copy

import pytest

from tools.auv_evidence import core, health, pipeline, stages


def values(scenario='default'):
    rows, config = health.fixture(scenario)
    return health.analyze(rows, config)


def test_health_native_conversion_and_independent_hand_calculation():
    rows, m = values()
    assert [r['voltage'] for r in rows] == [50.,49.,48.,50.]
    assert [r['current'] for r in rows] == [2.]*4
    assert [r['temperature'] for r in rows] == [20.,20.,21.,23.]
    assert rows[0]['voltage_native']==50000 and rows[0]['voltage_native_unit']=='mV'
    assert m['M01']['value']==49.25 and m['M01']['denominator']==4
    assert m['M02']['value']==2.
    # Three 1-second trapezoids: (100+98)/2 + (98+96)/2 + (96+100)/2 = 294 Ws.
    assert m['M03']['value']==pytest.approx(294/3600)
    assert m['M03']['coverage_s']==3
    assert m['M04']['value']==23
    assert m['M05']['value']==3 and m['M05']['baseline_samples']==2
    assert m['M06']['value']==1
    assert m['M07']['value'] is None and m['M07']['threshold_status']=='UNSET'


def test_signed_reverse_current_never_absolute_energy():
    rows, m = values('reverse_current')
    assert [r['current'] for r in rows]==[2.,2.,-2.,-2.]
    assert [r['power'] for r in rows]==[100.,98.,-96.,-100.]
    assert m['M03']['value']==pytest.approx((99+1-98)/3600)
    assert m['M02']['value']==2.


def test_sparse_sampling_excludes_gap_and_preserves_entire_window_denominator():
    rows, m = values('sparse_sampling')
    assert m['M03']['value']==pytest.approx((99+98)/3600)
    assert m['M03']['coverage_s']==2 and m['M03']['excluded_intervals']==1
    assert m['M06']['value']==pytest.approx(2/11) and m['M06']['denominator']==11


@pytest.mark.parametrize('scenario,reason', [('missing_temperature','NO_VALID_TEMPERATURE_DATA'),
                                            ('missing_baseline','NO_VALID_PRELOAD_BASELINE')])
def test_missing_temperature_or_baseline_never_filled(scenario,reason):
    rows, m = values(scenario)
    assert m['M05']['value'] is None and m['M05']['missing_reason']==reason
    assert all(r['temperature_rise'] is None for r in rows)
    if scenario=='missing_temperature':
        assert m['M04']['value'] is None
        assert rows[0]['field_missing_reasons']['temperature']=='MEASUREMENT_NOT_AVAILABLE'
    else:
        assert m['M04']['value']==23


def test_unknown_sign_removes_energy_only_and_positive_charge_is_explicit():
    rows,m = values('unknown_current_sign')
    assert m['M03']['value'] is None and m['M03']['missing_reason']=='CURRENT_SIGN_UNVERIFIED'
    assert m['M06']['value']==0 and m['M05']['value']==3
    rows, config = health.fixture('default')
    for row in rows: row['current_sign_convention']='POSITIVE_CHARGE'
    _,m = health.analyze(rows, config)
    assert m['M03']['value']==pytest.approx(-294/3600)


@pytest.mark.parametrize('case', ['rail','electrical_point','temperature_point','clock','reset','nan','conversion','native_unit','gap'])
def test_bad_health_contract_rejected_without_pooled_rails_or_clocks(case):
    rows,config = health.fixture('default')
    if case in {'rail','electrical_point','temperature_point'}:rows[1][case]='another'
    if case=='clock':rows[1]['clock_id']='another'
    if case=='reset':rows[1]['time_s']=0
    if case=='nan':rows[1]['voltage']=float('nan')
    if case=='conversion':rows[1]['voltage']=49000
    if case=='native_unit':rows[1]['current_native_unit']='ambiguous_amp'
    if case=='gap':config['maximum_gap_s']=float('inf')
    with pytest.raises(ValueError):health.analyze(rows,config)


def test_missing_voltage_excludes_adjacent_intervals_and_no_force_inference():
    rows,config=health.fixture('default')
    rows[1]['voltage_native']=None;rows[1]['voltage']=None
    normalized,m=health.analyze(rows,config)
    assert m['M03']['coverage_s']==1 and m['M03']['excluded_intervals']==2
    assert m['M03']['value']==pytest.approx(98/3600)
    assert normalized[1]['power'] is None
    assert m['M07']['value'] is None


def test_actual_pipeline_preserves_native_and_missing_reason(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'artifacts'))
    run=pipeline.create_fixture('AE-S1-04','missing_temperature',42)
    raw=core.read_records(run/'raw/records.jsonl')
    assert raw[0]['field_missing_reasons']['temperature']=='MEASUREMENT_NOT_AVAILABLE'
    rev=pipeline.analyze(run)
    assert core.read_json(rev/'quality.json')['status']=='PASS'
    metrics=core.read_json(rev/'metrics.json')
    assert metrics['AE-S1-04-M04']['value'] is None and metrics['AE-S1-04-M07']['value'] is None
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    report=pipeline.report(run)
    assert 'file-only analytic stage fixture' in (report/'paper.md').read_text()
    assert 'production-core fixture' not in (report/'paper.md').read_text()
    frozen=core.read_json(report/'report_manifest.json')
    source='tools/auv_evidence/pipeline.py'
    assert core.digest(report/'source_snapshot'/source)==frozen['environment']['source_hashes'][source]
    assert not core.verify(run)


def test_missing_temperature_preserves_specific_reasons_without_inventing_sensor_absence():
    rows,config=health.fixture('missing_temperature')
    rows[0]['field_missing_reasons']['temperature']='PERMISSION_DENIED'
    rows[1]['field_missing_reasons']['temperature']='SOURCE_PARSE_FAILED'
    rows=[health.normalize_sample(row) for row in rows]
    _,m=health.analyze(rows,config)
    assert m['M04']['missing_reason']=='NO_VALID_TEMPERATURE_DATA'
    assert m['M04']['field_missing_reason_counts']=={'PERMISSION_DENIED':1,'SOURCE_PARSE_FAILED':1,'MEASUREMENT_NOT_AVAILABLE':2}
