"""Independent table oracles, bounded restore failures and declared scopes."""
import copy
import json
from pathlib import Path
import shutil
from types import SimpleNamespace

import pytest

from tools.auv_evidence import core,pipeline,semantic_tables as t


@pytest.fixture
def sandbox(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    return tmp_path


def original_files(run):return {str(p):core.digest(p) for p in run.rglob('*') if p.is_file()}
def preserved(files):assert all(core.digest(p)==s for p,s in files.items())


@pytest.mark.parametrize('eid,expected,row_count',[
    ('AE-S0-01',[1,2],9),('AE-S0-03',[1],10),('AE-S0-04',[.75,1],11),
    ('AE-S2-02',[294/3600,2,None],5),('AE-S2-04',[.75,27,1],9),
    ('AE-S6-05',[.25,0,None],4),
])
def test_actual_analysis_reuses_raw_and_preserves_legacy_metrics(sandbox,eid,expected,row_count):
    run=pipeline.create_fixture(eid,'default',42);files=original_files(run)
    first=pipeline.analyze(run);protected=original_files(run);second=pipeline.analyze(run)
    metrics=core.read_json(second/'metrics.json');assert metrics==core.read_json(first/'metrics.json')
    assert [m['value'] for m in metrics.values()]==pytest.approx(expected) if None not in expected else [m['value'] for m in metrics.values()]==expected
    rows=core.read_records(second/(eid+'-T01.csv'));assert len(rows)==row_count
    if eid!='AE-S6-05':
        raw=core.read_records(run/'raw/records.jsonl');observed=[r for r in rows if r['record_kind']=='DECLARED_OBSERVATION']
        assert len(observed)==len(raw) and [r['record_id'] for r in observed]==[r['record_id'] for r in raw]
        assert core.read_json(second/'analysis_manifest.json')['semantic_table_status']=='PASS'
    else:
        assert [r['axis_depth'] for r in rows]==['','2.0','','']
        assert all(r['cover']=='' for r in rows)
        meta=core.read_json(second/(eid+'-T01.json'))
        assert meta['derived_column_units']['axis_depth']==meta['derived_column_units']['cover']=='m'
        assert meta['independent_burial_truth']=='NOT_ESTABLISHED' and meta['physical_unit_verified'] is False
    report=pipeline.report(run)
    assert '## Scientific table scope' in (report/'paper.md').read_text(encoding='utf-8')
    assert 'field_release_authorized=false' in (report/'defense.md').read_text(encoding='utf-8')
    preserved(files);preserved(protected);assert not core.verify(run)


def test_source_flags_and_arbitrary_declared_path_never_become_device_evidence(sandbox):
    run=pipeline.create_fixture('AE-S0-01','default',42);revision=run/'derived/test';revision.mkdir()
    rows=[{'record_id':'0','feature':'command_arbitration','confirmed':True,'evidence_path':'/not/a/reviewed/source'},
          {'record_id':'1','feature':'PID_placement','confirmed':True,'evidence_path':None}]
    table,metadata=t.capability_rows(run,revision,rows,'AE-S0-01')
    obs=[r for r in table if r['record_kind']=='DECLARED_OBSERVATION']
    assert all(r['declared_confirmed'] is True and r['physical_qualified'] is False for r in obs)
    assert obs[0]['declared_path_binding']=='NOT_IN_FIXED_REVIEW_SET'
    low=next(r for r in table if r.get('capability')=='low_level_PID_and_force_allocation')
    assert low['original_system_status']=='UNVERIFIED_DEVICE_OR_FIRMWARE' and low['source_path'] is None
    for r in table:
        if r.get('frozen_path'):assert core.digest(run/r['frozen_path'])==r['sha256']
    modes=next(r for r in table if r.get('capability')=='protocol_modes')
    assert json.loads(modes['declared_mode_values'])['REMOTE_CONTROL']==1
    assert json.loads(modes['declared_mode_values'])['JETSON_PROTOCOL']==238
    assert modes['physical_qualified'] is False
    assert metadata['analysis_source_not_historical_policy'] and (revision/'capability_audit/raw/capability_inventory.json').is_file()


def test_missing_source_api_is_negative_and_source_is_never_executed(sandbox,monkeypatch):
    from tools.auv_evidence import baseline
    fake=sandbox/'fake-repository'
    for _,relative,_,_,_,_ in baseline.CAPABILITY_SOURCES:
        dest=fake/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((core.ROOT/relative).read_bytes())
    (fake/'brain_linux/src/auv_bridge/auv_bridge/arbiter.py').write_text(
        'raise RuntimeError("MUST_NOT_EXECUTE")\nclass CommandArbiter:\n    def decide(self): pass\n',encoding='utf-8')
    run=pipeline.create_fixture('AE-S0-03','default',42);revision=run/'derived/test';revision.mkdir()
    monkeypatch.setattr(core,'ROOT',fake)
    table,_=t.capability_rows(run,revision,[], 'AE-S0-03')
    row=next(r for r in table if r.get('capability')=='command_ownership')
    assert row['new_system_status']=='SOURCE_CONTRACT_MISSING' and row['physical_qualified'] is False
    assert json.loads(row['member_source_spans'])=={'decide':[3,3]}


def test_nested_class_methods_do_not_satisfy_outer_class_api(sandbox,monkeypatch):
    from tools.auv_evidence import baseline
    fake=sandbox/'fake-repository'
    for _,relative,_,_,_,_ in baseline.CAPABILITY_SOURCES:
        dest=fake/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((core.ROOT/relative).read_bytes())
    (fake/'brain_linux/src/auv_bridge/auv_bridge/arbiter.py').write_text(
        'class CommandArbiter:\n    class Nested:\n'+''.join('        def '+name+'(self): pass\n' for name in ('update_pc_raw_command','update_mpc_command','force_remote','decide')),encoding='utf-8')
    run=pipeline.create_fixture('AE-S0-01','default',42);revision=run/'derived/test';revision.mkdir();monkeypatch.setattr(core,'ROOT',fake)
    table,_=t.capability_rows(run,revision,[],'AE-S0-01');row=next(r for r in table if r.get('capability')=='command_ownership')
    assert row['new_system_status']=='SOURCE_CONTRACT_MISSING'
    assert len(json.loads(row['missing_direct_required_members']))==4 and json.loads(row['member_source_spans'])=={}


def test_initial_capsule_restore_excludes_in_progress_and_later_derivatives(sandbox):
    run=pipeline.create_fixture('AE-S0-04','default',42);original=original_files(run)
    extra=run/'derived/in-progress';extra.mkdir();(extra/'not-capture.txt').write_text('must not enter initial capsule')
    (run/'media/later.txt').write_text('later media is outside initial capsule')
    checks,summary=t.archive_checks(run)
    assert summary['status']=='PASS' and summary['temporary_copy_removed'] is True
    assert [r['check_status'] for r in checks]==['PASS']*3
    assert next(r for r in checks if r['check']=='LOCAL_RESTORE')['restored_records']==8
    assert all(not n.startswith(('derived/','media/','reports/','figures/')) for n in summary['members'])
    preserved(original)


def test_missing_initial_seal_withholds_restore_and_propagates_partial(sandbox):
    run=pipeline.create_fixture('AE-S0-04','default',42);(run/'checksums.sha256').unlink()
    revision=pipeline.analyze(run);a=core.read_json(revision/'analysis_manifest.json')
    assert a['analysis_status']=='PARTIAL' and a['semantic_table_status']=='PARTIAL'
    assert core.read_json(revision/'metrics.json')['AE-S0-04-M01']['value']==.75
    rows=core.read_records(revision/'AE-S0-04-T01.csv')
    assert [r['check_status'] for r in rows if r['record_kind']=='ARCHIVE_CHECK']==['BLOCKED_DATA','NOT_RUN']
    report=pipeline.report(run)
    assert 'archive evaluation: **PARTIAL**' in (report/'paper.md').read_text(encoding='utf-8')


@pytest.mark.parametrize('case',['tampered_raw','missing_file','duplicate_seal_path','missing_required_metadata'])
def test_archive_negative_cases_do_not_get_pass(sandbox,case):
    run=pipeline.create_fixture('AE-S0-04','default',42);seal=run/'checksums.sha256'
    if case=='tampered_raw':
        with (run/'raw/records.jsonl').open('ab') as stream:stream.write(b'{broken\n')
    elif case=='missing_file':(run/'raw/records.jsonl').unlink()
    elif case=='duplicate_seal_path':
        with seal.open('a') as stream:stream.write(seal.read_text().splitlines()[0]+'\n')
    else:seal.write_text('\n'.join(line for line in seal.read_text().splitlines() if not line.endswith('  config_snapshot/config.json'))+'\n')
    checks,summary=t.archive_checks(run)
    assert summary['status']=='FAIL' and any(r['check_status']=='FAIL' for r in checks)
    assert not any(r['check']=='LOCAL_RESTORE' and r['check_status']=='PASS' for r in checks)


@pytest.mark.parametrize('name',['../not-to-be-read','/absolute/file','C:\\unsafe','..\\unsafe','./raw/records.jsonl','raw//records.jsonl'])
def test_unsafe_seal_paths_are_refused_before_external_digest(sandbox,monkeypatch,name):
    run=pipeline.create_fixture('AE-S0-04','default',42)
    (run/'checksums.sha256').write_text('0'*64+'  '+name+'\n')
    digest=core.digest
    def bounded(path):
        assert Path(path).resolve().is_relative_to(run.resolve()),'Unexpected external read'
        return digest(path)
    monkeypatch.setattr(core,'digest',bounded)
    _,summary=t.archive_checks(run);assert summary['status']=='FAIL'


@pytest.mark.parametrize('kind',['file','directory'])
def test_symlink_components_inside_the_run_are_not_restored(sandbox,kind):
    run=pipeline.create_fixture('AE-S0-04','default',42)
    if kind=='file':
        link=run/'raw/alias.jsonl';link.symlink_to(run/'raw/records.jsonl');relative='raw/alias.jsonl'
    else:
        link=run/'config_snapshot/alias';link.symlink_to(run/'config_snapshot',target_is_directory=True);relative='config_snapshot/alias/config.json'
    with (run/'checksums.sha256').open('a') as stream:stream.write(core.digest(run/relative)+'  '+relative+'\n')
    _,summary=t.archive_checks(run);assert summary['status']=='FAIL'


@pytest.mark.parametrize('target_exists',[True,False])
def test_root_seal_symlink_is_rejected_before_reading_target(sandbox,monkeypatch,target_exists):
    run=pipeline.create_fixture('AE-S0-04','default',42)
    seal=run/'checksums.sha256';target=sandbox/'external-seal.txt'
    if target_exists:target.write_bytes(seal.read_bytes())
    seal.unlink();seal.symlink_to(target)
    read=Path.read_text
    def no_seal_read(path,*args,**kwargs):
        assert path!=seal,'The root seal symlink must not be read'
        return read(path,*args,**kwargs)
    monkeypatch.setattr(Path,'read_text',no_seal_read)
    checks,summary=t.archive_checks(run)
    assert summary=={'status':'FAIL','members':{},'temporary_copy_removed':True}
    assert checks[0]['check_status']=='FAIL' and checks[0]['reason']=='INITIAL_ROOT_SEAL_SYMLINK'


@pytest.mark.parametrize('bound',['files','bytes','disk'])
def test_restore_bounds_are_partial_not_fabricated_failures_or_passes(sandbox,monkeypatch,bound):
    run=pipeline.create_fixture('AE-S0-04','default',42);protected=original_files(run)
    if bound=='files':monkeypatch.setattr(t,'MAX_FILES',1)
    elif bound=='bytes':monkeypatch.setattr(t,'MAX_BYTES',1)
    else:monkeypatch.setattr(t.shutil,'disk_usage',lambda _:SimpleNamespace(free=0))
    checks,summary=t.archive_checks(run)
    assert summary['status']=='PARTIAL' and summary['temporary_copy_removed'] is True
    assert any(r['check_status']=='BLOCKED_ENVIRONMENT' for r in checks)
    preserved(protected)


def test_copy_failure_is_not_pass_and_original_remains_unchanged(sandbox,monkeypatch):
    run=pipeline.create_fixture('AE-S0-04','default',42);protected=original_files(run)
    copy_file=t.shutil.copyfileobj
    def corrupt(source,dest):copy_file(source,dest);dest.write(b'corrupt-copy')
    monkeypatch.setattr(t.shutil,'copyfileobj',corrupt)
    checks,summary=t.archive_checks(run)
    assert summary['status']=='FAIL' and summary['temporary_copy_removed'] is True
    assert 'RESTORE_COPY_HASH_MISMATCH' in checks[-1]['reason'];preserved(protected)


def test_actual_restore_failure_propagates_to_analysis_and_report(sandbox,monkeypatch):
    run=pipeline.create_fixture('AE-S0-04','default',42);protected=original_files(run)
    def fail(source,dest):raise OSError('INJECTED_LOCAL_COPY_FAILURE')
    monkeypatch.setattr(t.shutil,'copyfileobj',fail)
    revision=pipeline.analyze(run)
    assert core.read_json(revision/'analysis_manifest.json')['analysis_status']=='FAIL'
    assert core.read_json(revision/'metrics.json')['AE-S0-04-M01']['value']==.75
    report=pipeline.report(run)
    assert core.read_json(report/'claim_links.json')['status']=='NOT_EVALUABLE'
    assert 'archive evaluation: **FAIL**' in (report/'paper.md').read_text(encoding='utf-8')
    preserved(protected)


def test_root_seal_cannot_smuggle_active_or_later_products_into_restore(sandbox):
    run=pipeline.create_fixture('AE-S0-04','default',42);extra=run/'derived/in-progress.txt';extra.write_text('not initial capture')
    with (run/'checksums.sha256').open('a') as stream:stream.write(core.digest(extra)+'  derived/in-progress.txt\n')
    checks,summary=t.archive_checks(run)
    assert summary['status']=='PARTIAL' and checks[-1]['reason']=='INITIAL_SEAL_INCLUDES_OUT_OF_SCOPE_PRODUCTS'
    assert not any(r['check']=='LOCAL_RESTORE' and r['check_status']=='PASS' for r in checks)


def common(**kw):
    return dict(source_id='declared-source',host_id='h',boot_id='b',clock_id='c',source_kind='SYNTHETIC',analysis_valid=True,**kw)


def test_observed_extrema_zero_and_charge_current_are_not_sensor_ranges():
    rows=[common(rail='input',time_s=0,voltage=0,current=-2,power=0,temperature=None),
          common(rail='input',time_s=2,voltage=50,current=0,power=-10,temperature=20)]
    row=t.group_summaries('AE-S2-02',rows,{})[0]
    assert row['recorded_rows']==2 and row['voltage_observed_min']==0 and row['current_observed_min']==-2
    assert row['power_observed_min']==-10 and row['temperature_recorded_values']==1 and row['analysis_window_s']==2
    assert row['voltage_measurement_range'] is None and row['approved_thresholds']=='UNVERIFIED'
    assert row['planned_target_duration_s'] is None and row['physical_unit_calibration']=='UNVERIFIED'


@pytest.mark.parametrize('change',[{'boot_id':'other'},{'clock_id':'other'},{'host_id':'other'},{'boot_id':None}])
def test_different_or_incomplete_clock_identities_are_never_pooled(change):
    a=common(time_s=0,cpu=0,ram=0,queue_dropped=0,restart_count=0,stream_received=True)
    b={**a,'time_s':1000,**change}
    summaries=t.group_summaries('AE-S2-04',[a,b],{})
    assert len(summaries)==2 and all(s['recorded_rows']==1 and s['analysis_window_s'] is None for s in summaries)


@pytest.mark.parametrize('field',['host_id','boot_id','clock_id'])
@pytest.mark.parametrize('empty',['',' '])
def test_blank_declared_identities_cannot_pool_two_rows(field,empty):
    rows=[common(time_s=i,cpu=0,ram=0,queue_dropped=0,restart_count=0,stream_received=True) for i in (0,100)]
    for row in rows:row[field]=empty
    groups=t.group_summaries('AE-S2-04',rows,{})
    assert len(groups)==2 and all(g['declared_identity_complete'] is False for g in groups)


def test_two_sources_with_same_rail_and_clock_do_not_merge_measurement_points():
    a=common(rail='input',time_s=0,voltage=1,current=1,power=1,temperature=None)
    b={**a,'source_id':'second-measurement-point','time_s':100,'voltage':50}
    groups=t.group_summaries('AE-S2-02',[a,b],{})
    assert len(groups)==2 and {g['source_id'] for g in groups}=={'declared-source','second-measurement-point'}


def test_all_rows_remain_denominator_and_reset_negative_unknowns_are_explicit():
    rows=[common(time_s=i,cpu=0,ram=100,queue_dropped=drop,restart_count=0,stream_received=received)
          for i,(drop,received) in enumerate([(3,True),(4,False),(-1,None),(0,True)])]
    rows[-1]['analysis_valid']=False
    row=t.group_summaries('AE-S2-04',rows,{})[0]
    assert row['recorded_rows']==4 and row['analysis_eligible_rows']==3
    assert row['stream_boolean_rows']==2 and row['stream_unknown_or_ineligible_rows']==2
    assert row['declared_stream_received_fraction'] is None
    assert row['queue_dropped_maximum_nonnegative_observation']==4 and row['queue_dropped_negative_values']==1 and row['queue_dropped_regressions']==1
    assert row['cpu_observed_min']==0 and row['cpu_recorded_values']==3


def test_registration_is_idempotent_and_does_not_replace_old_fields_metrics_or_variants():
    for eid in t.SUPPORTED|{'AE-S6-05'}:
        e=copy.deepcopy(core.experiment(eid));old=copy.deepcopy(e)
        e['table_contracts']={'custom':{'keep':True}};t.register_contract(e)
        assert e['assets']==old['assets'] and e['field_contract']==old['field_contract'] and e['metric_ids']==old['metric_ids']
        assert e['table_contracts']['custom']=={'keep':True}
        registered=copy.deepcopy(e);t.register_contract(e);assert e==registered
    assert t.extra_metadata('AE-S5-04')=={}  # Existing sufficient tables retain their scope.
