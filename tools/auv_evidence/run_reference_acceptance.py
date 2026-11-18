#!/usr/bin/env python3
"""Eight sealed AE-S4-03 synthetic workflows; no bag playback or hardware."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,external_reference as ref,pipeline


def main():
    # Like the existing acceptance supervisors, launch only fixed local CLI
    # and pytest argv below. Each ae.py child installs its own offline guard.
    # Installing that process-wide hook here would also forbid its Python child.
    out=core.data_root()/'reference_acceptance'/core.uid('reference-offline');out.mkdir(parents=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    cli=[sys.executable,'tools/auv_evidence/ae.py'];commands=[];run_ids=[];checks=[]
    print(str(out),flush=True)
    def execute(argv):
        start=time.monotonic()
        p=subprocess.run(argv,cwd=core.ROOT,text=True,capture_output=True,
                         env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg'))
        n=len(commands);(out/f'{n:03}.stdout.log').write_text(p.stdout);(out/f'{n:03}.stderr.log').write_text(p.stderr)
        item={'argv':argv,'created_utc':core.utc(),'exit_code':p.returncode,'expected_exit':0,
              'duration_s':time.monotonic()-start,'passed':p.returncode==0}
        commands.append(item)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
        print(json.dumps({'step':n,'exit_code':p.returncode,'command':argv[1:]}),flush=True)
        if p.returncode:
            core.write_json(out/'acceptance.json',{'status':'FAIL','commands':commands,'run_ids':run_ids,
                'scope':'reference acceptance stopped on unexpected command result','field_release_authorized':False})
            core.seal(out,out);raise RuntimeError(p.stdout[-1500:]+p.stderr[-1500:])
        return json.loads(p.stdout) if argv[:2]==cli else p
    audit=[]
    for relative in ('tools/offline_ekf_benchmark.py','common/sensor_extrinsics.py','tools/auv_evidence/metrics.py'):
        p=core.ROOT/relative;dest=out/'existing_source_audit'/relative
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
        audit.append({'path':relative,'sha256':core.digest(p),'frozen_sha256':core.digest(dest)})
    core.write_json(out/'existing_source_audit.json',{'sources':audit,
        'finding':'existing EKF truth topics are simulation/declared source, not proof of external independent apparatus; reuse scalar independent_rmse/wrapped_error_rad; reference planar transform requires separate provenance/calibration, no live tool executed'})
    execute(cli+['prepare','--id','AE-S4-03','--mode','offline'])
    for scenario in [s for s in ref.SCENARIOS if s!='default']+['default']:
        rid=execute(cli+['fixture','--id','AE-S4-03','--scenario',scenario,'--seed','42'])['run_id']
        run_ids.append(rid);run=core.find_run(rid)
        protected={str(p):core.digest(p) for p in [*list((run/'raw').rglob('*')),*list((run/'config_snapshot').rglob('*')),
                    run/'events.jsonl',run/'manifest.initial.yaml',run/'manifest.final.yaml'] if p.is_file()}
        execute(cli+['run','--run',rid])
        rev=core.latest(run,'derived','analysis_manifest.json')
        m=core.read_json(rev/'metrics.json');s=core.read_json(rev/'reference_summary.json')
        value=lambda n:m[f'AE-S4-03-M{n:02}']['value']
        expected={'default':(1.,1.),'reference_dropout':(4/7,2/6),'missing_navigation':(6/7,4/6)}.get(scenario,(0.,0.))
        ok=(abs(value(1)-expected[0])<1e-12 and abs(value(2)-expected[1])<1e-12
            and s['planned_samples']==7 and not core.verify(run)
            and core.read_json(rev/'quality.json')['status']=='PASS')
        if expected[0]:
            ok &= abs(value(3)-.5)<1e-12 and abs(value(4)-.02)<1e-12
            ok &= abs(value(6)-.1350000025)<1e-12 and abs(value(7)-.0150000005)<1e-12
        else:ok &= all(value(n) is None for n in range(3,8))
        figures=[]
        for figure in ('AE-S4-03-F01','AE-S4-03-F02'):
            path=sorted((run/'figures').glob('r*/'+figure+'.json'))[-1];side=core.read_json(path)
            ok &= not side['render_check']['text_outside_canvas']
            ok &= side['selection_and_exclusions']['recipe_sha256']==core.digest(Path(ref.__file__))
            figures.append({'png':str(path.with_suffix('.png')),'sidecar':str(path),'sha256':core.digest(path.with_suffix('.png'))})
        preservation={p:core.digest(p)==h for p,h in protected.items()};ok &= all(preservation.values())
        item={'scenario':scenario,'run_id':rid,'metrics':m,'summary':s,'figures':figures,'preservation':preservation,'passed':bool(ok)}
        checks.append(item);core.write_json(out/(scenario+'.assertions.json'),item)
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests','--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit','--id',core.PROJECT])
    ok=all(x['passed'] for x in commands+checks) and len(checks)==len(ref.SCENARIOS)
    core.write_json(out/'acceptance.json',{'status':'PASS' if ok else 'FAIL','commands':commands,'run_ids':run_ids,
        'scope':'eight synthetic planar independent-reference workflows and full current tools/auv_evidence/tests package; not physical/ROS/root-repository validation',
        'source_kind':'SYNTHETIC','physical_validation':'NOT_RUN','independent_physical_trials':0,'field_release_authorized':False})
    core.seal(out,out);print(json.dumps({'output':str(out),'status':'PASS' if ok else 'FAIL'}),flush=True)
    return 0 if ok else 2


if __name__=='__main__':raise SystemExit(main())
