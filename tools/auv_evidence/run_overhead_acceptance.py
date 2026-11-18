#!/usr/bin/env python3
"""Four analytic cases and bounded real host recorder/Agg measurement, file-only."""
from __future__ import annotations
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,overhead


def main():
    out=core.data_root()/'overhead_acceptance'/core.uid('overhead-offline');out.mkdir(parents=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    commands=[];run_ids=[];checks=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    def execute(argv):
        start=time.monotonic();p=subprocess.run(argv,cwd=core.ROOT,text=True,capture_output=True,
            env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg'))
        n=len(commands);(out/f'{n:03d}.stdout.log').write_text(p.stdout);(out/f'{n:03d}.stderr.log').write_text(p.stderr)
        item={'argv':argv,'exit_code':p.returncode,'created_utc':core.utc(),'duration_s':time.monotonic()-start,'passed':p.returncode==0};commands.append(item)
        with (out/'commands.jsonl').open('a') as stream:stream.write(json.dumps(item)+'\n')
        print(json.dumps({'step':n,'exit_code':p.returncode,'command':argv[1:]}),flush=True)
        if p.returncode:
            core.write_json(out/'acceptance.json',{'status':'FAIL','commands':commands,'run_ids':run_ids,'scope':'unexpected command failure; no target acceptance'})
            core.seal(out,out);raise RuntimeError(p.stderr[-2000:])
        return json.loads(p.stdout) if argv[:2]==cli else p
    execute(cli+['prepare','--id','AE-S3-05','--mode','offline'])
    for scenario in (*overhead.SCENARIOS,'host_measured'):
        result=execute(cli+['benchmark-recorder']) if scenario=='host_measured' else execute(cli+['fixture','--id','AE-S3-05','--scenario',scenario,'--seed','42'])
        rid=result['run_id'];run_ids.append(rid);run=core.find_run(rid)
        protected={str(p):core.digest(p) for p in [*list((run/'raw').rglob('*')),*list((run/'config_snapshot').rglob('*')),run/'events.jsonl',run/'manifest.initial.yaml',run/'manifest.final.yaml'] if p.is_file()}
        execute(cli+['run','--run',rid])
        analysis=core.latest(run,'derived','analysis_manifest.json');metrics=core.read_json(analysis/'metrics.json')
        m=lambda n:metrics['AE-S3-05-'+n]['value']
        passed=not core.verify(run)
        if scenario=='default':passed &= m('M01')==1 and m('M02')==7 and m('M04')==.5 and m('M10')==1
        if scenario=='missing_arm':passed &= m('M09')==.25 and m('M10')==.75
        if scenario=='record_loss':passed &= m('M09')==1/16
        if scenario=='unverified_observer':passed &= all(m('M'+str(i).zfill(2)) is None for i in range(1,9))
        if scenario=='host_measured':
            arms=core.read_json(run/'raw/arm_capture.json');raw=core.read_records(run/'raw/records.jsonl')
            passed &= len(raw)==360 and len(arms)==18 and len({a['workload_output_sha256'] for a in arms})==1
            passed &= m('M09')==0 and m('M10')==1
            passed &= core.read_json(run/'manifest.initial.yaml')['source_kind']=='REAL'
            passed &= all(r['source_kind']=='SYNTHETIC' for r in core.read_records(run/'raw/workload.jsonl'))
        table=core.read_records(analysis/'AE-S3-05-T01.csv')
        passed &= len(table)==3 and all('selected_for_target' in row for row in table)
        sidecar=sorted((run/'figures').glob('r*/AE-S3-05-F01.json'))[-1];meta=core.read_json(sidecar)
        passed &= not meta['render_check']['text_outside_canvas']
        preservation={p:core.digest(p)==h for p,h in protected.items()};passed &= all(preservation.values())
        item={'scenario':scenario,'run_id':rid,'passed':bool(passed),'metrics':metrics,
              'figure':str(sidecar),'png':str(sidecar.with_suffix('.png')),'preservation':preservation}
        checks.append(item);core.write_json(out/(scenario+'.assertions.json'),item)
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests','--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit','--id',core.PROJECT])
    status='PASS' if all(c['passed'] for c in commands+checks) and len(checks)==5 else 'FAIL'
    core.write_json(out/'acceptance.json',{'status':status,'commands':commands,'run_ids':run_ids,
        'scope':'four synthetic timing cases; one REAL local-host recorder/Agg benchmark on separate SYNTHETIC input; full current evidence package tests',
        'target_validation':'NOT_RUN / HANDOFF','vehicle_physical_validation':'NOT_RUN','field_release_authorized':False})
    core.seal(out,out);print(json.dumps({'output':str(out),'status':status}))
    return 0 if status=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
