#!/usr/bin/env python3
"""Reproducible local historical-bag verification, no ROS process or network IO."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core


def main():
    out=core.data_root()/'bag_acceptance'/core.uid('bag-offline')
    out.mkdir(parents=True)
    core.write_json(out/'environment.json',core.snapshot())
    core.archive_sources(out/'source_snapshot',core.snapshot())
    commands=[]
    cli=[sys.executable,'tools/auv_evidence/ae.py']
    def execute(argv,expected=0):
        start=time.monotonic()
        p=subprocess.run(argv,cwd=core.ROOT,env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg'),text=True,capture_output=True)
        i=len(commands)
        (out/f'{i:03d}.stdout.log').write_text(p.stdout)
        (out/f'{i:03d}.stderr.log').write_text(p.stderr)
        entry={'argv':argv,'cwd':str(core.ROOT),'created_utc':core.utc(),'duration_s':time.monotonic()-start,
               'exit_code':p.returncode,'expected_exit_code':expected,'passed':p.returncode==expected,
               'stdout':f'{i:03d}.stdout.log','stderr':f'{i:03d}.stderr.log'}
        commands.append(entry)
        with (out/'commands.jsonl').open('a') as stream:stream.write(json.dumps(entry)+'\n')
        print(json.dumps({'step':i,'command':argv[2:],'exit_code':p.returncode}),flush=True)
        if p.returncode!=expected:print(p.stderr[-1800:],flush=True)
        return p
    root=core.ROOT/'.auv_data'
    datasets=[
        ('sqlite',root/'bags/20260917_171838/rosbag',root/'bags/20260917_171838'),
        ('converted_mcap',root/'aux-smoke/mcap',root/'bags/20260917_171838'),
        ('mcap',root/'bags/20260917_172857/rosbag',root/'bags/20260917_172857')]
    sessions={}
    observed={}
    run_ids=[]
    blocked=[]
    for name,source,origin in datasets:
        if not source.is_dir() or not (origin/'metadata.txt').is_file():
            blocked.append({'dataset':name,'status':'BLOCKED_DATA','missing':str(source)})
            continue
        p=execute(cli+['inspect-bag','--source',str(source)])
        if p.returncode:continue
        from tools.auv_evidence.bags import resolve
        files,_,_=resolve(source)
        native=dict(line.split('=',1) for line in (origin/'metadata.txt').read_text().splitlines() if '=' in line)
        if native.get('sim_backend_override')!='pvs':
            blocked.append({'dataset':name,'status':'BLOCKED_PROVENANCE','reason':'PVS recording source not established'})
            continue
        recording=native['run_id']
        session=sessions.setdefault(recording,core.uid('AES'))
        evidence=[origin/'metadata.txt',origin/'child_logs/sim_launcher.log']
        if name=='converted_mcap':evidence.append(root/'aux-smoke/mcap-convert.log')
        declared=out/f'{name}.provenance.json'
        core.write_json(declared,{'schema_version':1,'source_kind':'SIMULATION','session_id':session,
            'original_run_id':recording,'original_recording_created_at':native.get('created_at'),
            'original_git_head':native.get('git_head'),'recording_host_id':'UNVERIFIED_HISTORICAL_HOST',
            'clock_id':'NATIVE_BAG_RECORD_CLOCK_UNVERIFIED',
            'source_hashes':{str(f):core.digest(f) for f in files},
            'origin_evidence':[{'path':str(p),'sha256':core.digest(p)} for p in evidence],
            'classification_basis':'metadata sim_backend_override=pvs and archived simulation launcher log; historical simulation, not real vehicle',
            'field_release_authorized':False})
        # S0 gives native clock/type inventory; S3 additionally demonstrates missing control/feedback layers.
        for eid in (['AE-S0-02','AE-S3-02'] if name=='mcap' else ['AE-S0-02']):
            p=execute(cli+['import','--id',eid,'--source',str(source),'--format','rosbag','--provenance',str(declared),'--mode','offline'])
            if p.returncode:continue
            rid=json.loads(p.stdout)['run_id']
            run_ids.append(rid)
            execute(cli+['run','--run',rid])
            if eid=='AE-S0-02':observed[name]=core.find_run(rid)
    parity={'status':'NOT_RUN','reason':'requires original SQLite and converted MCAP observations'}
    if {'sqlite','converted_mcap'}<=observed.keys():
        def identity(run):
            return Counter((r['topic'],r['bag_log_time_ns'],r['payload_sha256']) for r in core.read_records(run/'raw/bag_messages.jsonl'))
        a,b=identity(observed['sqlite']),identity(observed['converted_mcap'])
        parity={'status':'PASS' if a==b else 'FAIL','definition':'multiset(topic, exact log timestamp, encoded payload SHA-256); duplicates included, ordering not assumed',
            'sqlite_selected_records':sum(a.values()),'converted_selected_records':sum(b.values()),
            'missing_from_converted':sum((a-b).values()),'extra_in_converted':sum((b-a).values()),
            'session_ids':[core.read_json(r/'manifest.initial.yaml')['session_id'] for r in (observed['sqlite'],observed['converted_mcap'])],
            'limitation':'two storage variants of one original recording, NOT independent repeated experiments'}
    core.write_json(out/'storage_parity.json',parity)
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests','tests/test_protocol_contract.py',
             'brain_linux/src/auv_bridge/test/test_arbiter.py','--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit','--id',core.PROJECT])
    execute(cli+['collect','--id','AE-S3-04','--live-passive'],expected=2)
    result={'status':'PASS' if all(c['passed'] for c in commands) and parity['status']=='PASS' and not blocked else 'PARTIAL' if blocked and all(c['passed'] for c in commands) else 'FAIL',
            'commands':commands,'run_ids':run_ids,'storage_parity':parity,'blocked':blocked,
            'data_source':'historical SIMULATION / REPLAY; no real data or physical validation',
            'live_tests':'NOT_RUN','field_release_authorized':False}
    core.write_json(out/'acceptance.json',result)
    core.seal(out,out)
    print(json.dumps({'output':str(out),'status':result['status'],'storage_parity':parity['status']}))
    return 0 if result['status']=='PASS' else 2


if __name__=='__main__':
    raise SystemExit(main())
