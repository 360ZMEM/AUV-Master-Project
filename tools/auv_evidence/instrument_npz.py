"""Read-only ADC NPZ inspection and explicit acquisition-bundle replay.

Never unpickle, infer a sensitivity, reverse resampling, reconstruct ADC codes,
or turn a float header timestamp into a native sensor clock. File hashes and
declarations preserve provenance; they do not authenticate physical truth.
"""
from __future__ import annotations

import copy
from fractions import Fraction
import hashlib
import io
import json
import math
from pathlib import Path
import re
import stat
import sys
import zipfile
import zlib

import numpy as np

from . import core,magnetic_calibration as magnetic
from .metrics import integer_ns
from .recorder import record_jsonl

MAX_FILE_BYTES=64*1024*1024
MAX_EXPANDED_BYTES=256*1024*1024
MAX_MEMBERS=128
MAX_BUNDLE_BYTES=256*1024*1024
MAX_BUNDLE_EXPANDED_BYTES=512*1024*1024
MAX_RECORDS=1_000_000
IDENTITY_FIELDS={'acquisition_id','canonical_acquisition_id','split','sample_index','sample_time_s',
                 'sample_native_ns','acquisition_clock_id','sample_time_role'}
UNITS={**magnetic.FIELDS,'reference_sample_native_ns':'ns_string_or_null'}
MAPPABLE=set(magnetic.FIELDS)-IDENTITY_FIELDS-{'voltage_'+a for a in 'xyz'}-{'instrument_profile_id','scale_verified','magnetic_source_id'}
MAPPABLE.update({'sample_native_ns','sample_index','reference_sample_native_ns'})
PROCESSING={'ORIGINAL_UNFILTERED','RECORDER_POSSIBLY_RESAMPLED','SNAPSHOT_WINDOW_UNVERIFIED'}


def strict_json(data):
    def invalid(value):raise ValueError('nonfinite JSON constant: '+value)
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('duplicate JSON key: '+key)
            result[key]=value
        return result
    return json.loads(data,parse_constant=invalid,object_pairs_hook=pairs)


def read_regular(path,limit=MAX_FILE_BYTES):
    path=Path(path).resolve()
    if not stat.S_ISREG(path.stat().st_mode) or not 0<path.stat().st_size<=limit:
        raise ValueError('bounded nonempty regular local file required: '+str(path))
    with path.open('rb') as f:data=f.read(limit+1)
    if len(data)>limit:raise ValueError('source grew beyond size limit')
    if data.startswith(b'version https://git-lfs.github.com/spec/v1'):
        raise ValueError('LFS pointer is not an instrument original')
    return path,data


def scalar_description(array):
    result={'dtype':str(array.dtype),'shape':list(array.shape)}
    if array.size<=16 and array.dtype.kind in 'biufUS':
        result['native_repr']=repr(array.tolist())
        if array.dtype.kind=='f':result['native_ieee_bytes_hex']=array.tobytes().hex()
    return result


def scan(source,*,require_instrument=True):
    """Bounded ZIP/NPY preflight before loading any array; no extraction."""
    source,data=read_regular(source)
    arrays={};members={}
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries=archive.infolist()
            if not entries or len(entries)>MAX_MEMBERS or sum(i.file_size for i in entries)>MAX_EXPANDED_BYTES:
                raise ValueError('NPZ member/expanded size limit')
            if len({i.filename for i in entries})!=len(entries):raise ValueError('duplicate NPZ members')
            for entry in entries:
                if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*\.npy',entry.filename) or entry.flag_bits&1:
                    raise ValueError('unsupported NPZ member name/encryption')
                content=archive.read(entry);stream=io.BytesIO(content)
                version=np.lib.format.read_magic(stream)
                if version==(1,0):shape,fortran,dtype=np.lib.format.read_array_header_1_0(stream,max_header_size=10000)
                elif version==(2,0):shape,fortran,dtype=np.lib.format.read_array_header_2_0(stream,max_header_size=10000)
                else:raise ValueError('unsupported NPY header version')
                if dtype.hasobject:raise ValueError('object arrays/pickle are never allowed')
                expected=math.prod(shape)*dtype.itemsize
                if expected>MAX_EXPANDED_BYTES or expected!=len(content)-stream.tell():
                    raise ValueError('NPY declared shape/dtype/payload size conflict')
                key=entry.filename[:-4]
                value=np.load(io.BytesIO(content),allow_pickle=False,max_header_size=10000)
                arrays[key]=value
                members[key]={**scalar_description(value),'member_sha256':hashlib.sha256(content).hexdigest(),
                              'member_bytes':len(content),'fortran_order':bool(fortran)}
    except (zipfile.BadZipFile,EOFError,zlib.error,RuntimeError,NotImplementedError) as exc:
        raise ValueError('damaged or unsupported NPZ/NPY: '+str(exc)) from exc
    volts=None;rate=None
    if require_instrument:
        for key in ['voltage','sample_rate_hz','channels']:
            if key not in arrays:raise ValueError('missing native instrument array '+key)
        volts=arrays['voltage'];rate=arrays['sample_rate_hz'];channels=arrays['channels']
        if volts.ndim!=2 or volts.shape[1]!=3 or volts.shape[0]<1 or volts.dtype.kind not in 'fiu':
            raise ValueError('voltage must be a nonempty N x 3 real numeric array')
        if rate.shape!=() or rate.dtype.kind not in 'fiu' or not math.isfinite(float(rate)) or float(rate)<=0:
            raise ValueError('sample_rate_hz must be an explicit positive finite scalar')
        if channels.shape!=(3,) or channels.dtype.kind not in 'iu' or channels.tolist()!=[0,1,2]:
            raise ValueError('explicit native channels [0,1,2] required; never select/reorder silently')
    if core.digest(source)!=hashlib.sha256(data).hexdigest():raise ValueError('NPZ changed during inspection')
    inventory={'status':'PASS','source':str(source),'source_sha256':hashlib.sha256(data).hexdigest(),
               'source_bytes':len(data),'arrays':members,'recorded_rows':len(volts) if volts is not None else None,
               'stored_sample_rate_hz':float(rate) if rate is not None else None,
               'nonfinite_voltage_cells':int(np.count_nonzero(~np.isfinite(volts))) if volts is not None else None,
               'source_kind':'UNVERIFIED','original_adc_sample_rate_hz':None,
               'clock_scope':'stored array grid only unless separately declared native clock array is bound',
               'header_timestamp_scope':'float header values/bits preserved; not a reconstructed source/receive clock',
               'calibration_header_scope':'metadata retained; never evidence voltage is already calibrated'}
    if inventory['nonfinite_voltage_cells']:inventory['status']='PARTIAL'
    return arrays,inventory,data


def inspect(source):
    out=core.data_root()/'instrument_inventory'/core.uid('npz')
    path,data=read_regular(source)
    try:
        _,inventory,_=scan(path)
    except (ValueError,OSError,TypeError) as exc:
        inventory={'status':'FAIL','source':str(path),'source_sha256':hashlib.sha256(data).hexdigest(),
                   'source_kind':'UNVERIFIED','error':str(exc),'physical_validation':'NOT_RUN'}
    out.mkdir(parents=True)
    with (out/'source.original.npz').open('xb') as f:f.write(data)
    core.write_json(out/'inventory.json',inventory);core.seal(out,out)
    return out


def reference_file(ref,base,files):
    path=Path(ref['path']);path=(base/path).resolve() if not path.is_absolute() else path.resolve()
    path,data=read_regular(path)
    sha=hashlib.sha256(data).hexdigest()
    if ref.get('sha256')!=sha:raise ValueError('declared source hash mismatch: '+str(path))
    if path in files and files[path]!=data:raise ValueError('source changed during bundle loading')
    files[path]=data
    if sum(len(value) for value in files.values())>MAX_BUNDLE_BYTES:raise ValueError('bundle byte limit exceeded')
    return path,data


def validate_profile(profile):
    if profile.get('schema_version')!=1 or profile.get('experiment_id')!='AE-S6-01':
        raise ValueError('instrument NPZ supports explicit AE-S6-01 profile version 1 only')
    if not isinstance(profile.get('source_id'),str) or not profile['source_id'].strip():raise ValueError('source_id required')
    if not profile.get('allowed_source_kinds') or not set(profile['allowed_source_kinds'])<={'SYNTHETIC','SIMULATION','REAL'}:
        raise ValueError('explicit allowed original source kinds required')
    config=copy.deepcopy(profile['parameters']);plans=magnetic.validate_plan(config)
    if len(plans)>64 or sum(s['planned_samples'] for s in plans.values())>MAX_RECORDS:
        raise ValueError('bounded offline acquisition/sample count limit exceeded; no truncation')
    if config.get('vendor_hashes')!={name:core.digest(core.ROOT/path) for name,path in magnetic.SOURCES.items()}:
        raise ValueError('explicit reviewed vendor source hashes required; no arbitrary source/version fallback')
    if not config['fit'].get('target_source'):raise ValueError('declared scalar fit-target source required')
    if set(profile['acquisitions'])!=set(plans):raise ValueError('profile must cover ALL planned acquisitions, including absent ones')
    for aid,spec in profile['acquisitions'].items():
        if spec.get('sample_processing') not in PROCESSING or type(spec.get('scale_verified')) is not bool:
            raise ValueError('explicit processing role and scale verification required')
        if not isinstance(spec.get('instrument_profile_id'),str):raise ValueError('explicit instrument version required')
        constants=spec.get('constants',{});bindings=spec.get('array_fields',{})
        if set(constants)&set(bindings) or not set(constants)<=MAPPABLE-{'sample_index','sample_native_ns'} or not set(bindings)<=MAPPABLE:
            raise ValueError('unknown/protected/ambiguous NPZ field mapping')
        for field,binding in bindings.items():
            if binding.get('input') not in {'instrument','reference'} or not isinstance(binding.get('key'),str):
                raise ValueError('explicit NPZ input and array key required')
            if binding.get('unit')!=UNITS.get(field):raise ValueError('NPZ native/target units must match reviewed contract: '+field)
            if field=='reference_source_id':raise ValueError('reference source identity must be a fixed witnessed constant, not an array alias')
            if field=='reference_sample_native_ns' and binding['input']!='reference':
                raise ValueError('reference sample clock must come from the separate reference original')
            if 'column' in binding and (type(binding['column']) is not int or binding['column']<0):raise ValueError('invalid array column')
            if field.startswith('counts_') or field in {'sample_index','sample_native_ns'}:
                if binding['input']!='instrument':raise ValueError('instrument counts/index/clock cannot come from reference file')
            if field.startswith('counts_') and spec['sample_processing']!='ORIGINAL_UNFILTERED':
                raise ValueError('native counts cannot qualify resampled/unknown-processing voltage')
        mapped_counts={field for field in bindings if field.startswith('counts_')}
        if mapped_counts and mapped_counts!={'counts_'+a for a in 'xyz'}:raise ValueError('all three native count bindings required')
        if any(field.startswith('counts_') for field in constants):raise ValueError('ADC counts must be native arrays, not constants')
        if 'reference_sample_native_ns' in constants:raise ValueError('reference sample clock must be a native array')
        if any(field in bindings for field in ['reference_'+a+'_ut' for a in 'xyz']):
            if not isinstance(constants.get('reference_source_id'),str) or not constants['reference_source_id'].strip():
                raise ValueError('independent vector bindings require a fixed witnessed reference_source_id')
        if any(field in constants for field in ['reference_'+a+'_ut' for a in 'xyz']):
            raise ValueError('independent reference vector must be bound to original arrays, not constants')
        for field,value in constants.items():
            if UNITS[field]=='bool' and type(value) is not bool:raise ValueError('explicit boolean constants required')
    return config,plans


def array_column(arrays,spec,n):
    if spec['key'] not in arrays:raise ValueError('explicitly bound NPZ array missing: '+spec['key'])
    array=arrays[spec['key']]
    if 'column' in spec:
        if array.ndim!=2 or array.shape[1]<=spec['column']:raise ValueError('NPZ bound column shape conflict')
        array=array[:,spec['column']]
    if array.shape!=(n,):raise ValueError('NPZ bound vector length mismatch; no interpolation or truncation')
    return array


def native_value(array,index,field):
    value=array[index].item();unit=UNITS[field]
    if isinstance(value,bytes):value=value.decode('utf-8')
    if field=='sample_index' or field.endswith('_native_ns') or field.startswith('counts_'):
        if array.dtype.kind not in ('iuUS' if field.endswith('_native_ns') else 'iu'):
            raise ValueError('native counts/index/ns must be integers or explicit ns strings, never float')
        if field.endswith('_native_ns'):return str(integer_ns(value))
        return int(value)
    if unit=='bool':
        if array.dtype.kind!='b':raise ValueError('NPZ boolean mapping requires native boolean dtype')
        return bool(value)
    if unit in {'text','text_or_null','enum'}:
        if array.dtype.kind not in 'US':raise ValueError('NPZ text mapping requires native string dtype')
        return str(value)
    if array.dtype.kind not in 'fiu':raise ValueError('real numeric NPZ column required')
    return float(value) if math.isfinite(float(value)) else None


def _ingest(eid,source,profile_path,provenance_path):
    if eid!='AE-S6-01':raise ValueError('NPZ acquisition adapter supports AE-S6-01 only')
    source,bundle_bytes=read_regular(source);profile_path,profile_bytes=read_regular(profile_path)
    provenance_path,provenance_bytes=read_regular(provenance_path)
    bundle=strict_json(bundle_bytes);profile=strict_json(profile_bytes);provenance=strict_json(provenance_bytes)
    config,plans=validate_profile(profile)
    if bundle.get('schema_version')!=1 or not isinstance(bundle.get('entries'),list) or not bundle['entries']:
        raise ValueError('explicit nonempty NPZ acquisition bundle version 1 required')
    kind=provenance.get('source_kind')
    if kind not in profile['allowed_source_kinds'] or not provenance.get('original_run_id') or not provenance.get('session_id'):
        raise ValueError('explicit allowed original source kind/run/canonical replay session required')
    files={source:bundle_bytes};loaded=[];seen=set();expanded=0
    for entry in bundle['entries']:
        aid=entry['acquisition_id']
        if aid not in plans or aid in seen:raise ValueError('unknown/duplicate NPZ acquisition binding')
        seen.add(aid);session=plans[aid];spec=profile['acquisitions'][aid]
        if entry.get('canonical_acquisition_id')!=session['canonical_acquisition_id']:
            raise ValueError('NPZ canonical acquisition identity differs from plan')
        origin_path,origin_bytes=reference_file(entry['acquisition_evidence'],source.parent,files)
        origin=strict_json(origin_bytes)
        if (origin.get('canonical_acquisition_id')!=session['canonical_acquisition_id'] or origin.get('source_kind')!=kind
                or origin.get('original_run_id')!=provenance['original_run_id']):
            raise ValueError('original acquisition/source witness conflict; filenames do not establish independence')
        instrument_path,instrument_bytes=reference_file(entry['instrument'],source.parent,files)
        arrays,inventory,_=scan(instrument_path)
        expanded+=sum(item['member_bytes'] for item in inventory['arrays'].values())
        if inventory['source_sha256']!=entry['instrument']['sha256']:raise ValueError('NPZ changed after hash check')
        n=inventory['recorded_rows'];fs=inventory['stored_sample_rate_hz']
        if fs!=session['sample_rate_hz'] or n>session['planned_samples']:raise ValueError('NPZ stored rate/count differs from frozen full plan')
        if 'sensitivity_mv_per_ut' in arrays and not np.array_equal(arrays['sensitivity_mv_per_ut'],config['instrument_profile']['sensitivity_mv_per_ut']):
            raise ValueError('NPZ sensitivity header conflicts with explicit profile; no fallback')
        inputs={'instrument':arrays};ref_inventory=None;evidence={}
        if entry.get('reference'):
            ref=entry['reference'];ref_path,ref_bytes=reference_file(ref,source.parent,files)
            if ref_path==instrument_path or ref['sha256']==entry['instrument']['sha256']:
                raise ValueError('independent reference cannot be the instrument original or its duplicate')
            ref_arrays,ref_inventory,_=scan(ref_path,require_instrument=False)
            if ref_inventory['source_sha256']!=ref['sha256']:raise ValueError('reference NPZ changed after hash check')
            expanded+=sum(item['member_bytes'] for item in ref_inventory['arrays'].values())
            inputs['reference']=ref_arrays
            _,evidence_bytes=reference_file(entry['reference_evidence'],source.parent,files)
            evidence=strict_json(evidence_bytes)
            if (evidence.get('canonical_acquisition_id')!=session['canonical_acquisition_id'] or evidence.get('source_kind')!=kind
                    or evidence.get('reference_source_id')!=spec.get('constants',{}).get('reference_source_id')
                    or evidence.get('independent') is not True or evidence.get('used_for_fit') is not False):
                raise ValueError('independent reference witness conflicts with profile')
        if spec.get('constants',{}).get('reference_valid') is True and 'reference' not in inputs:
            raise ValueError('independent reference values require a separately hashed reference NPZ and witness')
        if expanded>MAX_BUNDLE_EXPANDED_BYTES:raise ValueError('expanded acquisition bundle limit exceeded')
        columns={}
        for field,binding in spec.get('array_fields',{}).items():
            if binding['input'] not in inputs:raise ValueError('bound NPZ input missing')
            if field.startswith('reference_') and field.endswith('_ut') and binding['input']!='reference':
                raise ValueError('independent reference vector must come from separate original')
            columns[field]=array_column(inputs[binding['input']],binding,n)
            native_value(columns[field],0,field)  # Reject incompatible native dtype before allocating a run.
        # Equal measurement content cannot become a new independent acquisition
        # just by changing timestamps, ZIP metadata or a filename.
        identity=hashlib.sha256(np.asarray(arrays['voltage'],dtype='<f8').tobytes(order='C')+
                                json.dumps([list(arrays['voltage'].shape),fs]).encode()).hexdigest()
        session['data_identity']=identity
        loaded.append((entry,arrays,columns,inventory,ref_inventory,evidence))
    magnetic.validate_plan(config)
    for ref in provenance.get('origin_evidence',[]):reference_file(ref,source.parent,files)
    if not provenance.get('origin_evidence'):raise ValueError('explicit original-source evidence required')
    expected={str(path):hashlib.sha256(data).hexdigest() for path,data in files.items()}
    if provenance.get('source_hashes')!=expected:raise ValueError('provenance must hash the exact bundle, NPZ originals and witnesses')
    config.update(adapter='instrument_npz',npz_profile=profile,original_run_id=provenance['original_run_id'],
                  measurement_scope='frozen original NPZ replay; stored-grid coordinate is not hardware loss/latency evidence',
                  provenance_authentication='DECLARED_WITH_HASHED_WITNESSES_NOT_PHYSICALLY_AUTHENTICATED')
    run=core.new_run(eid,source_kind=kind,run_mode='offline_import',processing='REPLAY',session=provenance['session_id'],
        config=config,feedback_kind='UNKNOWN',external_source={'type':'instrument_npz_frozen_copy','source_recording_run_id':provenance['original_run_id'],
        'bundle_path':str(source),'bundle_sha256':hashlib.sha256(bundle_bytes).hexdigest()})
    try:
        frozen={}
        for i,(path,data) in enumerate(files.items()):
            dest=run/'raw/originals'/f'{i:03d}{path.suffix.lower()}'
            dest.parent.mkdir(exist_ok=True)
            with dest.open('xb') as f:f.write(data)
            frozen[str(path)]=str(dest.relative_to(run))
        for name,data in [('profile.original.json',profile_bytes),('provenance.original.json',provenance_bytes)]:
            with (run/'config_snapshot'/name).open('xb') as f:f.write(data)
        magnetic.freeze_sources(run,config)
        storage=core.ROOT/'hardware_wrappers/fangkong_adc/core/storage.py'
        dest=run/'raw/reused_sources/hardware_wrappers/fangkong_adc/core/storage.py'
        with dest.open('xb') as f:f.write(storage.read_bytes())
        offsets={};offset=Fraction(0)
        for aid,s in plans.items():
            offsets[aid]=offset;offset+=Fraction(s['planned_samples'],1)/Fraction(str(s['sample_rate_hz']))*1_000_000_000
        rows=[];inventories=[]
        for entry,arrays,columns,inventory,ref_inventory,evidence in loaded:
            aid=entry['acquisition_id'];s=plans[aid];spec=profile['acquisitions'][aid];n=len(arrays['voltage'])
            for i in range(n):
                row={field:None for field in magnetic.FIELDS}
                row.update(reference_kind='NONE',reference_valid=False,reference_independent=False,reference_used_for_fit=False,
                           reference_frame_verified=False,reference_clock_verified=False,geometry_verified=False,
                           magnetic_source_id=profile['source_id'],instrument_profile_id=spec['instrument_profile_id'],scale_verified=spec['scale_verified'])
                row.update(spec.get('constants',{}));row.update({field:native_value(array,i,field) for field,array in columns.items()})
                index=row['sample_index'] if 'sample_index' in columns else i
                if type(index) is not int or not 0<=index<s['planned_samples']:raise ValueError('source sample index outside full plan')
                native=row['sample_native_ns'];has_native=native is not None
                if has_native:integer_ns(native)
                reference_clock_reason=None
                if row.get('reference_clock_verified') is True:
                    if (not has_native or row.get('reference_sample_native_ns')!=native
                            or evidence.get('clock_id')!=s.get('clock_id')):
                        row['reference_clock_verified']=False
                        reference_clock_reason='EXACT_COMMON_NATIVE_SAMPLE_CLOCK_PAIR_NOT_ESTABLISHED'
                    elif row.get('reference_delay_s')!=0:
                        row['reference_clock_verified']=False
                        reference_clock_reason='NONZERO_REFERENCE_DELAY_CORRECTION_NOT_IMPLEMENTED'
                stamp=round(offsets[aid]+Fraction(index,1)/Fraction(str(s['sample_rate_hz']))*1_000_000_000)
                row.update(acquisition_id=aid,canonical_acquisition_id=s['canonical_acquisition_id'],split=s['split'],sample_index=index,
                           sample_time_s=index/s['sample_rate_hz'],sample_native_ns=native,acquisition_clock_id=s.get('clock_id') if has_native else None,
                           sample_time_role='DECLARED_NATIVE_SOURCE_CLOCK' if has_native else 'STORED_UNIFORM_GRID_ORIGINAL_CLOCK_UNRECORDED',
                           **{'voltage_'+a:float(arrays['voltage'][i,k]) if np.isfinite(arrays['voltage'][i,k]) else None for k,a in enumerate('xyz')})
                missing={field:'NOT_RECORDED_IN_NPZ_OR_FROZEN_PROFILE' for field in magnetic.FIELDS if row[field] is None}
                for field in columns:
                    if row[field] is None:missing[field]='NONFINITE_NATIVE_ARRAY_VALUE'
                for a in 'xyz':
                    if row['voltage_'+a] is None:missing['voltage_'+a]='NONFINITE_NATIVE_VOLTAGE_CELL'
                valid=all(row['voltage_'+a] is not None for a in 'xyz')
                row.update(run_id=run.name,session_id=provenance['session_id'],source_kind=kind,source_id=profile['source_id'],
                    host_id=provenance.get('recording_host_id','UNVERIFIED_RECORDING_HOST'),boot_id=provenance.get('recording_boot_id','UNVERIFIED_RECORDING_BOOT'),
                    clock_id='NPZ_STORED_ARRAY_COORDINATE',analysis_clock_id='NPZ_STORED_ARRAY_COORDINATE',record_id=f'{aid}:{i}',
                    source_seq=None,source_stamp_ns=native,receive_monotonic_ns=None,receive_utc_ns=None,
                    timestamp_kind='NPZ_REPLAY_STORED_GRID_NOT_RECEIVE_TIME',value_valid=valid,missing_reason=None if valid else 'NONFINITE_NATIVE_VOLTAGE',
                    source_file=frozen[str(Path(inventory['source']))],source_offset=None,source_record_index=i,
                    source_sample_index_role='EXPLICIT_NATIVE_INDEX' if 'sample_index' in columns else 'STORED_ROW_NOT_ADC_COUNTER',
                    t_ns=str(stamp),analysis_time_ns=str(stamp),time_s=stamp/1e9,units=UNITS,
                    native_voltage_array_row=i,native_voltage_array_key='voltage',npz_sample_processing=spec['sample_processing'],
                    field_missing_reasons={**missing,'source_seq':'NO_ORIGINAL_PACKET_SEQUENCE','source_offset':'COMPRESSED_ARRAY_BYTE_OFFSET_UNAVAILABLE',
                        'source_stamp_ns':None if has_native else 'NO_NATIVE_SOURCE_SAMPLE_CLOCK','receive_monotonic_ns':'NOT_RECORDED',
                        'receive_utc_ns':'NOT_RECORDED','reference_clock_verified':reference_clock_reason})
                rows.append(row)
            inventories.append({'acquisition_id':aid,'instrument':inventory,'reference':ref_inventory,
                                'original_acquisition_witness':entry['acquisition_evidence'],'native_bindings':spec.get('array_fields',{})})
        record_jsonl(run/'raw/records.jsonl',rows);record_jsonl(run/'events.jsonl',[])
        core.write_json(run/'raw/instrument_inventory.json',{'acquisitions':inventories,'source_hashes':expected,'frozen_paths':frozen,
            'stored_grid_only_without_native_clock':True,'field_release_authorized':False})
        for path,data in files.items():
            if core.digest(path)!=hashlib.sha256(data).hexdigest():raise ValueError('original changed before import seal: '+str(path))
        if profile_path.read_bytes()!=profile_bytes or provenance_path.read_bytes()!=provenance_bytes:
            raise ValueError('profile/provenance changed before import seal')
        core.finish_run(run)
    except BaseException as exc:
        if not (run/'manifest.final.yaml').exists():core.finish_run(run,status='ABORTED',reason=str(exc))
        raise ValueError(f'NPZ import aborted; preserved {run.name}: {exc}') from exc
    return run


def ingest(eid,source,profile_path,provenance_path):
    try:return _ingest(eid,source,profile_path,provenance_path)
    except (KeyError,TypeError,IndexError,OverflowError) as exc:
        raise ValueError('invalid explicit NPZ contract: '+str(exc)) from exc
