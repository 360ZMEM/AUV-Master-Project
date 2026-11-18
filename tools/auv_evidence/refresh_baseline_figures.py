#!/usr/bin/env python3
"""Append baseline outcome captions/model scope using intact original evidence."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,baseline as b


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--acceptance',type=Path,required=True);args=parser.parse_args()
    a=core.read_json(args.acceptance/'acceptance.json')
    if a['status']!='PASS':raise ValueError('passing original acceptance required')
    runs=[core.find_run(rid) for rid in a['run_ids']]
    if len(runs)!=9 or len(set(runs))!=9:raise ValueError('nine unique baseline variants required')
    scenarios=set()
    for r in runs:
        m=core.read_json(r/'manifest.initial.yaml');c=core.read_json(r/'config_snapshot/config.json')
        if m['experiment_id']!='AE-S5-02' or m['source_kind'] not in {'SYNTHETIC','SIMULATION'} or core.verify(r):
            raise ValueError('intact declared baseline source required')
        scenarios.add('existing_model' if c.get('adapter')=='bounded_existing_guidance_comparison' else c['scenario'])
    if scenarios!=set(b.SCENARIOS)|{'existing_model'}:raise ValueError('all original variants required')
    out=core.data_root()/'checks'/core.uid('baseline-final');out.mkdir(parents=True)
    e=core.snapshot();core.write_json(out/'environment.json',e);core.archive_sources(out/'source_snapshot',e)
    print(str(out),flush=True);commands=[];protected={};old_metrics={};metrics_by_run={}
    for r in runs:
        protected.update({str(p):core.digest(p) for p in [*list((r/'raw').rglob('*')),*list((r/'config_snapshot').rglob('*')),
                         r/'events.jsonl',r/'manifest.initial.yaml',r/'manifest.final.yaml'] if p.is_file()})
        p=core.latest(r,'derived','analysis_manifest.json')/'metrics.json';old_metrics[str(p)]=core.digest(p);metrics_by_run[r.name]=core.digest(p)
    cli=[sys.executable,'tools/auv_evidence/ae.py']
    test_argv=[sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_baseline.py',
        'tools/auv_evidence/tests/test_rendering.py','tools/auv_evidence/tests/test_ledger.py',
        'tools/auv_evidence/tests/test_overhead.py','tools/auv_evidence/tests/test_external_reference.py','--junitxml='+str(out/'pytest.xml')]
    def execute(argv):
        start=time.monotonic();p=subprocess.run(argv,cwd=core.ROOT,capture_output=True,text=True,
                    env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg'))
        n=len(commands);(out/f'{n:03}.stdout.log').write_text(p.stdout);(out/f'{n:03}.stderr.log').write_text(p.stderr)
        item={'argv':argv,'created_utc':core.utc(),'exit_code':p.returncode,'duration_s':time.monotonic()-start};commands.append(item)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
        print(json.dumps({'step':n,'exit_code':p.returncode,'command':argv[1:]}),flush=True)
        if p.returncode:raise RuntimeError(p.stdout[-1500:]+p.stderr[-1500:])
    try:
        execute(test_argv)
        for r in runs:
            c=core.read_json(r/'config_snapshot/config.json')
            if c.get('adapter')=='bounded_existing_guidance_comparison':execute(cli+['analyze','--run',r.name])
            if c.get('scenario')!='conflicting_duplicate':execute(cli+['plot','--run',r.name,'--figure','AE-S5-02-F01'])
            execute(cli+['report','--run',r.name,'--audience','both'])
            p=core.latest(r,'derived','analysis_manifest.json')/'metrics.json'
            if core.digest(p)!=metrics_by_run[r.name]:raise RuntimeError('metric bytes changed after source-scope classification')
        preservation={p:core.digest(p)==h for p,h in protected.items()};same_old_metrics={p:core.digest(p)==h for p,h in old_metrics.items()}
        if not all(preservation.values()) or not all(same_old_metrics.values()) or any(core.verify(r) for r in runs):
            raise RuntimeError('protected original bytes changed')
        figures=[]
        for r in runs:
            if core.read_json(r/'config_snapshot/config.json').get('scenario')=='conflicting_duplicate':continue
            p=sorted((r/'figures').glob('r*/AE-S5-02-F01.json'))[-1];s=core.read_json(p)
            if s['render_check']['text_outside_canvas']:raise RuntimeError('canvas text overflow')
            figures.append({'run_id':r.name,'png':str(p.with_suffix('.png')),'sidecar':str(p),'sha256':core.digest(p.with_suffix('.png'))})
        core.write_json(out/'preservation.json',{'raw_config_initial_final_events':preservation,'original_metric_files':same_old_metrics,'latest_metric_hashes_match_original_by_run':metrics_by_run})
        core.write_json(out/'figures.json',figures)
        core.write_json(out/'result.json',{'status':'PASS','exit_code':0,'created_utc':core.utc(),'argv':test_argv,'commands':commands,
            'run_ids':[r.name for r in runs],'protected_files':len(protected),'unchanged_original_metric_files':len(old_metrics),
            'scope':'final documented outcome/unknown counts, native counter negative guard, actual model-vs-fixture metadata and shared writer/ledger/render/overhead/reference regression; actual model reanalyzed only for source-scope metadata, no recapture and metric bytes unchanged'})
    except BaseException as e:
        core.write_json(out/'failure.json',{'created_utc':core.utc(),'exception':type(e).__name__,'reason':str(e),'commands':commands});core.seal(out,out);raise
    core.seal(out,out);print(json.dumps({'output':str(out),'status':'PASS'}),flush=True)


if __name__=='__main__':main()
