import pytest

from tools.auv_evidence import core, pipeline


def documents(root):
    text="\n".join(f"#### {e['id']}｜{e['title']}\n"+"\n".join(a['id'] for a in e['assets'])+"\n" for e in core.registry()['experiments'])
    for name in ('PLAN','OUTPUT'):
        (root/f'AUV-EVID-S0S6_{name}.md').write_text(text)


def test_ot16_sync_preserves_all_ids_and_detects_ledger_loss(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'artifacts'))
    documents(tmp_path)
    monkeypatch.setattr(core,'ROOT',tmp_path)
    pipeline.sync_ledgers()
    _,result=pipeline.audit()
    assert result['integrity_status']=='PASS'
    output=tmp_path/'AUV-EVID-S0S6_OUTPUT.md'
    output.write_text(output.read_text().replace('AE-S6-06-F01','missing'))
    _,result=pipeline.audit()
    assert result['integrity_status']=='FAIL'
    assert any('missing asset' in e for e in result['errors'])


def test_ledger_refresh_is_idempotent_and_preserves_human_notes(tmp_path, monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT', str(tmp_path/'artifacts'))
    documents(tmp_path)
    monkeypatch.setattr(core, 'ROOT', tmp_path)
    note = '人工说明：保持原编号与待采数据，不可覆盖。'
    for name in ('PLAN', 'OUTPUT'):
        p = tmp_path/f'AUV-EVID-S0S6_{name}.md'
        p.write_text(p.read_text().replace('#### AE-S1-02｜', note+'\n\n#### AE-S1-02｜'))
    pipeline.sync_ledgers()
    before = {name: (tmp_path/f'AUV-EVID-S0S6_{name}.md').read_bytes() for name in ('PLAN', 'OUTPUT')}
    pipeline.sync_ledgers()
    for name in ('PLAN', 'OUTPUT'):
        p = tmp_path/f'AUV-EVID-S0S6_{name}.md'
        assert p.read_bytes() == before[name]
        assert note in p.read_text()


def test_unrendered_figure_reuses_existing_data_and_invalid_data_remains_blocked(tmp_path,monkeypatch):
    from tools.auv_evidence import stages
    saved_sync=pipeline.sync_ledgers
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'artifacts'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{},'test_fixture':True})
    run=pipeline.create_fixture('AE-S1-04','default',42)
    pipeline.analyze(run)
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    report=pipeline.report(run)
    figures=core.read_json(report/'report_manifest.json')['figures']
    assert len(figures)==2 and all(f['status']=='PLANNED' and f['path'] is None for f in figures)
    documents(tmp_path)
    monkeypatch.setattr(core,'ROOT',tmp_path)
    from tools.auv_evidence.ledger import pending_asset_status
    saved_sync()
    text=(tmp_path/'AUV-EVID-S0S6_OUTPUT.md').read_text()
    assert '| AE-S1-04-F01 | PLANNED |' in text
    assert '先复用已有run' in text
    _,audit=pipeline.audit('AE-S1-04')
    assert audit['integrity_status']=='PASS'
    assert 'reuse registered raw' in audit['gaps'][0]['minimum_next_step']
    assert all(a['status']=='PLANNED' for a in audit['coverage'][0]['assets'])
    # A sealed invalid-unit fixture must not get the same reuse-ready classification.
    original=stages.fixtures
    def invalid(eid,scenario,seed):
        rows,events,config=original(eid,scenario,seed)
        rows[0]['units']={**rows[0]['units'],'voltage':'mV'}
        return rows,events,config
    monkeypatch.setattr(stages,'fixtures',invalid)
    bad=pipeline.create_fixture('AE-S1-04','default',42)
    pipeline.analyze(bad)
    asset=core.experiment('AE-S1-04')['assets'][0]
    assert pending_asset_status(asset,bad,True)=='BLOCKED_DATA'
    assert pending_asset_status({'id':'AE-S1-04-F99','kind':'F'},run,True)=='BLOCKED_CODE'


def test_ot16_raw_only_is_not_analyzed_pass(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'artifacts'))
    run=pipeline.create_fixture('AE-S3-02','default',42)
    documents(tmp_path)
    monkeypatch.setattr(core,'ROOT',tmp_path)
    pipeline.sync_ledgers()
    text=(tmp_path/'AUV-EVID-S0S6_OUTPUT.md').read_text()
    assert 'analysis_status=NOT_RUN' in text
    assert 'NOT_RUN' in text.split('<!-- AE:RUNS:BEGIN -->')[1]


def test_latest_import_and_mixed_source_status_are_not_relabelled_synthetic(tmp_path,monkeypatch):
    from tools.auv_evidence import bags
    from tools.auv_evidence.tests.test_bags import mcap_file,declared,profile
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'artifacts'))
    fixture=pipeline.create_fixture('AE-S3-02','default',42)
    bag=mcap_file(tmp_path/'input.mcap')
    imported=bags.ingest('AE-S3-02',bag,declared(tmp_path,bag,kind='SIMULATION'),profile())
    pipeline.analyze(imported)
    documents(tmp_path)
    monkeypatch.setattr(core,'ROOT',tmp_path)
    pipeline.sync_ledgers()
    text=(tmp_path/'AUV-EVID-S0S6_OUTPUT.md').read_text()
    assert 'data_status=MIXED' in text
    assert imported.name in text
    assert 'SIMULATION / REPLAY / offline_host' in text
    assert '历史文件离线观察' in text
