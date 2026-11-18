#!/usr/bin/env python3
"""Six actual AE-S1-02 file-only workflows and bounded regression evidence."""
from __future__ import annotations

import json
import argparse
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,pipeline,actuator_step as step


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reuse-acceptance',type=Path,help='reuse six sealed SYNTHETIC fixture raws from an earlier step acceptance')
    args=parser.parse_args()
    out=core.data_root()/'step_acceptance'/core.uid('step-offline')
    out.mkdir(parents=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    commands=[];run_ids=[];checks=[]
    cli=[sys.executable,'tools/auv_evidence/ae.py']
    def execute(argv,expected=0):
        start=time.monotonic()
        p=subprocess.run(argv,cwd=core.ROOT,env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg'),text=True,capture_output=True)
        n=len(commands);(out/f'{n:03d}.stdout.log').write_text(p.stdout);(out/f'{n:03d}.stderr.log').write_text(p.stderr)
        item={'argv':argv,'created_utc':core.utc(),'exit_code':p.returncode,'expected_exit':expected,
              'duration_s':time.monotonic()-start,'passed':p.returncode==expected}
        commands.append(item)
        with (out/'commands.jsonl').open('a') as stream:stream.write(json.dumps(item)+'\n')
        print(json.dumps({'step':n,'exit_code':p.returncode,'command':argv[1:]}),flush=True)
        if p.returncode!=expected:
            core.write_json(out/'acceptance.json',{'status':'FAIL','commands':commands,'run_ids':run_ids,
                'scope':'step acceptance stopped on unexpected command result','physical_validation':'NOT_RUN','field_release_authorized':False})
            core.seal(out,out)
            raise RuntimeError(p.stderr[-2000:])
        return json.loads(p.stdout) if argv[:2]==cli and p.returncode==0 else p
    audited=[]
    for relative in ('tools/actuator_polarity_recorder.py','brain_linux/src/auv_controller/auv_controller/mappers.py'):
        source=core.ROOT/relative;dest=out/'existing_source_audit'/relative
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(source.read_bytes())
        audited.append({'path':relative,'sha256':core.digest(source),'frozen_sha256':core.digest(dest)})
    core.write_json(out/'existing_source_audit.json',{'sources':audited,'finding':'polarity CSV contains wall time/uplink only, no synchronized command or verified independent clock; thrust_to_rpm is a configured mapper, not measured calibration; no live tool executed'})
    execute(cli+['prepare','--id','AE-S1-02','--mode','offline'])
    reused={}
    if args.reuse_acceptance:
        previous=core.read_json(args.reuse_acceptance/'acceptance.json')
        for rid in previous['run_ids']:
            run=core.find_run(rid);manifest=core.read_json(run/'manifest.initial.yaml')
            config=core.read_json(run/'config_snapshot/config.json')
            if manifest['experiment_id']!='AE-S1-02' or manifest['source_kind']!='SYNTHETIC' or manifest['run_mode']!='fixture' or core.verify(run):
                raise ValueError('reuse requires intact synthetic step fixture raws')
            if config['scenario'] in reused:raise ValueError('duplicate scenario in reuse acceptance')
            reused[config['scenario']]=rid
        if set(reused)!=set(step.SCENARIOS):raise ValueError('reuse acceptance must contain every declared step scenario')
    scenarios=[s for s in step.SCENARIOS if s!='default']+['default']
    for scenario in scenarios:
        rid=reused[scenario] if reused else execute(cli+['fixture','--id','AE-S1-02','--scenario',scenario,'--seed','42'])['run_id']
        run_ids.append(rid)
        run=core.find_run(rid)
        protected={str(p):core.digest(p) for p in [*list((run/'raw').rglob('*')),*list((run/'config_snapshot').rglob('*')),run/'events.jsonl',run/'manifest.initial.yaml',run/'manifest.final.yaml'] if p.is_file()}
        execute(cli+['run','--run',rid])
        analysis=core.latest(run,'derived','analysis_manifest.json')
        results=core.read_json(analysis/'trial_results.json')
        metrics=core.read_json(analysis/'metrics.json')
        m=lambda n:metrics['AE-S1-02-'+n]['value']
        s=next(s for s in results if s['trial_id']=='cmd+20_r1')
        passed=len(results)==26 and m('M01')==1 and not core.verify(run)
        if scenario=='default':
            passed &= abs(s['delay10_s']-.3)<1e-10 and abs(s['rise10_90_s']-1.1)<1e-10 and abs(s['settling_s']-2.2)<1e-10
            passed &= m('M05')==6 and m('M06')==6 and m('M08')==1
        elif scenario=='missing_trial':
            passed &= abs(m('M08')-25/26)<1e-12 and len(metrics['AE-S1-02-M07']['excluded_pairs'])==1
        elif scenario=='no_plateau':
            passed &= 'NO_STABLE_PLATEAU' in s['reasons'] and abs(m('M08')-10/26)<1e-12
        else:
            passed &= all(m('M'+str(i).zfill(2)) is None for i in range(2,8)) and m('M08')==0
        figures=[]
        for figure in ('AE-S1-02-F01','AE-S1-02-F02'):
            path=sorted((run/'figures').glob('r*/'+figure+'.json'))[-1];sidecar=core.read_json(path)
            passed &= sidecar['selection_and_exclusions']['recipe_sha256']==core.digest(Path(step.__file__))
            passed &= 'environment' in sidecar and not sidecar['render_check']['text_outside_canvas']
            passed &= sidecar['units']['feedback']==('A' if scenario=='current_only' else 'rpm')
            figures.append({'figure':figure,'sidecar':str(path),'png':str(path.with_suffix('.png')),'clipped':sidecar['render_check']['text_outside_canvas']})
        preserved={p:core.digest(p)==h for p,h in protected.items()}
        passed &= all(preserved.values())
        checks.append({'scenario':scenario,'run_id':rid,'planned_trials':len(results),'eligible_fraction':m('M08'),
                       'representative':s,'metrics':metrics,'figures':figures,'preservation':preserved,'passed':bool(passed)})
        core.write_json(out/(scenario+'.assertions.json'),checks[-1])
    # Verify the shared figure writer with an existing non-step recipe as well.
    health_runs=[r for r in pipeline.runs() if r.name.startswith('AE-S1-04__')
                 and core.read_json(r/'manifest.initial.yaml')['run_mode']=='fixture'
                 and core.read_json(r/'config_snapshot/config.json').get('scenario')=='default'
                 and (r/'manifest.final.yaml').is_file() and core.read_json(r/'manifest.final.yaml')['status']=='COMPLETE']
    if health_runs:
        execute(cli+['plot','--run',health_runs[-1].name,'--figure','AE-S1-04-F01'])
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_actuator_step.py',
             'tools/auv_evidence/tests/test_stages.py','tools/auv_evidence/tests/test_csv_input.py',
             'tools/auv_evidence/tests/test_health.py','tools/auv_evidence/tests/test_offline.py',
             'tools/auv_evidence/tests/test_ledger.py','tools/auv_evidence/tests/test_rendering.py',
             '-k','not test_stage_contract_and_actual_analyze','--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit','--id',core.PROJECT])
    status='PASS' if all(c['passed'] for c in commands+checks) and len(checks)==len(step.SCENARIOS) else 'FAIL'
    core.write_json(out/'acceptance.json',{'status':status,'commands':commands,'run_ids':run_ids,
         'scope':'six synthetic AE-S1-02 step/deadzone/saturation/missing-clock/feedback/plateau/attempt workflows, targeted existing stage and CSV/health/ledger/render regression',
         'reused_acceptance':str(args.reuse_acceptance) if args.reuse_acceptance else None,
         'source_kind':'SYNTHETIC','physical_validation':'NOT_RUN','independent_physical_trials':0,'field_release_authorized':False})
    core.seal(out,out);print(json.dumps({'output':str(out),'status':status}))
    return 0 if status=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
