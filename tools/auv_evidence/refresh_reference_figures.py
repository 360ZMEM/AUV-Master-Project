#!/usr/bin/env python3
"""Reuse eight intact reference fixture raws; append plots/reports without analysis."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,external_reference as ref


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--acceptance',type=Path,required=True)
    args=parser.parse_args()
    a=core.read_json(args.acceptance/'acceptance.json')
    if a['status']!='PASS':raise ValueError('reuse requires a passing reference acceptance')
    runs=[core.find_run(rid) for rid in a['run_ids']]
    if len(runs)!=len(ref.SCENARIOS) or len(set(runs))!=len(runs):raise ValueError('eight unique runs required')
    scenarios=set()
    for r in runs:
        m=core.read_json(r/'manifest.initial.yaml');c=core.read_json(r/'config_snapshot/config.json')
        if m['experiment_id']!='AE-S4-03' or m['source_kind']!='SYNTHETIC' or m['run_mode']!='fixture' or core.verify(r):
            raise ValueError('intact AE-S4-03 synthetic fixtures required')
        scenarios.add(c['scenario'])
    if scenarios!=set(ref.SCENARIOS):raise ValueError('all reference scenarios required')
    out=core.data_root()/'checks'/core.uid('reference-final');out.mkdir(parents=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    print(str(out),flush=True)
    commands=[];protected={};metrics={}
    for r in runs:
        protected.update({str(p):core.digest(p) for p in [*list((r/'raw').rglob('*')),*list((r/'config_snapshot').rglob('*')),
                         r/'events.jsonl',r/'manifest.initial.yaml',r/'manifest.final.yaml'] if p.is_file()})
        p=core.latest(r,'derived','analysis_manifest.json')/'metrics.json';metrics[str(p)]=core.digest(p)
    cli=[sys.executable,'tools/auv_evidence/ae.py']
    argv=[sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_external_reference.py',
          'tools/auv_evidence/tests/test_rendering.py','tools/auv_evidence/tests/test_ledger.py',
          'tools/auv_evidence/tests/test_overhead.py','--junitxml='+str(out/'pytest.xml')]
    def execute(command):
        start=time.monotonic();p=subprocess.run(command,cwd=core.ROOT,capture_output=True,text=True,
                   env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg'))
        n=len(commands);(out/f'{n:03}.stdout.log').write_text(p.stdout);(out/f'{n:03}.stderr.log').write_text(p.stderr)
        item={'argv':command,'exit_code':p.returncode,'created_utc':core.utc(),'duration_s':time.monotonic()-start}
        commands.append(item)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
        print(json.dumps({'step':n,'exit_code':p.returncode,'command':command[1:]}),flush=True)
        if p.returncode:raise RuntimeError(p.stdout[-2000:]+p.stderr[-2000:])
    try:
        execute(argv)
        for r in runs:
            for figure in ('AE-S4-03-F01','AE-S4-03-F02'):execute(cli+['plot','--run',r.name,'--figure',figure])
            execute(cli+['report','--run',r.name,'--audience','both'])
        preservation={p:core.digest(p)==h for p,h in protected.items()}
        same_metrics={p:core.digest(p)==h for p,h in metrics.items()}
        errors=[str(r) for r in runs if core.verify(r)]
        if not all(preservation.values()) or not all(same_metrics.values()) or errors:
            raise RuntimeError('protected original or metric bytes changed: '+str(errors))
        figures=[]
        for r in runs:
            for figure in ('AE-S4-03-F01','AE-S4-03-F02'):
                p=sorted((r/'figures').glob('r*/'+figure+'.json'))[-1]
                side=core.read_json(p)
                if side['render_check']['text_outside_canvas']:raise RuntimeError('text outside exported canvas')
                figures.append({'run_id':r.name,'figure':figure,'sidecar':str(p),'png':str(p.with_suffix('.png')),
                                'sha256':core.digest(p.with_suffix('.png'))})
        core.write_json(out/'preservation.json',{'raw_config_initial_final_events':preservation,'original_metrics':same_metrics})
        core.write_json(out/'figures.json',figures)
        core.write_json(out/'result.json',{'status':'PASS','exit_code':0,'created_utc':core.utc(),'argv':argv,'commands':commands,
            'run_ids':[r.name for r in runs],'scope':'final reference common time window, outside-data missing annotation, exact plot columns/derived units and shared renderer/overhead/ledger regression; no raw capture or metric recomputation',
            'protected_files':len(protected),'unchanged_metric_files':len(metrics),'field_release_authorized':False})
    except BaseException as e:
        core.write_json(out/'failure.json',{'created_utc':core.utc(),'exception':type(e).__name__,'reason':str(e),'commands':commands})
        core.seal(out,out);raise
    core.seal(out,out);print(json.dumps({'output':str(out),'status':'PASS'}),flush=True)


if __name__=='__main__':main()
