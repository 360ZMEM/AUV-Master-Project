"""Container fixtures verify native time, byte retention, missing data and isolation."""
import base64
import copy
import json
from pathlib import Path
import shutil
import sqlite3
import struct

import pytest

from tools.auv_evidence import bags,core,pipeline

EPOCH=1_800_000_000_000_000_001


def cdr_string(text):
    data=text.encode()+b'\0'
    return b'\x00\x01\x00\x00'+struct.pack('<I',len(data))+data


def profile():
    return {'topics':{'tracking':{'topic':'/fixture/json','type':'std_msgs/msg/String','payload_format':'json_string'}},'sqlite_schema_overrides':{}}


def mcap_file(path, records=None, *, topic='/fixture/json', typename='std_msgs/msg/String', definition=b'string data\n', schema=True):
    from mcap.writer import Writer,CompressionType
    with path.open('wb') as stream:
        writer=Writer(stream,compression=CompressionType.LZ4)
        writer.start()
        sid=writer.register_schema(typename,'ros2msg',definition) if schema else 0
        channel=writer.register_channel(topic,'cdr',sid)
        for i,raw in enumerate(records or [cdr_string('{"value":1}')]):
            writer.add_message(channel,EPOCH+i*10_000_000,raw,EPOCH+i*10_000_000-7,sequence=i)
        writer.finish()
    return path


def sqlite_file(path,records=None,*,distro='humble',typename='std_msgs/msg/String'):
    with sqlite3.connect(path) as connection:
        connection.executescript('CREATE TABLE schema(schema_version INTEGER,ros_distro TEXT); CREATE TABLE topics(id INTEGER,name TEXT,type TEXT,serialization_format TEXT); CREATE TABLE messages(id INTEGER,topic_id INTEGER,timestamp INTEGER,data BLOB);')
        connection.execute('INSERT INTO schema VALUES(3,?)',(distro,))
        connection.execute('INSERT INTO topics VALUES(1,?,?,?)',('/fixture/json',typename,'cdr'))
        for i,raw in enumerate(records or [cdr_string('{"value":1}')]):
            connection.execute('INSERT INTO messages VALUES(?,?,?,?)',(i+1,1,EPOCH+i*10_000_000,raw))
    return path


def declared(tmp_path,source,*,kind='SYNTHETIC',session='AES__fixture_session_1'):
    evidence=tmp_path/'origin.txt'
    if not evidence.exists():
        evidence.write_text('Synthetic manually constructed CDR fixture, no device input.\n')
    files,_,_=bags.resolve(source)
    path=tmp_path/(source.name+'.provenance.json')
    core.write_json(path,{'source_kind':kind,'session_id':session,'original_run_id':'fixture_original',
        'source_hashes':{str(p):core.digest(p) for p in files},
        'origin_evidence':[{'path':str(evidence),'sha256':core.digest(evidence)}]})
    return path


@pytest.fixture
def isolated(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'artifacts'))
    return tmp_path


def test_mcap_retains_invalid_and_empty_json_without_timestamp_rounding(isolated):
    p=mcap_file(isolated/'input.mcap',[cdr_string('{"x":3}'),cdr_string(''),cdr_string('{bad')])
    reader=bags.Reader(p,profile())
    rows=list(reader.records())
    assert len(rows)==3
    assert rows[0]['bag_log_time_ns']==str(EPOCH)
    assert rows[0]['bag_publish_time_ns']==str(EPOCH-7)
    assert rows[0]['decoded']['json_payload']=={'x':3}
    assert [r['decode_status'] for r in rows]==['DECODED','DECODE_ERROR','DECODE_ERROR']
    assert base64.b64decode(rows[2]['payload_base64'])==cdr_string('{bad')
    assert rows[0]['source_offset'] is None and rows[0]['source_record_index']==0


def test_sqlite_reader_is_readonly_and_matches_manual_cdr(isolated):
    folder=isolated/'source';folder.mkdir()
    p=sqlite_file(folder/'input.db3',[cdr_string('{"x":3}'),cdr_string('')])
    before={f.name:core.digest(f) for f in folder.iterdir()}
    rows=list(bags.Reader(p,profile()).records())
    assert rows[0]['decoded']['json_payload']=={'x':3}
    assert rows[0]['bag_log_time_ns']==str(EPOCH)
    assert rows[0]['bag_publish_time_ns'] is None and rows[0]['source_seq'] is None
    assert rows[1]['decode_status']=='DECODE_ERROR'
    assert {f.name:core.digest(f) for f in folder.iterdir()}==before


def test_schema_id_is_local_to_each_mcap_fragment(isolated):
    folder=isolated/'split';folder.mkdir()
    mcap_file(folder/'a.mcap')
    mcap_file(folder/'b.mcap',[b'\x00\x01\x00\x00'+struct.pack('<f',3.5)],topic='/fixture/float',typename='std_msgs/msg/Float32',definition=b'float32 data\n')
    p=profile();p['topics']['float']={'topic':'/fixture/float','type':'std_msgs/msg/Float32'}
    rows=list(bags.Reader(folder,p).records())
    assert rows[0]['decoded']['json_payload']['value']==1
    assert rows[1]['decoded']['data']==3.5
    assert rows[0]['schema_key']!=rows[1]['schema_key']


def test_missing_schema_retains_raw_and_marks_decode_error(isolated):
    p=mcap_file(isolated/'no_schema.mcap',schema=False)
    rows=list(bags.Reader(p,profile()).records())
    assert rows[0]['decoded'] is None and rows[0]['schema_key'] is None
    assert rows[0]['decode_status']=='DECODE_ERROR'
    assert base64.b64decode(rows[0]['payload_base64'])==cdr_string('{"value":1}')


def test_profile_type_mismatch_not_silently_decoded(isolated):
    p=mcap_file(isolated/'input.mcap')
    config=profile();config['topics']['tracking']['type']='auv_interfaces/msg/ArbiterStatus'
    r=list(bags.Reader(p,config).records())[0]
    assert r['decode_status']=='TYPE_MISMATCH' and r['decoded'] is None


def test_sqlite_unverified_distro_cannot_claim_schema_compatibility(isolated):
    p=sqlite_file(isolated/'input.db3',distro='unverified')
    rows=list(bags.Reader(p,profile()).records())
    assert rows[0]['decode_status']=='DECODE_ERROR'
    assert 'distro' in rows[0]['decode_issues'][0]['message']


def test_explicit_provenance_required_and_no_source_level_upgrade(isolated):
    p=mcap_file(isolated/'input.mcap')
    prov=declared(isolated,p,kind='SIMULATION')
    run=bags.ingest('AE-S3-02',p,prov,profile())
    m=core.read_json(run/'manifest.initial.yaml')
    assert m['source_kind']=='SIMULATION' and m['processing_mode']=='REPLAY'
    assert m['execution_environment']=='offline_host' and m['actuation_state']=='NONE'
    assert m['feedback_kind']=='UNKNOWN'  # A bag container cannot establish feedback capability.
    rows=core.read_records(run/'raw/bag_messages.jsonl')
    assert rows[0]['receive_monotonic_ns'] is None
    assert rows[0]['receive_utc_ns'] is None and rows[0]['source_stamp_ns'] is None
    assert rows[0]['bag_log_time_ns']==str(EPOCH)
    assert not core.verify(run)
    a=pipeline.analyze(run)
    assert all(x['value'] is None for x in core.read_json(a/'metrics.json').values())


def test_unknown_source_kind_and_wrong_hash_are_rejected_before_import(isolated):
    p=mcap_file(isolated/'input.mcap')
    prov=declared(isolated,p,kind='UNVERIFIED')
    with pytest.raises(ValueError,match='source_kind'):
        bags.ingest('AE-S3-02',p,prov,profile())
    d=core.read_json(prov);d['source_kind']='SYNTHETIC';d['source_hashes']={}
    other=isolated/'wrong.json';core.write_json(other,d)
    with pytest.raises(ValueError,match='hashes'):
        bags.ingest('AE-S3-02',p,other,profile())
    assert not list((isolated/'artifacts').glob('*/*/manifest.initial.yaml'))


def test_external_original_corruption_blocks_reanalysis(isolated):
    p=mcap_file(isolated/'input.mcap')
    run=bags.ingest('AE-S0-02',p,declared(isolated,p),profile())
    p.write_bytes(b'corrupted original')
    assert any('external raw bag' in e for e in core.verify(run))
    with pytest.raises(ValueError,match='external raw bag'):
        pipeline.analyze(run)
    assert (run/'raw/bag_messages.jsonl').exists()


def test_reimport_reuses_declared_original_session(isolated):
    p=mcap_file(isolated/'input.mcap')
    prov=declared(isolated,p)
    a=bags.ingest('AE-S0-02',p,prov,profile())
    b=bags.ingest('AE-S3-02',p,prov,profile())
    assert a.name!=b.name
    assert core.read_json(a/'manifest.initial.yaml')['session_id']==core.read_json(b/'manifest.initial.yaml')['session_id']


def test_bag_cannot_supply_physical_stop_metrics(isolated,monkeypatch):
    p=mcap_file(isolated/'input.mcap')
    run=bags.ingest('AE-S3-02',p,declared(isolated,p),profile())
    pipeline.analyze(run)
    f=pipeline.plot(run,'AE-S3-02-F01')
    assert core.read_json(f/'AE-S3-02-F01.json')['source_kind']=='SYNTHETIC'
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    report=pipeline.report(run)
    assert 'NOT_EVALUABLE' in (report/'paper.md').read_text()
    assert not core.verify(run)


@pytest.mark.parametrize('case',['duplicate','missing','escape','wal','lfs'])
def test_unsafe_or_incomplete_fragment_sets_rejected(isolated,case):
    folder=isolated/'source';folder.mkdir()
    if case=='wal':
        p=sqlite_file(folder/'input.db3');Path(str(p)+'-wal').write_bytes(b'pending')
    elif case=='lfs':
        (folder/'input.mcap').write_text('version https://git-lfs.github.com/spec/v1\n')
    else:
        p=mcap_file(folder/'a.mcap')
        if case=='duplicate':shutil.copyfile(p,folder/'b.mcap')
        if case in {'missing','escape'}:
            (folder/'metadata.yaml').write_text('rosbag2_bagfile_information:\n  relative_file_paths: ['+('missing.mcap' if case=='missing' else '../escape.mcap')+']\n')
    with pytest.raises(ValueError):bags.resolve(folder)


def test_big_integer_and_nonfinite_json_semantics():
    issues=[]
    result=bags.plain({'ns':EPOCH,'x':float('nan')},issues)
    assert result=={'ns':str(EPOCH),'x':None}
    assert issues[0]['reason']=='NONFINITE_VALUE'


def test_corrupt_container_keeps_aborted_import_and_failed_inventory(isolated):
    p=mcap_file(isolated/'broken.mcap')
    p.write_bytes(p.read_bytes()[:-20])
    before=core.digest(p)
    with pytest.raises(ValueError,match='partial inventory preserved'):
        bags.inspect_bag(p,profile())
    files=list((isolated/'artifacts/bag_inventory').glob('*/inventory.json'))
    assert len(files)==1 and core.read_json(files[0])['read_status']=='FAIL'
    with pytest.raises(ValueError,match='aborted; preserved run'):
        bags.ingest('AE-S0-02',p,declared(isolated,p),profile())
    final=list((isolated/'artifacts/synthetic').glob('*/manifest.final.yaml'))
    assert len(final)==1 and core.read_json(final[0])['status']=='ABORTED'
    assert core.digest(p)==before
