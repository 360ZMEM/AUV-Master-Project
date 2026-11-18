"""Independent wire bytes, source dependencies and immutable semantic tables."""
import copy
import dataclasses
import json
from pathlib import Path
import struct

import pytest

from common import protocol
from tools.auv_evidence import core,pipeline,protocol_table as t


def golden(kind,*,frame=255,uptime=10000,dvl=9000,time_marker=0x5453,echo_marker=0x4543,echo_frame=0,recv=0):
    """Manual byte layout, deliberately independent of production builders."""
    b=bytearray(72 if kind=='downlink' else 145)
    b[:5]=b'$CKTH' if kind=='downlink' else b'$AUV\x91'
    b[5:8]=bytes((frame,1,0xEE));b[22]=1
    b[23:25]=b'\x00\x78';b[29:31]=b'\x00\x7b';b[35:37]=b'\x12\x34'
    if kind=='downlink':
        b[37:41]=struct.pack('>i',123);b[41:45]=struct.pack('>i',456)
    else:
        b[18:20]=struct.pack('>h',echo_marker);b[20:22]=struct.pack('>h',echo_frame)
        b[40:44]=struct.pack('>i',recv);b[48:52]=struct.pack('>i',uptime)
        b[52:56]=struct.pack('>i',dvl);b[70:72]=struct.pack('>h',time_marker)
        b[56:58]=struct.pack('>h',-1234);b[66:68]=struct.pack('>h',-321)
        b[102:104]=struct.pack('>H',501);b[126:130]=bytes.fromhex('12345678')
        b[108:114]=bytes.fromhex('a1b2c3d4e5f6')  # Unread does not mean zero/reserved.
    b[-2:]=b'\xff\xff';b[-3]=sum(b[:-3]) & 255
    return bytes(b)


def fields():
    rows=t.SourceAudit((core.ROOT/'common/protocol.py').read_bytes()).rows()
    return rows,{(r['frame_kind'],r['field']):r for r in rows if r['record_kind']=='WIRE_FIELD'}


def fake_run(tmp_path):
    run=tmp_path/'run';(run/'raw').mkdir(parents=True);(run/'config_snapshot').mkdir()
    core.write_json(run/'manifest.initial.yaml',{'session_id':'AES__test','source_kind':'SYNTHETIC'})
    core.write_json(run/'manifest.final.yaml',{'raw_hashes':{}})
    return run


def sources():return {name:core.ROOT/name for name in t.SOURCE_NAMES}


def test_all_return_fields_and_raw_only_ranges_are_explicit():
    rows,by=fields()
    assert len(by)==72
    for kind,cls in [('downlink',protocol.ProtocolDownlinkState),('uplink',protocol.ProtocolUplinkTelemetry)]:
        assert {name for direction,name in by if direction==kind}=={f.name for f in dataclasses.fields(cls)}
    spans={r['field']:json.loads(r['wire_accesses']) for r in rows if r['record_kind']=='RAW_ONLY'}
    assert spans=={'unread_bytes_8_18':[{'offset':8,'length':10}],
                   'unread_bytes_44_48':[{'offset':44,'length':4}],
                   'unread_bytes_108_114':[{'offset':108,'length':6}]}
    assert all(r['firmware_match']=='UNVERIFIED' and r['physical_unit_verified'] is False for r in rows)


@pytest.mark.parametrize('kind,name,offset,length,fmt',[
    ('downlink','frame_number',5,1,'B'),('downlink','right_fin_deg',29,2,'>h'),
    ('uplink','total_voltage_v',102,2,'>H'),('uplink','dvl_body_x_mps',56,2,'>h'),
    ('uplink','gyro_z_rps',66,2,'>h'),('uplink','sys_abnorm_info',126,4,'>I'),
])
def test_ast_wire_dependencies_match_independent_byte_layout(kind,name,offset,length,fmt):
    _,by=fields();reads=json.loads(by[kind,name]['wire_accesses'])
    assert [(r['offset'],r['length'],r['struct_format']) for r in reads]==[(offset,length,fmt)]


def test_manual_big_endian_vectors_and_direction_scaling_are_not_normalized():
    down=protocol.parse_downlink_packet(golden('downlink'));up=protocol.parse_uplink_packet(golden('uplink'))
    assert down.main_motor_rpm==120 and down.thrust_percent==8
    assert down.right_fin_deg==pytest.approx(12.3) and up.right_fin_deg==123
    assert down.target_depth_m==pytest.approx(12.3) and down.mock_amd_timestamp_us==456
    assert up.total_voltage_v==pytest.approx(50.1) and up.dvl_body_x_mps==pytest.approx(-1.234)
    assert up.gyro_z_rps==pytest.approx(-.321)
    assert up.orientation_deg==466 and up.internal_pressure_psi==pytest.approx(4.66)
    assert up.sys_abnorm_info==0x12345678 and (up.system_alarm,up.depth_alarm,up.bottom_alarm)==(0x34,0x56,0x78)
    _,by=fields()
    assert 'internal_pressure_psi' in json.loads(by['uplink','orientation_deg']['dependency_overlap_fields'])
    assert 'sys_abnorm_info' in json.loads(by['uplink','depth_alarm']['dependency_overlap_fields'])
    assert by['uplink','right_fin_deg']['codec_declared_unit']=='deg'  # Source label, not calibration proof.


@pytest.mark.parametrize('change,time_valid,dvl_valid,echo_valid',[
    ({},True,True,True),({'uptime':0,'dvl':0},True,False,True),
    ({'time_marker':0},False,False,True),({'uptime':-2147483648},False,False,True),
    ({'dvl':-2147483648},True,False,True),({'dvl':10001},True,False,True),
    ({'echo_marker':0},True,True,False),({'echo_frame':256},True,True,False),
    ({'recv':-1},True,True,False),
])
def test_native_counter_flags_zero_and_signed_boundary_remain_separate(tmp_path,change,time_valid,dvl_valid,echo_valid):
    decoded=dataclasses.asdict(protocol.parse_uplink_packet(golden('uplink',**change)))
    assert (decoded['pc104_time_valid'],decoded['pc104_dvl_bi_time_valid'],decoded['pc104_downlink_echo_valid'])==(time_valid,dvl_valid,echo_valid)
    run=fake_run(tmp_path);rev=run/'derived';rev.mkdir()
    rows=t.write_table(run,rev,[{'record_id':'0','frame_kind':'uplink','valid':True,'decoded':decoded}],sources=sources(),effective_kwargs={})
    by={r['field']:r for r in rows if r['record_kind']=='WIRE_FIELD' and r['frame_kind']=='uplink'}
    assert by['pc104_uptime_ms']['guarded_value_records']==int(time_valid)
    assert by['pc104_dvl_bi_uptime_ms']['guarded_value_records']==int(dvl_valid)
    assert by['pc104_downlink_recv_uptime_ms']['guarded_value_records']==int(echo_valid)
    assert by['pc104_downlink_echo_frame']['recorded_value_records']==1  # False-guard fallback zero is still present, not a verified association.
    clock={r['field']:r for r in rows if r['record_kind']=='EXTERNAL_CLOCK_OR_EVIDENCE'}
    assert clock['boot_id']['decoded_records']==0 and 'No boot identity' in clock['boot_id']['semantic_note']


@pytest.mark.parametrize('cut',[-1,1])
def test_manual_length_and_checksum_negatives_are_rejected(cut):
    original=golden('downlink');bad=original[:cut] if cut==-1 else original+b'\0'
    with pytest.raises(ValueError,match='length'):protocol.parse_downlink_packet(bad)
    corrupt=bytearray(original);corrupt[24]^=1
    with pytest.raises(ValueError,match='checksum'):protocol.parse_downlink_packet(corrupt)


def test_wrap_is_not_loss_or_boot_proof_and_unreviewed_source_never_executes(tmp_path):
    assert [protocol.parse_uplink_packet(golden('uplink',frame=n)).frame_number for n in (255,0)]==[255,0]
    rows,_=fields();r=next(r for r in rows if r['record_kind']=='WIRE_FIELD' and r['field']=='frame_number')
    assert 'no exact network loss' in r['semantic_note']
    marker=tmp_path/'not-created'
    with pytest.raises(ValueError,match='UNREVIEWED_PROTOCOL_SOURCE'):
        t.SourceAudit(('open('+repr(str(marker))+',"w").write("bad")').encode())
    assert not marker.exists()


def test_registry_table_registration_preserves_other_fields_assets_and_variants():
    e=copy.deepcopy(core.experiment('AE-S0-02'));before=copy.deepcopy(e)
    e['table_contracts']={'other_table':{'custom':'preserve'}};t.register_contract(e)
    assert e['assets']==before['assets'] and e['field_contract']==before['field_contract'] and e['metric_ids']==before['metric_ids']
    assert e['table_contracts']['other_table']=={'custom':'preserve'}
    old=copy.deepcopy(e);t.register_contract(e);assert old==e


def test_actual_generic_analysis_creates_source_table_and_preserves_old_metrics(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    run=pipeline.create_fixture('AE-S0-02','default',42);protected={str(p):core.digest(p) for p in run.rglob('*') if p.is_file()}
    a=pipeline.analyze(run);b=pipeline.analyze(run)
    assert core.read_json(a/'metrics.json')==core.read_json(b/'metrics.json')
    m=core.read_json(b/'metrics.json');assert m['AE-S0-02-M01']['value']==1/3 and m['AE-S0-02-M03']['value'] is None
    c=core.read_json(b/'protocol_field_contract.json');assert c['public_fields']==72 and c['decoded_records']==1 and c['observed_records']==3
    rows=core.read_records(b/'AE-S0-02-T01.csv')
    assert sum(r['record_kind']=='WIRE_FIELD' for r in rows)==72
    assert all(r['decoded_records']=='0' for r in rows if r['frame_kind']=='uplink')
    assert all(core.digest(p)==sha for p,sha in protected.items()) and not core.verify(run)
    for name in t.SOURCE_NAMES:assert core.digest(b/'protocol_sources'/name)==core.digest(core.ROOT/name)
    report=pipeline.report(run)
    assert '72 public Python parser fields' in (report/'paper.md').read_text(encoding='utf-8')
    assert 'guarded_value_records' in (report/'defense.md').read_text(encoding='utf-8')
    assert not core.verify(run)


@pytest.mark.parametrize('scenario,total,valid,unresolved',[
    ('default',5,3,0),('fragmented',2,1,1),('unsupported_link',5,0,5),
    ('empty',0,0,0),('multi_clock',2,2,0),
])
def test_pcap_uses_frozen_sources_and_keeps_all_record_and_interface_denominators(tmp_path,monkeypatch,scenario,total,valid,unresolved):
    from tools.auv_evidence import pcap,pcap_fixture
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    paths=pcap_fixture.make(tmp_path/'capture',scenario)
    run=pcap.ingest('AE-S0-02',paths['source'],paths['profile'],paths['provenance'])
    before={str(p):core.digest(p) for p in run.rglob('*') if p.is_file()}
    a=pcap.analyze(run);old_metrics=core.read_json(a/'metrics.json')
    # This path has no live common/ decoder. It must still use the raw source
    # snapshot and retained original observations, never load current Python.
    monkeypatch.setattr(core,'ROOT',tmp_path/'no-live-checkout')
    b=pcap.analyze(run)
    assert old_metrics==core.read_json(b/'metrics.json')
    c=core.read_json(b/'protocol_field_contract.json')
    assert (c['public_fields'],c['observed_records'],c['decoded_records'])==(72,total,valid)
    observations=core.read_json(b/'protocol_decode_observations.json')
    assert len(observations)==total and sum(r['selected'] is None for r in observations)==unresolved
    assert all(r['valid'] is False and r['decoded'] is None for r in observations if r['selected'] is None)
    interfaces=core.read_records(b/'capture_interfaces.csv')
    table=core.read_records(b/'AE-S0-02-T01.csv')
    assert len(interfaces)==sum(r['record_kind']=='CAPTURE_INTERFACE' for r in table)
    assert sum(int(r['captured_records']) for r in interfaces)==total
    for name in t.SOURCE_NAMES:assert core.digest(b/'protocol_sources'/name)==core.digest(run/'raw/protocol_sources'/name)
    enums=[r for r in table if r['record_kind']=='ENUM_VALUE']
    assert enums and all(json.loads(r['wire_accesses'])[0]['source_path']=='common/protocol.py' for r in enums)
    report=pcap.report(run)
    assert '72 public Python parser fields' in (report/'paper.md').read_text(encoding='utf-8')
    assert all(core.digest(p)==sha for p,sha in before.items()) and not core.verify(run)


def test_frozen_source_tamper_rejected_and_profile_conversion_preserved(tmp_path,monkeypatch):
    from tools.auv_evidence import pcap,pcap_fixture
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    paths=pcap_fixture.make(tmp_path/'capture')
    profile=core.read_json(paths['profile']);profile['nominal_main_motor_rpm_scale']=30.
    Path(paths['profile']).write_text(json.dumps(profile),encoding='utf-8')
    origin=core.read_json(paths['provenance']);origin['profile_sha256']=core.digest(paths['profile'])
    Path(paths['provenance']).write_text(json.dumps(origin),encoding='utf-8')
    run=pcap.ingest('AE-S0-02',paths['source'],paths['profile'],paths['provenance'])
    a=pcap.analyze(run)
    assert core.read_json(a/'protocol_field_contract.json')['effective_decoder_kwargs']=={'downlink_main_motor_rpm_scale':30.}
    (run/'raw/protocol_sources/common/enums.py').write_text('# changed',encoding='utf-8')
    with pytest.raises(ValueError,match='changed'):pcap.analyze(run)
    revision=tmp_path/'direct';revision.mkdir()
    with pytest.raises(ValueError,match='Frozen PCAP protocol source changed'):t.from_pcap(run,revision,[],[])


def test_bag_keeps_topic_schema_clock_contract_and_never_invents_wire_fields(tmp_path,monkeypatch):
    from tools.auv_evidence import bags
    from tools.auv_evidence.tests.test_bags import mcap_file,declared,profile
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    path=mcap_file(tmp_path/'input.mcap');run=bags.ingest('AE-S0-02',path,declared(tmp_path,path),profile())
    a=pipeline.analyze(run);m=core.read_json(a/'metrics.json');b=pipeline.analyze(run)
    assert m==core.read_json(b/'metrics.json') and m['AE-S0-02-M01']['value']==1
    assert not (b/'protocol_field_contract.json').exists()
    table=core.read_json(b/'AE-S0-02-T01.json')
    assert table['scope']=='bag topic/schema/clock capability mapping; not legacy UDP field mapping'
    rows=core.read_records(b/'AE-S0-02-T01.csv')
    assert len(rows)==1 and rows[0]['topic']=='/fixture/json' and 'wire_accesses' not in rows[0]
    report=pipeline.report(run)
    assert '72 public Python parser fields' not in (report/'paper.md').read_text(encoding='utf-8')
    assert not core.verify(run)
