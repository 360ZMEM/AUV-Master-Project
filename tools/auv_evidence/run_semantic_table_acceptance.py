#!/usr/bin/env python3
"""Reuse old table inputs, preserve metrics, and verify same-source regressions."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,pipeline,semantic_tables as tables
from tools.auv_evidence.run_protocol_table_acceptance import protect,unchanged
from tools.auv_evidence.run_tegrastats_acceptance import verify_seal

COMPAT={'AE-S1-01','AE-S1-03','AE-S4-01','AE-S5-03','AE-S5-04'}
TARGETS=tables.SUPPORTED|{'AE-S6-05'}|COMPAT


def inspect(run,expected,protected,original_table_sha256):
    unchanged(protected);assert not core.verify(run)
    manifest=core.read_json(run/'manifest.initial.yaml');eid=manifest['experiment_id']
    assert manifest['source_kind']=='SYNTHETIC' and manifest['field_release_authorized'] is False
    analysis=core.latest(run,'derived','analysis_manifest.json');metrics=core.read_json(analysis/'metrics.json')
    assert metrics==expected and core.read_json(analysis/'analysis_manifest.json')['analysis_status']=='PASS'
    asset=eid+'-T01';csv=analysis/(asset+'.csv');meta=core.read_json(analysis/(asset+'.json'));rows=core.read_records(csv)
    raw=core.read_records(run/'raw/records.jsonl')
    mode='EXISTING_TABLE_RETAINED'
    if eid in tables.SUPPORTED:
        mode='SEMANTIC_CONTENT';assert meta['contract']==tables.CONTRACT and meta['semantic_table_status']=='PASS'
        observed=[r for r in rows if r['record_kind']=='DECLARED_OBSERVATION']
        assert len(observed)==len(raw) and [r['record_id'] for r in observed]==[r['record_id'] for r in raw]
        assert meta['physical_unit_verified'] is False
        if eid in {'AE-S0-01','AE-S0-03'}:
            source=[r for r in rows if r['record_kind']=='SOURCE_CAPABILITY'];assert len(source)==5
            assert all(r['original_system_status']=='UNVERIFIED_DEVICE_OR_FIRMWARE' and r['physical_qualified']=='False' for r in source)
            for row in source:
                if row['frozen_path']:assert core.digest(run/row['frozen_path'])==row['sha256']
            assert any(r['record_kind']=='EFFECTIVE_DEPLOYMENT_UNKNOWN' for r in rows)
        elif eid=='AE-S0-04':
            check=core.read_json(analysis/'initial_capsule_checks.json')
            assert check['status']=='PASS' and check['temporary_copy_removed'] is True
            assert all(not n.startswith(('derived/','figures/','reports/','media/')) for n in check['members'])
            assert check['members']['checksums.sha256']==core.digest(run/'checksums.sha256')
            assert [r['check_status'] for r in rows if r['record_kind']=='ARCHIVE_CHECK']==['PASS']*3
            assert next(r for r in rows if r.get('check')=='LOCAL_RESTORE')['restored_records']==str(len(raw))
        else:
            summary=[r for r in rows if r['record_kind']=='DECLARED_GROUP_SUMMARY'];assert len(summary)==1
            s=summary[0];assert int(s['recorded_rows'])==len(raw) and s['approved_thresholds']=='UNVERIFIED' and s['planned_target_duration_s']==''
            assert s['physical_unit_calibration']=='UNVERIFIED' and s['device_stability_acceptance']=='NOT_EVALUABLE'
            if eid=='AE-S2-02':assert s['voltage_measurement_range']=='' and float(s['voltage_observed_min'])==48 and float(s['voltage_observed_max'])==50
            else:assert float(s['declared_stream_received_fraction'])==.75 and int(s['stream_unknown_or_ineligible_rows'])==0
    else:
        assert core.digest(csv)==original_table_sha256
        if eid=='AE-S6-05':
            mode='GEOMETRY_METADATA_ONLY'
            assert meta['semantic_metadata_contract']==tables.CONTRACT and meta['derived_column_units']['axis_depth']==meta['derived_column_units']['cover']=='m'
            assert meta['independent_burial_truth']=='NOT_ESTABLISHED' and meta['physical_unit_verified'] is False
    report=core.latest(run,'reports','report_manifest.json')
    for kind in ('paper','defense'):
        text=(report/(kind+'.md')).read_text(encoding='utf-8')
        assert ('## Scientific table scope' in text)==(eid not in COMPAT)
    for figure in core.read_json(report/'report_manifest.json')['figures']:
        if not figure.get('path'):continue
        p=run/figure['path'];data=core.read_json(p)
        assert p.with_suffix('.png').is_file() and not data.get('render_check',{}).get('text_outside_canvas',[])
    return {'experiment_id':eid,'run_id':run.name,'source_kind':manifest['source_kind'],'session_id':manifest['session_id'],
        'mode':mode,'analysis':str(analysis.relative_to(run)),'metrics':metrics,'original_table_sha256':original_table_sha256,
        'new_table_sha256':core.digest(csv),'table_rows':len(rows),'raw_records':len(raw),'protected_files':protect(run),
        'physical_trials':0,'field_release_authorized':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=('workflows','regression'),required=True)
    parser.add_argument('--reuse',type=Path)
    args=parser.parse_args()
    if (args.phase=='regression')!=bool(args.reuse):parser.error('regression requires --reuse; workflows selects existing completed default SYNTHETIC inputs')
    parent=args.reuse.resolve() if args.reuse else None
    if parent:
        verify_seal(parent);old=core.read_json(parent/'acceptance.json');assert old['status']=='PASS' and old['phase']=='workflows'
    out=core.data_root()/'semantic_table_acceptance'/core.uid('semantic-table-'+args.phase);out.mkdir(parents=True)
    core.write_json(out/'job.started.json',{'created_utc':core.utc(),'pid':os.getpid(),'phase':args.phase});print(out,flush=True)
    commands=[];assertions=[];started=time.monotonic()
    env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8',LANG='C.UTF-8',LC_ALL='C.UTF-8',PYTHONUNBUFFERED='1',
        PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',MPLBACKEND='Agg',PYTHONPATH=os.pathsep.join((str(core.ROOT),str(core.ROOT/'brain_linux/src/auv_bridge'))))
    cli=[sys.executable,'-X','utf8',str(core.ROOT/'tools/auv_evidence/ae.py')]
    def stop(signum,frame):raise InterruptedError('driver observed signal '+str(signum))
    for sig in (signal.SIGINT,signal.SIGTERM):signal.signal(sig,stop)
    def execute(argv):
        i=len(commands);e={'argv':list(map(str,argv)),'expected_exit_code':0,'started_utc':core.utc()};commands.append(e)
        core.write_json(out/f'{i:03}.started.json',e)
        with (out/f'{i:03}.stdout').open('wb') as stdout,(out/f'{i:03}.stderr').open('wb') as stderr:
            child=subprocess.Popen(e['argv'],cwd=core.ROOT,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
            e['pid']=child.pid;core.write_json(out/f'{i:03}.process.json',dict(e))
            try:e['exit_code']=child.wait()
            finally:
                if child.poll() is None:
                    try:os.killpg(child.pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                    try:child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        try:os.killpg(child.pid,signal.SIGKILL)
                        except ProcessLookupError:pass
                        child.wait()
        e['finished_utc']=core.utc();core.write_json(out/f'{i:03}.terminal.json',e)
        print(json.dumps({'command':i,'exit_code':e['exit_code']}),flush=True);assert e['exit_code']==0,e
    try:
        environment=core.snapshot();core.write_json(out/'environment.json',environment);core.archive_sources(out/'source_snapshot',environment)
        if parent:assert environment['source_hashes']==old['environment']['source_hashes'],'Same-source regression only'
        targets=[]
        if parent:
            for a in old['assertions']:
                run=core.find_run(a['run_id']);inspect(run,a['metrics'],a['protected_files'],a['original_table_sha256'])
                targets.append((run,a['metrics'],a['protected_files'],a['original_table_sha256']))
        else:
            all_runs=pipeline.runs()
            for eid in sorted(TARGETS):
                candidates=[]
                for run in all_runs:
                    if not run.name.startswith(eid+'__'):continue
                    m=core.read_json(run/'manifest.initial.yaml');c=core.read_json(run/'config_snapshot/config.json')
                    if m['source_kind']!='SYNTHETIC' or c.get('adapter') is not None or c.get('scenario')!='default':continue
                    try:d=core.latest(run,'derived','analysis_manifest.json')
                    except ValueError:continue
                    if core.read_json(run/'manifest.final.yaml')['status']=='COMPLETE':candidates.append((run,d))
                assert candidates,'BLOCKED_DATA: existing analyzed default required for '+eid
                run,d=sorted(candidates,key=lambda pair:pair[0].name)[0];assert not core.verify(run)
                targets.append((run,core.read_json(d/'metrics.json'),protect(run),core.digest(d/(eid+'-T01.csv'))))
        assert {core.read_json(r/'manifest.initial.yaml')['experiment_id'] for r,_,_,_ in targets}==TARGETS
        prior={p:s for _,_,files,_ in targets for p,s in files.items()};core.write_json(out/'prior_protected.json',prior)
        execute([sys.executable,'-X','utf8','-m','pip','check'])
        for run,expected,protected,original_table in targets:
            if not parent:
                execute(cli+['analyze','--run',run.name])
                eid=core.read_json(run/'manifest.initial.yaml')['experiment_id']
                # Reports may otherwise select old pre-render-fix figures.
                # Reuse every input, append current plots, preserve old files.
                for asset in core.experiment(eid)['assets']:
                    if asset['kind']=='F':execute(cli+['plot','--run',run.name,'--figure',asset['id']])
                execute(cli+['report','--run',run.name,'--audience','both'])
            a=inspect(run,expected,protected,original_table);assertions.append(a);core.write_json(out/(run.name+'.assertions.json'),a)
        documents={name:core.digest(core.ROOT/f'AUV-EVID-S0S6_{name}.md') for name in ('PLAN','OUTPUT')}
        core.write_json(out/'documents.before_pytest.json',documents)
        tests=[str(core.ROOT/'tools/auv_evidence/tests')]
        if not parent:
            tests=[str(core.ROOT/'tools/auv_evidence/tests'/name) for name in ('test_semantic_tables.py','test_protocol_table.py','test_ledger.py')]
            tests += [str(core.ROOT/'tools/auv_evidence/tests/test_spatial_reference.py')+'::test_actual_run_reuse_preserves_raw_and_freezes_original_helper',
                      str(core.ROOT/'tools/auv_evidence/tests/test_tegrastats_capture.py')+'::test_canonical_invalid_lines_all_retained_no_energy_or_compute_claim']
        execute([sys.executable,'-X','utf8','-m','pytest','-q',*tests,'--junitxml='+str(out/'pytest.xml')])
        after={name:core.digest(core.ROOT/f'AUV-EVID-S0S6_{name}.md') for name in ('PLAN','OUTPUT')}
        core.write_json(out/'documents.after_pytest.json',after);assert after==documents,'Unit tests changed real permanent records'
        unchanged(prior)
        for a in assertions:inspect(core.find_run(a['run_id']),a['metrics'],a['protected_files'],a['original_table_sha256'])
        execute(cli+['audit','--id',core.PROJECT])
        assert all(core.digest(core.ROOT/n)==s for n,s in environment['source_hashes'].items())
        cases=list(ET.parse(out/'pytest.xml').getroot().iter('testcase'))
        failed=sum(c.find('failure') is not None or c.find('error') is not None for c in cases)
        skipped=sum(c.find('skipped') is not None for c in cases);assert not failed and not skipped
        core.write_json(out/'acceptance.json',{'created_utc':core.utc(),'status':'PASS','phase':args.phase,
            'scope':('Full tools/auv_evidence/tests on genuinely reused workflow evidence' if parent else 'Six semantic/metadata CLI workflows and five unchanged existing fixture tables')+'; file-only source/host checks and SYNTHETIC declarations, no physical/native-platform acceptance',
            'environment':environment,'commands':commands,'assertions':assertions,'run_ids':[a['run_id'] for a in assertions],
            'passed':len(cases),'failed':failed,'skipped':skipped,'prior_protected_files':len(prior),
            'parent_workflows':str(parent) if parent else None,'parent_workflows_sha256':core.digest(parent/'acceptance.json') if parent else None,
            'root_records_unchanged_by_tests':True,'permanent_document_hashes':documents,
            'elapsed_seconds':time.monotonic()-started,'physical_trials':0,'field_release_authorized':False})
        core.write_json(out/'job.terminal.json',{'created_utc':core.utc(),'status':'PASS','exit_code':0});core.seal(out,out)
        print(json.dumps({'output':str(out),'status':'PASS','passed':len(cases)}),flush=True)
    except BaseException as exc:
        core.write_json(out/'failure.json',{'created_utc':core.utc(),'status':'INTERRUPTED' if isinstance(exc,InterruptedError) else 'FAIL','error':repr(exc),'commands':commands,'assertions':assertions})
        core.write_json(out/'job.terminal.json',{'created_utc':core.utc(),'status':'FAIL','error':repr(exc)});core.seal(out,out);raise


if __name__=='__main__':main()
