#!/usr/bin/env python3
"""Native Recorder/Storage/extended NPZ CLI, negative provenance and replay checks."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,npz_fixture


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume',type=Path,help='continue an incomplete acceptance using existing originals and run IDs')
    args=parser.parse_args()
    out=args.resume.resolve() if args.resume else core.data_root()/'npz_acceptance'/core.uid('npz-offline')
    if not args.resume:out.mkdir(parents=True)
    if args.resume and (out/'acceptance.json').exists():raise ValueError('sealed acceptance cannot be rewritten; only incomplete supervisor work may resume')
    environment=core.snapshot()
    capture=out/'attempts'/core.uid('resume') if args.resume else out
    core.write_json(capture/'environment.json',environment);core.archive_sources(capture/'source_snapshot',environment)
    core.write_json(capture/'invocation.json',{'argv':sys.argv,'created_utc':core.utc(),'resumed':bool(args.resume)})
    print(str(out),flush=True)
    commands=core.read_records(out/'commands.jsonl') if args.resume else []
    runs=[];checks=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]),
             PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg')
    if not args.resume:core.write_json(out/'test_environment.json',{key:env[key] for key in ['PYTHONPATH','PYTEST_DISABLE_PLUGIN_AUTOLOAD','MPLBACKEND']})
    def execute(argv,expected=0):
        started=time.monotonic();proc=subprocess.run(argv,cwd=core.ROOT,env=env,text=True,capture_output=True)
        index=len(commands);(out/f'{index:03}.stdout.log').write_text(proc.stdout);(out/f'{index:03}.stderr.log').write_text(proc.stderr)
        item={'argv':argv,'exit_code':proc.returncode,'expected_exit':expected,'passed':proc.returncode==expected,
              'created_utc':core.utc(),'duration_s':time.monotonic()-started}
        commands.append(item)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
        print(json.dumps({'step':index,'exit_code':proc.returncode,'argv':argv[1:]}),flush=True)
        if proc.returncode!=expected:
            core.write_json(out/'acceptance.json',{'status':'FAIL','commands':commands,'run_ids':runs,
                'scope':'NPZ acceptance stopped on unexpected command result','field_release_authorized':False})
            core.seal(out,out);raise RuntimeError(proc.stdout[-2000:]+proc.stderr[-2000:])
        return json.loads(proc.stdout) if argv[:2]==cli and proc.stdout.strip() else proc
    if not args.resume:execute(cli+['prepare','--id','AE-S6-01','--mode','offline'])
    rejected={'duplicate_content','canonical_alias','object_array','wrong_sensitivity'}
    order=[case for case in npz_fixture.SCENARIOS if case!='extended']+['extended']
    for case in order:
        assertions=out/(case+'.assertions.json')
        if args.resume and assertions.exists():
            check=core.read_json(assertions)
            if not check['passed']:raise ValueError('failed scientific assertions require a new review, not silent resume')
            if check.get('run_id'):
                if core.verify(core.find_run(check['run_id'])):raise ValueError('completed run changed before resume')
                runs.append(check['run_id'])
            provenance=core.read_json(out/case/'provenance.json')
            if any(core.digest(path)!=sha for path,sha in provenance['source_hashes'].items()):raise ValueError('completed input source changed before resume')
            checks.append(check);print(json.dumps({'reused_completed_case':case}),flush=True);continue
        if args.resume and (out/case/'bundle.json').is_file():
            bundle={key:str(out/case/(key+'.json')) for key in ['bundle','profile','provenance']}
        else:bundle=execute(cli+['fixture-npz','--output',str(out/case),'--scenario',case])
        before={path:core.digest(path) for path in core.read_json(bundle['provenance'])['source_hashes']}
        first=core.read_json(bundle['bundle'])['entries'][0]['instrument']['path']
        inspect=execute(cli+['inspect-npz','--source',first],2 if case=='object_array' else 0)
        inv=core.read_json(Path(inspect['output'])/'inventory.json')
        ok=inv['source_kind']=='UNVERIFIED'
        if case=='object_array':ok &= inv['status']=='FAIL'
        imported=None
        if args.resume and case not in rejected:
            for index,command in enumerate(commands):
                argv=command['argv']
                if 'import' in argv and '--source' in argv and argv[argv.index('--source')+1]==bundle['bundle'] and command['exit_code']==0:
                    imported=core.read_json(out/f'{index:03}.stdout.log')
        result=imported or execute(cli+['import','--id','AE-S6-01','--format','instrument-npz','--source',bundle['bundle'],
                            '--profile',bundle['profile'],'--provenance',bundle['provenance'],'--mode','offline'],2 if case in rejected else 0)
        if case in rejected:
            check={'scenario':case,'passed':bool(ok and all(core.digest(p)==sha for p,sha in before.items())),
                   'import':'REJECTED_BEFORE_RUN','source_kind':'SYNTHETIC'}
            checks.append(check);core.write_json(out/(case+'.assertions.json'),check);continue
        rid=result['run_id'];runs.append(rid);run=core.find_run(rid)
        protected={str(p.relative_to(run)):core.digest(p) for p in run.rglob('*') if p.is_file() and
                   (p.parts[len(run.parts)] in {'raw','config_snapshot'} or p.name in {'manifest.initial.yaml','manifest.final.yaml','events.jsonl'})}
        if case=='nonfinite_voltage':
            if not list((run/'derived').glob('r*/analysis_manifest.json')):execute(cli+['analyze','--run',rid])
            execute(cli+['plot','--run',rid,'--figure','AE-S6-01-F01'],2)
            execute(cli+['report','--run',rid,'--audience','both'])
        else:execute(cli+['run','--run',rid])
        derived=core.latest(run,'derived','analysis_manifest.json');quality=core.read_json(derived/'quality.json');metrics=core.read_json(derived/'metrics.json')
        raw=core.read_records(run/'raw/records.jsonl');manifest=core.read_json(run/'manifest.initial.yaml');figures=[]
        ok &= manifest['processing_mode']=='REPLAY' and manifest['source_kind']=='SYNTHETIC'
        ok &= manifest['session_id']=='AES__SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42'
        ok &= all(row['receive_monotonic_ns'] is None and row['receive_utc_ns'] is None for row in raw)
        if case=='nonfinite_voltage':
            ok &= quality['status']=='FAIL' and metrics=={} and not (derived/'calibration_profile.json').exists()
        else:
            ok &= quality['status']=='PASS'
            value=lambda i:metrics[f'AE-S6-01-M{i:02}']['value']
            ok &= value(8) is None
            if case=='extended':ok &= value(3)<.0001 and value(5)<.0001 and value(9)==1 and raw[0]['sample_native_ns']=='1800000000000000001'
            if case in {'recorder','storage','unknown_scale'}:
                ok &= value(2) is None and value(5) is None and all(row['counts_x'] is None and row['sample_native_ns'] is None for row in raw)
            if case in {'recorder','storage'}:ok &= value(3)<.0001
            if case=='unknown_scale':ok &= value(3) is None
            if case in {'clock_mismatch','no_reference'}:ok &= value(5) is None and value(6)==0
            if case=='missing_acquisition':ok &= value(1)==784/912 and value(6)==528/656 and value(9)==2/3
            for figure in ['AE-S6-01-F01','AE-S6-01-F02']:
                path=sorted((run/'figures').glob('r*/'+figure+'.json'))[-1];side=core.read_json(path)
                ok &= side['processing_mode']=='REPLAY' and not side['render_check']['text_outside_canvas']
                figures.append({'path':str(path.with_suffix('.png')),'sha256':core.digest(path.with_suffix('.png'))})
        preservation={path:core.digest(run/path)==sha for path,sha in protected.items()}
        source_preservation={path:core.digest(path)==sha for path,sha in before.items()}
        ok &= all(preservation.values()) and all(source_preservation.values()) and not core.verify(run)
        check={'scenario':case,'run_id':rid,'passed':bool(ok),'quality':quality,'metrics':metrics,
               'protected_files':preservation,'source_preservation':source_preservation,'figures':figures}
        checks.append(check);core.write_json(out/(case+'.assertions.json'),check)
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_instrument_npz.py',
             'tools/auv_evidence/tests/test_magnetic_calibration.py','tools/auv_evidence/tests/test_csv_input.py',
             'tools/auv_evidence/tests/test_offline.py','tools/auv_evidence/tests/test_ledger.py',
             'tools/auv_evidence/tests/test_rendering.py','tools/auv_evidence/tests/test_contract_edges.py',
             '--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit','--id',core.PROJECT])
    passed=all(check['passed'] for check in commands+checks)
    core.write_json(out/'acceptance.json',{'status':'PASS' if passed else 'FAIL','commands':commands,'run_ids':runs,
        'scope':'12 SYNTHETIC native NPZ cases: actual pure Recorder/Storage writer originals, extended native count/clock plus separately hashed reference, scale/clock/coverage negatives, malformed source/layout/provenance rejection; targeted NPZ/magnetic/CSV/offline/ledger/render/contracts regression, not full package',
        'input_source_kind':'SYNTHETIC','processing_mode':'REPLAY','physical_validation':'NOT_RUN',
        'independent_physical_trials':0,'native_clock_scope':'legacy headers do not reconstruct source clocks; exact paired declared native clocks only',
        'field_release_authorized':False})
    core.seal(out,out);print(json.dumps({'output':str(out),'status':'PASS' if passed else 'FAIL'}),flush=True)
    return 0 if passed else 2


if __name__=='__main__':raise SystemExit(main())
