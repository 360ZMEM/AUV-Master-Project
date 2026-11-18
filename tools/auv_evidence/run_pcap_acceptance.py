#!/usr/bin/env python3
"""Durable native capture CLI workflows; no live capture or network replay."""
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
from tools.auv_evidence import core,pcap,pcap_container

SCENARIOS=('default','nanosecond_big_endian','pcapng','multi_clock','no_timestamps','fragmented','unsupported_link','empty','backward_time')
REJECTED=('wrong_source_hash','missing_origin','wrong_profile_version','origin_alias','truncated_container')


def verify_seal(directory):
    for line in (directory/'checksums.sha256').read_text().splitlines():
        expected,name=line.split('  ',1);path=(directory/name).resolve()
        if not path.is_relative_to(directory) or core.digest(path)!=expected:raise ValueError('acceptance seal mismatch: '+name)


def protected(run):
    return {str(p):core.digest(p) for p in run.rglob('*') if p.is_file() and
            (p.parts[len(run.parts)] in {'raw','config_snapshot'} or p.name in {'events.jsonl','manifest.initial.yaml','manifest.final.yaml','metrics.json'})}


def validate_finalization(record):
    """Only a genuinely interrupted final audit may reuse all completed workflows."""
    commands=record.get('commands',[])
    if record.get('status')!='INTERRUPTED' or record.get('phase')!='workflows' or len(commands)<2:raise ValueError('finalization requires interrupted workflows with terminal command receipts')
    if any(not x.get('passed') or x.get('exit_code')!=x.get('expected_exit') for x in commands[:-1]):raise ValueError('prior workflow command failed; cannot finalize as a completed data workflow')
    last=commands[-1]
    if last.get('argv',[])[2:]!=['audit','--id',core.PROJECT] or not last.get('interrupted') or last.get('exit_code') is None:raise ValueError('only interrupted final project audit can be completed without redoing workflows')


def assert_case(run,scenario,original):
    manifest=core.read_json(run/'manifest.initial.yaml');eid=manifest['experiment_id']
    rev=core.latest(run,'derived','analysis_manifest.json');quality=core.read_json(rev/'quality.json');metrics=core.read_json(rev/'metrics.json')
    rows=core.read_records(run/'raw/packets.jsonl');errors=core.verify(run)
    if manifest['source_kind']!='SYNTHETIC' or manifest['processing_mode']!='REPLAY':errors.append('source grade/replay boundary')
    if any(r[k] is not None for r in rows for k in core.NS_FIELDS):errors.append('manufactured source/receive stamp')
    capture=pcap_container.Capture(run/'raw/original.capture').parse()
    if capture.error or len(capture.records)!=len(rows):errors.append('frozen original not complete')
    if any(pcap_container.digest_bytes(capture.data[r['source_offset']:r['source_offset']+r['captured_length']])!=r['packet_sha256'] for r in rows):errors.append('original packet byte binding')
    if eid=='AE-S0-02':
        if metrics[eid+'-M03']['value'] is not None:errors.append('loss rate fabricated')
        if scenario in {'default','nanosecond_big_endian','pcapng'} and (quality['native_frame_parsed']!=3 or metrics[eid+'-M01']['value']!=.6 or metrics[eid+'-M02']['value']!=2):errors.append('strict native selected denominator')
        if scenario=='unsupported_link' and (quality['selection_unresolved']!=5 or metrics[eid+'-M01']['value'] is not None):errors.append('unsupported packets disappeared')
        if scenario=='fragmented' and (quality['selection_unresolved']!=1 or quality['selected_known']!=1):errors.append('fragment inferred as selected/nonselected')
        if scenario=='backward_time' and quality['capture_interface_time_regressions']!=1:errors.append('capture time regression hidden')
        if scenario=='multi_clock' and (len(capture.interfaces)!=2 or len(core.read_records(rev/'normalized.jsonl'))!=2):errors.append('interfaces merged')
    elif len(metrics)!=6 or any(m['value'] is not None for m in metrics.values()):errors.append('safety latency fabricated')
    for side in (run/'figures').glob('r*/*-F*.json'):
        if core.read_json(side)['render_check']['text_outside_canvas']:errors.append('text outside final export canvas: '+str(side))
    report=core.latest(run,'reports','report_manifest.json')
    if eid=='AE-S3-02' and next(x for x in core.read_json(report/'report_manifest.json')['figures'] if x['id']=='AE-S3-02-F02')['status']!='BLOCKED_DATA':errors.append('missing fault statistics falsely generated')
    preservation={path:core.digest(path)==sha for path,sha in original.items()}
    if not all(preservation.values()):errors.append('raw/config/metric bytes changed')
    return {'run_id':run.name,'experiment_id':eid,'scenario':scenario,'passed':not errors,'errors':errors,
            'quality':quality,'metrics':metrics,'preservation':preservation,'independent_physical_trials':0}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=['all','workflows','regression'],default='all')
    parser.add_argument('--reuse',type=Path,help='Completed sealed workflow acceptance; reuse original files/runs')
    parser.add_argument('--resume-observation',type=Path,help='Sealed observed-stop JSON binding an interrupted workflow; reuse completed raw and append missing stages')
    parser.add_argument('--finalize-from',type=Path,help='Sealed twelve-case workflow interrupted only during final audit; validate and finish audit without redoing data')
    args=parser.parse_args()
    if args.phase=='regression' and not args.reuse:parser.error('regression requires --reuse')
    if args.phase=='workflows' and args.reuse:parser.error('reuse belongs to regression phase')
    if args.resume_observation and (args.reuse or args.phase=='regression'):parser.error('observed partial workflow recovery is distinct from regression reuse')
    if args.finalize_from and (args.phase!='workflows' or args.reuse or args.resume_observation):parser.error('finalize-from requires standalone workflows phase')
    parent=(args.finalize_from or args.reuse).resolve() if args.finalize_from or args.reuse else None
    if parent:verify_seal(parent)
    if args.finalize_from:validate_finalization(core.read_json(parent/'acceptance.json'))
    observation=args.resume_observation.resolve() if args.resume_observation else None
    existing={};observed_directory=None
    if observation:
        verify_seal(observation.parent);observed=core.read_json(observation)
        if observed.get('status')!='OBSERVED_STOPPED' or not observed.get('driver_and_last_child_absent'):raise ValueError('recovery requires observed terminal absence, never timeout alone')
        observed_directory=Path(observed['original_directory'])
        # Recheck actual command identity: PID reuse must not be mistaken for
        # the original process, and a still-live original must not be restarted.
        for pid in (observed['original_driver_pid'],observed['last_child_pid']):
            proc=Path('/proc')/str(pid)/'cmdline'
            if proc.exists() and any(name in proc.read_bytes() for name in (b'run_pcap_acceptance.py',b'tools/auv_evidence/ae.py')):raise ValueError('original driver/child still live')
        for name,sha in observed['files'].items():
            target=(observed_directory/name).resolve()
            if not target.is_relative_to(observed_directory) or core.digest(target)!=sha:raise ValueError('observed interrupted evidence changed')
        completed=[json.loads(line) for line in (observed_directory/'commands.jsonl').read_text().splitlines()]
        for item in completed:
            if item['argv'][2:3]!=['import'] or item['exit_code']!=0:continue
            payload=core.read_json(observed_directory/f'{item["command_index"]:03}.stdout.log');run=core.find_run(payload['run_id'])
            manifest=core.read_json(run/'manifest.initial.yaml');config=core.read_json(run/'config_snapshot/config.json')
            case=manifest['experiment_id']+'_'+config['original_run_id'].removeprefix('SYNTHETIC_WIRE_CAPTURE_')
            if case in existing or core.verify(run):raise ValueError('duplicate or invalid original run')
            existing[case]=run
    out=core.data_root()/'pcap_acceptance'/core.uid('pcap-'+args.phase);out.mkdir(parents=True)
    print(out,flush=True)
    environment=core.snapshot();core.write_json(out/'environment.json',environment);core.archive_sources(out/'source_snapshot',environment)
    core.write_json(out/'job.started.json',{'pid':os.getpid(),'created_utc':core.utc(),'phase':args.phase})
    process_env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',PYTHONUNBUFFERED='1',
                     PYTHONPATH=os.pathsep.join([str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge')]))
    core.write_json(out/'test_environment.json',{k:process_env[k] for k in ('PYTEST_DISABLE_PLUGIN_AUTOLOAD','MPLBACKEND','PYTHONPATH','PYTEST_ADDOPTS','PYTHONUTF8','PYTHONIOENCODING','LANG','LC_ALL') if k in process_env})
    commands=[];started=[];run_ids=[];cli=[sys.executable,'tools/auv_evidence/ae.py']
    def interrupted(signum,frame):raise InterruptedError('received signal '+str(signum))
    signal.signal(signal.SIGTERM,interrupted)
    def execute(argv,expected=0):
        index=len(commands);begin=time.monotonic();item={'argv':argv,'created_utc':core.utc(),'command_index':index,'expected_exit':expected}
        with (out/f'{index:03}.stdout.log').open('w') as stdout,(out/f'{index:03}.stderr.log').open('w') as stderr:
            child=subprocess.Popen(argv,cwd=core.ROOT,env=process_env,stdout=stdout,stderr=stderr);item['pid']=child.pid;started.append(dict(item))
            with (out/'commands-started.jsonl').open('a') as stream:stream.write(json.dumps(item)+'\n');stream.flush();os.fsync(stream.fileno())
            try:code=child.wait()
            except BaseException:
                if child.poll() is None:
                    child.terminate()
                    try:child.wait(timeout=5)
                    except subprocess.TimeoutExpired:child.kill();child.wait()
                item.update(exit_code=child.returncode,duration_s=time.monotonic()-begin,passed=False,interrupted=True);commands.append(item)
                with (out/'commands.jsonl').open('a') as stream:stream.write(json.dumps(item)+'\n')
                raise
        item.update(exit_code=code,duration_s=time.monotonic()-begin,passed=code==expected);commands.append(item)
        with (out/'commands.jsonl').open('a') as stream:stream.write(json.dumps(item)+'\n');stream.flush();os.fsync(stream.fileno())
        print({'step':index,'pid':child.pid,'exit_code':code},flush=True)
        if code!=expected:raise RuntimeError('unexpected command exit; original files/logs retained')
        output=(out/f'{index:03}.stdout.log').read_text()
        return json.loads(output) if argv[:2]==cli and output.strip() else None
    result={'created_utc':core.utc(),'phase':args.phase,'physical_validation':'NOT_RUN','field_release_authorized':False}
    if observation:result.update(parent_interruption_observation=str(observation.relative_to(core.ROOT)),parent_interruption_observation_sha256=core.digest(observation),reused_original_run_ids=[run.name for run in existing.values()])
    try:
        if parent:
            prior=core.read_json(parent/'acceptance.json')
            if not args.finalize_from and prior['status']!='PASS':raise ValueError('reuse requires completed passing workflow')
            assertions=list(parent.glob('*.assertions.json'))
            if len(assertions)!=12:raise ValueError('reuse needs all twelve case assertions')
            for path in assertions:
                item=core.read_json(path);run=core.find_run(item['run_id'])
                if not item['passed'] or core.verify(run) or not all(core.digest(p)==sha for p,sha in core.read_json(parent/(path.stem.removesuffix('.assertions')+'.protected.json')).items()):raise ValueError('original case changed')
                shutil.copy2(path,out/path.name)
                companion=parent/(path.stem.removesuffix('.assertions')+'.protected.json');shutil.copy2(companion,out/companion.name)
            # Verify unknown original captures and rejected-input receipts too.
            for path in parent.glob('*.inventory-reference.json'):
                reference=core.read_json(path);verify_seal(Path(reference['path']));shutil.copy2(path,out/path.name)
            run_ids.extend(prior['run_ids'])
            key='parent_partial_acceptance' if args.finalize_from else 'parent_workflow_acceptance'
            result.update({key:str(parent.relative_to(core.ROOT)),key+'_sha256':core.digest(parent/'acceptance.json')})
            if not args.finalize_from and prior.get('parent_partial_acceptance'):result.update(parent_partial_acceptance=prior['parent_partial_acceptance'],parent_partial_acceptance_sha256=prior['parent_partial_acceptance_sha256'])
            for key in ('actual_capture_files','actual_unique_content','actual_source_kind','actual_experiment_runs','reused_original_run_ids'):
                if key in prior:result[key]=prior[key]
            if prior.get('parent_interruption_observation'):result.update(parent_interruption_observation=prior['parent_interruption_observation'],parent_interruption_observation_sha256=prior['parent_interruption_observation_sha256'])
        else:
            for eid,scenario in [('AE-S0-02',s) for s in SCENARIOS]+[('AE-S3-02',s) for s in ('default','multi_clock','no_timestamps')]:
                case=eid+'_'+scenario
                run=existing.get(case)
                if run is None:
                    paths=execute(cli+['fixture-pcap','--output',str(out/'inputs'/case),'--scenario',scenario])
                    rid=execute(cli+['import','--id',eid,'--format','pcap','--source',paths['source'],'--profile',paths['profile'],'--provenance',paths['provenance'],'--mode','offline'])['run_id']
                    run=core.find_run(rid)
                rid=run.name;run_ids.append(rid);before=protected(run)
                complete=observed_directory/(case+'.assertions.json') if observed_directory else None
                if complete and complete.exists():
                    old_protected=core.read_json(observed_directory/(case+'.protected.json'))
                    if not all(core.digest(name)==sha for name,sha in old_protected.items()):raise ValueError('completed original case inputs/metrics changed')
                    item=assert_case(run,scenario,old_protected)
                    if not item['passed']:raise ValueError('completed original assertions no longer pass')
                    item['reused_complete_original']=True
                    core.write_json(out/(case+'.assertions.json'),item);core.write_json(out/(case+'.protected.json'),old_protected)
                    continue
                if not list((run/'derived').glob('r*/analysis_manifest.json')):execute(cli+['analyze','--run',rid])
                execute(cli+['plot','--run',rid,'--figure',eid+'-F01'],2 if scenario=='empty' or eid=='AE-S3-02' and scenario in {'multi_clock','no_timestamps'} else 0)
                if eid=='AE-S3-02':execute(cli+['plot','--run',rid,'--figure',eid+'-F02'],2)
                execute(cli+['report','--run',rid,'--audience','both'])
                # Metrics join the protected set only after their first creation.
                preserved={**before,**protected(run)}
                if not all(core.digest(path)==sha for path,sha in before.items()):raise ValueError('input changed during workflow')
                item=assert_case(run,scenario,preserved);core.write_json(out/(case+'.assertions.json'),item);core.write_json(out/(case+'.protected.json'),preserved)
                if not item['passed']:raise RuntimeError('capture assertions failed: '+case)
            for scenario in REJECTED:
                paths=execute(cli+['fixture-pcap','--output',str(out/'inputs'/scenario),'--scenario',scenario])
                execute(cli+['import','--id','AE-S0-02','--format','pcap','--source',paths['source'],'--profile',paths['profile'],'--provenance',paths['provenance'],'--mode','offline'],2)
                if scenario in {'truncated_container','wrong_profile_version'}:
                    receipt=execute(cli+['inspect-pcap','--source',paths['source'],'--profile',paths['profile']],2)
                    core.write_json(out/(scenario+'.inventory-reference.json'),{'path':receipt['output'],'sha256':core.digest(Path(receipt['output'])/'inventory.json')})
            default_run=core.find_run(next(r for r in run_ids if core.read_json(core.find_run(r)/'manifest.initial.yaml')['experiment_id']=='AE-S0-02' and core.read_json(core.find_run(r)/'config_snapshot/config.json')['original_run_id']=='SYNTHETIC_WIRE_CAPTURE_default'))
            profile=core.read_json(default_run/'config_snapshot/profile.original.json');profile['profile_id']='CURRENT_PROTOCOL_CANDIDATE_NOT_ORIGIN_PROOF';profile['selectors'][0]['source_id']='candidate_capture_stream_UNVERIFIED'
            profile_path=out/'candidate-profile.json';core.write_json(profile_path,profile)
            source_hashes=[]
            for index,name in enumerate(('PC104抓包结果.pcapng','PC104.pcapng')):
                source=core.ROOT/'console_soft/auv_console_pyside6'/name
                receipt=execute(cli+['inspect-pcap','--source',str(source),'--profile',str(profile_path)])
                path=Path(receipt['output']);inv=core.read_json(path/'inventory.json')
                if inv['source_kind']!='UNVERIFIED' or inv['packet_count']!=138 or inv['frame_status_counts']!={'DECODED':103,'NOT_SELECTED':35}:raise ValueError('current native inspection unexpected; no source upgrade allowed')
                if core.digest(source)!=core.digest(path/'original.capture'):raise ValueError('original capture changed')
                source_hashes.append(inv['sha256']);core.write_json(out/(f'actual-{index}.inventory-reference.json'),{'path':str(path),'sha256':core.digest(path/'inventory.json')})
            if len(set(source_hashes))!=1:raise ValueError('previous identical-file audit no longer holds')
            result.update(actual_capture_files=2,actual_unique_content=1,actual_source_kind='UNVERIFIED',actual_experiment_runs=0)
        if args.phase in {'all','regression'}:
            execute([sys.executable,'-m','pip','check'])
            execute([sys.executable,'-u','-m','pytest','-q','tools/auv_evidence/tests','--junitxml='+str(out/'pytest.xml')])
        execute(cli+['audit','--id',core.PROJECT])
        after=core.snapshot();core.write_json(out/'source_stability.json',{'before':environment['source_hashes'],'after':after['source_hashes'],'unchanged':environment['source_hashes']==after['source_hashes']})
        if environment['source_hashes']!=after['source_hashes']:raise ValueError('source/config changed during acceptance')
        result.update(status='PASS',scope='Twelve SYNTHETIC native capture run variants, five rejected contract/container inputs, two actual file aliases inspected as one UNVERIFIED content; '+('full current tools/auv_evidence/tests' if args.phase!='workflows' else 'workflow-only; pytest NOT_RUN in this phase')+'; no native macOS/Windows, target devices or physical validation')
    except BaseException as exc:result.update(status='INTERRUPTED' if isinstance(exc,(InterruptedError,KeyboardInterrupt)) else 'FAIL',error=repr(exc),scope='Stopped acceptance; original captures/runs and durable partial command records retained')
    finally:
        result.update(commands=commands,commands_started=started,run_ids=run_ids,finished_utc=core.utc())
        core.write_json(out/'acceptance.json',result);core.write_json(out/'job.terminal.json',{'pid':os.getpid(),'status':result['status'],'created_utc':core.utc()})
        core.seal(out,out);print({'output':str(out),'status':result['status']},flush=True)
    return 0 if result['status']=='PASS' else 1


if __name__=='__main__':raise SystemExit(main())
