"""Explicit CSV columns, units, clock roles and source provenance. No I/O devices."""
from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import io
import json
import math
from pathlib import Path
import re
import shutil

from . import core, stages
from .recorder import record_jsonl
from .units import convert

TIME_FACTORS = {'ns':1, 'us':1000, 'ms':1000000, 's':1000000000}
ROLES = {'SOURCE_STAMP', 'RECEIVE_MONOTONIC', 'RELATIVE_COORDINATE'}
TYPES = {'number','integer','integer_string','boolean','string'}
RESERVED = {*core.COMMON, 't_ns','time_s','analysis_time_ns','analysis_clock_id',
            'native_time_ns','units','source_cells','csv_issues','analysis_valid','field_missing_reasons'}


def validate_profile(profile, eid=None):
    eid = eid or profile.get('experiment_id')
    if profile.get('schema_version')!=1 or profile.get('experiment_id')!=eid:
        raise ValueError('CSV profile schema/experiment mismatch')
    if eid not in stages.CONTRACTS:
        raise ValueError('BLOCKED_CODE: CSV mapping requires an implemented stage contract; S3 fault CSV events need a separate adapter')
    dialect=profile.get('csv',{})
    if dialect.get('encoding') not in {'utf-8','utf-8-sig'}:
        raise ValueError('CSV encoding must be explicit UTF-8 or UTF-8-sig')
    for key in ('delimiter','quotechar'):
        if not isinstance(dialect.get(key),str) or len(dialect[key])!=1 or dialect[key] in '\r\n':
            raise ValueError('explicit single-character delimiter/quotechar required')
    if dialect['delimiter']==dialect['quotechar']:raise ValueError('delimiter and quotechar must differ')
    clock=profile.get('clock',{})
    if (not clock.get('column') or clock.get('unit') not in TIME_FACTORS or clock.get('role') not in ROLES
            or not clock.get('clock_id') or not profile.get('source_id')):
        raise ValueError('CSV requires explicit time column/unit/role, clock_id and source_id')
    kinds=profile.get('allowed_source_kinds')
    if not isinstance(kinds,list) or not kinds or not set(kinds)<={'SYNTHETIC','SIMULATION','REAL'}:
        raise ValueError('CSV profile must explicitly list allowed original source kinds')
    fields=profile.get('fields')
    if not isinstance(fields,dict) or not fields:
        raise ValueError('CSV profile has no mapped fields')
    generated=set(fields)
    for field,spec in fields.items():
        if field in RESERVED or not isinstance(spec,dict) or spec.get('type') not in TYPES:
            raise ValueError(f'unknown/protected CSV field or type: {field}')
        if ('column' in spec)==('constant' in spec):
            raise ValueError(f'{field}: exactly one column or constant required')
        if not isinstance(spec.get('nullable',False),bool):
            raise ValueError('nullable must be boolean')
        if spec.get('nullable') and not spec.get('missing_reason'):
            raise ValueError(f'{field}: nullable field needs a specific missing reason')
        expected_unit=stages.CONTRACTS[eid].get(field)
        if expected_unit=='explicit_feedback_unit':
            declared_unit=fields.get('feedback_unit',{}).get('constant')
            if declared_unit not in {'rpm','N','m','A'} or spec.get('unit')!=declared_unit:
                raise ValueError('dynamic feedback mapping requires an explicit constant feedback_unit and matching physical unit')
            expected_unit=declared_unit
        if spec.get('unit')!=expected_unit:
            raise ValueError(f'{field}: target unit must match the registered stage contract')
        if spec['type'] in {'number','integer'}:
            if not spec.get('native_unit'):
                raise ValueError(f'{field}: explicit native unit required')
            if field+'_native' in fields or field+'_native_unit' in fields:
                raise ValueError('native values are derived from the same source cell, not independently overridden')
            generated.update({field+'_native',field+'_native_unit'})
            convert(0,spec['native_unit'],spec['unit'])  # Reject unknown calibration/unit rules before any run.
        if spec['type']=='boolean':
            if spec.get('nullable'):raise ValueError('unknown boolean state must not be silently treated as false by a stage')
            yes,no=spec.get('true_values'),spec.get('false_values')
            if type(spec.get('constant')) is bool:
                continue
            if (not isinstance(yes,list) or not isinstance(no,list) or not yes or not no
                    or any(not isinstance(t,str) for t in yes+no) or set(yes)&set(no)):
                raise ValueError(f'{field}: disjoint explicit boolean tokens required')
        if spec['type']=='integer_string' and spec['unit']=='ns_string' and spec.get('native_unit')!='ns':
            raise ValueError('integer_string nanosecond fields require explicit native_unit=ns')
    missing=set(stages.CONTRACTS[eid])-generated
    if missing:
        raise ValueError('CSV profile omits required contract fields: '+','.join(sorted(missing)))
    if not isinstance(profile.get('parameters'),dict):
        raise ValueError('explicit stage parameters required; never borrow a fixture calibration/window')
    return eid


def native_ns(token, unit):
    try:
        number=Decimal(token)
    except (InvalidOperation,TypeError,ValueError) as exc:
        raise ValueError('INVALID_NATIVE_TIME') from exc
    if not number.is_finite():
        raise ValueError('NONFINITE_NATIVE_TIME')
    exact=Fraction(number)*TIME_FACTORS[unit]
    if exact.denominator!=1:
        raise ValueError('FRACTIONAL_NANOSECOND; explicit time resolution/rounding policy required')
    return exact.numerator


def cell(value, spec):
    """No truthiness conversion or numeric/unit inference from column names."""
    if value is None or (isinstance(value,str) and value in spec.get('missing_tokens',[''])):
        if spec.get('nullable'):
            return None,None,spec['missing_reason']
        raise ValueError('MISSING_REQUIRED_CELL')
    kind=spec['type']
    if kind=='string':
        if not isinstance(value,str):raise ValueError('EXPECTED_STRING')
        return value,None,None
    if kind=='boolean':
        if 'constant' in spec and type(value) is bool:return value,None,None
        if value in spec['true_values']:return True,None,None
        if value in spec['false_values']:return False,None,None
        raise ValueError('INVALID_BOOLEAN_TOKEN')
    if kind in {'integer','integer_string'}:
        if isinstance(value,bool) or not re.fullmatch(r'-?\d+',str(value)):
            raise ValueError('INVALID_INTEGER_TOKEN')
        parsed=int(value)
        if kind=='integer_string':return str(parsed),None,None
        if abs(parsed)>=2**53:
            raise ValueError('UNSAFE_JSON_INTEGER; use an explicit integer_string contract')
    else:
        try:
            number=Decimal(str(value))
        except InvalidOperation as exc:
            raise ValueError('INVALID_NUMERIC_TOKEN') from exc
        if not number.is_finite():raise ValueError('NONFINITE_NUMERIC_TOKEN')
        parsed=float(number)
        if not math.isfinite(parsed):raise ValueError('NUMERIC_OVERFLOW')
    canonical=convert(parsed,spec['native_unit'],spec['unit'])
    if not math.isfinite(canonical):raise ValueError('CANONICAL_OVERFLOW')
    return canonical,parsed,None


def scan(source, profile=None):
    """CSV records retain exact raw byte spans, including quoted multiline cells."""
    source=Path(source).resolve()
    if not source.is_file():raise ValueError('CSV source must be a regular local file, never a device/pipe/directory')
    data=source.read_bytes()
    if data.startswith(b'version https://git-lfs.github.com/spec/v1'):
        raise ValueError('CSV is an unfetched LFS pointer')
    if profile:
        eid=validate_profile(profile)
        dialect=profile['csv']
    else:
        eid=None;dialect={'encoding':'utf-8-sig','delimiter':',','quotechar':'"'}
    text=data.decode(dialect['encoding'],errors='strict')
    reader=csv.reader(io.StringIO(text,newline=''),delimiter=dialect['delimiter'],quotechar=dialect['quotechar'],strict=True)
    boundaries=[0]+[m.end() for m in re.finditer(rb'\r\n|\r|\n',data)]
    if boundaries[-1]!=len(data):boundaries.append(len(data))
    try:header=next(reader)
    except (StopIteration,csv.Error) as exc:raise ValueError('empty/invalid CSV header') from exc
    if not header or any(not name for name in header) or len(set(header))!=len(header):
        raise ValueError('CSV column names must be nonempty and unique')
    used=set()
    if profile:
        used={s['column'] for s in profile['fields'].values() if 'column' in s}|{profile['clock']['column']}
        if used-set(header):raise ValueError('CSV missing mapped columns: '+','.join(sorted(used-set(header))))
    previous_line=reader.line_num
    origin=previous_time=None
    rows=[];issues=[];fatal=None
    while True:
        start_line=previous_line+1
        start=boundaries[min(previous_line,len(boundaries)-1)]
        try:
            values=next(reader)
        except StopIteration:
            break
        except csv.Error as exc:
            fatal=str(exc)
            values=None
        end_line=reader.line_num
        end=len(data) if fatal else boundaries[min(end_line,len(boundaries)-1)]
        previous_line=end_line
        row={'source_offset':start,'source_byte_end':end,'source_line_start':start_line,'source_line_end':end_line,
             'source_record_index':len(rows),'source_record_sha256':hashlib.sha256(data[start:end]).hexdigest(),
             'source_cells':values,'csv_issues':[],'field_missing_reasons':{}}
        if fatal:
            row['csv_issues'].append({'field':None,'reason':'CSV_SYNTAX_ERROR','detail':fatal})
        elif len(values)!=len(header):
            row['csv_issues'].append({'field':None,'reason':'COLUMN_COUNT_MISMATCH'})
        lookup=dict(zip(header,values or []))
        if profile:
            for field,spec in profile['fields'].items():
                raw=lookup.get(spec['column']) if 'column' in spec else spec['constant']
                native=None
                try:
                    value,native,reason=cell(raw,spec)
                except (ValueError,TypeError,OverflowError) as exc:
                    value,reason=None,str(exc)
                    row['csv_issues'].append({'field':field,'reason':reason,'source_token':raw})
                row[field]=value
                if spec['type'] in {'number','integer'}:
                    row[field+'_native']=native
                    row[field+'_native_unit']=spec['native_unit']
                if reason:row['field_missing_reasons'][field]=reason
            try:
                stamp=native_ns(lookup.get(profile['clock']['column']),profile['clock']['unit'])
                if origin is None:origin=stamp
                if previous_time is not None and stamp<=previous_time:
                    row['csv_issues'].append({'field':profile['clock']['column'],'reason':'NATIVE_TIME_NOT_INCREASING'})
                if stamp<0 and profile['clock']['role']!='RELATIVE_COORDINATE':
                    row['csv_issues'].append({'field':profile['clock']['column'],'reason':'NEGATIVE_NONRELATIVE_TIME'})
                previous_time=stamp
                row.update(native_time_ns=str(stamp),analysis_time_ns=str(stamp-origin),
                           time_s=(stamp-origin)/1e9,t_ns=str(stamp-origin))
            except (ValueError,KeyError,TypeError) as exc:
                row.update(native_time_ns=None,analysis_time_ns=None,time_s=None,t_ns=None)
                row['csv_issues'].append({'field':profile['clock']['column'],'reason':str(exc)})
            row['units']={field:row.get('feedback_unit') if unit=='explicit_feedback_unit' else unit
                          for field,unit in stages.CONTRACTS[eid].items()}
            row['analysis_clock_id']=profile['clock']['clock_id']
        row['value_valid']=not row['csv_issues']
        row['missing_reason']='CSV_MAPPING_ERROR' if row['csv_issues'] else None
        if row['csv_issues']:issues.append({'record':row['source_record_index'],'issues':row['csv_issues']})
        rows.append(row)
        if fatal:break
    inventory={'source':str(source),'source_sha256':hashlib.sha256(data).hexdigest(),'source_bytes':len(data),
        'columns':header,'mapped_columns':sorted(used),'unmapped_columns':[n for n in header if n not in used],
        'rows':len(rows),'valid_rows':sum(r['value_valid'] for r in rows),'issues':issues,'fatal_error':fatal,
        'clock_origin_ns':str(origin) if origin is not None else None,
        'status':'FAIL' if fatal or not rows else 'PARTIAL' if issues else 'PASS',
        'source_kind':'UNVERIFIED','limits':'structural/mapping inspection only; no inferred units, source grade or independent reference'}
    return rows,inventory


def inspect(source,profile=None):
    _,inventory=scan(source,profile)
    out=core.data_root()/'csv_inventory'/core.uid('csv')
    core.write_json(out/'inventory.json',inventory)
    core.seal(out,out)
    return out


def provenance(path, source):
    if not Path(path).is_file():raise ValueError('CSV provenance must be a regular local JSON file')
    p=core.read_json(path)
    if p.get('source_kind') not in {'SYNTHETIC','SIMULATION','REAL'} or not p.get('original_run_id') or not p.get('session_id'):
        raise ValueError('explicit CSV origin source_kind/original_run_id/canonical session required')
    if p.get('source_hashes')!={str(source):core.digest(source)}:
        raise ValueError('CSV provenance source hash mismatch')
    if not p.get('origin_evidence'):
        raise ValueError('CSV origin evidence required, not inferred from filename/columns')
    for ref in p['origin_evidence']:
        if not Path(ref['path']).is_file():raise ValueError('CSV origin witness must be a regular local file')
        if core.digest(ref['path'])!=ref['sha256']:raise ValueError('CSV origin witness hash mismatch')
    return p


def ingest(eid,source,profile_path,provenance_path):
    source,profile_path=Path(source).resolve(),Path(profile_path).resolve()
    if not source.is_file():raise ValueError('CSV source must be a regular local file')
    if not profile_path.is_file():raise ValueError('CSV profile must be a regular local JSON file')
    profile_bytes=profile_path.read_bytes()
    def invalid_constant(value):raise ValueError('nonstandard/nonfinite profile JSON constant: '+value)
    profile=json.loads(profile_bytes,parse_constant=invalid_constant);validate_profile(profile,eid)
    p=provenance(provenance_path,source)
    if p['source_kind'] not in profile['allowed_source_kinds']:
        raise ValueError('CSV original source kind is not allowed by this profile')
    # Header/profile errors are rejected before allocating a run.
    parsed,inventory=scan(source,profile)
    config={**profile['parameters'],'adapter':'csv_mapped','profile':profile,
            'clock_policy':'CSV_NATIVE_LOCAL_COORDINATE','original_run_id':p['original_run_id']}
    run=core.new_run(eid,source_kind=p['source_kind'],run_mode='offline_import',processing='REPLAY',session=p['session_id'],config=config,
        external_source={'type':'csv_frozen_copy','source_path':str(source),'sha256':inventory['source_sha256'],
                         'frozen_path':'raw/source.original.csv','source_recording_run_id':p['original_run_id'],
                         'profile_path':str(profile_path),'profile_sha256':hashlib.sha256(profile_bytes).hexdigest()})
    try:
        shutil.copyfile(source,run/'raw/source.original.csv')
        if core.digest(run/'raw/source.original.csv')!=inventory['source_sha256']:
            raise ValueError('CSV changed before frozen copy')
        core.write_json(run/'config_snapshot/profile.json',profile)
        with (run/'config_snapshot/profile.original.json').open('xb') as stream:stream.write(profile_bytes)
        core.write_json(run/'config_snapshot/provenance.json',p)
        for i,ref in enumerate(p['origin_evidence']):
            target=run/'config_snapshot/origin_evidence'/f'{i:03d}-{Path(ref["path"]).name}'
            target.parent.mkdir(exist_ok=True);target.write_bytes(Path(ref['path']).read_bytes())
            if core.digest(target)!=ref['sha256']:raise ValueError('CSV origin evidence changed before snapshot')
        rows=[]
        for row in parsed:
            role=profile['clock']['role'];native=row.get('native_time_ns')
            row.update(run_id=run.name,session_id=p['session_id'],source_kind=p['source_kind'],original_run_id=p['original_run_id'],
                source_id=profile['source_id'],host_id=p.get('recording_host_id','UNVERIFIED_RECORDING_HOST'),
                boot_id=p.get('recording_boot_id','UNVERIFIED_RECORDING_BOOT'),clock_id=profile['clock']['clock_id'],
                record_id=str(row['source_record_index']),source_seq=None,
                source_stamp_ns=native if role=='SOURCE_STAMP' and native and int(native)>=0 else None,
                receive_monotonic_ns=native if role=='RECEIVE_MONOTONIC' and native and int(native)>=0 else None,
                receive_utc_ns=None,timestamp_kind='CSV_'+role+'_REPLAY',source_file='raw/source.original.csv')
            for field in ('source_seq','source_stamp_ns','receive_monotonic_ns','receive_utc_ns'):
                if row[field] is None:row['field_missing_reasons'][field]='NOT_RECORDED_OR_NOT_THIS_CLOCK_ROLE'
            rows.append(row)
        record_jsonl(run/'raw/records.jsonl',rows)
        core.write_json(run/'raw/csv_inventory.json',inventory)
        record_jsonl(run/'events.jsonl',[])
        if provenance(provenance_path,source)!=p:raise ValueError('CSV provenance changed during import')
        if inventory['fatal_error']:raise ValueError('CSV_SYNTAX_ERROR: '+inventory['fatal_error'])
        core.finish_run(run)
    except BaseException as exc:
        if not (run/'manifest.final.yaml').exists():core.finish_run(run,status='ABORTED',reason=str(exc))
        raise ValueError(f'CSV import aborted; preserved {run.name}: {exc}') from exc
    return run
