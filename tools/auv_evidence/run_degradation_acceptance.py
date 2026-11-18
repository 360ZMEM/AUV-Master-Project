#!/usr/bin/env python3
"""Run labelled synthetic full-v2 degradation cases and evidence-package tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,degradation as d


def main():
    out=core.data_root()/'degradation_acceptance'/core.uid('degradation-offline');out.mkdir(parents=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    print(str(out),flush=True)
    process_env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',
                     PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]))
    core.write_json(out/'test_environment.json',{k:process_env[k] for k in ['PYTEST_DISABLE_PLUGIN_AUTOLOAD','MPLBACKEND','PYTHONPATH']})
    commands=[];checks=[];run_ids=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    def execute(argv,expected=0):
        start=time.monotonic();p=subprocess.run(argv,cwd=core.ROOT,env=process_env,text=True,capture_output=True)
        n=len(commands);(out/f'{n:03}.stdout.log').write_text(p.stdout);(out/f'{n:03}.stderr.log').write_text(p.stderr)
        item=dict(argv=argv,created_utc=core.utc(),exit_code=p.returncode,expected_exit=expected,
                  duration_s=time.monotonic()-start,passed=p.returncode==expected);commands.append(item)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
        print({'step':n,'exit_code':p.returncode,'command':argv[1:]},flush=True)
        if p.returncode!=expected:raise RuntimeError(p.stdout[-3000:]+p.stderr[-3000:])
        return json.loads(p.stdout) if argv[:2]==cli and p.stdout.strip() else p
    try:
        execute(cli+['prepare','--id','AE-S6-04','--mode','offline'])
        for scenario in [s for s in d.SCENARIOS if s!='default']+['default']:
            rid=execute(cli+['fixture','--id','AE-S6-04','--scenario',scenario,'--seed','42'])['run_id']
            run_ids.append(rid);run=core.find_run(rid)
            protected={str(p):core.digest(p) for p in run.rglob('*') if p.is_file() and
                       (p.parts[len(run.parts)] in {'raw','config_snapshot'} or p.name in {'events.jsonl','manifest.initial.yaml','manifest.final.yaml'})}
            if scenario=='mixed_session':
                execute(cli+['analyze','--run',rid]);execute(cli+['plot','--run',rid,'--figure','AE-S6-04-F01'],2)
                execute(cli+['report','--run',rid,'--audience','both'])
            else:execute(cli+['run','--run',rid])
            rev=core.latest(run,'derived','analysis_manifest.json');q=core.read_json(rev/'quality.json');m=core.read_json(rev/'metrics.json')
            value=lambda i:m[f'AE-S6-04-M{i:02}']['value']
            ok=not core.verify(run)
            if scenario=='mixed_session':
                ok &= q['status']=='FAIL' and m=={} and not (rev/'AE-S6-04-T01.csv').exists() and not list((run/'figures').glob('r*/*.png'))
            else:
                ok &= q['status']=='PASS' and value(7) is None and m['AE-S6-04-M06']['denominator']==382
                summary=core.read_json(rev/'degradation_summary.json')
                ok &= len(summary['windows'])==5 and sum(w['planned'] for w in summary['windows'])==382
                ok &= m['AE-S6-04-M08']['denominator']==40 and m['AE-S6-04-M05']['denominator']==1
                if scenario=='default':ok &= value(2)==7/20 and abs(value(4)-32.8)<1e-9 and value(5)==1 and value(9)==13/20
                if scenario=='source_absent':ok &= value(1)==value(2)==0
                if scenario=='false_peak':ok &= value(1)==39/40 and value(2)==1
                if scenario=='multiple_sources':ok &= value(2)==0
                if scenario=='low_quality':ok &= value(2)==0 and value(9)==1
                if scenario in {'short_loss','background_change'}:ok &= value(2)==1 and value(4) is None and value(5) is None
                if scenario in {'unknown_labels','labels_from_estimate'}:ok &= all(value(i) is None for i in (1,2,3,4,5)) and value(8)==0
                if scenario=='missing_recovery_sample':ok &= value(4) is None and value(5) is None and value(6)==381/382
                if scenario=='no_recovery':ok &= value(4) is None and value(5) is None and value(2)==7/30
                side=core.read_json(sorted((run/'figures').glob('r*/AE-S6-04-F01.json'))[-1])
                ok &= not side['render_check']['text_outside_canvas']
                ok &= side['selection_and_exclusions']['recipe_sha256']==core.digest(Path(d.__file__))
            contract=core.read_json(run/'raw/degradation_source_contract.json')
            ok &= bool(contract['executed_sources']) and not contract['label_inputs_consumed']
            ok &= set(contract['executed_sources'])<=set(contract['sources'])
            preservation={name:core.digest(name)==sha for name,sha in protected.items()};ok &= all(preservation.values())
            item=dict(scenario=scenario,run_id=rid,passed=bool(ok),quality=q,metrics=m,preservation=preservation,physical_validation='NOT_RUN')
            checks.append(item);core.write_json(out/(scenario+'.assertions.json'),item)
            if not ok:raise RuntimeError('degradation scientific/lineage assertion failed: '+rid)
        execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests','--junitxml='+str(out/'pytest.xml')])
        execute(cli+['audit','--id',core.PROJECT])
        result=dict(status='PASS',created_utc=core.utc(),commands=commands,run_ids=run_ids,
                    scope='Twelve SYNTHETIC full original pure v2 API scripted-input workflows and full tools/auv_evidence/tests; negative algorithm results retained. Not root/ROS/transport/plant/device/field tests.',
                    independent_physical_trials=0,physical_validation='NOT_RUN',field_release_authorized=False)
    except Exception as exc:
        result=dict(status='FAIL',created_utc=core.utc(),commands=commands,run_ids=run_ids,
                    scope='degradation acceptance stopped; failed inputs/runs/logs preserved',error=repr(exc),field_release_authorized=False)
        core.write_json(out/'acceptance.json',result);core.seal(out,out);raise
    core.write_json(out/'acceptance.json',result);core.seal(out,out)
    print({'output':str(out),'status':result['status']},flush=True)
    return 0


if __name__=='__main__':raise SystemExit(main())
