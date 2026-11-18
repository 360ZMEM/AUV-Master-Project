#!/usr/bin/env python3
"""Durable existing-method workflows and regression; never recapture on reuse."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,attribution as a

REJECTED={'leaked_test_label','split_alias','duplicate_content','wrong_version','mismatched_input','mixed_session'}


def verify_seal(directory):
    for line in (directory/'checksums.sha256').read_text().splitlines():
        expected,name=line.split('  ',1);path=(directory/name).resolve()
        if not path.is_relative_to(directory) or core.digest(path)!=expected:raise ValueError('acceptance seal mismatch: '+name)


def assert_case(run,scenario,protected):
    rev=core.latest(run,'derived','analysis_manifest.json');quality=core.read_json(rev/'quality.json');metrics=core.read_json(rev/'metrics.json')
    value=lambda n:metrics[f'AE-S6-06-M{n:02}']['value']
    errors=core.verify(run)
    if scenario in REJECTED:
        if quality['status']!='FAIL' or metrics or (rev/'AE-S6-06-T01.csv').exists() or list((run/'figures').glob('r*/*.png')):errors.append('quality rejection did not withhold metrics/table/figure')
    else:
        if quality['status']!='PASS':errors.append('valid scenario unexpectedly rejected')
        summary=core.read_json(rev/'attribution_summary.json')
        if len(summary['groups'])!=3 or len(summary['test_cases'])!=9 or value(7) is not None or value(8) is not None:errors.append('full-plan/physical/timing scope mismatch')
        if metrics['AE-S6-06-M01']['denominator']!=3 or metrics['AE-S6-06-M02']['denominator']!=9:errors.append('planned denominator changed')
        if scenario=='default' and not (abs(value(1)-(-.06155190878205804))<1e-9 and all(value(i)==1 for i in (2,3,4,5,6,9))):errors.append('default actual-method result mismatch')
        if scenario!='default' and value(1) is not None:errors.append('partial/invalid final plan published primary effect')
        if scenario=='out_of_range' and not(value(2)==1 and value(3)==0):errors.append('native affine range rejection not retained')
        if scenario=='wrong_shape' and not(value(2)==value(3)==0):errors.append('native wrong-shape rejection not retained')
        if scenario=='partial_native_failure' and not(value(2)==value(3)==6/9):errors.append('observed native failures dropped')
        if scenario=='missing_failed_test' and not(value(2)==value(3)==6/9 and value(6)==30/33):errors.append('deleting failed records improved denominator')
        if scenario=='missing_test_record' and not(value(2)==value(3)==8/9 and value(6)==32/33 and value(5)==2/3):errors.append('missing TEST plan shrunk')
        if scenario=='unknown_reference' and not(value(2)==value(3)==1 and value(9)==0):errors.append('unknown TEST reference used for error')
        figure=core.latest(run,'figures','AE-S6-06-F01.json')/'AE-S6-06-F01.json';sidecar=core.read_json(figure)
        if sidecar['render_check']['text_outside_canvas']:errors.append('figure text outside canvas')
        if sidecar['selection_and_exclusions']['recipe_sha256']!=core.digest(Path(a.__file__)):errors.append('wrong renderer source')
    contract=core.read_json(run/'raw/attribution_source_contract.json')
    if contract['executed_sources']!=contract['sources'] or len(contract['sources'])!=4 or contract['runtime_test_truth_supplied'] is not False:errors.append('source/runtime-truth contract mismatch')
    if contract['test_labels_used_for_fit'] is not (scenario=='leaked_test_label'):errors.append('actual fit leakage receipt mismatch')
    for relative,sha in contract['sources'].items():
        if core.digest(run/'raw/reused_sources'/relative)!=sha:errors.append('frozen vendor source mismatch')
    preservation={name:core.digest(name)==sha for name,sha in protected.items()}
    if not all(preservation.values()):errors.append('original raw/config bytes changed')
    return {'scenario':scenario,'run_id':run.name,'passed':not errors,'quality':quality,'metrics':metrics,
            'preservation':preservation,'errors':errors,'physical_validation':'NOT_RUN'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=['all','workflows','regression'],default='all')
    parser.add_argument('--reuse',type=Path,help='Sealed complete thirteen-case acceptance; no new raw')
    parser.add_argument('--resume-partial',type=Path,help='Terminal partial workflow; reuse completed raw/analysis and append display/report only')
    args=parser.parse_args()
    if args.phase=='regression' and not args.reuse:parser.error('regression requires --reuse of completed workflows')
    if args.phase=='workflows' and args.reuse:parser.error('workflows creates new records; use regression --reuse to preserve raw')
    if args.resume_partial and (args.reuse or args.phase=='regression'):parser.error('partial workflows and full regression reuse are separate phases')
    parent=args.reuse.resolve() if args.reuse else None
    partial=args.resume_partial.resolve() if args.resume_partial else None
    for previous in [p for p in (parent,partial) if p]:
        startup=core.read_json(previous/'job.started.json')
        if (Path('/proc')/str(startup['pid'])).exists():raise ValueError('parent driver still live; poll the same job instead of restarting')
        verify_seal(previous)
    out=core.data_root()/'attribution_acceptance'/core.uid('attribution-'+args.phase);out.mkdir(parents=True)
    print(out,flush=True)
    env=core.snapshot();core.write_json(out/'environment.json',env);core.archive_sources(out/'source_snapshot',env)
    process_env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',PYTHONUNBUFFERED='1',
                     PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]))
    core.write_json(out/'test_environment.json',{k:process_env[k] for k in ['PYTEST_DISABLE_PLUGIN_AUTOLOAD','MPLBACKEND','PYTHONUNBUFFERED','PYTHONPATH']})
    core.write_json(out/'job.started.json',{'pid':os.getpid(),'created_utc':core.utc(),'phase':args.phase,'terminal_record':'job.terminal.json'})
    commands=[];started=[];run_ids=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    def interrupted(signum,frame):raise InterruptedError('received signal '+str(signum))
    signal.signal(signal.SIGTERM,interrupted)
    def execute(argv,expected=0):
        n=len(commands);start=time.monotonic();item={'argv':argv,'created_utc':core.utc(),'command_index':n,'expected_exit':expected}
        with (out/f'{n:03}.stdout.log').open('w') as stdout,(out/f'{n:03}.stderr.log').open('w') as stderr:
            p=subprocess.Popen(argv,cwd=core.ROOT,env=process_env,stdout=stdout,stderr=stderr)
            item['pid']=p.pid;started.append(dict(item))
            with (out/'commands-started.jsonl').open('a') as f:f.write(json.dumps(item)+'\n');f.flush();os.fsync(f.fileno())
            try:code=p.wait()
            except BaseException:
                if p.poll() is None:
                    p.terminate()
                    try:p.wait(timeout=5)
                    except subprocess.TimeoutExpired:p.kill();p.wait()
                item.update(exit_code=p.returncode,duration_s=time.monotonic()-start,passed=False,interrupted=True);commands.append(item)
                with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
                raise
        item.update(exit_code=code,duration_s=time.monotonic()-start,passed=code==expected);commands.append(item)
        with (out/'commands.jsonl').open('a') as f:f.write(json.dumps(item)+'\n');f.flush();os.fsync(f.fileno())
        print({'step':n,'pid':p.pid,'exit_code':code},flush=True)
        if code!=expected:raise RuntimeError('unexpected command exit; durable logs retained')
        return json.loads((out/f'{n:03}.stdout.log').read_text()) if argv[:2]==cli and expected==0 else None
    result={'created_utc':core.utc(),'phase':args.phase,'physical_validation':'NOT_RUN','independent_physical_trials':0,'field_release_authorized':False}
    try:
        if parent:
            prior=core.read_json(parent/'acceptance.json')
            if {p.stem.removesuffix('.assertions') for p in parent.glob('*.assertions.json')}!=set(a.SCENARIOS):raise ValueError('reuse requires all thirteen completed scenario assertions')
            for scenario in a.SCENARIOS:
                p=parent/(scenario+'.assertions.json');item=core.read_json(p)
                if not item['passed'] or not all(item['preservation'].values()) or core.verify(core.find_run(item['run_id'])):raise ValueError('cannot reuse unverified original case')
                shutil.copy2(p,out/p.name)
            run_ids.extend(prior['run_ids'])
            result.update(parent_workflow_acceptance=str(parent.relative_to(core.ROOT)),parent_workflow_acceptance_sha256=core.digest(parent/'acceptance.json'))
            if prior.get('parent_partial_acceptance'):
                result.update(parent_partial_acceptance=prior['parent_partial_acceptance'],parent_partial_acceptance_sha256=prior['parent_partial_acceptance_sha256'])
        else:
            existing={}
            if partial:
                previous=core.read_json(partial/'acceptance.json')
                for rid in previous['run_ids']:
                    run=core.find_run(rid);config=core.read_json(run/'config_snapshot/config.json');scenario=config['scenario']
                    if scenario not in a.SCENARIOS or scenario in existing or core.read_json(run/'manifest.final.yaml')['status']!='COMPLETE' or core.verify(run):
                        raise ValueError('partial original is incomplete, duplicate or invalid; no automatic recapture')
                    existing[scenario]=run
                result.update(parent_partial_acceptance=str(partial.relative_to(core.ROOT)),parent_partial_acceptance_sha256=core.digest(partial/'acceptance.json'))
            execute(cli+['prepare','--id','AE-S6-06','--mode','offline'])
            for scenario in [s for s in a.SCENARIOS if s!='default']+['default']:
                run=existing.get(scenario)
                if run is None:
                    rid=execute(cli+['fixture','--id','AE-S6-06','--scenario',scenario,'--seed','42'])['run_id'];run=core.find_run(rid)
                rid=run.name;run_ids.append(rid)
                protected={str(p):core.digest(p) for p in run.rglob('*') if p.is_file() and
                           (p.parts[len(run.parts)] in {'raw','config_snapshot'} or p.name in {'events.jsonl','manifest.initial.yaml','manifest.final.yaml','metrics.json'})}
                if scenario in existing and list((run/'derived').glob('r*/analysis_manifest.json')):
                    execute(cli+['plot','--run',rid,'--figure','AE-S6-06-F01'],2 if scenario in REJECTED else 0)
                    execute(cli+['report','--run',rid,'--audience','both'])
                else:
                    execute(cli+['run','--run',rid],2 if scenario in REJECTED else 0)
                    if scenario in REJECTED:execute(cli+['report','--run',rid,'--audience','both'])
                item=assert_case(run,scenario,protected);core.write_json(out/(scenario+'.assertions.json'),item)
                if not item['passed']:raise RuntimeError('attribution case assertions failed: '+scenario)
        if args.phase in {'all','regression'}:
            execute([sys.executable,'-m','pip','check'])
            execute([sys.executable,'-u','-m','pytest','-q','tools/auv_evidence/tests','--junitxml='+str(out/'pytest.xml')])
        execute(cli+['audit','--id',core.PROJECT])
        result.update(status='PASS',scope='Thirteen existing-method SYNTHETIC paired API workflows, strict source/split/denominator assertions; '+('full current tools/auv_evidence/tests and project audit' if args.phase!='workflows' else 'project audit, full pytest NOT_RUN in this workflow-only phase')+'; not root/ROS/controller/device/field acceptance.')
    except BaseException as exc:
        result.update(status='INTERRUPTED' if isinstance(exc,(InterruptedError,KeyboardInterrupt)) else 'FAIL',error=repr(exc),scope='Stopped acceptance; original runs and partial durable command logs retained')
    finally:
        result.update(commands=commands,commands_started=started,run_ids=run_ids,finished_utc=core.utc())
        core.write_json(out/'acceptance.json',result)
        core.write_json(out/'job.terminal.json',{'pid':os.getpid(),'status':result['status'],'created_utc':core.utc()})
        core.seal(out,out);print({'output':str(out),'status':result['status']},flush=True)
    return 0 if result['status']=='PASS' else 1


if __name__=='__main__':raise SystemExit(main())
