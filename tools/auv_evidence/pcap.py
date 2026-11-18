"""Frozen PCAP file observation with explicit origin/profile, never live capture."""
from __future__ import annotations

from collections import Counter
import dataclasses
from fractions import Fraction
import importlib
import ipaddress
import json
import math
from pathlib import Path
import sys
import types

from . import core
from .bags import plain
from .metrics import metric
from .pcap_container import Capture,datagram,timestamp,digest_bytes
from .recorder import record_jsonl

SUPPORTED_IDS={'AE-S0-02','AE-S3-02'}
SOURCE_NAMES=('common/protocol.py','common/enums.py','common/physics.py')


def strict_json(data):
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('duplicate JSON key: '+key)
            result[key]=value
        return result
    def invalid(value):raise ValueError('nonfinite JSON constant: '+value)
    return json.loads(data,object_pairs_hook=pairs,parse_constant=invalid)


def json_bytes(path):
    path=Path(path)
    if not path.is_file() or path.stat().st_size>1024*1024:raise ValueError('bounded local JSON contract required')
    with path.open('rb') as stream:data=stream.read(1024*1024+1)
    if len(data)>1024*1024:raise ValueError('JSON contract grew beyond bound')
    return data,strict_json(data)


def protocol():
    hashes={name:core.digest(core.ROOT/name) for name in SOURCE_NAMES}
    key='_ae_wire_'+digest_bytes(json.dumps(hashes,sort_keys=True).encode())[:16]
    if key not in sys.modules:
        package=types.ModuleType(key);package.__path__=[str(core.ROOT/'common')];sys.modules[key]=package
    return importlib.import_module(key+'.protocol'),hashes


def validate_profile(profile):
    _,hashes=protocol()
    if not isinstance(profile,dict) or type(profile.get('schema_version')) is not int or profile.get('schema_version')!=1 or not isinstance(profile.get('profile_id'),str):raise ValueError('explicit PCAP profile schema/id required')
    if profile.get('protocol_source_hashes')!=hashes:raise ValueError('profile requires exact current protocol/enums/physics source hashes')
    scale=profile.get('nominal_main_motor_rpm_scale')
    if isinstance(scale,bool) or not isinstance(scale,(int,float)) or not math.isfinite(scale) or scale<=0:raise ValueError('explicit positive nominal RPM conversion required')
    selectors=profile.get('selectors')
    if not isinstance(selectors,list) or not 1<=len(selectors)<=32:raise ValueError('bounded explicit UDP selectors required; no automatic header/port filtering')
    for s in selectors:
        if not isinstance(s,dict):raise ValueError('selector must be an explicit object')
        if not isinstance(s.get('source_id'),str) or not s['source_id']:raise ValueError('declared stream source identity required')
        for key in ('source_ip','destination_ip'):
            if s.get(key)!='*':
                if not isinstance(s.get(key),str):raise ValueError('explicit address or wildcard required')
                if str(ipaddress.ip_address(s[key]))!=s[key]:raise ValueError('use canonical exact IP addresses')
        for key in ('source_port','destination_port'):
            v=s.get(key)
            if v!='*' and (type(v) is not int or not 0<=v<=65535):raise ValueError('explicit UDP port or wildcard required')
        if not isinstance(s.get('interface_key'),str):raise ValueError('explicit capture interface or wildcard required')
        if not isinstance(s.get('frame_kinds'),list) or not s['frame_kinds'] or not set(s['frame_kinds'])<={'uplink','downlink'}:raise ValueError('explicit native frame classes required')
    return profile


def selected(network,key,profile):
    if profile is None:return None,[]
    if network['network_status'] in {'NON_IP','NON_UDP'}:return False,[]
    # A corrupt/truncated/fragmented/unsupported packet must not disappear into
    # the non-selected count merely because its endpoint cannot be established.
    if any(network[k] is None for k in ('source_ip','destination_ip','source_port','destination_port')):return None,[]
    matches=[s for s in profile['selectors'] if s['interface_key'] in ('*',key) and
        all(s[k]=='*' or s[k]==network[k] for k in ('source_ip','destination_ip','source_port','destination_port'))]
    return bool(matches),matches


def decode_records(capture,profile=None):
    if profile is not None:validate_profile(profile)
    decoder,hashes=protocol() if profile is not None else (None,{})
    for packet in capture.records:
        key=packet['interface_key'];interface=capture.interfaces[key]
        raw=capture.data[packet['source_offset']:packet['source_offset']+packet['captured_length']]
        net=datagram(raw,interface['linktype']);payload=net.pop('payload')
        choose,matches=selected(net,key,profile)
        record={**packet,**net,'selected':choose,'frame_kind':None,'frame_status':'UNVERIFIED_NO_PROFILE' if profile is None else 'NOT_SELECTED' if choose is False else 'SELECTION_UNRESOLVED',
                'decoded':None,'decode_issues':[],'udp_payload_hex':payload.hex() if payload is not None and choose is True else None,
                'source_id':matches[0]['source_id'] if len(matches)==1 else 'CAPTURE_INTERFACE/'+key,
                'protocol_source_hashes':hashes}
        if choose is True:
            if len(matches)!=1:record['frame_status']='AMBIGUOUS_PROFILE_SELECTION'
            elif payload is None:record['frame_status']='TRANSPORT_PAYLOAD_UNAVAILABLE'
            else:
                kind='downlink' if payload.startswith(decoder.PROTOCOL_DOWNLINK_HEADER) else 'uplink' if payload.startswith(decoder.PROTOCOL_UPLINK_HEADER) else None
                record['frame_kind']=kind
                if kind not in matches[0]['frame_kinds']:record['frame_status']='UNEXPECTED_OR_UNKNOWN_FRAME_HEADER'
                else:
                    try:
                        value=decoder.parse_downlink_packet(payload,main_motor_rpm_scale=profile['nominal_main_motor_rpm_scale']) if kind=='downlink' else decoder.parse_uplink_packet(payload)
                        record['decoded']=plain(dataclasses.asdict(value),record['decode_issues'])
                        record['frame_status']='DECODED_WITH_MISSING' if record['decode_issues'] else 'DECODED'
                    except (ValueError,TypeError,OverflowError) as exc:
                        record['frame_status']='NATIVE_FRAME_REJECTED';record['decode_issues'].append({'reason':type(exc).__name__,'message':str(exc)})
        record['frame_parse_valid']=record['frame_status'] in {'DECODED','DECODED_WITH_MISSING'}
        record['value_valid']=record['frame_status']=='DECODED' and not record['issues'] and not record['capture_truncated']
        yield record


def inspect_capture(source,profile_path=None):
    out=core.data_root()/'pcap_inventory'/core.uid('inventory');out.mkdir(parents=True)
    profile=None;capture=None;rows=[];error=None;profile_valid=False
    try:
        capture=Capture(source)
        (out/'original.capture').write_bytes(capture.data)
        profile=json_bytes(profile_path)[1] if profile_path else None
        if profile is not None:validate_profile(profile);profile_valid=True
        capture.parse();rows=list(decode_records(capture,profile))
    except (ValueError,OSError,TypeError,KeyError) as exc:error={'type':type(exc).__name__,'message':str(exc)}
    record_jsonl(out/'packets.jsonl',rows)
    core.write_json(out/'profile.json',profile)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    for name,sha in (profile['protocol_source_hashes'] if profile_valid else {}).items():
        p=out/'protocol_sources'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((core.ROOT/name).read_bytes());assert core.digest(p)==sha
    inventory={**(capture.inventory() if capture else {'source_path':str(Path(source).resolve()),'source_kind':'UNVERIFIED','read_status':'FAIL','complete_file_parsed':False}),
               'inspection_error':error,'frozen_original':'original.capture' if (out/'original.capture').exists() else None,'selected_known':sum(r['selected'] is True for r in rows),
               'selection_unresolved':sum(r['selected'] is None for r in rows),'frame_status_counts':dict(Counter(r['frame_status'] for r in rows)),
               'network_status_counts':dict(Counter(r['network_status'] for r in rows)),
               'profile_id':profile.get('profile_id') if isinstance(profile,dict) else None,'field_release_authorized':False,
               'scope':'native container/network/frame observations only; original/source/clock authenticity UNVERIFIED; no experiment run allocated'}
    if error:inventory['read_status']='FAIL'
    core.write_json(out/'inventory.json',inventory);core.seal(out,out)
    return out


def is_pcap(run):return core.read_json(run/'config_snapshot/config.json').get('adapter')=='pcap_frozen_capture'


def provenance(p,capture,profile_sha256):
    if not isinstance(p,dict):raise ValueError('explicit provenance JSON object required')
    if p.get('source_kind') not in {'SYNTHETIC','SIMULATION','REAL'}:raise ValueError('explicit source grade and evidence required; inspect unknown captures without a run')
    if p.get('source_hashes')!={str(capture.path):capture.sha256}:raise ValueError('capture provenance must bind the exact original file SHA')
    if p.get('profile_sha256')!=profile_sha256:raise ValueError('provenance must bind exact profile bytes')
    if not isinstance(p.get('original_run_id'),str) or not p['original_run_id'] or not isinstance(p.get('session_id'),str):raise ValueError('original recording identity/session required')
    if not isinstance(p.get('origin_evidence'),list) or not 1<=len(p['origin_evidence'])<=16:raise ValueError('capture origin witness required; filename/interface/address is not provenance')
    if any(not isinstance(x,dict) or not isinstance(x.get('path'),str) or not isinstance(x.get('sha256'),str) for x in p['origin_evidence']):raise ValueError('explicit witness path and SHA required')
    return p


def ingest(eid,source,profile_path,provenance_path):
    if eid not in SUPPORTED_IDS:raise ValueError('PCAP observation currently maps AE-S0-02 / AE-S3-02 only')
    profile_bytes,profile=json_bytes(profile_path);validate_profile(profile);provenance_bytes,p=json_bytes(provenance_path)
    capture=Capture(source);p=provenance(p,capture,digest_bytes(profile_bytes))
    witnesses=[]
    for item in p['origin_evidence']:
        source_path=Path(item['path']).resolve()
        if not source_path.is_file() or source_path.stat().st_size>1024*1024:raise ValueError('bounded local origin witness required')
        with source_path.open('rb') as stream:data=stream.read(1024*1024+1)
        if len(data)>1024*1024:raise ValueError('origin witness grew beyond bound')
        if digest_bytes(data)!=item['sha256']:raise ValueError('origin witness SHA mismatch')
        witness=strict_json(data)
        if not isinstance(witness,dict) or witness.get('schema_version')!=1 or any(witness.get(k)!=p[k] for k in ('source_kind','original_run_id','session_id')) or witness.get('capture_sha256')!=capture.sha256:
            raise ValueError('origin witness must bind capture, source grade and original recording/session')
        witnesses.append(data)
    if len({digest_bytes(v) for v in witnesses})!=len(witnesses):raise ValueError('duplicate origin witnesses are not independent evidence')
    # Parse the exact in-memory bytes that will be frozen; never race a second
    # external-file read or rely on original paths after import.
    capture.parse()
    if capture.error:raise ValueError('malformed/incomplete container: inspect first and retain partial inventory')
    rows=list(decode_records(capture,profile))
    run=core.new_run(eid,source_kind=p['source_kind'],run_mode='offline_import',processing='REPLAY',session=p['session_id'],
        config={'adapter':'pcap_frozen_capture','profile':profile,'original_run_id':p['original_run_id'],
                'clock_scope':'capture record coordinate only; per section/interface; no source/receive/synchronization inference'},
        external_source={'type':'pcap_frozen_copy','sha256':capture.sha256,'frozen_path':'raw/original.capture',
                         'source_recording_run_id':p['original_run_id'],'source_path':str(capture.path),
                         'original_actuation_state':p.get('original_actuation_state','UNKNOWN')},feedback_kind='UNKNOWN')
    try:
        (run/'raw/original.capture').write_bytes(capture.data)
        (run/'config_snapshot/profile.original.json').write_bytes(profile_bytes)
        if core.digest(run/'config_snapshot/profile.original.json')!=p['profile_sha256']:raise ValueError('profile changed while importing')
        core.write_json(run/'config_snapshot/provenance.json',p)
        (run/'config_snapshot/provenance.original.json').write_bytes(provenance_bytes)
        for i,data in enumerate(witnesses):
            target=run/'raw/origin_evidence'/f'{i:03d}.original';target.parent.mkdir(exist_ok=True);target.write_bytes(data)
        for name,sha in profile['protocol_source_hashes'].items():
            target=run/'raw/protocol_sources'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((core.ROOT/name).read_bytes())
            if core.digest(target)!=sha:raise ValueError('protocol source changed while decoding')
        records=[]
        for r in rows:
            key=r['interface_key'];payload=r['decoded'] or {};sample={**r,'run_id':run.name,'session_id':p['session_id'],
                'source_kind':p['source_kind'],'host_id':p.get('recording_host_id','UNVERIFIED'),
                'boot_id':'UNVERIFIED','clock_id':'PCAP_CAPTURE_UNVERIFIED/'+key,'record_id':str(r['packet_index']),
                'source_seq':payload.get('frame_number'),'source_stamp_ns':None,'receive_monotonic_ns':None,'receive_utc_ns':None,
                'timestamp_kind':'NATIVE_CAPTURE_TIME_NOT_SOURCE_OR_RECEIVE','source_file':'raw/original.capture',
                'missing_reason':None if r['value_valid'] else r['frame_status'],
                'field_missing_reasons':{'source_stamp_ns':'NO_VERIFIED_SENSOR_SAMPLE_CLOCK','receive_monotonic_ns':'NOT_RECORDED',
                    'receive_utc_ns':'CAPTURE_CLOCK_NOT_VERIFIED_HOST_RECEIVE_UTC','boot_id':'NOT_ESTABLISHED',
                    'physical_feedback':'NATIVE_COMMAND_OR_ECHO_IS_NOT_INDEPENDENT_ACTION_FEEDBACK'}}
            # Raw native milliseconds and validity flags remain in decoded.
            # No receive-time anchor is manufactured or called synchronization.
            records.append(sample)
        record_jsonl(run/'raw/packets.jsonl',records);record_jsonl(run/'events.jsonl',[])
        core.write_json(run/'raw/capture_inventory.json',capture.inventory())
        core.write_json(run/'raw/capture_source_contract.json',{'source_hashes':profile['protocol_source_hashes'],
            'origin_witnesses':p['origin_evidence'],'profile_sha256':p['profile_sha256'],'frozen_original_sha256':capture.sha256,
            'decode_scope':'original exact frame decoder on selected complete UDP payload; no source authenticity or live receipt proof',
            'selected_known':sum(r['selected'] is True for r in rows),'all_captured_records':len(rows),'field_release_authorized':False})
        core.finish_run(run)
    except BaseException as exc:
        if not (run/'manifest.final.yaml').exists():core.finish_run(run,status='ABORTED',reason=repr(exc))
        raise
    return run


def analyze(run):
    if core.verify(run):raise ValueError('sealed capture/source evidence changed')
    manifest=core.read_json(run/'manifest.initial.yaml');rows=core.read_records(run/'raw/packets.jsonl')
    inventory=core.read_json(run/'raw/capture_inventory.json');selected_rows=[r for r in rows if r['selected'] is True]
    valid=[r for r in selected_rows if r['frame_parse_valid']];unknown=[r for r in rows if r['selected'] is None]
    intervals=[];previous={};missing_time=0;last_interface={};regressions=0
    for r in rows:
        t=timestamp(r);key=r['interface_key']
        if t is not None:
            if key in last_interface and t<last_interface[key]:regressions+=1
            last_interface[key]=t
    for r in selected_rows:
        t=timestamp(r);key=(r['interface_key'],r['source_id'],r['frame_kind'])
        if t is None:missing_time+=1;previous.pop(key,None);continue
        if key in previous:
            dt=t-previous[key];ns=dt*10**9
            intervals.append({'record_id':r['record_id'],'interface_key':r['interface_key'],'source_id':r['source_id'],
                'frame_kind':r['frame_kind'],'interval_num':str(dt.numerator),'interval_den':str(dt.denominator),
                'interval_ns':str(ns.numerator) if ns.denominator==1 else None,'nonpositive':dt<=0,
                'scope':'same capture-interface/declared-stream/frame-class record interval, not source/receive latency or loss'})
        previous[key]=t
    revision=core.revision(run,'derived');record_jsonl(revision/'normalized.jsonl',rows)
    core.write_csv(revision/'normalized.csv',[{k:v for k,v in r.items() if k not in {'decoded','udp_payload_hex'}} for r in rows])
    core.write_csv(revision/'record_intervals.csv',intervals)
    eid=manifest['experiment_id']
    if eid=='AE-S0-02':
        metrics={'M01':metric(len(valid)/len(selected_rows) if selected_rows else None,'fraction',len(selected_rows),
                    'NO_IDENTIFIED_SELECTED_UDP' if not selected_rows else None,scope='documented native frame parse coverage among identified selected UDP only; unresolved selection is separate, not whole-file/delivery coverage',selection_unresolved=len(unknown)),
                 'M02':metric(len(selected_rows)-len(valid),'count',len(selected_rows),None),
                 'M03':metric(None,'fraction',len(selected_rows),'NO_VERIFIED_SENDER_COUNT_BOOT_OR_CAPTURE_DROPS; native 8-bit sequence is not a loss-rate witness')}
    else:
        metrics={f'M{i:02}':metric(None,'ms' if i<=4 else 'samples',0,
                'NO_INDEPENDENT_EXECUTION_FEEDBACK' if i==4 else 'NO_ANNOTATED_FAULT_OR_VERIFIED_SOURCE_RECEIVE_CLOCK') for i in range(1,7)}
    metrics={eid+'-'+k:v for k,v in metrics.items()}
    quality={'status':'PARTIAL' if not selected_rows or unknown or len(valid)!=len(selected_rows) or missing_time or regressions or any(r['issues'] or r['decode_issues'] or r['capture_truncated'] for r in rows) or any(x['nonpositive'] for x in intervals) else 'PASS',
        'all_captured_records':len(rows),'selected_known':len(selected_rows),'selection_unresolved':len(unknown),
        'native_frame_parsed':len(valid),'selected_frame_failures':len(selected_rows)-len(valid),
        'native_frame_status_counts':dict(Counter(r['frame_status'] for r in rows)),
        'network_status_counts':dict(Counter(r['network_status'] for r in rows)),
        'selected_capture_time_missing':missing_time,'nonpositive_same_stream_intervals':sum(x['nonpositive'] for x in intervals),
        'capture_interface_time_regressions':regressions,
        'physical_feedback':'NOT_ESTABLISHED','causal_timing':'NOT_EVALUABLE','field_release_authorized':False}
    core.write_json(revision/'quality.json',quality);core.write_json(revision/'metrics.json',metrics)
    core.write_csv(revision/'association.csv',[{'record_id':r['record_id'],'interface_key':r['interface_key'],
        'association':'CAPTURE_RECORD_COORDINATE_ONLY','physical_feedback_association':'UNMATCHED',
        'native_sequence':r['source_seq'],'cross_clock_mapping':'NOT_ESTABLISHED'} for r in rows])
    table=[]
    for key,interface in inventory['interfaces'].items():
        rs=[r for r in rows if r['interface_key']==key];sel=[r for r in rs if r['selected'] is True]
        table.append({'interface_key':key,'linktype':interface['linktype'],'captured_records':len(rs),'selected_known':len(sel),
            'selection_unresolved':sum(r['selected'] is None for r in rs),'native_frame_valid':sum(r['frame_parse_valid'] for r in sel),
            'native_frame_failures':sum(not r['frame_parse_valid'] for r in sel),'ticks_per_second':str(interface['ticks_per_second']),
            'capture_offset_seconds':str(interface['offset_seconds']),'source_sample_clock':'UNVERIFIED',
            'receive_monotonic_clock':'NOT_RECORDED','pc104_uptime_marker_records':sum(bool((r['decoded'] or {}).get('pc104_time_valid')) for r in sel),
            'dvl_sample_marker_records':sum(bool((r['decoded'] or {}).get('pc104_dvl_bi_time_valid')) for r in sel),
            'downlink_echo_marker_records':sum(bool((r['decoded'] or {}).get('pc104_downlink_echo_valid')) for r in sel),
            'native_rejection_reasons':dict(Counter(x['message'] for r in sel for x in r['decode_issues'] if 'message' in x)),
            'independent_action_feedback':'NOT_ESTABLISHED','packet_loss_rate':'NOT_EVALUABLE',
            'limitation':'capture timestamps and raw device counters/echo stay separate; source grade declared by bound provenance, not certified by parsing'})
    for asset in core.experiment(eid)['assets']:
        if asset['kind']=='T':
            if eid=='AE-S0-02':
                from .protocol_table import from_pcap
                from_pcap(run,revision,rows,table)
                continue
            core.write_csv(revision/(asset['id']+'.csv'),table)
            core.write_json(revision/(asset['id']+'.json'),{'asset_id':asset['id'],'run_id':run.name,'source_kind':manifest['source_kind'],
                'source_file':'raw/original.capture','sha256':manifest['external_source']['sha256'],'columns':list(table[0]) if table else [],
                'table_evidence_kind':'NATIVE_CAPTURE_PROTOCOL_CLOCK_CAPABILITY','artifact_status':'GENERATED',
                'limitation':'documented file/interface/strict-frame capability only; not device/firmware/source authenticity, loss rate or physical response'})
    environment=core.snapshot();core.archive_sources(revision/'source_snapshot',environment)
    core.write_json(revision/'analysis_manifest.json',{'run_id':run.name,'session_id':manifest['session_id'],'source_kind':manifest['source_kind'],
        'processing_mode':'REPLAY','created_utc':core.utc(),'command':sys.argv,'environment':environment,'analysis_status':quality['status'],
        'source_hashes':core.read_json(run/'manifest.final.yaml')['raw_hashes'],'claim_status':'NOT_EVALUABLE',
        'claim_scope':'native file/framing and declared provenance only; causal fault/physical safety unverified','field_release_authorized':False})
    core.seal(run,revision);return revision


def plot(run,figure):
    if core.verify(run):raise ValueError('sealed capture/source evidence changed')
    manifest=core.read_json(run/'manifest.initial.yaml');eid=manifest['experiment_id']
    if figure not in {a['id'] for a in core.experiment(eid)['assets'] if a['kind']=='F'}:raise ValueError('figure not registered for capture experiment')
    analysis=core.latest(run,'derived','analysis_manifest.json');rows=core.read_records(analysis/'normalized.jsonl')
    if not rows:raise ValueError('BLOCKED_DATA: empty capture, no synthetic substitution')
    selected_rows=[r for r in rows if r['selected'] is True]
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from .rendering import text_bounds
    if eid=='AE-S3-02':
        if figure!='AE-S3-02-F01':raise ValueError('BLOCKED_DATA: F02 needs annotated faults and verified source/receive clock mapping; native capture alone cannot provide response statistics')
        keys={r['interface_key'] for r in selected_rows}
        if len(keys)!=1 or not selected_rows or any(timestamp(r) is None for r in selected_rows):raise ValueError('BLOCKED_CLOCK: F01 needs a single capture-interface clock with recorded timestamps; no cross-clock alignment inferred')
        origin=min(timestamp(r) for r in selected_rows);fig,axes=plt.subplots(4,1,figsize=(12,10),sharex=True)
        for ax,text in [(axes[0],'Source-sample age: NOT ESTABLISHED'),(axes[1],'Execution permission / withdrawal: NOT CAPTURED'),(axes[3],'Independent physical stop / motion: NOT OBSERVED')]:
            ax.text(.5,.5,text,ha='center',transform=ax.transAxes);ax.set_yticks([])
        down=[r for r in selected_rows if r['frame_kind']=='downlink' and r['frame_parse_valid']]
        if down:axes[2].plot([float(timestamp(r)-origin) for r in down],[(r['decoded'] or {})['thrust_percent'] for r in down],ls='none',marker='.',label='Decoded command request (% nominal RPM conversion)');axes[2].legend(fontsize=8)
        else:axes[2].text(.5,.5,'No decoded command requests',ha='center',transform=axes[2].transAxes);axes[2].set_yticks([])
        axes[2].set_ylabel('Command (%)')
        span=max(float(max(timestamp(r) for r in selected_rows)-origin),.001)
        axes[-1].set(xlim=(0,span),xlabel='Single-interface capture elapsed (s), not source/receive or causal time')
        roles='Capture observation coordinate only; missing layers remain empty; no causal synchronization'
    else:
        fig,axes=plt.subplots(2,1,figsize=(12,9));found=False
        for key in sorted({r['interface_key'] for r in selected_rows}):
            rs=[r for r in selected_rows if r['interface_key']==key]
            times=[timestamp(r) for r in rs if timestamp(r) is not None]
            if not times:continue
            origin=min(times);previous={};x=[];y=[]
            for r in rs:
                stream=(r['source_id'],r['frame_kind']);t=timestamp(r)
                if t is None:previous.pop(stream,None);continue
                if stream in previous:x.append(float(t-origin));y.append(float((t-previous[stream])*1000))
                previous[stream]=t
            if x:axes[0].plot(x,y,ls='none',marker='.',label='Capture interface '+key+' (own origin)');found=True
        if found:axes[0].legend(fontsize=8)
        else:
            axes[0].text(.5,.5,'No same-stream timestamp intervals available',ha='center',transform=axes[0].transAxes)
            axes[0].set_yticks([]);axes[0].set_xticks([])
        axes[0].set(ylabel='Record interval (ms)',xlabel='Each interface capture elapsed (s); origins are separate')
        for key in sorted({r['interface_key'] for r in rows}):
            rs=[r for r in rows if r['interface_key']==key]
            axes[1].plot([r['packet_index'] for r in rs],[1 if r['frame_parse_valid'] else 0 if r['selected'] is True else .5 for r in rs],ls='none',marker='.',label=key)
        axes[1].set(xlabel='Original capture packet ordinal',ylabel='Observation',ylim=(-.2,1.2),yticks=[0,.5,1],yticklabels=['Selected: rejected','Not selected / unresolved','Native frame parsed'])
        roles='Exact captured bytes; selected-subset parse coverage only, not network loss or delivery'
    for ax in axes:ax.grid(alpha=.2)
    fig.suptitle(figure+' | '+manifest['source_kind']+' / REPLAY\n'+roles,fontsize=11)
    fig.subplots_adjust(top=.88,bottom=.15,left=.20,right=.96,hspace=.5)
    fig.text(.08,.035,'Capture clocks, PC104 uptime/DVL markers and echoes remain separate. Actual feedback and field safety NOT_RUN.\nNo live sniff, replay, bridge or device operation. Final human publication review NOT_RUN.',fontsize=9)
    fig.set_dpi(150);check=text_bounds(fig);dest=core.revision(run,'figures')
    for ext in ('png','svg'):fig.savefig(dest/(figure+'.'+ext),dpi=150)
    plt.close(fig);environment=core.snapshot();core.archive_sources(dest/'source_snapshot',environment)
    core.write_json(dest/(figure+'.json'),{'figure_id':figure,'experiment_id':eid,'run_id':run.name,'session_id':manifest['session_id'],
        'source_kind':manifest['source_kind'],'processing_mode':'REPLAY','analysis_revision':analysis.name,
        'source_hashes':{str(p.relative_to(run)):core.digest(p) for p in [run/'raw/original.capture',run/'raw/packets.jsonl',analysis/'metrics.json']},
        'columns':['capture_time_num','capture_time_den','interface_key','source_id','frame_kind','packet_index','frame_parse_valid','selected','decoded.thrust_percent'],
        'time_window_ns':None,'time_window_coordinate':'exact rational native capture coordinates; local deltas only, no source/receive/causal mapping',
        'parameters':core.read_json(run/'config_snapshot/config.json'),'command':sys.argv,'script':'tools/auv_evidence/pcap.py',
        'script_sha256':core.digest(__file__),'environment':environment,'render_check':check,
        'artifact_status':'NEEDS_REVIEW','human_visual_review':'NOT_RUN','physical_feedback':'NOT_ESTABLISHED','field_release_authorized':False})
    core.seal(run,dest);return dest


def report(run,audience='both'):
    if core.verify(run):raise ValueError('sealed capture/source evidence changed')
    manifest=core.read_json(run/'manifest.initial.yaml');analysis=core.latest(run,'derived','analysis_manifest.json')
    quality=core.read_json(analysis/'quality.json');metrics=core.read_json(analysis/'metrics.json');out=core.revision(run,'reports')
    figures=[]
    for p in sorted((run/'figures').glob('r*/*-F*.json')):
        obj=core.read_json(p);figures.append({'id':obj['figure_id'],'path':str(p.relative_to(run)),'status':obj['artifact_status']})
    from .ledger import pending_asset_status
    for asset in core.experiment(manifest['experiment_id'])['assets']:
        if asset['kind']=='F' and not any(x['id']==asset['id'] for x in figures):
            figures.append({'id':asset['id'],'path':None,'status':pending_asset_status(asset,run,True)})
    gap={'id':manifest['experiment_id']+'-G005','kind':'BLOCKED_DATA','problem':'Capture/source/firmware clock authenticity, annotated fault and independent physical action feedback not established by bytes',
         'minimum_capture':'same original session, reviewed origin/firmware/profile, original sensor sample and actual receive clocks/boot+mapping error, independent fault event and action feedback',
         'requires_recapture':False,'scope':'audit existing origin/clock/event/feedback evidence first; missing facts may require later authorized capture','field_release_authorized':False}
    core.write_json(out/'gaps.json',[gap]);core.write_json(out/'claim_links.json',{'claim_id':manifest['experiment_id']+'-C01','status':'SUPPORTED',
        'scope':'file-only strict native frame observation under declared profile/provenance; not physical authenticity, response or vehicle safety','run_id':run.name,'metrics':list(metrics),'figures':figures,'physical_safety_claim':'NOT_EVALUABLE'})
    lines=[f"# {manifest['experiment_id']} — native capture observation",'',f"Run `{run.name}`; session `{manifest['session_id']}`.",
        f"**{manifest['source_kind']} / REPLAY / offline_host**. field_release_authorized=false; safety review NOT_REQUESTED.",
        f"Original recording `{manifest['external_source']['source_recording_run_id']}`; exact frozen capture: raw/original.capture, SHA {manifest['external_source']['sha256']}.",
        f"This file replay uses no actuation; original capture actuation is separately declared as {manifest['external_source'].get('original_actuation_state','UNKNOWN')}.",
        f"All captured records {quality['all_captured_records']}; selected known {quality['selected_known']}; unresolved selection {quality['selection_unresolved']}; native parsed {quality['native_frame_parsed']}; selected failures {quality['selected_frame_failures']}.",
        f"Analysis status {quality['status']}; analysis `{analysis.relative_to(run)}`.",
        '', '| Metric | Value | Unit | Denominator | Boundary |','|---|---|---|---|---|',
        *[f"| {k} | {v['value']} | {v['unit']} | {v['denominator']} | {v.get('scope') or v['missing_reason']} |" for k,v in metrics.items()],
        '', '## Evidence boundary','',
        'Profile/provenance bytes, bounded JSON origin witnesses, exact captured bytes, offsets, raw native frame payloads, decode failures and protocol source copies are frozen. Witness hashes bind declarations; they do not certify physical origin or firmware semantics.',
        'PCAP micro/nanosecond and PCAPNG per-interface decimal/binary resolution plus signed offsets remain exact rational strings. A sub-ns rational is not silently rounded into a fake native ns stamp. Epoch values are never subtracted as floats.',
        'Capture clocks are neither verified host receive_monotonic/UTC nor sensor sample clocks. Raw PC104 uptime, DVL uptime and downlink echo flags remain decoded fields; no receive anchor or clock synchronization is fabricated.',
        'S0 M01 is documented strict-frame parsing within the identified selected UDP subset; unresolved/unsupported/truncated traffic remains separately inventoried. It is not total packet delivery or network loss rate. Sequence wrap, reboot and unknown capture drops prevent M03 evaluation.',
        'S3 fault triggers, stale source age, withdrawal timing, source/receive mapping and independent physical stop remain unverified; M01–M06 are withheld. Command bytes and PC104 echoes are not measured RPM/force/motion. Native nominal RPM conversion is not actuator calibration.',
        'Checksum flags describe captured bytes; offload/delivery validity is not inferred. Fragments and unsupported traffic are not silently reassembled or passed. No live sniff, sockets, replay/publish, bridge or device operation started.',
        '', '## Figures','',*[f"- {x['id']}: `{x['path']}` ({x['status']})" for x in figures],
        '', '## Follow-up','',json.dumps(gap,ensure_ascii=False,indent=2)]
    if manifest['experiment_id']=='AE-S0-02':
        from .protocol_table import report_lines
        lines += report_lines(analysis)
    for kind in (['paper','defense'] if audience=='both' else [audience]):
        (out/(kind+'.md')).write_text('\n'.join(lines+(['','口述稿：这是原始捕获文件的严格离线解析；原件、坏包和未知时钟均保留，不等于真实撤权、停止或水下验收。'] if kind=='defense' else []))+'\n',encoding='utf-8')
    environment=core.snapshot();core.archive_sources(out/'source_snapshot',environment)
    core.write_json(out/'report_manifest.json',{'run_id':run.name,'analysis':str(analysis.relative_to(run)),
        'analysis_sha256':core.digest(analysis/'analysis_manifest.json'),'figures':figures,'command':sys.argv,'environment':environment,'field_release_authorized':False})
    core.seal(run,out)
    from .pipeline import sync_ledgers
    sync_ledgers();return out
