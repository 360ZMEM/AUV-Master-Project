#!/usr/bin/env python3
"""AE-S1-04 actual six-case offline evidence workflow, never a hardware load."""
from __future__ import annotations
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core, health


def main():
    out=core.data_root()/'health_acceptance'/core.uid('health-offline')
    out.mkdir(parents=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    commands=[];run_ids=[];checks=[]
    cli=[sys.executable,'tools/auv_evidence/ae.py']
    def execute(argv):
        start=time.monotonic()
        p=subprocess.run(argv,cwd=core.ROOT,env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg'),text=True,capture_output=True)
        n=len(commands);(out/f'{n:03d}.stdout.log').write_text(p.stdout);(out/f'{n:03d}.stderr.log').write_text(p.stderr)
        item={'argv':argv,'created_utc':core.utc(),'duration_s':time.monotonic()-start,'exit_code':p.returncode,
              'passed':p.returncode==0,'stdout':f'{n:03d}.stdout.log','stderr':f'{n:03d}.stderr.log'}
        commands.append(item)
        with (out/'commands.jsonl').open('a') as stream:stream.write(json.dumps(item)+'\n')
        print(json.dumps({'step':n,'exit_code':p.returncode,'command':argv[1:]}),flush=True)
        if p.returncode:print(p.stderr[-1500:],flush=True)
        return p
    execute(cli+['prepare','--id','AE-S1-04','--mode','offline'])
    figures={'default':['F01','F02'], 'missing_temperature':['F02'], 'reverse_current':['F01'],
             'sparse_sampling':['F01'], 'unknown_current_sign':['F01'], 'missing_baseline':['F02']}
    for scenario in health.SCENARIOS:
        p=execute(cli+['fixture','--id','AE-S1-04','--scenario',scenario,'--seed','42'])
        if p.returncode:continue
        rid=json.loads(p.stdout)['run_id'];run_ids.append(rid)
        analyzed=execute(cli+['analyze','--run',rid])
        if analyzed.returncode:continue
        for suffix in figures[scenario]:
            execute(cli+['plot','--run',rid,'--figure','AE-S1-04-'+suffix])
        execute(cli+['report','--run',rid,'--audience','both'])
        run=core.find_run(rid);metrics=core.read_json(core.latest(run,'derived','metrics.json')/'metrics.json')
        m=lambda n:metrics['AE-S1-04-'+n]['value']
        expected={'default':294/3600, 'reverse_current':2/3600, 'sparse_sampling':197/3600,
                  'missing_temperature':294/3600, 'missing_baseline':294/3600, 'unknown_current_sign':None}[scenario]
        energy=m('M03');numeric=(energy is None) if expected is None else energy is not None and abs(energy-expected)<1e-12
        check={'scenario':scenario,'run_id':rid,'expected_signed_energy_Wh':expected,'actual_signed_energy_Wh':energy,
               'physical_safety_assessment':m('M07'),'integrity_errors':core.verify(run)}
        check['passed']=numeric and m('M07') is None and not check['integrity_errors']
        if scenario in {'missing_temperature','missing_baseline'}:check['passed'] &= m('M05') is None
        if scenario=='sparse_sampling':check['passed'] &= abs(m('M06')-2/11)<1e-12
        checks.append(check)
    core.write_json(out/'numeric_assertions.json',checks)
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_health.py',
             'tools/auv_evidence/tests/test_stages.py','-k','not test_stage_contract_and_actual_analyze',
             '--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit','--id',core.PROJECT])
    status='PASS' if all(c['passed'] for c in commands) and len(checks)==len(health.SCENARIOS) and all(c['passed'] for c in checks) else 'FAIL'
    core.write_json(out/'acceptance.json',{'status':status,'commands':commands,'run_ids':run_ids,
                    'scope':'six AE-S1-04 synthetic evidence variants plus targeted health and existing pure-stage regression',
                    'source_kind':'SYNTHETIC','physical_validation':'NOT_RUN','field_release_authorized':False})
    core.seal(out,out);print(json.dumps({'output':str(out),'status':status}))
    return 0 if status=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
