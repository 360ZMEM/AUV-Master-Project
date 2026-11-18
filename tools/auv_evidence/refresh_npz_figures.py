#!/usr/bin/env python3
"""Recheck NPZ guards and append label/report revisions without recapturing data."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core


def main():
    acceptance=Path(sys.argv[1]).resolve()
    if acceptance.is_dir():acceptance=acceptance/'acceptance.json'
    record=core.read_json(acceptance)
    if record['status']!='PASS':raise ValueError('completed accepted originals required')
    out=core.data_root()/'checks'/core.uid('npz-final');out.mkdir(parents=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    print(str(out),flush=True)
    runs=[core.find_run(rid) for rid in record['run_ids']]
    protected={str(p):core.digest(p) for run in runs for p in run.rglob('*') if p.is_file() and
               (p.parts[len(run.parts)] in {'raw','config_snapshot'} or p.name in {'events.jsonl','manifest.initial.yaml','manifest.final.yaml','metrics.json'})}
    core.write_json(out/'protected-before.json',protected)
    commands=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    process_env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]),
                     PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg')
    core.write_json(out/'test_environment.json',{key:process_env[key] for key in ['PYTHONPATH','PYTEST_DISABLE_PLUGIN_AUTOLOAD','MPLBACKEND']})
    def execute(argv):
        started=time.monotonic();proc=subprocess.run(argv,cwd=core.ROOT,text=True,capture_output=True,env=process_env)
        index=len(commands);(out/f'{index:03}.stdout.log').write_text(proc.stdout);(out/f'{index:03}.stderr.log').write_text(proc.stderr)
        commands.append({'argv':argv,'exit_code':proc.returncode,'created_utc':core.utc(),'duration_s':time.monotonic()-started})
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(commands[-1])+'\n')
        print(json.dumps({'step':index,'exit_code':proc.returncode}),flush=True)
        if proc.returncode:raise RuntimeError(proc.stdout[-2000:]+proc.stderr[-2000:])
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_instrument_npz.py',
             'tools/auv_evidence/tests/test_magnetic_calibration.py','tools/auv_evidence/tests/test_csv_input.py',
             'tools/auv_evidence/tests/test_rendering.py','tools/auv_evidence/tests/test_ledger.py',
             '--junitxml='+str(out/'pytest.xml')])
    for run in runs:
        quality=core.read_json(core.latest(run,'derived','analysis_manifest.json')/'quality.json')
        if quality['status']=='PASS':execute(cli+['plot','--run',run.name,'--figure','AE-S6-01-F01'])
        execute(cli+['report','--run',run.name,'--audience','both'])
    preservation={name:core.digest(name)==sha for name,sha in protected.items()}
    errors=[error for run in runs for error in core.verify(run)]
    if not all(preservation.values()):errors.append('protected raw/config/metric bytes changed')
    core.write_json(out/'preservation.json',preservation)
    result={'exit_code':0 if not errors else 2,'created_utc':core.utc(),'commands':commands,
            'run_ids':record['run_ids'],'protected_files':len(protected),'errors':errors,
            'scope':'NPZ/magnetic/CSV/render/ledger targeted regression; append F01 and reports only; original raw/config/metrics unchanged, no reimport/refit'}
    core.write_json(out/'result.json',result);core.seal(out,out)
    print(json.dumps({'output':str(out),'exit_code':result['exit_code']}),flush=True)
    return result['exit_code']


if __name__=='__main__':raise SystemExit(main())
