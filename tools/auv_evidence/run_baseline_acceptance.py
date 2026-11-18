#!/usr/bin/env python3
"""Eight baseline fixtures, one actual bounded model rollout and source audits."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,baseline as b


def main():
    # Fixed local children install their own offline guard; supervisor must be
    # able to start Python, as in the existing acceptance supervisors.
    out=core.data_root()/'baseline_acceptance'/core.uid('baseline-offline');out.mkdir(parents=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    print(str(out),flush=True)
    commands=[];runs=[];checks=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    pythonpath=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge'),os.environ.get('PYTHONPATH','')])
    core.write_json(out/'test_environment.json',{'PYTHONPATH':pythonpath,'PYTEST_DISABLE_PLUGIN_AUTOLOAD':'1','MPLBACKEND':'Agg'})
    def execute(argv,expected=0):
        start=time.monotonic();p=subprocess.run(argv,cwd=core.ROOT,text=True,capture_output=True,
            env=dict(os.environ,PYTHONPATH=pythonpath,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg'))
        n=len(commands);(out/f'{n:03}.stdout.log').write_text(p.stdout);(out/f'{n:03}.stderr.log').write_text(p.stderr)
        item={'argv':argv,'exit_code':p.returncode,'expected_exit':expected,'passed':p.returncode==expected,
              'created_utc':core.utc(),'duration_s':time.monotonic()-start};commands.append(item)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
        print(json.dumps({'step':n,'exit_code':p.returncode,'command':argv[1:]}),flush=True)
        if p.returncode!=expected:
            core.write_json(out/'acceptance.json',{'status':'FAIL','commands':commands,'run_ids':runs,
                'scope':'baseline acceptance stopped on unexpected command result','field_release_authorized':False})
            core.seal(out,out);raise RuntimeError(p.stdout[-1500:]+p.stderr[-1500:])
        return json.loads(p.stdout) if argv[:2]==cli and p.returncode==0 else p
    source_audit=[]
    for rel in ('tools/mpc_xy_yaw_extreme_benchmark.py','tools/control_benchmark_module.py',
                'brain_linux/src/auv_bridge/test/test_arbiter.py'):
        source=core.ROOT/rel;dest=out/'existing_source_audit'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(source.read_bytes());source_audit.append({'source':rel,'sha256':core.digest(source),'frozen_sha256':core.digest(dest)})
    core.write_json(out/'existing_source_audit.json',{'sources':source_audit,
        'finding':'old guidance MPC may adjust speed and use variant-specific plant yaw gain while fixed-speed baselines cannot; old latency zero placeholders not measured here. New bounded comparison reuses existing tangent/LOS logic and identical offline plant/inputs/speed. Original hardware firmware and capability remain unverified; no solver, ROS or transport started.'})
    execute(cli+['prepare','--id','AE-S5-02','--mode','offline'])
    for case in [x for x in b.SCENARIOS if x!='default']+['default','existing_model']:
        result=execute(cli+['benchmark-guidance-pairs']) if case=='existing_model' else execute(cli+['fixture','--id','AE-S5-02','--scenario',case,'--seed','42'])
        rid=result['run_id'];runs.append(rid);r=core.find_run(rid)
        protected={str(p):core.digest(p) for p in [*list((r/'raw').rglob('*')),*list((r/'config_snapshot').rglob('*')),
                    r/'events.jsonl',r/'manifest.initial.yaml',r/'manifest.final.yaml'] if p.is_file()}
        if case=='conflicting_duplicate':
            execute(cli+['analyze','--run',rid]);execute(cli+['plot','--run',rid,'--figure','AE-S5-02-F01'],2)
            execute(cli+['report','--run',rid,'--audience','both'])
        else:execute(cli+['run','--run',rid])
        d=core.latest(r,'derived','analysis_manifest.json');q=core.read_json(d/'quality.json');m=core.read_json(d/'metrics.json')
        ok=not core.verify(r);value=lambda n:m[f'AE-S5-02-M{n:02}']['value']
        if case=='conflicting_duplicate':
            ok &= q['status']=='FAIL' and m=={} and not (d/'AE-S5-02-T01.csv').exists()
            summary=None;figures=[]
        else:
            summary=core.read_json(d/'comparison_summary.json');table=core.read_records(d/'AE-S5-02-T01.csv')
            ok &= q['status']=='PASS' and len(table)==5 and 'cycle_id' not in table[0]
            ok &= all(row['original_system_status']=='UNVERIFIED_DEVICE_OR_FIRMWARE' for row in table)
            if case in ('default','duplicate_copy','missing_failed_run'):
                ok &= value(3)==2/3 and value(4)==-1/3 and value(5)==-.5
                if case=='duplicate_copy':ok &= summary['duplicate_copy_records']==4 and len(summary['attempts'])==6
                if case=='missing_failed_run':ok &= value(8)==2/3 and value(9)==5/6
            elif case in ('manual_baseline','unsafe_baseline'):
                ok &= value(1)==0 and all(value(i) is None for i in range(2,9))
            elif case in ('config_mismatch','intervened_run'):ok &= value(5)==.25
            elif case=='existing_model':
                ok &= core.read_json(r/'manifest.initial.yaml')['source_kind']=='SIMULATION'
                ok &= all(value(i)==1 for i in (1,2,3,8,9)) and value(4)==0
                ok &= all(value(i) is not None for i in (5,6,7)) and len(summary['attempts'])==8
                ok &= len(core.read_records(r/'raw/records.jsonl'))==960
                ok &= len(core.read_json(r/'raw/terminal_states.json'))==8
            path=sorted((r/'figures').glob('r*/AE-S5-02-F01.json'))[-1];side=core.read_json(path)
            ok &= not side['render_check']['text_outside_canvas']
            ok &= side['selection_and_exclusions']['recipe_sha256']==core.digest(Path(b.__file__))
            figures=[{'sidecar':str(path),'png':str(path.with_suffix('.png')),'sha256':core.digest(path.with_suffix('.png'))}]
        preservation={p:core.digest(p)==h for p,h in protected.items()};ok &= all(preservation.values())
        check={'scenario':case,'run_id':rid,'passed':bool(ok),'quality':q,'metrics':m,'summary':summary,
               'figures':figures,'preservation':preservation};checks.append(check);core.write_json(out/(case+'.assertions.json'),check)
    argv=[sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_baseline.py','tools/auv_evidence/tests/test_stages.py',
          'tools/auv_evidence/tests/test_ledger.py','tools/auv_evidence/tests/test_rendering.py','tools/auv_evidence/tests/test_overhead.py',
          'tools/auv_evidence/tests/test_external_reference.py','tools/auv_evidence/tests/test_offline.py',
          'brain_linux/src/auv_bridge/test/test_arbiter.py','-k','not test_stage_contract_and_actual_analyze','--junitxml='+str(out/'pytest.xml')]
    execute(argv);execute(cli+['audit','--id',core.PROJECT])
    passed=all(x['passed'] for x in commands+checks) and len(checks)==len(b.SCENARIOS)+1
    core.write_json(out/'acceptance.json',{'status':'PASS' if passed else 'FAIL','commands':commands,'run_ids':runs,
        'scope':'eight synthetic baseline validity/failure/copy fixtures plus existing tangent/LOS bounded model, capability source audit, targeted baseline/stage-unit/ledger/render/overhead/reference/offline and actual arbiter regression; old stage integration selector excluded, not full package/ROS/vehicle validation',
        'source_kinds':['SYNTHETIC','SIMULATION'],'physical_validation':'NOT_RUN','independent_physical_trials':0,'field_release_authorized':False})
    core.seal(out,out);print(json.dumps({'output':str(out),'status':'PASS' if passed else 'FAIL'}),flush=True)
    return 0 if passed else 2


if __name__=='__main__':raise SystemExit(main())
