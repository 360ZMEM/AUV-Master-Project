#!/usr/bin/env python3
"""Frozen spatial workflows, preserved planar originals, and full offline reuse."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,spatial_reference as spatial
from tools.auv_evidence.run_tegrastats_acceptance import verify_seal


COUNTS={name:(0,0,0) for name in spatial.SCENARIOS}
COUNTS.update(spatial_default=(7,7,7),spatial_dropout=(4,4,4),spatial_missing_navigation=(6,6,6),
              spatial_missing_nav_attitude=(7,0,0),spatial_missing_nav_position=(0,7,7),
              spatial_vertical=(7,7,0),spatial_bad_covariance=(0,7,7))


def protect(run):
    return {str(p):core.digest(p) for p in run.rglob('*') if p.is_file()}


def unchanged(files):
    assert all(Path(p).is_file() and core.digest(p)==sha for p,sha in files.items())


def metrics(run):
    return core.read_json(core.latest(run,'derived','analysis_manifest.json')/'metrics.json')


def assert_spatial(run,scenario,protected):
    assert not core.verify(run);unchanged(protected)
    initial=core.read_json(run/'manifest.initial.yaml')
    assert initial['source_kind']=='SYNTHETIC' and initial['actuation_state']=='NONE' and initial['field_release_authorized'] is False
    config=core.read_json(run/'config_snapshot/config.json')
    assert config['adapter']==spatial.ADAPTER and config['scope']==spatial.SCOPE
    assert config['native_clock_binding_version']==1
    d=core.latest(run,'derived','analysis_manifest.json');m=metrics(run)
    rows=core.read_records(d/'normalized.jsonl');summary=core.read_json(d/'reference_summary.json')
    p,o,h=COUNTS[scenario]
    value=lambda n:m[f'AE-S4-03-M{n:02}']['value']
    assert len(rows)==7 and summary['planned_samples']==7
    assert (summary['eligible_samples'],summary['orientation_eligible_samples'],summary['heading_eligible_samples'])==(p,o,h)
    assert value(1)==p/7 and value(14)==o/7 and value(13)==h/7
    for key,count in ((2,p),(16,o),(15,h)):
        expected=(2/6 if scenario=='spatial_dropout' else 4/6 if scenario=='spatial_missing_navigation' else 1.) if count else 0.
        assert abs(value(key)-expected)<1e-12
    if p:
        for key,expected in ((3,.5),(8,math.sqrt(.29)),(9,.2),(10,math.sqrt(.29))):assert abs(value(key)-expected)<1e-12
        for r in rows:
            if r['eligible']:
                i=int(r['sample_id'])
                assert max(abs(a-b) for a,b in zip((r['reference_body_east'],r['reference_body_north'],r['reference_body_up']),(i,.5*i,-2.-.2*i)))<1e-12
    else:assert all(value(n) is None for n in (3,5,6,8,9,10))
    if o:assert abs(value(11)-.02)<1e-12
    else:assert value(11) is None and value(12) is None
    if h:assert abs(value(4)-.02)<1e-12 and value(7)>0
    else:assert value(4) is None and value(7) is None
    assert core.read_json(d/'quality.json')['status']=='PASS'
    raw_count=len(core.read_records(run/'raw/records.jsonl'))
    assert raw_count==(6 if scenario=='spatial_missing_navigation' else 7)
    for figure in ('AE-S4-03-F01','AE-S4-03-F02'):
        path=sorted(run.glob('figures/r*/'+figure+'.json'))[-1];side=core.read_json(path)
        assert side['export_formats']==['pdf','png'] and side['export_dpi']==600
        assert not side['render_check']['text_outside_canvas']
        assert side['selection_and_exclusions']['scope']==spatial.SCOPE
        for suffix in ('.pdf','.png'):assert path.with_suffix(suffix).is_file()
        assert (path.parent/'thesis_plot_style.py').is_file()
    report=core.latest(run,'reports','report_manifest.json')
    assert (report/'paper.md').is_file() and (report/'defense.md').is_file()
    assert 'Separate quantity counts:' in (report/'paper.md').read_text(encoding='utf-8')
    return {'scenario':scenario,'run_id':run.name,'metrics':m,'raw_records':raw_count,
            'protected_files':protected,'position_points':p,'orientation_points':o,'yaw_points':h,
            'physical_trials':0,'field_release_authorized':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=('workflows','regression'),required=True)
    parser.add_argument('--reuse',type=Path)
    args=parser.parse_args()
    if (args.phase=='regression') != bool(args.reuse):parser.error('regression requires --reuse; workflows creates new originals')
    parent=args.reuse.resolve() if args.reuse else None;old=None
    if parent:
        verify_seal(parent);old=core.read_json(parent/'acceptance.json')
        assert old['status']=='PASS' and old['phase']=='workflows'
    out=core.data_root()/'spatial_reference_acceptance'/core.uid('spatial-reference-'+args.phase);out.mkdir(parents=True)
    environment=core.snapshot();core.write_json(out/'environment.json',environment);core.archive_sources(out/'source_snapshot',environment)
    core.write_json(out/'job.started.json',{'created_utc':core.utc(),'pid':os.getpid(),'phase':args.phase})
    print(str(out),flush=True)
    env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8',LANG='C.UTF-8',LC_ALL='C.UTF-8',PYTHONUNBUFFERED='1',
             PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',PYTHONPATH=os.pathsep.join((str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge'))))
    cli=[sys.executable,'-X','utf8',str(core.ROOT/'tools/auv_evidence/ae.py')]
    commands=[];assertions=[];compatibility=[];started=time.monotonic()
    def execute(argv):
        i=len(commands);e={'argv':list(map(str,argv)),'expected_exit_code':0,'started_utc':core.utc()};commands.append(e)
        core.write_json(out/f'{i:03}.started.json',e)
        with (out/f'{i:03}.stdout').open('wb') as stdout,(out/f'{i:03}.stderr').open('wb') as stderr:
            p=subprocess.Popen(e['argv'],cwd=core.ROOT,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
            e['pid']=p.pid;core.write_json(out/f'{i:03}.process.json',dict(e))
            try:e['exit_code']=p.wait()
            finally:
                if p.poll() is None:
                    try:os.killpg(p.pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                    try:p.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        try:os.killpg(p.pid,signal.SIGKILL)
                        except ProcessLookupError:pass
                        p.wait()
        e['finished_utc']=core.utc();core.write_json(out/f'{i:03}.terminal.json',e)
        print(json.dumps({'command':i,'exit_code':e['exit_code']}),flush=True)
        assert e['exit_code']==0,e
        return (out/f'{i:03}.stdout').read_text(encoding='utf-8')
    def stop(signum,frame):raise InterruptedError('driver observed signal '+str(signum))
    for sig in (signal.SIGINT,signal.SIGTERM):signal.signal(sig,stop)
    prior={};legacy=[];diagnostics=[]
    if parent:
        prior=core.read_json(parent/'prior_reference_protected.json')
        diagnostics=list(old.get('preexisting_spatial_diagnostics',[]))
        for a in old['compatibility_assertions']:
            legacy.append((core.find_run(a['run_id']),a['metrics'],a['protected_files']))
    else:
        for run in sorted((core.data_root()/'synthetic').glob('AE-S4-03__*')):
            assert not core.verify(run)
            frozen=protect(run);prior.update(frozen)
            if core.read_json(run/'config_snapshot/config.json').get('adapter')==spatial.ADAPTER:
                diagnostics.append({'run_id':run.name,'scope':'Pre-existing spatial original preserved; not reinterpreted as current-schema acceptance'})
            else:legacy.append((run,metrics(run),frozen))
    core.write_json(out/'prior_reference_protected.json',prior)
    interruptions=old.get('prior_interruption_observations',[]) if old else [
        {'path':str(p),'sha256':core.digest(p)} for p in (core.data_root()/'checks').glob('spatial-clock-interruption__*/observation.json')]
    assert all(core.digest(Path(a['path']))==a['sha256'] for a in interruptions)
    try:
        execute([sys.executable,'-X','utf8','-m','pip','check'])
        for run,expected,protected in legacy:
            unchanged(protected);execute(cli+['analyze','--run',run.name]);assert metrics(run)==expected
            assert not core.verify(run);unchanged(protected)
            a={'run_id':run.name,'metrics':expected,'protected_files':protect(run)};compatibility.append(a)
            core.write_json(out/(run.name+'.compatibility.json'),a)
        if parent:
            for a in old['assertions']:
                run=core.find_run(a['run_id']);assert_spatial(run,a['scenario'],a['protected_files'])
                execute(cli+['analyze','--run',run.name])
                actual=assert_spatial(run,a['scenario'],a['protected_files']);assert actual['metrics']==a['metrics']
                assertions.append(actual)
        else:
            for scenario in [s for s in spatial.SCENARIOS if s!='spatial_default']+['spatial_default']:
                created=json.loads(execute(cli+['fixture','--id','AE-S4-03','--scenario',scenario,'--seed','42']))
                run=core.find_run(created['run_id']);protected=protect(run)
                execute(cli+['analyze','--run',run.name]);before=metrics(run)
                execute(cli+['run','--run',run.name]);assert metrics(run)==before
                a=assert_spatial(run,scenario,protected);assertions.append(a)
                core.write_json(out/(scenario+'.assertions.json'),a)
        tests=[str(core.ROOT/'tools/auv_evidence/tests')]
        if not parent:tests=[str(core.ROOT/'tools/auv_evidence/tests'/name) for name in ('test_spatial_reference.py','test_external_reference.py','test_clocks.py','test_media.py','test_video.py','test_ledger.py','test_rendering.py','test_offline.py')]
        execute([sys.executable,'-X','utf8','-m','pytest','-q',*tests,'--junitxml='+str(out/'pytest.xml')])
        for a in assertions:assert_spatial(core.find_run(a['run_id']),a['scenario'],a['protected_files'])
        unchanged(prior)
        for a in compatibility:unchanged(a['protected_files'])
        execute(cli+['audit','--id',core.PROJECT])
        assert all(core.digest(core.ROOT/name)==sha for name,sha in environment['source_hashes'].items())
        cases=list(ET.parse(out/'pytest.xml').getroot().iter('testcase'))
        failed=sum(c.find('failure') is not None or c.find('error') is not None for c in cases)
        skipped=sum(c.find('skipped') is not None for c in cases);assert not failed and not skipped
        core.write_json(out/'acceptance.json',{'created_utc':core.utc(),'status':'PASS','phase':args.phase,
            'scope':('Full tools/auv_evidence/tests regression with genuine reuse' if parent else 'All fourteen spatial fixture CLI workflows and related regression')+'; eight existing planar runs reused when present; file-only SYNTHETIC, no hardware/native other-platform acceptance',
            'environment':environment,'commands':commands,'assertions':assertions,'compatibility_assertions':compatibility,
            'run_ids':[a['run_id'] for a in assertions],'passed':len(cases),'failed':failed,'skipped':skipped,
            'parent_workflows':str(parent) if parent else None,'parent_workflows_sha256':core.digest(parent/'acceptance.json') if parent else None,
            'prior_interruption_observations':interruptions,'preexisting_spatial_diagnostics':diagnostics,
            'prior_reference_protected_files':len(prior),'elapsed_seconds':time.monotonic()-started,'physical_trials':0,'field_release_authorized':False})
        core.write_json(out/'job.terminal.json',{'status':'PASS','exit_code':0,'created_utc':core.utc()});core.seal(out,out)
        print(json.dumps({'output':str(out),'status':'PASS','passed':len(cases)}),flush=True)
    except BaseException as exc:
        core.write_json(out/'failure.json',{'created_utc':core.utc(),'status':'INTERRUPTED' if isinstance(exc,InterruptedError) else 'FAIL',
            'error':repr(exc),'commands':commands,'assertions':assertions,'compatibility_assertions':compatibility})
        core.write_json(out/'job.terminal.json',{'status':'FAIL','error':repr(exc),'created_utc':core.utc()});core.seal(out,out)
        raise


if __name__=='__main__':main()
