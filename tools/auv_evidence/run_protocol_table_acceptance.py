#!/usr/bin/env python3
"""Reuse existing S0-02 originals, audit semantic tables, then regress offline."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,protocol_table
from tools.auv_evidence.run_tegrastats_acceptance import verify_seal


def protect(run):
    return {str(p):core.digest(p) for p in run.rglob('*') if p.is_file()}


def unchanged(files):
    changed=[p for p,sha in files.items() if not Path(p).is_file() or core.digest(p)!=sha]
    if changed:raise ValueError('Prior evidence changed: '+repr(changed))


def inspect(run,expected,protected):
    unchanged(protected)
    assert not core.verify(run)
    m=core.read_json(run/'manifest.initial.yaml');config=core.read_json(run/'config_snapshot/config.json')
    d=core.latest(run,'derived','analysis_manifest.json');metrics=core.read_json(d/'metrics.json')
    assert metrics==expected and metrics['AE-S0-02-M03']['value'] is None
    assert m['field_release_authorized'] is False and m['source_kind'] in {'SYNTHETIC','SIMULATION'}
    adapter=config.get('adapter');table=core.read_records(d/'AE-S0-02-T01.csv')
    if adapter=='rosbag_observation':
        assert not (d/'protocol_field_contract.json').exists()
        assert core.read_json(d/'AE-S0-02-T01.json')['scope']=='bag topic/schema/clock capability mapping; not legacy UDP field mapping'
        assert table and all('wire_accesses' not in r and r['device_sample_clock']=='UNVERIFIED' for r in table)
        scope='BAG_TOPIC_SCHEMA_RECORD_CLOCK'
    else:
        c=core.read_json(d/'protocol_field_contract.json');obs=core.read_json(d/'protocol_decode_observations.json')
        assert c['contract']==protocol_table.CONTRACT and c['public_fields']==72
        assert c['device_firmware_match']=='UNVERIFIED' and c['source_clock_identity']=='NOT_ESTABLISHED'
        assert len(obs)==c['observed_records'] and sum(r['valid'] is True for r in obs)==c['decoded_records']
        fields=[r for r in table if r['record_kind']=='WIRE_FIELD']
        assert len(fields)==72 and sum(r['frame_kind']=='downlink' for r in fields)==19
        assert all(r['firmware_match']=='UNVERIFIED' and r['physical_unit_verified']=='False' for r in fields)
        for name in protocol_table.SOURCE_NAMES:
            assert core.digest(d/'protocol_sources'/name)==c['source_hashes'][name]
        if adapter=='pcap_frozen_capture':
            raw=core.read_records(run/'raw/packets.jsonl');assert len(raw)==len(obs)
            assert all(a['record_id']==b['record_id'] and a['selected'] is b['selected'] for a,b in zip(raw,obs))
            assert all(r['decoded'] is None and r['valid'] is False for r in obs if r['selected'] is not True)
            for name in protocol_table.SOURCE_NAMES:assert core.digest(run/'raw/protocol_sources'/name)==c['source_hashes'][name]
            assert c['effective_decoder_kwargs']['downlink_main_motor_rpm_scale']==config['profile']['nominal_main_motor_rpm_scale']
            interfaces=core.read_records(d/'capture_interfaces.csv')
            assert len(interfaces)==sum(r['record_kind']=='CAPTURE_INTERFACE' for r in table)
            assert sum(int(r['captured_records']) for r in interfaces)==len(raw)
            scope='FROZEN_PCAP_SOURCE_AND_ALL_RECORDS'
        else:
            assert adapter is None and len(obs)==3 and c['decoded_records']==1
            assert all(r['decoded_records']=='0' for r in fields if r['frame_kind']=='uplink')
            assert metrics['AE-S0-02-M01']['value']==1/3
            scope='ORIGINAL_GENERIC_DOWNLINK_SCOPE'
    report=core.latest(run,'reports','report_manifest.json')
    for kind in ('paper','defense'):
        text=(report/(kind+'.md')).read_text(encoding='utf-8')
        assert ('72 public Python parser fields' in text)==(adapter!='rosbag_observation')
    for figure in core.read_json(report/'report_manifest.json')['figures']:
        if not figure.get('path'):continue
        sidecar=run/figure['path'];metadata=core.read_json(sidecar)
        assert not metadata.get('render_check',{}).get('text_outside_canvas',[])
        assert sidecar.with_suffix('.png').is_file()
    return {'run_id':run.name,'adapter':adapter,'scope':scope,'source_kind':m['source_kind'],
            'session_id':m['session_id'],'metrics':metrics,'analysis':str(d.relative_to(run)),
            'table_sha256':core.digest(d/'AE-S0-02-T01.csv'),'protected_files':protect(run),
            'independent_physical_trials':0,'field_release_authorized':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=('workflows','regression'),required=True)
    parser.add_argument('--reuse',type=Path)
    args=parser.parse_args()
    if (args.phase=='regression')!=bool(args.reuse):parser.error('regression requires --reuse; workflows discovers existing runs')
    parent=args.reuse.resolve() if args.reuse else None
    if parent:
        verify_seal(parent);old=core.read_json(parent/'acceptance.json')
        assert old['status']=='PASS' and old['phase']=='workflows'
    out=core.data_root()/'protocol_table_acceptance'/core.uid('protocol-table-'+args.phase);out.mkdir(parents=True)
    core.write_json(out/'job.started.json',{'created_utc':core.utc(),'pid':os.getpid(),'phase':args.phase})
    print(str(out),flush=True)
    started=time.monotonic();commands=[];assertions=[]
    env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8',LANG='C.UTF-8',LC_ALL='C.UTF-8',
        PYTHONUNBUFFERED='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',
        PYTHONPATH=os.pathsep.join((str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge'))))
    cli=[sys.executable,'-X','utf8',str(core.ROOT/'tools/auv_evidence/ae.py')]
    def stop(signum,frame):raise InterruptedError('driver observed signal '+str(signum))
    for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,stop)
    def execute(argv):
        i=len(commands);e={'argv':list(map(str,argv)),'expected_exit_code':0,'started_utc':core.utc()};commands.append(e)
        core.write_json(out/f'{i:03}.started.json',e)
        with (out/f'{i:03}.stdout').open('wb') as stdout,(out/f'{i:03}.stderr').open('wb') as stderr:
            child=subprocess.Popen(e['argv'],cwd=core.ROOT,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
            e['pid']=child.pid;core.write_json(out/f'{i:03}.process.json',dict(e))
            try:e['exit_code']=child.wait()
            finally:
                if child.poll() is None:
                    try:os.killpg(child.pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                    try:child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        try:os.killpg(child.pid,signal.SIGKILL)
                        except ProcessLookupError:pass
                        child.wait()
        e['finished_utc']=core.utc();core.write_json(out/f'{i:03}.terminal.json',e)
        print(json.dumps({'command':i,'exit_code':e['exit_code']}),flush=True)
        assert e['exit_code']==0,e
    try:
        environment=core.snapshot();core.write_json(out/'environment.json',environment);core.archive_sources(out/'source_snapshot',environment)
        if parent:assert environment['source_hashes']==old['environment']['source_hashes'],'Workflows and regression must use identical sources'
        targets=[]
        if parent:
            for a in old['assertions']:targets.append((core.find_run(a['run_id']),a['metrics'],a['protected_files']))
        else:
            for path in sorted(core.data_root().glob('*/AE-S0-02__*/manifest.initial.yaml')):
                run=path.parent
                if not list((run/'derived').glob('r*/analysis_manifest.json')):continue
                assert not core.verify(run)
                d=core.latest(run,'derived','analysis_manifest.json')
                targets.append((run,core.read_json(d/'metrics.json'),protect(run)))
        adapters={core.read_json(run/'config_snapshot/config.json').get('adapter') for run,_,_ in targets}
        assert {None,'pcap_frozen_capture','rosbag_observation'}<=adapters,'BLOCKED_DATA: existing original branches required'
        prior={p:sha for _,_,files in targets for p,sha in files.items()};core.write_json(out/'prior_protected.json',prior)
        execute([sys.executable,'-X','utf8','-m','pip','check'])
        plotted=set()
        for run,expected,files in targets:
            execute(cli+['analyze','--run',run.name])
            config=core.read_json(run/'config_snapshot/config.json');adapter=config.get('adapter')
            quality=core.read_json(core.latest(run,'derived','analysis_manifest.json')/'quality.json')
            # F01's recipe is unchanged; smoke one renderable run per branch.
            can_plot=adapter!='pcap_frozen_capture' or (quality['selected_known']==5 and quality['native_frame_parsed']==3)
            if not parent and adapter not in plotted and can_plot:
                execute(cli+['plot','--run',run.name,'--figure','AE-S0-02-F01']);plotted.add(adapter)
            execute(cli+['report','--run',run.name,'--audience','both'])
            a=inspect(run,expected,files);assertions.append(a);core.write_json(out/(run.name+'.assertions.json'),a)
        tests=[str(core.ROOT/'tools/auv_evidence/tests')]
        if not parent:tests=[str(core.ROOT/'tools/auv_evidence/tests'/name) for name in ('test_protocol_table.py','test_pcap.py','test_bags.py')]
        execute([sys.executable,'-X','utf8','-m','pytest','-q',*tests,'--junitxml='+str(out/'pytest.xml')])
        unchanged(prior)
        for a in assertions:inspect(core.find_run(a['run_id']),a['metrics'],a['protected_files'])
        execute(cli+['audit','--id',core.PROJECT])
        assert all(core.digest(core.ROOT/name)==sha for name,sha in environment['source_hashes'].items())
        cases=list(ET.parse(out/'pytest.xml').getroot().iter('testcase'))
        failed=sum(c.find('failure') is not None or c.find('error') is not None for c in cases)
        skipped=sum(c.find('skipped') is not None for c in cases);assert not failed and not skipped
        core.write_json(out/'acceptance.json',{'created_utc':core.utc(),'status':'PASS','phase':args.phase,
            'scope':('Full tools/auv_evidence/tests regression' if parent else 'Existing generic/PCAP/bag CLI workflows and related tests')+'; original files and metrics preserved; no hardware or native other-platform acceptance',
            'environment':environment,'commands':commands,'assertions':assertions,'run_ids':[a['run_id'] for a in assertions],
            'passed':len(cases),'failed':failed,'skipped':skipped,'prior_protected_files':len(prior),
            'parent_workflows':str(parent) if parent else None,'parent_workflows_sha256':core.digest(parent/'acceptance.json') if parent else None,
            'elapsed_seconds':time.monotonic()-started,'physical_trials':0,'field_release_authorized':False})
        core.write_json(out/'job.terminal.json',{'status':'PASS','exit_code':0,'created_utc':core.utc()});core.seal(out,out)
        print(json.dumps({'output':str(out),'status':'PASS','passed':len(cases)}),flush=True)
    except BaseException as exc:
        core.write_json(out/'failure.json',{'created_utc':core.utc(),'status':'INTERRUPTED' if isinstance(exc,InterruptedError) else 'FAIL',
            'error':repr(exc),'commands':commands,'assertions':assertions})
        core.write_json(out/'job.terminal.json',{'status':'FAIL','created_utc':core.utc(),'error':repr(exc)});core.seal(out,out)
        raise


if __name__=='__main__':main()
