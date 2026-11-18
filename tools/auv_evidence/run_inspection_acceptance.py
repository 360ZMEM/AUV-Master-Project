#!/usr/bin/env python3
"""Same-session finite inspection trace, ten synthetic cases and full regression."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,inspection_route as ir


def main():
    out=core.data_root()/'inspection_acceptance'/core.uid('inspection-offline');out.mkdir(parents=True)
    environment=core.snapshot();core.write_json(out/'environment.json',environment);core.archive_sources(out/'source_snapshot',environment)
    print(str(out),flush=True)
    commands=[];checks=[];run_ids=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',
             PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]))
    core.write_json(out/'test_environment.json',{key:env[key] for key in ['PYTEST_DISABLE_PLUGIN_AUTOLOAD','MPLBACKEND','PYTHONPATH']})
    def execute(argv,expected=0):
        start=time.monotonic();p=subprocess.run(argv,cwd=core.ROOT,text=True,capture_output=True,env=env)
        n=len(commands);(out/f'{n:03}.stdout.log').write_text(p.stdout);(out/f'{n:03}.stderr.log').write_text(p.stderr)
        item={'argv':argv,'created_utc':core.utc(),'exit_code':p.returncode,'expected_exit':expected,
              'duration_s':time.monotonic()-start,'passed':p.returncode==expected}
        commands.append(item)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
        print(json.dumps({'step':n,'exit_code':p.returncode,'argv':argv[1:]}),flush=True)
        if p.returncode!=expected:
            core.write_json(out/'acceptance.json',{'status':'FAIL','commands':commands,'run_ids':run_ids,
                'scope':'inspection acceptance stopped on unexpected command result','field_release_authorized':False})
            core.seal(out,out);raise RuntimeError(p.stdout[-2000:]+p.stderr[-2000:])
        return json.loads(p.stdout) if argv[:2]==cli and p.stdout.strip() else p
    audit=[]
    for relative in [*ir.SOURCES.values(),'brain_linux/src/auv_control/auv_decision_ros/cable_tracking_node.py',
                     'brain_linux/src/auv_control/auv_decision_ros/cable_mission_autostart_node.py',
                     'tools/dlt1278_cable_report.py','tools/extract_cable_tracking_jsonl.py']:
        source=core.ROOT/relative;dest=out/'existing_source_audit'/relative
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(source.read_bytes())
        audit.append({'path':relative,'sha256':core.digest(source),'frozen_sha256':core.digest(dest)})
    core.write_json(out/'existing_source_audit.json',{'sources':audit,'scope':'pure detector/state/correction reused; ROS/report sources inspected only, not executed; numeric trace is not full perception or transport evidence'})
    execute(cli+['prepare','--id','AE-S6-03','--mode','offline'])
    for scenario in [s for s in ir.SCENARIOS if s!='default']+['default']:
        rid=execute(cli+['fixture','--id','AE-S6-03','--scenario',scenario,'--seed','42'])['run_id']
        run_ids.append(rid);run=core.find_run(rid)
        protected={str(p):core.digest(p) for p in run.rglob('*') if p.is_file() and
                   (p.parts[len(run.parts)] in {'raw','config_snapshot'} or p.name in {'events.jsonl','manifest.initial.yaml','manifest.final.yaml'})}
        if scenario=='mixed_session':
            execute(cli+['analyze','--run',rid]);execute(cli+['plot','--run',rid,'--figure','AE-S6-03-F01'],2)
            execute(cli+['report','--run',rid,'--audience','both'])
        else:execute(cli+['run','--run',rid])
        derived=core.latest(run,'derived','analysis_manifest.json');quality=core.read_json(derived/'quality.json');m=core.read_json(derived/'metrics.json')
        ok=not core.verify(run);value=lambda i:m[f'AE-S6-03-M{i:02}']['value']
        if scenario=='mixed_session':ok &= quality['status']=='FAIL' and m=={} and not list((run/'figures').glob('r*/*.png'))
        else:
            ok &= quality['status']=='PASS' and value(11) is None
            ok &= value(7)==(1 if scenario=='default' else 0)
            ok &= m['AE-S6-03-M04']['denominator']==96 and m['AE-S6-03-M08']['denominator']==960
            if scenario=='default':ok &= abs(value(4)-.07739269502516286)<1e-12 and value(5)==value(6)==value(8)==value(9)==1
            if scenario=='missing_core_sample':ok &= value(4) is None and value(5)==94/96 and value(9)==119/120
            if scenario=='no_reference':ok &= value(4) is None and value(6) is None and value(8)==1
            for figure in ('AE-S6-03-F01','AE-S6-03-F02'):
                path=sorted((run/'figures').glob('r*/'+figure+'.json'))[-1];side=core.read_json(path)
                ok &= not side['render_check']['text_outside_canvas']
                ok &= side['selection_and_exclusions']['recipe_sha256']==core.digest(Path(ir.__file__))
        preservation={path:core.digest(path)==sha for path,sha in protected.items()};ok &= all(preservation.values())
        item={'scenario':scenario,'run_id':rid,'passed':bool(ok),'quality':quality,'metrics':m,
              'preservation':preservation,'physical_validation':'NOT_RUN'}
        checks.append(item);core.write_json(out/(scenario+'.assertions.json'),item)
        if not ok:raise RuntimeError('scientific assertions failed; original run retained: '+rid)
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests','--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit','--id',core.PROJECT])
    result={'status':'PASS' if all(x['passed'] for x in commands+checks) else 'FAIL',
            'created_utc':core.utc(),'commands':commands,'run_ids':run_ids,
            'scope':'ten SYNTHETIC same-session finite straight-route trace workflows and full tools/auv_evidence/tests; not root tests, full perception, ROS/transport, physical motion or vehicle mission validation',
            'independent_physical_trials':0,'physical_validation':'NOT_RUN','field_release_authorized':False}
    core.write_json(out/'acceptance.json',result);core.seal(out,out)
    print(json.dumps({'output':str(out),'status':result['status']}),flush=True)
    return 0 if result['status']=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
