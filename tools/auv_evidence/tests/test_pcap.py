"""Independent byte/time invariants and file-only adapter boundary tests."""
import copy
from fractions import Fraction
import json
from pathlib import Path
import struct

import pytest

from tools.auv_evidence import core,pcap as p,pcap_container as c,pcap_fixture as f,pipeline
from tools.auv_evidence.ledger import pending_asset_status


def capture(tmp_path,data):
    path=tmp_path/'bytes.capture';path.write_bytes(data)
    return c.Capture(path).parse()


@pytest.fixture
def sandbox(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    # These integration tests check frozen raw/profile/native sources; actual
    # full environment capsules are checked by the separate CLI acceptance.
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    return tmp_path


@pytest.mark.parametrize('endian,nano',[('<',False),('>',False),('<',True),('>',True)])
def test_four_magic_variants_exact_epoch_and_original_offsets(tmp_path,endian,nano):
    packet=f.udp_packet(b'abc');cap=capture(tmp_path,f.classic([packet,packet],endian=endian,nanoseconds=nano,stamp=4_000_000_000))
    assert cap.error is None and len(cap.records)==2
    first,second=cap.records
    assert first['source_offset']==40 and second['source_offset']==56+len(packet)
    assert first['capture_time_ns']=='4000000000000000000'
    assert second['capture_time_ns']=='4000000000000100000'
    assert cap.data[second['source_offset']:second['source_offset']+len(packet)]==packet
    assert c.timestamp(second)-c.timestamp(first)==Fraction(1,10000)


def test_sections_reset_endianness_interfaces_and_exact_binary_subnanosecond(tmp_path):
    packet=f.udp_packet(b'abc')
    data=f.section()+f.interface(offset=-2)+f.enhanced(packet,2_000_001)
    data+=f.section('>')+f.interface('>',resolution=0x80+40,offset=3)+f.enhanced(packet,1,'>')
    cap=capture(tmp_path,data)
    assert cap.error is None and list(cap.interfaces)==['0:0','1:0']
    assert c.timestamp(cap.records[0])==Fraction(1,1000000)
    assert c.timestamp(cap.records[1])==3+Fraction(1,2**40)
    assert cap.records[1]['capture_time_ns'] is None
    assert cap.interfaces['1:0']['ticks_per_second']==str(2**40)


def test_finite_section_length_excludes_shb_and_unknown_blocks_do_not_leak_secrets(tmp_path):
    body=f.interface()+f.block(0x0000000a,b'TOP_SECRET_BYTES')
    cap=capture(tmp_path,f.section(length=len(body))+body)
    assert cap.error is None and cap.inventory()['unknown_block_types']=={'10':1}
    assert 'TOP_SECRET' not in json.dumps(cap.inventory())
    bad=capture(tmp_path,f.section(length=0)+body)
    assert bad.error and 'section boundary' in bad.error['message']


def test_simple_packet_has_no_timestamp_and_obsolete_packet_retains_drop_marker(tmp_path):
    packet=f.udp_packet(b'abc')
    data=f.section()+f.interface()+f.block(3,struct.pack('<I',len(packet))+packet)
    data+=f.block(2,struct.pack('<HHIIII',0,12,0,123,len(packet),len(packet))+packet)
    data+=f.block(5,struct.pack('<III',0,0,124)+f.option(5,struct.pack('<Q',2**60)))
    cap=capture(tmp_path,data)
    assert cap.error is None and c.timestamp(cap.records[0]) is None
    assert cap.records[1]['obsolete_drop_count']==12
    assert cap.blocks[-1]['statistics']['native_counts']=={'5':str(2**60)}
    assert cap.records[1]['source_offset']==len(f.section()+f.interface()+f.block(3,struct.pack('<I',len(packet))+packet))+28


@pytest.mark.parametrize('case',['short_header','short_record','short_payload','subsec','snaplen','length_pair','absent_interface','bad_option','duplicate_resolution','bad_section_version'])
def test_corrupt_container_never_silently_passes(tmp_path,case):
    packet=f.udp_packet(b'x');data=f.classic([packet])
    if case=='short_header':data=data[:20]
    elif case=='short_record':data=data[:32]
    elif case=='short_payload':data=data[:-1]
    elif case=='subsec':data=data[:28]+struct.pack('<I',1000000)+data[32:]
    elif case=='snaplen':data=data[:16]+struct.pack('<I',1)+data[20:]
    elif case=='length_pair':data=f.section()+f.interface()+f.enhanced(packet,1)[:-4]+struct.pack('<I',12)
    elif case=='absent_interface':data=f.section()+f.enhanced(packet,1)
    elif case=='bad_option':data=f.section()+f.block(1,struct.pack('<HHI',1,0,100)+struct.pack('<HH',9,100))
    elif case=='duplicate_resolution':data=f.section()+f.block(1,struct.pack('<HHI',1,0,100)+f.option(9,b'\x06')*2)
    elif case=='bad_section_version':data=f.block(0x0a0d0d0a,struct.pack('<IHHq',0x1a2b3c4d,2,0,-1))
    cap=capture(tmp_path,data)
    assert cap.error and cap.inventory()['read_status']=='FAIL' and not cap.inventory()['complete_file_parsed']


def test_partial_capture_retains_prior_packet_and_explicit_error(tmp_path):
    cap=capture(tmp_path,f.classic([b'abc',b'def'])[:-1])
    assert len(cap.records)==1 and cap.error['offset']==43


def test_file_packet_and_record_bounds_lfs_and_no_extension_guess(tmp_path,monkeypatch):
    path=tmp_path/'REAL.pcap';path.write_bytes(b'version https://git-lfs.github.com/spec/v1\n')
    with pytest.raises(ValueError,match='LFS'):c.Capture(path)
    path.write_bytes(b'unknown');assert c.Capture(path).parse().error
    monkeypatch.setattr(c,'MAX_FILE',2)
    with pytest.raises(ValueError,match='64MiB'):c.Capture(path)
    monkeypatch.setattr(c,'MAX_FILE',64*1024*1024);monkeypatch.setattr(c,'MAX_RECORDS',1)
    assert capture(tmp_path,f.classic([b'a',b'b'])).error


@pytest.mark.parametrize('linktype,ipv6,vlan',[(1,False,False),(1,False,True),(113,False,False),(276,False,False),(101,False,False),(101,True,False),(1,True,True)])
def test_native_network_layouts_and_udp_payload_not_ethernet_padding(linktype,ipv6,vlan):
    raw=f.udp_packet(b'hello',linktype=linktype,ipv6=ipv6,vlan=vlan)
    result=c.datagram(raw+(b'\0'*10 if linktype==1 else b''),linktype)
    assert result['network_status']=='UDP' and result['payload']==b'hello'
    assert result['source_port']==12345 and result['destination_port']==23456
    assert result['udp_checksum']==('VALID' if ipv6 else 'NOT_PRESENT_IPV4')
    assert result['issues']==[]


def test_checksum_known_ipv4_vector_and_corruption_scope():
    # RFC 1071-style Internet checksum vector, independent of our packet helper.
    assert c.checksum(bytes.fromhex('0001f203f4f5f6f7'))==0x220d
    raw=bytearray(f.udp_packet(b'hello',ipv6=True));raw[-1]^=1
    result=c.datagram(bytes(raw),1)
    assert result['network_status']=='UDP' and result['udp_checksum']=='INVALID_IN_CAPTURE'
    assert result['issues']==['UDP_CHECKSUM_INVALID_IN_CAPTURE_OFFLOAD_NOT_ESTABLISHED']
    raw[60:62]=b'\0\0';assert c.datagram(bytes(raw),1)['udp_checksum']=='INVALID_ZERO_IPV6'


def test_ipv6_extension_fragment_and_routing_boundaries():
    raw=f.udp_packet(b'hello',ipv6=True,linktype=101)
    extended=raw[:4]+struct.pack('!H',len(raw)-40+8)+b'\x00'+raw[7:40]+b'\x11\x00'+b'\0'*6+raw[40:]
    assert c.datagram(extended,101)['udp_checksum']=='VALID'
    for next_header,status in [(44,'FRAGMENTED_IP_NOT_REASSEMBLED'),(43,'SOURCE_ROUTING_NOT_SUPPORTED'),(50,'ENCRYPTED_IP_NOT_DECODED')]:
        changed=raw[:6]+bytes([next_header])+raw[7:]
        assert c.datagram(changed,101)['network_status']==status


@pytest.mark.parametrize('case',['fragment','unsupported','short','length_mismatch'])
def test_unresolved_network_remains_observable_never_nonselected(case):
    raw=f.udp_packet(b'abc',fragment=case=='fragment');link=999 if case=='unsupported' else 1
    if case=='short':raw=raw[:10]
    if case=='length_mismatch':raw=raw[:38]+b'\x00\x08'+raw[40:]
    net=c.datagram(raw,link);profile={'selectors':[{'interface_key':'*','source_id':'explicit','source_ip':'*','destination_ip':'*','source_port':'*','destination_port':'*'}]}
    choose,_=p.selected(net,'0:0',profile)
    assert choose is (True if case=='length_mismatch' else None)
    assert net['network_status']!='UDP'


def test_strict_native_parser_selected_denominator_and_no_fake_source_clock(sandbox):
    paths=f.make(sandbox/'default');cap=c.Capture(paths['source']).parse();profile=core.read_json(paths['profile'])
    rows=list(p.decode_records(cap,profile))
    assert len(rows)==5 and sum(r['frame_parse_valid'] for r in rows)==3
    assert rows[2]['frame_status']=='NATIVE_FRAME_REJECTED' and rows[3]['frame_status']=='UNEXPECTED_OR_UNKNOWN_FRAME_HEADER'
    run=p.ingest('AE-S0-02',paths['source'],paths['profile'],paths['provenance']);rev=pipeline.analyze(run)
    metrics=core.read_json(rev/'metrics.json')
    assert metrics['AE-S0-02-M01']['value']==3/5 and metrics['AE-S0-02-M02']['value']==2 and metrics['AE-S0-02-M03']['value'] is None
    records=core.read_records(run/'raw/packets.jsonl')
    assert all(r[k] is None for r in records for k in core.NS_FIELDS)
    assert all(cap.data[r['source_offset']:r['source_offset']+r['captured_length']]==bytes.fromhex(f.udp_packet(bytes.fromhex(r['udp_payload_hex'])).hex()) for r in records)
    assert records[0]['source_seq']==7 and core.verify(run)==[]


@pytest.mark.parametrize('scenario',['wrong_source_hash','missing_origin','wrong_profile_version','origin_alias','truncated_container'])
def test_invalid_contract_refused_before_allocating_run(sandbox,monkeypatch,scenario):
    paths=f.make(sandbox/scenario,scenario)
    monkeypatch.setattr(core,'new_run',lambda *a,**k:pytest.fail('invalid origin/container must not allocate a run'))
    with pytest.raises(ValueError):p.ingest('AE-S0-02',paths['source'],paths['profile'],paths['provenance'])


def test_ambiguous_selectors_cannot_double_parse_or_silently_choose(tmp_path):
    paths=f.make(tmp_path/'source');profile=core.read_json(paths['profile']);profile['selectors']*=2
    rows=list(p.decode_records(c.Capture(paths['source']).parse(),profile))
    assert all(r['selected'] is True and r['frame_status']=='AMBIGUOUS_PROFILE_SELECTION' and not r['frame_parse_valid'] for r in rows)


def test_original_frozen_copy_is_independent_of_external_path_and_tamper_is_detected(sandbox):
    paths=f.make(sandbox/'default');run=p.ingest('AE-S0-02',paths['source'],paths['profile'],paths['provenance'])
    Path(paths['source']).unlink();Path(paths['profile']).unlink();Path(paths['provenance']).unlink()
    assert core.verify(run)==[];p.analyze(run)
    (run/'raw/original.capture').write_bytes(b'changed')
    assert core.verify(run)
    with pytest.raises(ValueError,match='changed'):p.analyze(run)


@pytest.mark.parametrize('scenario',['default','multi_clock','no_timestamps','backward_time','empty'])
def test_safety_metrics_and_clock_layer_gates_never_invent_latency(sandbox,scenario):
    paths=f.make(sandbox/scenario,scenario);run=p.ingest('AE-S3-02',paths['source'],paths['profile'],paths['provenance'])
    rev=p.analyze(run);metrics=core.read_json(rev/'metrics.json')
    assert len(metrics)==6 and all(m['value'] is None for m in metrics.values())
    with pytest.raises(ValueError,match='BLOCKED_DATA'):p.plot(run,'AE-S3-02-F02')
    assets=core.experiment('AE-S3-02')['assets'];assert pending_asset_status(next(a for a in assets if a['id'].endswith('F02')),run,True)=='BLOCKED_DATA'
    if scenario in {'multi_clock','no_timestamps','empty'}:
        with pytest.raises(ValueError,match='BLOCKED_'):p.plot(run,'AE-S3-02-F01')
    if scenario=='backward_time':assert core.read_json(rev/'quality.json')['capture_interface_time_regressions']==1


def test_inspection_unknown_grade_preserves_original_partial_packets_and_bad_profile(sandbox):
    paths=f.make(sandbox/'truncated','truncated_container')
    out=p.inspect_capture(paths['source'],paths['profile']);inv=core.read_json(out/'inventory.json')
    assert inv['source_kind']=='UNVERIFIED' and inv['read_status']=='FAIL' and inv['packet_count']==4
    assert (out/'original.capture').read_bytes()==Path(paths['source']).read_bytes()
    assert not list((core.data_root()/'runs').glob('*'))
    profile=core.read_json(paths['profile']);profile['protocol_source_hashes']={'../../secret':'x'}
    bad=sandbox/'bad.json';bad.write_text(json.dumps(profile));out=p.inspect_capture(paths['source'],bad)
    assert core.read_json(out/'inventory.json')['read_status']=='FAIL' and not (out/'protocol_sources').exists()


def test_plots_reports_record_withheld_layers_and_no_fake_response_statistics(sandbox,monkeypatch):
    paths=f.make(sandbox/'default');run=p.ingest('AE-S3-02',paths['source'],paths['profile'],paths['provenance']);p.analyze(run)
    fig=p.plot(run,'AE-S3-02-F01');side=core.read_json(fig/'AE-S3-02-F01.json')
    assert side['render_check']['text_outside_canvas']==[] and side['human_visual_review']=='NOT_RUN'
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    original_write=Path.write_text
    def latin1_default(path,data,**kwargs):
        # Simulate a host default that cannot represent Chinese or em dash;
        # the artifact protocol must choose UTF-8 explicitly.
        if path.name in {'paper.md','defense.md'}:kwargs.setdefault('encoding','latin-1')
        return original_write(path,data,**kwargs)
    monkeypatch.setattr(Path,'write_text',latin1_default)
    report=p.report(run);manifest=core.read_json(report/'report_manifest.json')
    assert next(x for x in manifest['figures'] if x['id']=='AE-S3-02-F02')=={'id':'AE-S3-02-F02','path':None,'status':'BLOCKED_DATA'}
    assert core.verify(run)==[] and 'not measured RPM/force/motion' in (report/'paper.md').read_text()
    assert '口述稿'.encode('utf-8') in (report/'defense.md').read_bytes()


@pytest.mark.parametrize('data',['{"a":1,"a":2}','{"a":NaN}','{"a":Infinity}'])
def test_contract_json_rejects_ambiguous_keys_and_nonfinite_values(data):
    with pytest.raises(ValueError):p.strict_json(data)


def test_missing_timestamp_breaks_interval_in_both_analysis_and_plot(sandbox,monkeypatch):
    import matplotlib.pyplot as plt
    paths=f.make(sandbox/'source');packet=f.udp_packet(p.protocol()[0].build_downlink_packet([0]*5))
    source=Path(paths['source']);source.write_bytes(f.section()+f.interface()+f.enhanced(packet,1_000_000)+f.block(3,struct.pack('<I',len(packet))+packet)+f.enhanced(packet,3_000_000))
    provenance=core.read_json(paths['provenance']);provenance['source_hashes']={str(source):core.digest(source)}
    witness=core.read_json(source.parent/'origin.json');witness['capture_sha256']=core.digest(source)
    (source.parent/'origin.json').write_text(json.dumps(witness));provenance['origin_evidence'][0]['sha256']=core.digest(source.parent/'origin.json')
    Path(paths['provenance']).write_text(json.dumps(provenance))
    run=p.ingest('AE-S0-02',paths['source'],paths['profile'],paths['provenance']);rev=p.analyze(run)
    assert not (rev/'record_intervals.csv').read_text().strip()
    figures=[];original=plt.close
    def observe(fig=None):
        if hasattr(fig,'axes'):figures.append(fig)
        original(fig)
    monkeypatch.setattr(plt,'close',observe)
    p.plot(run,'AE-S0-02-F01')
    assert len(figures[-1].axes[0].lines)==0 and len(figures[-1].axes[0].get_yticks())==0


@pytest.mark.parametrize('scenario',['default','multi_clock','unsupported_link','no_timestamps'])
def test_s0_layout_at_final_export_dpi(sandbox,scenario):
    paths=f.make(sandbox/scenario,scenario);run=p.ingest('AE-S0-02',paths['source'],paths['profile'],paths['provenance']);p.analyze(run)
    dest=p.plot(run,'AE-S0-02-F01');side=core.read_json(dest/'AE-S0-02-F01.json')
    assert side['render_check']['text_outside_canvas']==[]
    assert side['render_check']['size_px']==[1800,1350]


def test_empty_interval_panel_has_no_fictitious_time_scale(sandbox,monkeypatch):
    import matplotlib.pyplot as plt
    paths=f.make(sandbox/'multi','multi_clock');run=p.ingest('AE-S0-02',paths['source'],paths['profile'],paths['provenance']);p.analyze(run)
    seen=[];original=plt.close
    def observe(fig=None):
        if hasattr(fig,'axes'):seen.append(fig)
        original(fig)
    monkeypatch.setattr(plt,'close',observe);p.plot(run,'AE-S0-02-F01')
    assert len(seen[-1].axes[0].get_xticks())==0 and len(seen[-1].axes[0].get_yticks())==0


def test_recovery_refuses_changed_observed_inputs_before_allocating_any_job(sandbox,monkeypatch):
    from tools.auv_evidence import run_pcap_acceptance as acceptance
    import sys
    old=sandbox/'stopped';old.mkdir();source=old/'input.capture';source.write_bytes(b'original')
    observation=sandbox/'observation';observation.mkdir()
    core.write_json(observation/'observation.json',{'status':'OBSERVED_STOPPED','driver_and_last_child_absent':True,
        'original_directory':str(old),'original_driver_pid':99999999,'last_child_pid':99999998,'files':{'input.capture':core.digest(source)}})
    core.seal(observation,observation);source.write_bytes(b'changed')
    monkeypatch.setattr(sys,'argv',['run_pcap_acceptance.py','--phase','workflows','--resume-observation',str(observation/'observation.json')])
    monkeypatch.setattr(core,'snapshot',lambda:pytest.fail('changed evidence must be refused before starting a new job'))
    with pytest.raises(ValueError,match='evidence changed'):acceptance.main()


@pytest.mark.parametrize('change',['earlier_failure','non_audit_failure','no_terminal_exit','no_interruption'])
def test_finalization_cannot_upgrade_unfinished_or_failed_data_workflows(change):
    from tools.auv_evidence.run_pcap_acceptance import validate_finalization
    record={'status':'INTERRUPTED','phase':'workflows','commands':[
        {'passed':True,'expected_exit':2,'exit_code':2},
        {'argv':['python','ae.py','audit','--id',core.PROJECT],'interrupted':True,'exit_code':-15}]}
    validate_finalization(record)
    if change=='earlier_failure':record['commands'][0]['passed']=False
    if change=='non_audit_failure':record['commands'][-1]['argv'][2]='analyze'
    if change=='no_terminal_exit':record['commands'][-1]['exit_code']=None
    if change=='no_interruption':record['commands'][-1]['interrupted']=False
    with pytest.raises(ValueError):validate_finalization(record)
