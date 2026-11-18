#!/usr/bin/env python3
"""Durable S5-01 file-only workflows and source-frozen regression; no recapture on reuse."""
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
from tools.auv_evidence import core,pipeline,route_following as route

REJECTED={'polyline_bad_units','polyline_bad_geometry','polyline_bad_source_version'}


def verify_seal(base):
    for line in (base/'checksums.sha256').read_text(encoding='utf-8').splitlines():
        sha,name=line.split('  ',1);p=(base/name).resolve()
        if not p.is_relative_to(base) or not p.is_file() or core.digest(p)!=sha:raise ValueError('acceptance seal differs: '+name)


def assert_case(run,scenario,protected):
    errors=core.verify(run);analysis=core.latest(run,'derived','analysis_manifest.json')
    quality=core.read_json(analysis/'quality.json');metrics=core.read_json(analysis/'metrics.json')
    c=core.read_json(run/'config_snapshot/config.json');n=len(c['planned_samples'])
    v=lambda k:metrics['AE-S5-01-'+k]['value']
    if scenario in REJECTED:
        assert quality['status']=='FAIL' and not metrics
        assert not list((run/'figures').glob('r*/*.png'))
    else:
        assert quality['status']=='PASS' and len(core.read_records(analysis/'normalized.jsonl'))==n
        assert v('M01') is None and v('M11') is None
        assert metrics['AE-S5-01-M04']['denominator']==n
        if scenario in {'polyline_turns','polyline_crossing','polyline_revisit'}:assert v('M06')==1
        if scenario in {'polyline_gap','polyline_missing_point','polyline_reanchor','polyline_early_abort'}:assert v('M08')<1 and v('M04') is None
        if scenario in {'polyline_manual_intervention','polyline_backtrack','polyline_early_abort'}:assert v('M03') is False
        if scenario in {'polyline_unknown_clock','polyline_unknown_anchor'}:assert v('M06')==0
        if scenario in {'polyline_ambiguous_window','polyline_near_parallel'}:assert v('M04') is None
        for fid in ('AE-S5-01-F01','AE-S5-01-F02'):
            sidecar=sorted((run/'figures').glob('r*/'+fid+'.json'))[-1];s=core.read_json(sidecar)
            assert s['export_dpi']==600 and s['export_formats']==['pdf','png']
            assert not s['render_check']['text_outside_canvas']
            assert sidecar.with_suffix('.png').is_file() and sidecar.with_suffix('.pdf').is_file()
    assert all(core.digest(Path(p))==sha for p,sha in protected.items())
    assert not errors,errors
    report=core.latest(run,'reports','report_manifest.json');assert (report/'paper.md').exists() and (report/'defense.md').exists()
    assert 'Generator progress/segment annotations never enter projection' in (report/'paper.md').read_text(encoding='utf-8')
    return {'run_id':run.name,'scenario':scenario,'quality':quality['status'],'planned':n,'raw_records':len(core.read_records(run/'raw/records.jsonl')),
       'metrics':metrics,'protected_files':protected,'field_release_authorized':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--phase',choices=['workflows','regression'],required=True)
    parser.add_argument('--reuse',type=Path);parser.add_argument('--reuse-run',help='Existing near_parallel raw from the diagnostic probe, never regenerated')
    args=parser.parse_args()
    if args.phase=='regression' and (not args.reuse or args.reuse_run):parser.error('regression requires --reuse of completed workflows')
    if args.phase=='workflows' and args.reuse:parser.error('workflows uses new data except the explicitly bound probe')
    parent=args.reuse.resolve() if args.reuse else None
    if parent:
        verify_seal(parent);old=core.read_json(parent/'acceptance.json');assert old['status']=='PASS' and old['phase']=='workflows'
        pid=core.read_json(parent/'job.started.json')['pid']
        if Path('/proc',str(pid)).exists() and b'run_route_acceptance.py' in Path('/proc',str(pid),'cmdline').read_bytes():raise ValueError('original driver still live; poll that job')
    out=core.data_root()/'route_acceptance'/core.uid('route-'+args.phase);out.mkdir(parents=True)
    print(json.dumps({'output':str(out),'phase':args.phase,'status':'STARTED'}),flush=True)
    environment=core.snapshot();core.write_json(out/'environment.json',environment);core.archive_sources(out/'source_snapshot',environment)
    core.write_json(out/'job.started.json',{'created_utc':core.utc(),'pid':os.getpid(),'phase':args.phase})
    env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8',LANG='C.UTF-8',LC_ALL='C.UTF-8',
      PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',PYTHONUNBUFFERED='1',
      PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]))
    commands=[];runs=[];started=time.monotonic();cli=[sys.executable,'-X','utf8',str(core.ROOT/'tools/auv_evidence/ae.py')]
    def execute(argv,expected=0):
        index=len(commands);entry={'argv':argv,'expected_exit_code':expected,'started_utc':core.utc()};commands.append(entry)
        core.write_json(out/f'{index:03}.started.json',entry)
        with (out/f'{index:03}.stdout').open('wb') as stdout,(out/f'{index:03}.stderr').open('wb') as stderr:
            child=subprocess.Popen(argv,cwd=core.ROOT,env=env,stdout=stdout,stderr=stderr);entry['pid']=child.pid
            core.write_json(out/f'{index:03}.process.json',{'argv':argv,'pid':child.pid,'started_utc':entry['started_utc']})
            entry['exit_code']=child.wait()
        entry['finished_utc']=core.utc();core.write_json(out/f'{index:03}.terminal.json',entry)
        print(json.dumps({'command':index,'exit_code':entry['exit_code'],'expected':expected}),flush=True)
        assert entry['exit_code']==expected,entry
        if argv[:len(cli)]==cli and expected==0:return json.loads((out/f'{index:03}.stdout').read_text(encoding='utf-8'))
    def stopped(signum,frame):raise InterruptedError('driver observed signal '+str(signum))
    for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,stopped)
    try:
        execute([sys.executable,'-X','utf8','-m','pip','check'])
        if args.phase=='workflows':
            for scenario in route.SCENARIOS:
                if scenario=='polyline_near_parallel' and args.reuse_run:
                    run=core.find_run(args.reuse_run);c=core.read_json(run/'config_snapshot/config.json');assert c['scenario']==scenario and c['adapter']==route.ADAPTER
                else:run=core.find_run(execute(cli+['fixture','--id','AE-S5-01','--scenario',scenario,'--seed','42'])['run_id'])
                runs.append(run.name)
                protected={str(p):core.digest(p) for p in run.rglob('*') if p.is_file() and
                    ('raw' in p.relative_to(run).parts or 'config_snapshot' in p.relative_to(run).parts or p.parent==run)}
                execute(cli+['analyze','--run',run.name])
                for fid in ('AE-S5-01-F01','AE-S5-01-F02'):execute(cli+['plot','--run',run.name,'--figure',fid],2 if scenario in REJECTED else 0)
                execute(cli+['report','--run',run.name,'--audience','both'])
                core.write_json(out/(scenario+'.assertions.json'),assert_case(run,scenario,protected))
        else:
            runs=old['run_ids']
        tests=[str(core.ROOT/'tools/auv_evidence/tests')]
        if args.phase=='workflows':tests=[str(core.ROOT/'tools/auv_evidence/tests'/p) for p in ('test_route_following.py','test_stages.py','test_ledger.py','test_rendering.py','test_contract_edges.py')]
        execute([sys.executable,'-X','utf8','-m','pytest','-q',*tests,'--junitxml='+str(out/'pytest.xml')])
        for scenario,rid in zip(route.SCENARIOS,runs):
            source=parent if parent else out;previous=core.read_json(source/(scenario+'.assertions.json'))
            actual=assert_case(core.find_run(rid),scenario,previous['protected_files'])
            if parent:core.write_json(out/(scenario+'.assertions.json'),actual)
        execute(cli+['audit','--id',core.PROJECT])
        assert all(core.digest(core.ROOT/name)==sha for name,sha in environment['source_hashes'].items())
        cases=list(ET.parse(out/'pytest.xml').getroot().iter('testcase'));failed=sum(x.find('failure') is not None or x.find('error') is not None for x in cases);skipped=sum(x.find('skipped') is not None for x in cases)
        assert not failed and not skipped
        core.write_json(out/'acceptance.json',{'created_utc':core.utc(),'status':'PASS','phase':args.phase,'scope':'Directed-polyline file observation and '+('related regression' if args.phase=='workflows' else 'full tools/auv_evidence/tests regression')+' only; no guidance/controller/ROS/target/physical task validation',
          'commands':commands,'run_ids':runs,'parent_workflows':str(parent.relative_to(core.ROOT)) if parent else None,
          'parent_workflows_sha256':core.digest(parent/'acceptance.json') if parent else None,
          'environment':environment,'passed':len(cases),'failed':failed,'skipped':skipped,'elapsed_seconds':time.monotonic()-started,
          'physical_trials':0,'field_release_authorized':False})
        core.write_json(out/'job.terminal.json',{'created_utc':core.utc(),'status':'PASS','exit_code':0});core.seal(out,out)
        print(json.dumps({'output':str(out),'status':'PASS','passed':len(cases),'phase':args.phase}),flush=True)
    except BaseException as exc:
        core.write_json(out/'failure.json',{'created_utc':core.utc(),'status':'INTERRUPTED' if isinstance(exc,InterruptedError) else 'FAIL','error':repr(exc),'commands':commands,'run_ids':runs})
        core.write_json(out/'job.terminal.json',{'created_utc':core.utc(),'status':'FAIL','error':repr(exc)});raise


if __name__=='__main__':main()
