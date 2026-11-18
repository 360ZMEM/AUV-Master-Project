import copy

import pytest

from tools.auv_evidence import core,overhead,pipeline,stages


def test_independent_numeric_oracles_for_matched_cost_deadlines_resources_and_loss():
    rows,config=overhead.fixture()
    summary,m=overhead.summarize(rows,config)
    # baseline [1,2,1,2], durable [2,3,2,3], serial preview [4,12,6,12] ms.
    assert [m[f'M{i:02d}']['value'] for i in range(1,11)]==[1,7,0,.5,1,3,1,2,0,1]
    assert len(summary['arms'])==6 and len(summary['paired'])==4 and len(summary['modes'])==3
    assert m['M07']['unit']=='MiB'
    assert all(t['selected_for_target'].startswith('NOT_SELECTED') for t in summary['modes'])


def test_missing_arm_keeps_planned_cycles_comparisons_and_log_denominators():
    rows,config=overhead.fixture('missing_arm')
    summary,m=overhead.summarize(rows,config)
    arm=next(a for a in summary['arms'] if a['pair_id']=='p00' and a['mode']=='durable')
    assert arm['observed_cycles']==0 and arm['planned_cycles']==4
    assert arm['miss_or_unobserved_fraction']==1
    assert m['M01']['denominator']==1 and m['M01']['planned_pairs']==2
    assert m['M03']['value']==.5 and m['M09']['value']==.25 and m['M09']['denominator']==16
    assert m['M10']['value']==.75 and m['M10']['denominator']==4


def test_missing_observer_cycle_is_not_silently_removed_from_denominator():
    rows,config=overhead.fixture()
    rows=[r for r in rows if not(r['pair_id']=='p00' and r['mode']=='durable' and r['cycle_id']==1)]
    summary,m=overhead.summarize(rows,config)
    arm=next(a for a in summary['arms'] if a['pair_id']=='p00' and a['mode']=='durable')
    assert arm['missing_cycles']==1 and arm['miss_or_unobserved_fraction']==.25
    assert m['M10']['value']==.75 and m['M09']['value']==1/16


def test_record_loss_does_not_drop_timing_rows_or_minimal_baseline():
    rows,config=overhead.fixture('record_loss')
    summary,m=overhead.summarize(rows,config)
    assert m['M09']['value']==1/16 and m['M09']['lost_records']==1
    assert m['M10']['value']==1
    assert next(a for a in summary['arms'] if a['mode']=='minimal')['expected_log_records']==0


def test_unverified_independent_observer_does_not_produce_timings_or_resources():
    rows,config=overhead.fixture('unverified_observer')
    _,m=overhead.summarize(rows,config)
    assert all(m[f'M{i:02d}']['value'] is None for i in range(1,9))
    assert m['M09']['value']==0 and m['M10']['value']==0


def test_missing_optional_resource_provider_stays_null_without_losing_valid_timings():
    rows,config=overhead.fixture()
    for r in rows:r.update(arm_rss_start_mb=None,arm_rss_peak_mb=None,arm_write_bytes=None)
    summary,m=overhead.summarize(rows,config)
    assert m['M01']['value']==1 and m['M07']['value'] is None and m['M08']['value'] is None
    assert all(a['median_os_write_bytes'] is None for a in summary['modes'])


@pytest.mark.parametrize('case',['duplicate','profile','workload','clock','host','session','period','negative_time','overlap','resource','status'])
def test_pairing_and_clock_integrity_rejects_confounded_input(case):
    rows,config=overhead.fixture()
    if case=='duplicate':rows.append(copy.deepcopy(rows[0]))
    if case=='profile':rows[0]['profile_fingerprint']='bad'
    if case=='workload':rows[0]['workload_sha256']='bad'
    if case=='clock':rows[0]['clock_id']='different'
    if case=='host':rows[0]['host_id']='different'
    if case=='session':rows[0]['session_id']='different'
    if case=='period':rows[0]['period_ns']='1000'
    if case=='negative_time':rows[0]['end_ns']=str(int(rows[0]['start_ns'])-1)
    if case=='overlap':rows[1]['start_ns']=rows[0]['start_ns']
    if case=='resource':rows[0]['arm_cpu_ms']=-1
    if case=='status':rows[0]['status']='unknown'
    with pytest.raises(ValueError,match='invalid overhead pairing'):overhead.summarize(rows,config)


def test_signed_negative_cost_difference_is_retained():
    rows,config=overhead.fixture()
    for r in rows:
        if r['mode']=='durable':
            r['end_ns']=str(int(r['start_ns'])+500_000);r['arm_cpu_ms']=.5
    _,m=overhead.summarize(rows,config)
    assert m['M01']['value']==-1 and m['M05']['value']==-.5


def test_semantic_table_and_failed_input_report_are_not_generic_rows(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    run=pipeline.create_fixture('AE-S3-05','default',42);analysis=pipeline.analyze(run)
    table=core.read_records(analysis/'AE-S3-05-T01.csv')
    assert len(table)==3 and [r['mode'] for r in table]==list(overhead.MODES)
    assert 'planned_arms' in table[0] and 'cycle_id' not in table[0]
    figure=pipeline.plot(run,'AE-S3-05-F01');meta=core.read_json(figure/'AE-S3-05-F01.json')
    assert meta['units']['arm_rss_peak_mb']=='MiB' and 'scheduled_ns' in meta['columns']
    assert not meta['render_check']['text_outside_canvas'] and not core.verify(run)
    original=stages.fixtures
    def bad_fixture(eid,scenario,seed):
        rows,events,config=original(eid,scenario,seed);rows[0]['profile_fingerprint']='bad';return rows,events,config
    monkeypatch.setattr(stages,'fixtures',bad_fixture)
    invalid=pipeline.create_fixture('AE-S3-05','default',42);bad=pipeline.analyze(invalid)
    assert core.read_json(bad/'quality.json')['status']=='FAIL' and not (bad/'AE-S3-05-T01.csv').exists()
    with pytest.raises(ValueError,match='BLOCKED_DATA'):pipeline.plot(invalid,'AE-S3-05-F01')
    assert core.read_json(pipeline.report(invalid)/'claim_links.json')['status']=='NOT_EVALUABLE'


@pytest.fixture
def host_capture(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    return {'pairs':1,'cycles':4,'period_ms':2,'work_iterations':1,'payload_bytes':16,'preview_every':4}


def test_actual_host_measurement_and_synthetic_workload_are_separate_grades(host_capture):
    run=overhead.capture(host_capture);manifest=core.read_json(run/'manifest.initial.yaml')
    assert run.parent.name=='host_measurements' and manifest['source_kind']=='REAL'
    assert manifest['execution_environment']=='offline_host' and manifest['field_release_authorized'] is False and manifest['actuation_state']=='NONE'
    assert all(r['source_kind']=='SYNTHETIC' for r in core.read_records(run/'raw/workload.jsonl'))
    rows=core.read_records(run/'raw/records.jsonl');config=core.read_json(run/'config_snapshot/config.json')
    assert len(rows)==12 and all(r['source_kind']=='REAL' and r['source_stamp_ns'] is None for r in rows)
    assert core.digest(run/'raw/workload.jsonl')==config['workload_sha256']
    assert all(int(r['end_ns'])>=int(r['start_ns'])>=int(r['scheduled_ns']) for r in rows)
    analysis=pipeline.analyze(run)
    assert core.read_json(analysis/'quality.json')['status']=='PASS'
    assert core.read_json(analysis/'metrics.json')['AE-S3-05-M09']['value']==0
    summary=core.read_json(analysis/'overhead_summary.json')
    by_mode={m['mode']:m for m in summary['modes']}
    assert by_mode['minimal']['median_frozen_log_file_bytes']==0
    assert by_mode['durable']['median_frozen_log_file_bytes']>0
    assert by_mode['preview']['median_frozen_log_file_bytes']>0
    for entry in summary['log_file_inventory']:
        if entry['path']:assert core.digest(run/entry['path'])==entry['sha256']
    assert 'host recorder microbenchmark' in (pipeline.report(run)/'paper.md').read_text()
    assert not core.verify(run)


def test_logger_failure_keeps_minimum_observation_and_all_declared_cycles(host_capture,monkeypatch):
    actual=overhead.record_jsonl
    def fail_durable(path,rows,**kwargs):
        if str(path).endswith('p00-durable.jsonl'):raise OSError('injected logger failure')
        return actual(path,rows,**kwargs)
    monkeypatch.setattr(overhead,'record_jsonl',fail_durable)
    run=overhead.capture(host_capture)
    rows=core.read_records(run/'raw/records.jsonl');config=core.read_json(run/'config_snapshot/config.json')
    _,m=overhead.summarize(rows,config)
    assert len(rows)==12 and all(r['status']=='not_run' for r in rows if r['mode']=='durable')
    assert m['M09']['value']==.5 and m['M10']['value']==.5 and m['M05']['value'] is None
    assert not core.verify(run)


def test_interruption_preserves_current_arm_minimum_observer_and_aborted_status(host_capture,monkeypatch):
    actual=overhead.record_jsonl
    def interrupt(path,rows,**kwargs):
        if str(path).endswith('p00-durable.jsonl'):
            next(iter(rows))
            raise KeyboardInterrupt('injected interruption')
        return actual(path,rows,**kwargs)
    monkeypatch.setattr(overhead,'record_jsonl',interrupt)
    with pytest.raises(KeyboardInterrupt):overhead.capture(host_capture)
    run=next((core.data_root()/'host_measurements').iterdir())
    assert core.read_json(run/'manifest.final.yaml')['status']=='ABORTED'
    rows=core.read_records(run/'raw/records.jsonl')
    assert len(rows)==5 and rows[-1]['mode']=='durable' and rows[-1]['status']=='logger_abort'
    assert rows[-1]['arm_cpu_ms'] is None and not core.verify(run)


@pytest.mark.parametrize('change',[{'pairs':0},{'cycles':1000},{'period_ms':0},{'work_iterations':False},{'target_ip':'not_supported'}])
def test_host_profile_bounds_and_no_live_options(host_capture,change):
    with pytest.raises(ValueError):overhead.capture({**host_capture,**change})


@pytest.mark.parametrize('scenario',['default','unverified_observer'])
def test_final_dpi_keeps_two_line_title_and_canvas_text_inside(scenario):
    from tools.auv_evidence.rendering import text_bounds
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows,config=overhead.fixture(scenario)
    fig,_=overhead.render(rows,config,'AE-S3-05-F01','SYNTHETIC timing fixture; target NOT_RUN')
    fig.set_dpi(150)
    checked=text_bounds(fig)
    assert not checked['text_outside_canvas']
    box=fig._suptitle.get_window_extent(fig.canvas.get_renderer())
    assert box.y0>=0 and box.y1<=fig.bbox.height
    plt.close(fig)
