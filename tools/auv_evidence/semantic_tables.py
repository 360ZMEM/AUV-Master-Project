"""Scientific table content from retained observations and bounded file audits.

No target state, firmware behavior, sensor limits or physical qualification is
inferred from a source file, a fixture flag, a checksum or an observed extreme.
"""
from __future__ import annotations

import ast
from collections import Counter,defaultdict
import json
import math
import os
from pathlib import Path,PurePosixPath
import re
import shutil
import tempfile

from . import core

CONTRACT='scientific_table_content_v1'
SUPPORTED={'AE-S0-01','AE-S0-03','AE-S0-04','AE-S2-02','AE-S2-04'}
MAX_FILES=4096
MAX_BYTES=64*1024*1024
MIN_HEADROOM=1024*1024


class RestoreBound(ValueError):
    """A valid capsule can exceed the bounded local check's capabilities."""


def compact(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)


def finite(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)


def register_contract(experiment):
    eid=experiment['id']
    if eid not in SUPPORTED|{'AE-S6-05'}:return
    table=next(a for a in experiment['assets'] if a['kind']=='T')
    experiment.setdefault('table_contracts',{}).setdefault(table['id'],{})[CONTRACT]={
        'scope':'Reviewed analysis-source facts, initial-capsule restore checks or declared observation summaries; no device qualification',
        'preserve':'All input observations, old metric IDs/definitions/values and original raw/config/derived bytes',
        'evidence_roles':['DECLARED_OBSERVATION','SOURCE_CAPABILITY','EFFECTIVE_DEPLOYMENT_UNKNOWN','ARCHIVE_CHECK','DECLARED_GROUP_SUMMARY'],
        'archive_scope':'Initial root seal only; bounded local temporary copy, not later media/derived products, fresh install or power-loss durability',
        'archive_analysis_status':'Missing seal/bounds/free-space -> PARTIAL; invalid seal/hash/restore -> FAIL; numeric M01/M02 retain their own scope',
        'unknowns':['effective_firmware','native_clock_identity','physical_unit_calibration','sensor_range_bandwidth','approved_thresholds','independent_physical_trials'],
        'geometry_metadata_only':eid=='AE-S6-05'}


def extra_metadata(eid):
    if eid!='AE-S6-05':return {}
    return {'semantic_metadata_contract':CONTRACT,'derived_column_units':{
        'relative_z':'m','height':'m','radius':'m','axis_depth':'m','cover':'m',
        'relative_valid':'bool','reference_fresh':'bool','same_origin':'bool',
        'axis_reason':'reason_text_or_null','cover_reason':'reason_text_or_null'},
        'quantity_roles':{'relative_z':'relative magnetic vertical separation; independent of seabed availability',
            'axis_depth':'relative_z-height only under declared relative_valid, present height, reference_fresh and same_origin',
            'cover':'axis_depth-radius; unknown radius withdraws cover separately'},
        'uncertainty_status':'UNVERIFIED: covariance/shared-height bias and total uncertainty not established',
        'independent_burial_truth':'NOT_ESTABLISHED','physical_unit_verified':False,
        'limitation':'Declared numeric fixture release conditions only; unchanged values and reasons, no real acoustic fusion, datum/calibration or absolute burial accuracy inferred.'}


def observations(rows):
    return [{**r,'record_kind':'DECLARED_OBSERVATION',
        'observation_scope':'Retained input declarations/file observations; not an authenticated device or independent physical trial'} for r in rows]


def capability_rows(run,revision,rows,eid):
    """Reuse the original repository capability audit in a new derived view."""
    from . import baseline
    view=revision/'capability_audit';view.mkdir()
    baseline.freeze_capabilities(view)
    inventory=baseline.capability_table(view)
    contracts={item[0]:item for item in baseline.CAPABILITY_SOURCES}
    result=[]
    for item in inventory:
        row={**item,'record_kind':'SOURCE_CAPABILITY','snapshot_role':'ANALYSIS_SOURCE_NOT_EFFECTIVE_DEPLOYMENT',
             'physical_qualified':False,'firmware_match':'UNVERIFIED'}
        if item['frozen_path']:
            path=view/item['frozen_path'];row['frozen_path']=str(path.relative_to(run))
            _,relative,cls,members,_,_=contracts[item['capability']]
            tree=ast.parse(path.read_bytes())
            nodes=[n for n in ast.walk(tree) if isinstance(n,ast.ClassDef) and n.name==cls] if cls else []
            row.update(class_name=cls,required_members=compact(members),class_source_line=nodes[0].lineno if nodes else None)
            direct={}
            for node in nodes[0].body if nodes else []:
                if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):direct[node.name]=node
                if isinstance(node,ast.Assign):
                    for target in node.targets:
                        if isinstance(target,ast.Name):direct[target.id]=node
            row['member_source_spans']=compact({name:[direct[name].lineno,direct[name].end_lineno] for name in members if name in direct})
            row['api_check_scope']='DIRECT_CLASS_DECLARATIONS_NOT_RUNTIME_BEHAVIOR' if cls else 'SOURCE_FILE_PRESENT_ONLY'
            row['missing_direct_required_members']=compact(sorted(set(members)-set(direct))) if cls else None
            row['baseline_api_presence_status']=row['new_system_status']
            if cls and (not nodes or set(members)-set(direct)):row['new_system_status']='SOURCE_CONTRACT_MISSING'
            if cls=='ControlModeByte' and nodes:
                declared={};uninterpreted=[];spans=json.loads(row['member_source_spans'])
                for node in nodes[0].body:
                    if not isinstance(node,ast.Assign) or not isinstance(node.targets[0],ast.Name):continue
                    name=node.targets[0].id
                    if name in members:spans[name]=[node.lineno,node.end_lineno]
                    if isinstance(node.value,ast.Constant) and type(node.value.value) is int:declared[name]=node.value.value
                    else:uninterpreted.append(name)
                row.update(declared_mode_values=compact(declared),uninterpreted_enum_members=compact(uninterpreted),
                    member_source_spans=compact(spans),enum_scope='Source declarations only; not a parser allowlist, effective policy or firmware permission')
            recorded=run/'config_snapshot/source'/relative
            row['recorded_snapshot_sha256']=core.digest(recorded) if recorded.is_file() else None
            row['analysis_vs_recorded_source']='SAME_BYTES' if row['recorded_snapshot_sha256']==item['sha256'] else 'DIFFERENT_OR_NOT_RECORDED'
        result.append(row)
    by={r['capability']:r for r in result};obs=observations(rows)
    aliases={'command_arbitration':'command_ownership','thrust_allocation':'low_level_PID_and_force_allocation',
             'PID_placement':'low_level_PID_and_force_allocation'}
    allowed_paths={r['source_path'] for r in result if r['source_path']}
    for row in obs:
        capability=aliases.get(row.get('feature'));source=by.get(capability,{})
        row.update(declared_confirmed=row.get('confirmed'),matched_capability=capability,
            source_contract_observation=source.get('new_system_status'),
            declared_path_binding='IN_FIXED_REVIEW_SET' if row.get('evidence_path') in allowed_paths else 'NOT_IN_FIXED_REVIEW_SET',
            declared_transition_scope='FIXTURE_INPUT_NOT_EXECUTED_POLICY' if eid=='AE-S0-03' else None,
            deployed_permission_verified=False,physical_qualified=False)
    result+=obs
    result.append({'record_kind':'EFFECTIVE_DEPLOYMENT_UNKNOWN','effective_mode_policy':'UNVERIFIED',
        'effective_safety_configuration':'UNVERIFIED','original_PID_STM32_placement':'UNVERIFIED_DEVICE_OR_FIRMWARE',
        'source_clock_propagation':'NOT_ESTABLISHED','independent_action_feedback':'NOT_ESTABLISHED',
        'limitation':'Source/API membership and input transition flags do not establish original firmware, active configuration, executed policy, execution permission or physical response.'})
    return result,{'capability_source_audit':str((view/'raw/capability_inventory.json').relative_to(run)),
        'capability_audit_function':'baseline.freeze_capabilities/capability_table',
        'capability_audit_script_sha256':core.digest(Path(baseline.__file__)),'analysis_source_not_historical_policy':True}


def _capsule_members(run):
    seal=run/'checksums.sha256'
    if seal.stat().st_size>1024*1024:raise RestoreBound('INITIAL_SEAL_TOO_LARGE')
    members={};total=seal.stat().st_size
    for line in seal.read_text(encoding='utf-8').splitlines():
        if not line:continue
        try:sha,name=line.split('  ',1)
        except ValueError as exc:raise ValueError('INVALID_INITIAL_SEAL_LINE') from exc
        portable_name=name.replace('\\','/') if os.name=='nt' else name
        relative=PurePosixPath(portable_name)
        if (not re.fullmatch('[0-9a-f]{64}',sha) or relative.is_absolute() or '..' in relative.parts
                or relative.as_posix()!=portable_name or ('\\' in name and os.name!='nt') or ':' in name or any(ord(c)<32 for c in name)):
            raise ValueError('UNSAFE_OR_INVALID_INITIAL_SEAL_PATH')
        name=portable_name
        if name in members:raise ValueError('DUPLICATE_INITIAL_SEAL_PATH')
        if name not in {'manifest.initial.yaml','manifest.final.yaml','events.jsonl'} and not name.startswith(('raw/','config_snapshot/')):
            raise RestoreBound('INITIAL_SEAL_INCLUDES_OUT_OF_SCOPE_PRODUCTS')
        if len(members)>=MAX_FILES-1:raise RestoreBound('INITIAL_CAPSULE_FILE_COUNT_BOUND')
        path=run/name
        linked=any(run.joinpath(*relative.parts[:i]).is_symlink() for i in range(1,len(relative.parts)+1))
        if not path.resolve().is_relative_to(run.resolve()) or linked or not path.is_file():
            raise ValueError('INITIAL_CAPSULE_FILE_MISSING_OR_UNSAFE')
        total+=path.stat().st_size
        if total>MAX_BYTES:raise RestoreBound('INITIAL_CAPSULE_BYTE_BOUND')
        if core.digest(path)!=sha:raise ValueError('INITIAL_CAPSULE_HASH_MISMATCH')
        members[name]=sha
    required={'manifest.initial.yaml','manifest.final.yaml','events.jsonl',
              'config_snapshot/config.json','config_snapshot/registry.json','config_snapshot/environment.json'}
    if not required<=members.keys():raise ValueError('INITIAL_CAPSULE_REQUIRED_METADATA_MISSING')
    raw_original=core.read_json(run/'manifest.final.yaml')['raw_hashes']
    raw={name.replace('\\','/') if os.name=='nt' else name:sha for name,sha in raw_original.items()}
    if len(raw)!=len(raw_original):raise ValueError('AMBIGUOUS_RAW_INVENTORY_PATHS')
    if any(members.get(name)!=sha for name,sha in raw.items()):raise ValueError('INITIAL_SEAL_RAW_INVENTORY_MISMATCH')
    members['checksums.sha256']=core.digest(seal)
    return members


def archive_checks(run):
    """Actual original-capture capsule restoration; never copy an active revision."""
    checks=[]
    def add(name,status,**kw):checks.append({'record_kind':'ARCHIVE_CHECK','check':name,'check_status':status,
        'check_scope':'INITIAL_CAPTURE_CAPSULE_ONLY_NOT_LATER_MEDIA_OR_DERIVED_PRODUCTS',**kw})
    seal=run/'checksums.sha256'
    if seal.is_symlink():
        add('INITIAL_SEAL','FAIL',reason='INITIAL_ROOT_SEAL_SYMLINK')
        return checks,{'status':'FAIL','members':{},'temporary_copy_removed':True}
    if not seal.is_file():
        add('INITIAL_SEAL','BLOCKED_DATA',reason='INITIAL_ROOT_SEAL_MISSING')
        add('LOCAL_RESTORE','NOT_RUN',reason='NO_VERIFIABLE_INITIAL_CAPSULE')
        return checks,{'status':'PARTIAL','members':{},'temporary_copy_removed':True}
    try:
        members=_capsule_members(run);total=sum((run/n).stat().st_size for n in members)
        add('INITIAL_SEAL_AND_MEMBERS','PASS',files=len(members),bytes=total,seal_sha256=members['checksums.sha256'])
        if len(members)>MAX_FILES or total>MAX_BYTES:
            add('LOCAL_RESTORE','BLOCKED_ENVIRONMENT',reason='BOUNDED_RESTORE_LIMIT_EXCEEDED',maximum_files=MAX_FILES,maximum_bytes=MAX_BYTES)
            return checks,{'status':'PARTIAL','members':members,'temporary_copy_removed':True}
        with tempfile.TemporaryDirectory(prefix='auv-initial-capsule-') as temp:
            scratch=Path(temp)
            if shutil.disk_usage(scratch).free<2*total+MIN_HEADROOM:
                add('LOCAL_RESTORE','BLOCKED_ENVIRONMENT',reason='INSUFFICIENT_TEMPORARY_HEADROOM')
                return checks,{'status':'PARTIAL','members':members,'temporary_copy_removed':True}
            restored=scratch/run.name;restored.mkdir()
            for name,sha in members.items():
                target=restored/name;target.parent.mkdir(parents=True,exist_ok=True)
                with (run/name).open('rb') as source,target.open('xb') as output:shutil.copyfileobj(source,output)
                if core.digest(target)!=sha:raise ValueError('RESTORE_COPY_HASH_MISMATCH')
            errors=core.verify(restored)
            if errors:raise ValueError('RESTORE_VERIFICATION_FAILED: '+repr(errors))
            raw=restored/'raw/records.jsonl';records=core.read_records(raw)
            add('LOCAL_RESTORE','PASS',files=len(members),bytes=total,restored_records=len(records),raw_sha256=core.digest(raw))
        if Path(temp).exists():raise ValueError('TEMPORARY_RESTORE_NOT_REMOVED')
        if any(core.digest(run/name)!=sha for name,sha in members.items()):raise ValueError('SOURCE_CHANGED_DURING_RESTORE')
        add('ORIGINAL_BYTES_AND_CLEANUP','PASS',original_files_unchanged=len(members),temporary_copy_removed=True)
        return checks,{'status':'PASS','members':members,'temporary_copy_removed':True}
    except RestoreBound as exc:
        add('LOCAL_RESTORE','BLOCKED_ENVIRONMENT',reason=str(exc),maximum_files=MAX_FILES,maximum_bytes=MAX_BYTES)
        return checks,{'status':'PARTIAL','members':{},'temporary_copy_removed':True}
    except (OSError,ValueError,KeyError,TypeError) as exc:
        add('LOCAL_RESTORE_OR_SEAL','FAIL',reason=type(exc).__name__+': '+str(exc))
        return checks,{'status':'FAIL','members':locals().get('members',{}),
                       'temporary_copy_removed':'temp' not in locals() or not Path(temp).exists()}


def _groups(rows,field):
    groups=defaultdict(list)
    for i,row in enumerate(rows):
        key=(row.get(field) or row.get('source_id'),row.get('source_id'),row.get('host_id'),row.get('boot_id'),row.get('clock_id'),row.get('source_kind'))
        # Missing identities cannot authorize cross-record pooling/time windows.
        if not all(isinstance(v,str) and v.strip() for v in key):key+=('UNVERIFIED_ROW_'+str(i),)
        groups[key].append(row)
    return list(groups.values())


def group_summaries(eid,rows,config):
    summaries=[]
    for rs in _groups(rows,'rail' if eid=='AE-S2-02' else 'stream'):
        r=rs[0];eligible=[x for x in rs if x.get('analysis_valid',True) is True]
        times=[x['time_s'] for x in eligible if finite(x.get('time_s'))]
        row={'record_kind':'DECLARED_GROUP_SUMMARY','rail_or_source':r.get('rail') or r.get('stream') or r.get('source_id'),
            'source_id':r.get('source_id'),'host_id':r.get('host_id'),'boot_id':r.get('boot_id'),'clock_id':r.get('clock_id'),'source_kind':r.get('source_kind'),
            'declared_identity_complete':all(isinstance(r.get(k),str) and r[k].strip() for k in ('source_id','host_id','boot_id','clock_id','source_kind')),
            'recorded_rows':len(rs),'analysis_eligible_rows':len(eligible),'time_min_s':min(times) if times else None,
            'time_max_s':max(times) if times else None,'analysis_window_s':max(times)-min(times) if len(times)>1 else None,
            'time_role':'DECLARED_ANALYSIS_COORDINATE_NOT_DEVICE_UPTIME_OR_NATIVE_SAMPLING',
            'planned_target_duration_s':None,'planned_target_duration_status':'UNVERIFIED',
            'declared_threshold_source':config.get('threshold_source'),'approved_thresholds':'UNVERIFIED',
            'physical_unit_calibration':'UNVERIFIED','native_sample_clock':'UNVERIFIED','device_stability_acceptance':'NOT_EVALUABLE'}
        quantities=('voltage','current','power','temperature') if eid=='AE-S2-02' else ('cpu','ram')
        for field in quantities:
            values=[x[field] for x in eligible if finite(x.get(field))]
            row.update({field+'_observed_min':min(values) if values else None,field+'_observed_max':max(values) if values else None,
                        field+'_recorded_values':len(values),field+'_measurement_range':None,
                        field+'_range_bandwidth_calibration_status':'UNVERIFIED_SENSOR_SPEC'})
        if eid=='AE-S2-04':
            received=[x['stream_received'] for x in eligible if type(x.get('stream_received')) is bool]
            row.update(declared_stream_received_rows=sum(received),declared_stream_unreceived_rows=len(received)-sum(received),
                declared_stream_received_fraction=sum(received)/len(rs) if received and len(received)==len(rs) else None,
                stream_fraction_missing_reason=None if received and len(received)==len(rs) else 'INCOMPLETE_DECLARATIONS_OR_INVALID_ROWS',
                stream_denominator_scope='All recorded rows; fraction withheld with any unknown/ineligible bool, not verified sender samples',
                stream_boolean_rows=len(received),stream_unknown_or_ineligible_rows=len(rs)-len(received))
            for field in ('queue_dropped','restart_count'):
                values=[x[field] for x in eligible if finite(x.get(field))]
                valid=[v for v in values if v>=0]
                row.update({field+'_maximum_nonnegative_observation':max(valid) if valid else None,
                    field+'_negative_values':sum(v<0 for v in values),
                    field+'_regressions':sum(b<a for a,b in zip(values,values[1:])),
                    field+'_meaning':'Observed cumulative declarations; no summed cross-reset/device total inferred'})
        summaries.append(row)
    return summaries


def write_table(run,revision,eid,rows):
    """Return semantic analysis status, or None when the old table stays intact."""
    if eid not in SUPPORTED:return None
    manifest=core.read_json(run/'manifest.initial.yaml');config=core.read_json(run/'config_snapshot/config.json')
    metadata={};status='PASS'
    if eid in {'AE-S0-01','AE-S0-03'}:
        table,metadata=capability_rows(run,revision,rows,eid)
    elif eid=='AE-S0-04':
        checks,summary=archive_checks(run);table=observations(rows)+checks;status=summary['status']
        core.write_json(revision/'initial_capsule_checks.json',summary)
        metadata={'archive_checks':checks,'archive_evaluation_status':status,
            'restore_scope':'Original root seal only; later derived/media not restored; no power-loss durability or full fresh-platform acceptance'}
    else:table=observations(rows)+group_summaries(eid,rows,config)
    fid=eid+'-T01';core.write_csv(revision/(fid+'.csv'),table)
    units={'time_min_s':'s','time_max_s':'s','analysis_window_s':'s','recorded_rows':'count','analysis_eligible_rows':'count',
           'files':'count','bytes':'byte','restored_records':'count','temporary_copy_removed':'bool',
           'planned_target_duration_s':'s','declared_identity_complete':'bool','original_files_unchanged':'count',
           'class_source_line':'one_based_source_line','declared_stream_received_rows':'count',
           'declared_stream_unreceived_rows':'count','declared_stream_received_fraction':'fraction',
           'stream_boolean_rows':'count','stream_unknown_or_ineligible_rows':'count'}
    for name in ('queue_dropped','restart_count'):
        for suffix in ('_maximum_nonnegative_observation','_negative_values','_regressions'):units[name+suffix]='count'
    for name,unit in {'voltage':'V','current':'A','power':'W','temperature':'degC','cpu':'percent','ram':'MB'}.items():
        for suffix in ('_observed_min','_observed_max'):units[name+suffix]=unit
        units[name+'_recorded_values']='count'
    core.write_json(revision/(fid+'.json'),{'asset_id':fid,'title':next(a['title'] for a in core.experiment(eid)['assets'] if a['id']==fid),
        'run_id':run.name,'session_id':manifest['session_id'],'source_kind':manifest['source_kind'],'contract':CONTRACT,
        'raw_hashes':core.read_json(run/'manifest.final.yaml')['raw_hashes'],'columns':list(dict.fromkeys(k for r in table for k in r)),
        'declared_input_units':rows[0].get('units',{}) if rows else {},'summary_column_units':units,
        'record_counts':dict(Counter(r['record_kind'] for r in table)),'semantic_table_status':status,
        'table_evidence_kind':'SOURCE_OR_HOST_FILE_CHECKS_AND_DECLARED_OBSERVATIONS_NOT_DEVICE_PROOF',
        'artifact_status':'GENERATED','physical_unit_verified':False,'field_release_authorized':False,
        'limitation':'All observations retained. Source/API membership, observed extrema, fixture counters and file hashes do not certify firmware, effective permissions, sensor limits, actual data completeness or physical independent trials.',**metadata})
    return status


def report_lines(analysis,eid):
    if eid not in SUPPORTED|{'AE-S6-05'}:return []
    path=analysis/(eid+'-T01.json')
    if not path.is_file():return []
    data=core.read_json(path)
    if data.get('contract')!=CONTRACT and data.get('semantic_metadata_contract')!=CONTRACT:return []
    lines=['','## Scientific table scope','',f"Table `{analysis.parent.name}/{analysis.name}/{eid}-T01.csv`; contract `{CONTRACT}`.",
        data['limitation'],'All original metric definitions and denominators retain their declared scope; table generation is not target acceptance. field_release_authorized=false.']
    if eid=='AE-S0-04':lines += [f"Actual initial-capsule archive evaluation: **{data['archive_evaluation_status']}**. Numeric receipt/drop metrics do not certify archive restoration.",data['restore_scope']]
    if eid in {'AE-S0-01','AE-S0-03'}:lines += ['Source facts use the analysis-time frozen repository, separately compared to recorded source hashes. Input confirmed/transition flags are declarations, not executed policy or deployed firmware permission.']
    if eid in {'AE-S2-02','AE-S2-04'}:lines += ['Groups use declared source/host/boot/clock identities; incomplete identities are not pooled. Observed extrema are not sensor ranges. Cumulative maxima are not summed losses across resets. Target duration, sampling bandwidth, calibration and approved limits remain unknown.']
    if eid=='AE-S6-05':lines += ['Axis depth and cover retain their original m units and conditional nulls. Shared height bias/covariance and independent burial truth remain unverified; no new real acoustic fusion or uncertainty bound is inferred.']
    return lines
