#!/usr/bin/env python3
"""Nine controlled magnetic fixtures through CLI; no instrument connection."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,magnetic_calibration as m


def main():
    out=core.data_root()/'magnetic_acceptance'/core.uid('magnetic-offline');out.mkdir(parents=True)
    environment=core.snapshot();core.write_json(out/'environment.json',environment)
    core.archive_sources(out/'source_snapshot',environment)
    print(str(out),flush=True)
    commands=[];runs=[];checks=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]),
             PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg')
    core.write_json(out/'test_environment.json',{key:env[key] for key in ['PYTHONPATH','PYTEST_DISABLE_PLUGIN_AUTOLOAD','MPLBACKEND']})
    def execute(argv,expected=0):
        start=time.monotonic()
        proc=subprocess.run(argv,cwd=core.ROOT,env=env,text=True,capture_output=True)
        index=len(commands)
        (out/f'{index:03}.stdout.log').write_text(proc.stdout)
        (out/f'{index:03}.stderr.log').write_text(proc.stderr)
        record={'argv':argv,'exit_code':proc.returncode,'expected_exit':expected,
                'passed':proc.returncode==expected,'created_utc':core.utc(),'duration_s':time.monotonic()-start}
        commands.append(record)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
        print(json.dumps({'step':index,'exit_code':proc.returncode,'argv':argv[1:]}),flush=True)
        if proc.returncode!=expected:
            core.write_json(out/'acceptance.json',{'status':'FAIL','commands':commands,'run_ids':runs,
                'scope':'magnetic acceptance stopped on unexpected command result','field_release_authorized':False})
            core.seal(out,out)
            raise RuntimeError(proc.stdout[-2000:]+proc.stderr[-2000:])
        return json.loads(proc.stdout) if argv[:2]==cli and proc.returncode==0 else proc
    execute(cli+['prepare','--id','AE-S6-01','--mode','offline'])
    for case in [s for s in m.SCENARIOS if s!='default']+['default']:
        result=execute(cli+['fixture','--id','AE-S6-01','--scenario',case,'--seed','42'])
        rid=result['run_id'];runs.append(rid);run=core.find_run(rid)
        paths=[*(run/'raw').rglob('*'),*(run/'config_snapshot').rglob('*'),run/'events.jsonl',
               run/'manifest.initial.yaml',run/'manifest.final.yaml']
        protected={str(p.relative_to(run)):core.digest(p) for p in paths if p.is_file()}
        bad=case in {'point_random_split','session_alias'}
        if bad:
            execute(cli+['analyze','--run',rid])
            execute(cli+['plot','--run',rid,'--figure','AE-S6-01-F01'],2)
            execute(cli+['report','--run',rid,'--audience','both'])
        else:execute(cli+['run','--run',rid])
        derived=core.latest(run,'derived','analysis_manifest.json')
        quality=core.read_json(derived/'quality.json');metrics=core.read_json(derived/'metrics.json')
        ok=not core.verify(run);summary=None;figures=[]
        if bad:
            ok &= quality['status']=='FAIL' and metrics=={} and not (derived/'calibration_profile.json').exists()
        else:
            summary=core.read_json(derived/'magnetic_summary.json')
            value=lambda i:metrics[f'AE-S6-01-M{i:02}']['value']
            ok &= quality['status']=='PASS' and value(8) is None and summary['selected_for_device']=='NOT_SELECTED'
            if case=='default':ok &= value(3)<.0001 and value(5)<.0001 and value(9)==1
            if case=='axis_reversed':ok &= value(3)<.0001 and value(5)>50 and value(7)==0
            if case=='missing_holdout':ok &= value(1)==784/912 and value(6)==528/656 and value(9)==2/3
            if case=='saturated_samples':ok &= value(2)==2/912 and value(6)==655/656 and value(9)==2/3
            if case in {'unknown_scale','wrong_version'}:ok &= summary['profile'] is None and value(5) is None and value(6)==0
            if case=='no_reference':ok &= summary['profile'] is not None and value(5) is None and value(6)==0
            for figure in ['AE-S6-01-F01','AE-S6-01-F02']:
                path=sorted((run/'figures').glob('r*/'+figure+'.json'))[-1]
                side=core.read_json(path)
                ok &= not side['render_check']['text_outside_canvas']
                ok &= side['selection_and_exclusions']['recipe_sha256']==core.digest(Path(m.__file__))
                figures.append({'path':str(path.with_suffix('.png')),'sha256':core.digest(path.with_suffix('.png'))})
        preservation={name:core.digest(run/name)==sha for name,sha in protected.items()}
        ok &= all(preservation.values())
        check={'scenario':case,'run_id':rid,'passed':bool(ok),'quality':quality,'metrics':metrics,
               'summary':summary,'figures':figures,'preservation':preservation}
        checks.append(check);core.write_json(out/(case+'.assertions.json'),check)
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_magnetic_calibration.py',
             'tools/auv_evidence/tests/test_stages.py','tools/auv_evidence/tests/test_ledger.py',
             'tools/auv_evidence/tests/test_rendering.py','tools/auv_evidence/tests/test_offline.py',
             'tools/auv_evidence/tests/test_baseline.py','tools/auv_evidence/tests/test_external_reference.py',
             '-k','not test_stage_contract_and_actual_analyze','--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit','--id',core.PROJECT])
    passed=all(item['passed'] for item in commands+checks)
    core.write_json(out/'acceptance.json',{'status':'PASS' if passed else 'FAIL','commands':commands,'run_ids':runs,
        'scope':'nine SYNTHETIC magnetic acquisition/calibration/holdout fixtures, frozen five vendor sources, train-only inverse and explicit reference/uncertainty gates; targeted magnetic/stage-unit/ledger/render/offline/baseline/reference regression, not full package',
        'source_kinds':['SYNTHETIC'],'physical_validation':'NOT_RUN','native_npz_import':'NOT_IMPLEMENTED',
        'independent_physical_trials':0,'field_release_authorized':False})
    core.seal(out,out)
    print(json.dumps({'output':str(out),'status':'PASS' if passed else 'FAIL'}),flush=True)
    return 0 if passed else 2


if __name__=='__main__':raise SystemExit(main())
