#!/usr/bin/env python3
"""Source-frozen local process workflows and immutable-run regression reuse."""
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
from tools.auv_evidence import core


def verify_seal(base):
    for line in (base/'checksums.sha256').read_text(encoding='utf-8').splitlines():
        sha,name=line.split('  ',1)
        p=(base/name).resolve()
        if not p.is_relative_to(base) or not p.is_file() or core.digest(p)!=sha:
            raise ValueError('acceptance original changed: '+name)


def assert_run(run,scenario,protected):
    assert not core.verify(run)
    assert all(core.digest(Path(p))==sha for p,sha in protected.items())
    m=core.read_json(run/'manifest.initial.yaml')
    assert m['source_kind']=='SYNTHETIC' and not m['field_release_authorized']
    d=core.latest(run,'derived','analysis_manifest.json')
    rows=core.read_records(d/'normalized.jsonl');metrics=core.read_json(d/'metrics.json')
    assert len(rows)=={'normal':3,'invalid':6,'nonzero':1,'ignore-term':3}[scenario]
    assert metrics['AE-S3-04-M01']['value']==(40 if scenario=='nonzero' else 42)
    assert metrics['AE-S3-04-M02']['value'] is None and metrics['AE-S3-04-M03']['value'] is None
    assert core.read_json(d/'analysis_manifest.json')['analysis_status']=='PARTIAL'
    assert all(r['source_stamp_ns'] is None and r['source_seq'] is None for r in rows)
    result=core.read_json(run/'raw/capture_result.json')
    assert result['cleanup']['direct_child_reaped'] and result['target_validation']=='NOT_RUN'
    assert result['cleanup']['returncode']=={'normal':0,'invalid':0,'nonzero':7,'ignore-term':-9}[scenario]
    for fid in ('AE-S3-04-F01','AE-S3-04-F02'):
        p=sorted((run/'figures').glob('r*/'+fid+'.json'))[-1]
        side=core.read_json(p)
        assert side['export_dpi']==600 and side['export_formats']==['pdf','png']
        assert not side['render_check']['text_outside_canvas']
        assert p.with_suffix('.png').is_file() and p.with_suffix('.pdf').is_file()
        assert (p.parent/'thesis_plot_style.py').is_file()
    report=core.latest(run,'reports','report_manifest.json')
    assert (report/'paper.md').exists() and (report/'defense.md').exists()
    return {'run_id':run.name,'scenario':scenario,'retained_lines':len(rows),'metrics':metrics,
            'protected_files':protected,'physical_trials':0,'field_release_authorized':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=['workflows','regression'],required=True)
    parser.add_argument('--reuse',type=Path)
    args=parser.parse_args()
    if (args.phase=='regression') != bool(args.reuse):
        parser.error('regression requires --reuse; workflows creates new originals')
    parent=args.reuse.resolve() if args.reuse else None
    old=None
    if parent:
        verify_seal(parent)
        old=core.read_json(parent/'acceptance.json')
        assert old['status']=='PASS' and old['phase']=='workflows'
    out=core.data_root()/'tegrastats_acceptance'/core.uid('tegrastats-'+args.phase)
    out.mkdir(parents=True)
    environment=core.snapshot()
    core.write_json(out/'environment.json',environment)
    core.archive_sources(out/'source_snapshot',environment)
    core.write_json(out/'job.started.json',{'pid':os.getpid(),'created_utc':core.utc(),'phase':args.phase})
    # Also protect all 18 prior route originals/configs/metrics, without rerunning them.
    previous=core.data_root()/'route_acceptance/route-workflows__20261108T141332817859Z__fe906cfc9187'
    legacy={}
    if previous.exists():
        verify_seal(previous)
        for p in previous.glob('*.assertions.json'):
            legacy.update(core.read_json(p)['protected_files'])
    core.write_json(out/'prior_protected.json',legacy)
    env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8',LANG='C.UTF-8',LC_ALL='C.UTF-8',
        PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',PYTHONUNBUFFERED='1',
        PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]))
    cli=[sys.executable,'-X','utf8',str(core.ROOT/'tools/auv_evidence/ae.py')]
    commands=[];assertions=[];started=time.monotonic()
    def execute(argv,expected=0):
        index=len(commands)
        e={'argv':argv,'expected_exit_code':expected,'started_utc':core.utc()}
        commands.append(e);core.write_json(out/f'{index:03}.started.json',e)
        with (out/f'{index:03}.stdout').open('wb') as stdout,(out/f'{index:03}.stderr').open('wb') as stderr:
            p=subprocess.Popen(argv,cwd=core.ROOT,env=env,stdout=stdout,stderr=stderr,start_new_session=True)
            e['pid']=p.pid;core.write_json(out/f'{index:03}.process.json',dict(e))
            try:
                e['exit_code']=p.wait()
            finally:
                if p.poll() is None:
                    p.terminate()
                    try:p.wait(timeout=10)
                    except subprocess.TimeoutExpired:p.kill();p.wait()
        e['finished_utc']=core.utc();core.write_json(out/f'{index:03}.terminal.json',e)
        print(json.dumps({'command':index,'exit_code':e['exit_code'],'expected':expected}),flush=True)
        assert e['exit_code']==expected,e
        return (out/f'{index:03}.stdout').read_text(encoding='utf-8')
    def stop(signum,frame):raise InterruptedError('driver observed signal '+str(signum))
    for sig in (signal.SIGINT,signal.SIGTERM):signal.signal(sig,stop)
    try:
        execute([sys.executable,'-X','utf8','-m','pip','check'])
        if parent:
            for a in old['assertions']:
                run=core.find_run(a['run_id'])
                assert_run(run,a['scenario'],a['protected_files'])
                execute(cli+['analyze','--run',run.name])
                actual=assert_run(run,a['scenario'],a['protected_files'])
                assert actual['metrics']==a['metrics']
                assertions.append(actual)
        else:
            for scenario in ('normal','invalid','nonzero','ignore-term'):
                text=execute(cli+['capture-tegrastats','--fixture',scenario,'--duration-seconds','2','--idle-seconds','.4'],
                             2 if scenario in {'nonzero','ignore-term'} else 0)
                run=core.find_run(json.loads(text)['run_id'])
                protected={str(p):core.digest(p) for p in run.rglob('*') if p.is_file()}
                execute(cli+['analyze','--run',run.name])
                first=core.latest(run,'derived','metrics.json')
                execute(cli+['analyze','--run',run.name])
                assert (first/'metrics.json').read_bytes()==(core.latest(run,'derived','metrics.json')/'metrics.json').read_bytes()
                for fid in ('AE-S3-04-F01','AE-S3-04-F02'):
                    execute(cli+['plot','--run',run.name,'--figure',fid])
                execute(cli+['report','--run',run.name])
                a=assert_run(run,scenario,protected);assertions.append(a)
                core.write_json(out/(scenario+'.assertions.json'),a)
            before={str(p.relative_to(core.data_root())) for p in core.data_root().glob('*/*/manifest.initial.yaml')}
            execute(cli+['capture-tegrastats','--profile',str(out/'unverified-target-profile.json')],2)
            execute(cli+['collect','--id','AE-S3-04','--live-passive'],2)
            assert before=={str(p.relative_to(core.data_root())) for p in core.data_root().glob('*/*/manifest.initial.yaml')}
        tests=[str(core.ROOT/'tools/auv_evidence/tests')]
        if not parent:
            tests=[str(core.ROOT/'tools/auv_evidence/tests'/p) for p in
                   ('test_tegrastats_capture.py','test_offline.py','test_stages.py','test_clocks.py','test_recorder.py','test_rendering.py')]
        execute([sys.executable,'-X','utf8','-m','pytest','-q',*tests,'--junitxml='+str(out/'pytest.xml')])
        for a in assertions:assert_run(core.find_run(a['run_id']),a['scenario'],a['protected_files'])
        assert all(Path(p).is_file() and core.digest(Path(p))==sha for p,sha in legacy.items())
        execute(cli+['audit','--id',core.PROJECT])
        assert all(core.digest(core.ROOT/p)==sha for p,sha in environment['source_hashes'].items())
        cases=list(ET.parse(out/'pytest.xml').getroot().iter('testcase'))
        failed=sum(x.find('failure') is not None or x.find('error') is not None for x in cases)
        skipped=sum(x.find('skipped') is not None for x in cases)
        assert not failed and not skipped
        core.write_json(out/'acceptance.json',{'created_utc':core.utc(),'status':'PASS','phase':args.phase,
            'scope':'fixed local process lifecycle and immutable receipt analysis; '+('full tools/auv_evidence/tests regression' if parent else 'related regression')+'; Linux only, target/native other platforms NOT_RUN',
            'commands':commands,'assertions':assertions,'passed':len(cases),'failed':failed,'skipped':skipped,
            'run_ids':[a['run_id'] for a in assertions],
            'environment':environment,'parent_workflows':str(parent) if parent else None,
            'parent_workflows_sha256':core.digest(parent/'acceptance.json') if parent else None,
            'prior_protected_files':len(legacy),'elapsed_seconds':time.monotonic()-started,
            'physical_trials':0,'field_release_authorized':False})
        core.write_json(out/'job.terminal.json',{'status':'PASS','exit_code':0,'created_utc':core.utc()})
        core.seal(out,out)
        print(json.dumps({'output':str(out),'status':'PASS','passed':len(cases)}),flush=True)
    except BaseException as exc:
        core.write_json(out/'failure.json',{'status':'INTERRUPTED' if isinstance(exc,InterruptedError) else 'FAIL',
            'error':repr(exc),'commands':commands,'assertions':assertions,'created_utc':core.utc()})
        core.write_json(out/'job.terminal.json',{'status':'FAIL','error':repr(exc),'created_utc':core.utc()})
        core.seal(out,out)
        raise


if __name__=='__main__':main()
