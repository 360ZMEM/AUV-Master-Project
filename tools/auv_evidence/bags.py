"""Direct, read-only MCAP/SQLite3 observation. Never starts ROS or replays topics."""
from __future__ import annotations

import base64
from collections import Counter
import dataclasses
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import textwrap

from . import core
from .metrics import metric
from .recorder import record_jsonl, interruption_handlers

DEFAULT_PROFILE = core.CONFIG / 'profiles/bag_observation.yaml'
SUPPORTED_IDS = {'AE-S0-02', 'AE-S3-02'}


def plain(value, issues, path='message'):
    """JSON conversion keeps large integers exact and nonfinite values explicit."""
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, int):
        return str(value) if abs(value) >= 2**53 else value
    if isinstance(value, float):
        if not math.isfinite(value):
            issues.append({'field': path, 'reason': 'NONFINITE_VALUE', 'original': str(value)})
            return None
        return value
    if isinstance(value, bytes):
        return {'encoding': 'base64', 'data': base64.b64encode(value).decode()}
    if isinstance(value, dict):
        return {str(k): plain(v, issues, f'{path}.{k}') for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [plain(v, issues, f'{path}[{i}]') for i, v in enumerate(value)]
    if hasattr(value, 'tolist'):
        return plain(value.tolist(), issues, path)
    if dataclasses.is_dataclass(value):
        return plain({f.name: getattr(value, f.name) for f in dataclasses.fields(value)}, issues, path)
    if hasattr(value, '__slots__'):
        slots=value.__slots__
        slots=[slots] if isinstance(slots,str) else slots
        fields={**getattr(value,'__dict__',{}),**{k:getattr(value,k) for k in slots if k not in {'__dict__','__weakref__'}}}
        return plain(fields, issues, path)
    if hasattr(value, '__dict__'):
        return plain(vars(value), issues, path)
    raise ValueError(f'unsupported decoded value at {path}: {type(value).__name__}')


def resolve(source):
    import yaml
    source = Path(source).resolve()
    metadata_path = source / 'metadata.yaml' if source.is_dir() else source.parent / 'metadata.yaml'
    metadata = yaml.safe_load(metadata_path.read_text()) if metadata_path.is_file() else {}
    info = (metadata or {}).get('rosbag2_bagfile_information', {})
    if source.is_file():
        paths = [source]
    elif source.is_dir():
        declared = info.get('relative_file_paths')
        if declared:
            paths = [(source / name).resolve() for name in declared]
            if any(not p.is_relative_to(source) for p in paths):
                raise ValueError('bag metadata fragment escapes source directory')
        else:
            paths = sorted([*source.glob('*.mcap'), *source.glob('*.db3')])
    else:
        raise ValueError('bag source not found')
    if not paths or len({p.suffix for p in paths}) != 1:
        raise ValueError('one homogeneous bag/session required; mixed/empty fragment set refused')
    if paths[0].suffix not in {'.mcap', '.db3'}:
        raise ValueError('supported storage: MCAP or SQLite3 .db3')
    for p in paths:
        if not p.is_file():
            raise ValueError(f'missing declared fragment: {p.name}')
        with p.open('rb') as stream:
            prefix = stream.read(128)
        if prefix.startswith(b'version https://git-lfs.github.com/spec/v1'):
            raise ValueError('BLOCKED_DATA: bag is an unfetched LFS pointer')
        if p.suffix == '.db3' and Path(str(p) + '-wal').exists():
            raise ValueError('SQLite WAL present: require a finalized read-only export, never ignore pending WAL')
    hashes = [core.digest(p) for p in paths]
    if len(set(hashes)) != len(hashes):
        raise ValueError('duplicate bag fragment content; independent repetitions cannot be inferred')
    return paths, info, metadata_path if metadata_path.is_file() else None


class Reader:
    def __init__(self, source, profile=None):
        self.files, self.metadata, self.metadata_path = resolve(source)
        self.profile = profile or core.read_json(DEFAULT_PROFILE)
        self.mapping = {v['topic']: {'logical_name': k, **v} for k,v in self.profile['topics'].items()}
        self.channels = {}
        self.schemas = {}
        self.count = 0
        self.selected_count = 0
        self.errors = []

    def _channel(self, path, cid, topic, typename, encoding, qos=None):
        key = f'{path.name}:{cid}'
        self.channels.setdefault(key, {'source_file': str(path), 'channel_id': cid,
            'topic': topic, 'type': typename, 'message_encoding': encoding,
            'qos_native': qos, 'count': 0, 'first_log_time_ns': None, 'last_log_time_ns': None})
        return key

    def _schema(self, path, sid, name, encoding, data, origin):
        key = f'{path.name}:{sid}'
        self.schemas[key] = {'source_file': str(path), 'schema_id': sid, 'name': name,
            'encoding': encoding, 'data_base64': base64.b64encode(data).decode(),
            'sha256': hashlib.sha256(data).hexdigest(), 'origin': origin}
        return key

    def _decode(self, raw, callback, topic, typename):
        if topic not in self.mapping:
            return None, 'NOT_SELECTED', []
        issues = []
        if typename=='UNKNOWN':
            return None,'DECODE_ERROR',[{'reason':'SCHEMA_ABSENT','message':'no embedded schema; original payload retained'}]
        if self.mapping[topic]['type'] != typename:
            return None, 'TYPE_MISMATCH', [{'reason': 'PROFILE_TYPE_MISMATCH', 'actual': typename}]
        try:
            decoded = plain(callback(raw), issues)
            if self.mapping[topic].get('payload_format') == 'json_string':
                text = decoded.get('data') if isinstance(decoded, dict) else None
                if not isinstance(text, str):
                    raise ValueError('String.data missing or wrong type')
                # Empty and malformed JSON remain observable failures, not dropped messages.
                decoded = {'ros_message': decoded, 'json_payload': plain(json.loads(text), issues, 'json_payload')}
            return decoded, 'DECODED_WITH_MISSING' if issues else 'DECODED', issues
        except Exception as exc:
            return None, 'DECODE_ERROR', [{'reason': type(exc).__name__, 'message': str(exc)}]

    def _mcap(self, path):
        from mcap.reader import make_reader
        from mcap_ros2.decoder import DecoderFactory
        decoder = DecoderFactory()  # Schema IDs are file-local, never shared across fragments.
        with path.open('rb') as stream:
            reader = make_reader(stream, validate_crcs=True)
            summary = reader.get_summary()
            if summary:
                for sid,s in summary.schemas.items():
                    self._schema(path, sid, s.name, s.encoding, s.data, 'EMBEDDED_MCAP')
                for cid,c in summary.channels.items():
                    s = summary.schemas.get(c.schema_id)
                    self._channel(path, cid, c.topic, s.name if s else 'UNKNOWN', c.message_encoding, dict(c.metadata))
            for index,(schema, channel, msg) in enumerate(reader.iter_messages(log_time_order=False)):
                name = schema.name if schema else 'UNKNOWN'
                schema_key = self._schema(path, schema.id, schema.name, schema.encoding, schema.data, 'EMBEDDED_MCAP') if schema else None
                key = self._channel(path, channel.id, channel.topic, name, channel.message_encoding, dict(channel.metadata))
                def decode(raw):
                    func = decoder.decoder_for(channel.message_encoding, schema)
                    if func is None:
                        raise ValueError('schema absent or unsupported encoding; original payload retained')
                    return func(raw)
                decoded,status,issues = self._decode(msg.data, decode, channel.topic, name)
                yield key, schema_key, index, msg.log_time, msg.publish_time, msg.sequence, msg.data, decoded, status, issues, None

    def _sqlite(self, path):
        from rosbags.typesys import Stores, TypesysError, get_typestore, get_types_from_msg
        store = get_typestore(Stores.ROS2_HUMBLE)
        for typename, spec in self.profile.get('sqlite_schema_overrides', {}).items():
            p = core.ROOT / spec['path']
            if core.digest(p) != spec['sha256']:
                raise ValueError('versioned SQLite schema override hash mismatch')
            store.register(get_types_from_msg(p.read_text(), typename))
        # immutable=1 prevents creation of SQLite journal/shm files in the source folder.
        with sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True) as connection:
            if connection.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                raise ValueError('SQLite integrity check failed; source preserved')
            columns = {r[1] for r in connection.execute('PRAGMA table_info(topics)')}
            qos = 'offered_qos_profiles' if 'offered_qos_profiles' in columns else 'NULL'
            topics = connection.execute(f'SELECT id,name,type,serialization_format,{qos} FROM topics').fetchall()
            try:
                distro = connection.execute('SELECT ros_distro FROM schema').fetchone()[0]
            except sqlite3.OperationalError:
                distro = None
            mapping = {}
            schemas = {}
            for tid,topic,typename,encoding,q in topics:
                mapping[tid] = self._channel(path, tid, topic, typename, encoding, q)
                try:
                    text, _ = store.generate_msgdef(typename, ros_version=2)
                    origin = 'VERSIONED_OVERRIDE' if typename in self.profile.get('sqlite_schema_overrides', {}) else f'ROSBAGS_BUILTIN_{distro}'
                    schemas[tid] = self._schema(path, tid, typename, 'ros2msg', text.encode(), origin)
                except (KeyError,TypesysError):
                    schemas[tid] = None
            topic_specs = {t[0]: t for t in topics}
            for index,(row_id,tid,stamp,data) in enumerate(connection.execute('SELECT id,topic_id,timestamp,data FROM messages ORDER BY id')):
                _,topic,typename,encoding,_ = topic_specs[tid]
                def decode(raw):
                    if distro != 'humble' or encoding != 'cdr':
                        raise ValueError('SQLite distro/encoding unverified for the selected typestore')
                    return store.deserialize_cdr(raw, typename)
                decoded,status,issues = self._decode(bytes(data), decode, topic, typename)
                yield mapping[tid], schemas[tid], index, stamp, None, None, bytes(data), decoded, status, issues, row_id

    def records(self):
        for path in self.files:
            for key, skey, index, log, publish, seq, raw, decoded, status, issues, rowid in (self._mcap(path) if path.suffix == '.mcap' else self._sqlite(path)):
                channel = self.channels[key]
                channel['count'] += 1
                channel['first_log_time_ns'] = str(log) if channel['first_log_time_ns'] is None else str(min(int(channel['first_log_time_ns']), log))
                channel['last_log_time_ns'] = str(log) if channel['last_log_time_ns'] is None else str(max(int(channel['last_log_time_ns']), log))
                self.count += 1
                if status == 'NOT_SELECTED':
                    continue
                self.selected_count += 1
                yield {'source_file': str(path), 'source_offset': None, 'source_record_index': index,
                    'sqlite_row_id': rowid, 'topic': channel['topic'], 'message_type': channel['type'],
                    'schema_key': skey, 'channel_key': key, 'bag_log_time_ns': str(log),
                    'bag_publish_time_ns': str(publish) if publish is not None else None,
                    'source_seq': seq, 'sequence_semantics': 'CONTAINER_FIELD_ONLY_NOT_VERIFIED_DEVICE_COUNTER',
                    'payload_base64': base64.b64encode(raw).decode(), 'payload_sha256': hashlib.sha256(raw).hexdigest(),
                    'decoded': decoded, 'decode_status': status, 'decode_issues': issues}

    def inventory(self):
        reported = self.metadata.get('message_count')
        return {'storage': 'mcap' if self.files[0].suffix == '.mcap' else 'sqlite3',
            'files': [{'path': str(p), 'sha256': core.digest(p), 'bytes': p.stat().st_size} for p in self.files],
            'observed_messages': self.count, 'selected_messages': self.selected_count,
            'metadata_reported_messages': reported, 'metadata_count_match': reported == self.count if reported is not None else None,
            'channels': self.channels, 'schemas': self.schemas, 'metadata_native': self.metadata,
            'time_semantics': 'native bag record times retained; publish_time and header stamp are distinct; UTC/monotonic/source-age mapping UNVERIFIED',
            'raw_payloads': 'selected topic CDR/encoded bytes retained as base64; all other topic counts explicit',
            'network_started': False, 'replay_publish_started': False}


def inspect_bag(source, profile=None):
    reader = Reader(source, profile)
    failures = Counter()
    error = None
    try:
        for record in reader.records():
            failures[record['decode_status']] += 1
    except Exception as exc:
        error = {'type':type(exc).__name__,'message':str(exc)}
    result = reader.inventory()
    result['selected_decode_counts'] = dict(failures)
    result['source_kind'] = 'UNVERIFIED'  # A container cannot prove simulation or physical origin.
    result['read_status'] = 'FAIL' if error else 'PASS'
    result['read_error'] = error
    out = core.data_root() / 'bag_inventory' / core.uid('inventory')
    core.write_json(out / 'inventory.json', result)
    core.seal(out, out)
    if error:
        raise ValueError(f'bag inspection failed; partial inventory preserved at {out}: {error}')
    return out


def provenance(path, reader):
    p = core.read_json(path)
    if p.get('source_kind') not in {'SYNTHETIC', 'SIMULATION', 'REAL'}:
        raise ValueError('explicit source_kind required; no inference from bag topic names')
    expected = p.get('source_hashes', {})
    actual = {str(f): core.digest(f) for f in reader.files}
    if expected != actual:
        raise ValueError('provenance source hashes differ from exact bag fragment set')
    if not p.get('original_run_id') or not p.get('session_id'):
        raise ValueError('original run and canonical session mapping required')
    for evidence in p.get('origin_evidence', []):
        if core.digest(evidence['path']) != evidence['sha256']:
            raise ValueError('origin evidence hash mismatch')
    if not p.get('origin_evidence'):
        raise ValueError('origin evidence required; container is not a real/simulation provenance witness')
    return p


def ingest(eid, source, provenance_path, profile=None):
    if eid not in SUPPORTED_IDS:
        raise ValueError('BLOCKED_CODE: bag observation mapping currently supports AE-S0-02 / AE-S3-02')
    reader = Reader(source, profile)
    p = provenance(provenance_path, reader)
    refs = [{'path': str(f), 'sha256': core.digest(f)} for f in reader.files]
    run = core.new_run(eid, source_kind=p['source_kind'], run_mode='offline_import', processing='REPLAY',
        session=p['session_id'], config={'adapter': 'rosbag_observation', 'profile': reader.profile,
            'original_run_id': p['original_run_id'], 'clock_id': p.get('clock_id', 'NATIVE_BAG_CLOCK_UNVERIFIED'),
            'recording_host_id': p.get('recording_host_id', 'UNVERIFIED')},
        external_source={'type': 'rosbag_readonly_reference', 'source':str(Path(source).resolve()), 'files': refs,
            'provenance_path': str(Path(provenance_path).resolve()), 'provenance_sha256': core.digest(provenance_path),
            'source_recording_run_id': p['original_run_id']})
    core.write_json(run / 'config_snapshot/provenance.json', p)
    for i,evidence in enumerate(p['origin_evidence']):
        origin=Path(evidence['path'])
        target=run/'config_snapshot/origin_evidence'/f'{i:03d}-{origin.name}'
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(origin.read_bytes())
    if reader.metadata_path:
        (run / 'config_snapshot/bag_metadata.original.yaml').write_bytes(reader.metadata_path.read_bytes())
    try:
        def rows():
            for i,r in enumerate(reader.records()):
                stamp = None
                decoded = r['decoded']
                if isinstance(decoded, dict) and isinstance(decoded.get('header'), dict):
                    header = decoded['header'].get('stamp', {})
                    if isinstance(header.get('sec'), int) and isinstance(header.get('nanosec'), int):
                        stamp = str(header['sec'] * 10**9 + header['nanosec'])
                yield {**r, 'run_id': run.name, 'session_id': p['session_id'], 'source_kind': p['source_kind'],
                    'source_id': r['topic'], 'host_id': p.get('recording_host_id', 'UNVERIFIED'),
                    'boot_id': 'UNVERIFIED', 'clock_id': p.get('clock_id', 'NATIVE_BAG_CLOCK_UNVERIFIED'),
                    'record_id': str(i), 'source_stamp_ns': stamp, 'receive_monotonic_ns': None,
                    'receive_utc_ns': None, 'timestamp_kind': 'NATIVE_BAG_LOG_TIME_ONLY',
                    'value_valid': r['decode_status'] in {'DECODED', 'DECODED_WITH_MISSING'},
                    'missing_reason': None if r['decode_status'] == 'DECODED' else r['decode_status'],
                    'field_missing_reasons': {'source_offset': 'BYTE_OFFSET_NOT_EXPOSED; source_record_index is an ordinal',
                        'receive_monotonic_ns': 'NOT_RECORDED', 'receive_utc_ns': 'BAG_CLOCK_NOT_VERIFIED_UTC',
                        'source_stamp_ns': None if stamp is not None else 'NO_NATIVE_HEADER_STAMP',
                        'physical_feedback': 'NOT_ESTABLISHED_BY_BAG_CONTAINER'},
                    'source_stamp_clock_id': 'ROS_HEADER_CLOCK_UNVERIFIED' if stamp is not None else None}
        with interruption_handlers():
            record_jsonl(run / 'raw/bag_messages.jsonl', rows())
        core.write_json(run / 'raw/bag_inventory.json', reader.inventory())
        core.write_json(run / 'raw/schemas.json', reader.schemas)
        record_jsonl(run / 'events.jsonl', [])
        # Source bytes must still match the pre-import classification and hash set.
        provenance(provenance_path, reader)
        core.finish_run(run)
    except BaseException as exc:
        if not (run / 'manifest.final.yaml').exists():
            core.finish_run(run, status='ABORTED', reason=f'{type(exc).__name__}: {exc}')
        raise ValueError(f'bag import aborted; preserved run {run.name}: {exc}') from exc
    return run


def is_bag(run):
    return core.read_json(run / 'config_snapshot/config.json').get('adapter') == 'rosbag_observation'


def analyze(run):
    errors = core.verify(run)
    if errors:
        raise ValueError('; '.join(errors))
    m = core.read_json(run / 'manifest.initial.yaml')
    inventory = core.read_json(run / 'raw/bag_inventory.json')
    rows = core.read_records(run / 'raw/bag_messages.jsonl')
    failures = [r for r in rows if not r['value_valid']]
    profile = core.read_json(run / 'config_snapshot/config.json')['profile']
    by_topic = Counter(r['topic'] for r in rows)
    missing = [v['topic'] for v in profile['topics'].values() if not by_topic[v['topic']]]
    revision = core.revision(run, 'derived')
    record_jsonl(revision / 'normalized.jsonl', rows)
    core.write_csv(revision / 'normalized.csv', [{k:v for k,v in r.items() if k not in {'payload_base64', 'decoded'}} for r in rows])
    intervals = []
    previous = {}
    for r in rows:
        key = r['channel_key']
        t = int(r['bag_log_time_ns'])
        if key in previous:
            intervals.append({'topic': r['topic'], 'channel_key': key, 'bag_log_time_ns': str(t),
                'interval_ns': str(t-previous[key]), 'negative_or_zero': t<=previous[key],
                'semantics': 'record-time interval, NOT verified arrival/sample age'})
        previous[key] = t
    core.write_csv(revision / 'record_intervals.csv', intervals,
        ['topic','channel_key','bag_log_time_ns','interval_ns','negative_or_zero','semantics'])
    if m['experiment_id'] == 'AE-S3-02':
        metrics = {f'M{i:02d}': metric(None, 'ms' if i<=4 else 'samples', 0,
            'NO_ANNOTATED_FAULT_TRIGGER_OR_VALIDATED_SOURCE_CLOCK' if i!=4 else 'NO_INDEPENDENT_EXECUTION_FEEDBACK') for i in range(1,7)}
    else:
        metrics = {'M01': metric((len(rows)-len(failures))/len(rows) if rows else None, 'fraction', len(rows),
            'NO_SELECTED_MESSAGES' if not rows else None, scope='selected-topic decoding coverage, NOT PC104 binary/network validation'),
            'M02': metric(len(failures), 'count', len(rows)),
            'M03': metric(None, 'fraction', len(rows), 'NO_VERIFIED_SENDER_SEQUENCE_OR_COUNT')}
    metrics = {f"{m['experiment_id']}-{k}":v for k,v in metrics.items()}
    core.write_json(revision / 'metrics.json', metrics)
    quality = {'status': 'PARTIAL' if failures or missing or any(r['decode_issues'] for r in rows) or inventory['metadata_count_match'] is False else 'PASS',
        'raw_records_retained': len(rows), 'decoded': len(rows)-len(failures),
        'decode_failures': len(failures), 'failed_record_ids': [r['record_id'] for r in failures],
        'missing_topics': missing, 'metadata_count_match': inventory['metadata_count_match'],
        'observed_command_snapshot': 'AVAILABLE' if any(r['topic']==profile['topics'].get('selected_command',{}).get('topic') and r['value_valid'] for r in rows) else 'UNAVAILABLE',
        'independent_feedback_kind': 'UNKNOWN',
        'causal_timing': 'NOT_EVALUABLE', 'receive_age_vs_sample_age': 'NOT_ESTABLISHED',
        'source_kind': m['source_kind'], 'processing_mode': 'REPLAY'}
    core.write_json(revision / 'quality.json', quality)
    core.write_csv(revision / 'association.csv', [{'record_id':r['record_id'], 'session_id':r['session_id'],
        'association':'NATIVE_RECORD_ORDER_ONLY', 'physical_feedback_association':'UNMATCHED'} for r in rows])
    for asset in core.experiment(m['experiment_id'])['assets']:
        if asset['kind'] == 'T':
            table = [{**c, 'timestamp_available':'bag log only; header/publish independent',
                'device_sample_clock':'UNVERIFIED', 'independent_physical_feedback':'UNVERIFIED'} for c in inventory['channels'].values()]
            core.write_csv(revision / f"{asset['id']}.csv", table)
            core.write_json(revision / f"{asset['id']}.json", {'asset_id':asset['id'], 'run_id':run.name,
                'source_kind':m['source_kind'], 'scope':'bag topic/schema/clock capability mapping; not legacy UDP field mapping'})
    env=core.snapshot()
    core.archive_sources(revision/'source_snapshot',env)
    core.write_json(revision/'analysis_manifest.json', {'run_id':run.name, 'session_id':m['session_id'],
        'source_kind':m['source_kind'], 'processing_mode':'REPLAY', 'command':sys.argv, 'created_utc':core.utc(),
        'analysis_status':quality['status'], 'environment':env,
        'source_hashes':core.read_json(run/'manifest.final.yaml')['raw_hashes'],
        'metric_scope':'direct file observations only; no fault response or live timing claim',
        'field_release_authorized':False})
    core.seal(run, revision)
    return revision


def at_path(value, fields):
    for key in fields:
        if not isinstance(value,dict) or key not in value:
            return None
        value=value[key]
    return value


def plot(run, figure):
    if core.verify(run):
        raise ValueError('sealed/source bag evidence changed')
    manifest=core.read_json(run/'manifest.initial.yaml')
    eid=manifest['experiment_id']
    allowed={a['id'] for a in core.experiment(eid)['assets'] if a['kind']=='F'}
    if figure not in allowed:
        raise ValueError('figure not registered for imported experiment')
    analysis=core.latest(run,'derived','analysis_manifest.json')
    rows=core.read_records(analysis/'normalized.jsonl')
    if not rows:
        raise ValueError('BLOCKED_DATA: no selected messages; no synthetic substitution')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    config=core.read_json(run/'config_snapshot/config.json')
    profile=config['profile']
    origin=min(int(r['bag_log_time_ns']) for r in rows)
    t=lambda r:(int(r['bag_log_time_ns'])-origin)/1e9
    span=max((max(int(r['bag_log_time_ns']) for r in rows)-origin)/1e9,.001)
    fig,axes=plt.subplots(4 if eid=='AE-S3-02' else 1,1,figsize=(10,8 if eid=='AE-S3-02' else 4),squeeze=False,sharex=True,constrained_layout=True)
    fig.suptitle(f'{figure} | {manifest["source_kind"]} / REPLAY\nNative bag record time only; causal synchronization NOT_VERIFIED',fontsize=12)
    if eid=='AE-S0-02':
        previous={}
        series={}
        for r in rows:
            key=r['channel_key']
            if key in previous:
                series.setdefault(r['topic'],[]).append((t(r),(int(r['bag_log_time_ns'])-previous[key])/1e6))
            previous[key]=int(r['bag_log_time_ns'])
        ax=axes[0,0]
        for i,(topic,points) in enumerate(sorted(series.items())):
            ax.scatter([p[0] for p in points],[p[1] for p in points],marker=('o','x','s','+')[i%4],s=8,label=topic)
        ax.set_ylabel('Native record interval (ms)')
        ax.set_xlabel('Bag record time minus first selected record (s)')
        ax.legend(fontsize=8)
        ax.text(.02,.95,'Not sensor sample age; not verified network arrival/loss',transform=ax.transAxes,va='top',fontsize=9)
    elif figure.endswith('F02'):
        plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,4),constrained_layout=True)
        fig.suptitle(f'{figure} | {manifest["source_kind"]} / REPLAY',fontsize=12)
        ax.text(.5,.5,'Fault response latency: NOT_EVALUABLE\nNo annotated trigger, validated source clock or independent action feedback',ha='center',va='center',transform=ax.transAxes)
        ax.set_axis_off()
    else:
        arb=profile['topics'].get('arbiter',{'topic':None,'age_path':['UNVERIFIED'],'permission_path':['UNVERIFIED']})
        selected=profile['topics'].get('selected_command',{'topic':None,'command_path':['UNVERIFIED']})
        arb_rows=[r for r in rows if r['topic']==arb['topic'] and r['value_valid']]
        age=[(t(r),at_path(r['decoded'],arb['age_path'])) for r in arb_rows]
        age=[(x,y) for x,y in age if isinstance(y,(float,int)) and not isinstance(y,bool)]
        permission=[(t(r),at_path(r['decoded'],arb['permission_path'])) for r in arb_rows]
        permission=[(x,int(y)) for x,y in permission if type(y) is bool]
        command=[(t(r),at_path(r['decoded'],selected['command_path'])) for r in rows if r['topic']==selected['topic'] and r['value_valid']]
        command=[(x,y) for x,y in command if isinstance(y,(float,int)) and not isinstance(y,bool)]
        for ax,points,label,missing in zip(axes[:,0],[age,permission,command,[]],
             ['Reported uplink age (ms)','Recorded permission','Bridge snapshot thrust (%)','Independent action feedback'],
             ['Reported age absent','Permission absent','Command snapshot NOT_RECORDED','Physical response NOT_EVALUABLE']):
            if points:
                ax.scatter([p[0] for p in points],[p[1] for p in points],s=7,marker='o')
            else:
                ax.text(.5,.5,missing,ha='center',va='center',transform=ax.transAxes)
            ax.set_ylabel(textwrap.fill(label,width=24),fontsize=9)
            ax.set_xlim(0,span)
        axes[1,0].set_ylim(-.05,1.05)
        axes[1,0].set_yticks([0,1])
        axes[-1,0].set_xlabel('Bag record time minus first selected record (s)')
    for ax in fig.axes:
        ax.grid(alpha=.25)
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    outside=[]
    for artist in fig.findobj(matplotlib.text.Text):
        if artist.get_visible() and artist.get_text() and artist in [fig._suptitle,*[ax.xaxis.label for ax in fig.axes],*[ax.yaxis.label for ax in fig.axes]]:
            bb=artist.get_window_extent(renderer)
            if bb.x0<0 or bb.y0<0 or bb.x1>fig.bbox.x1 or bb.y1>fig.bbox.y1:
                outside.append(artist.get_text())
    out=core.revision(run,'figures')
    for ext in ('png','svg'):
        fig.savefig(out/f'{figure}.{ext}',dpi=150)
    plt.close(fig)
    core.write_json(out/f'{figure}.json',{'figure_id':figure,'experiment_id':eid,'run_id':run.name,
        'session_id':manifest['session_id'],'source_kind':manifest['source_kind'],'processing_mode':'REPLAY',
        'analysis_revision':analysis.name,'source_hashes':{
            'raw/bag_messages.jsonl':core.digest(run/'raw/bag_messages.jsonl'),
            str((analysis/'normalized.jsonl').relative_to(run)):core.digest(analysis/'normalized.jsonl'),
            str((analysis/'metrics.json').relative_to(run)):core.digest(analysis/'metrics.json')},
        'external_source_hashes':manifest['external_source']['files'],
        'columns':['bag_log_time_ns','topic','decoded','decode_status'],
        'time_window_ns':[str(origin),str(max(int(r['bag_log_time_ns']) for r in rows))],
        'parameters':profile,'units':{'record_time':'s relative native record time','reported_uplink_age':'ms','snapshot_thrust':'percent'},
        'reference':'NONE; record-time comparison is not a cross-host synchronization proof',
        'coordinate_frame':'NOT_APPLICABLE','exclusion':'decode failures retained raw; unavailable values not plotted, never zero-filled',
        'command':sys.argv,'script':'tools/auv_evidence/bags.py','script_sha256':core.digest(Path(__file__)),
        'allowed_claim':'offline historical container/schema/selected observation inspection only',
        'missing':['annotated fault trigger','validated sensor sample clock','independent measured action feedback'],
        'render_check':{'text_outside_canvas':outside,'native_record_span_s':span,'shared_x_axis':True},'artifact_status':'NEEDS_REVIEW','human_visual_review':'NOT_RUN'})
    core.archive_sources(out/'source_snapshot',core.snapshot())
    core.seal(run,out)
    return out


def report(run,audience='both'):
    if core.verify(run):
        raise ValueError('sealed/source bag evidence changed')
    manifest=core.read_json(run/'manifest.initial.yaml')
    analysis=core.latest(run,'derived','analysis_manifest.json')
    quality=core.read_json(analysis/'quality.json')
    metrics=core.read_json(analysis/'metrics.json')
    inventory=core.read_json(run/'raw/bag_inventory.json')
    out=core.revision(run,'reports')
    figures=[]
    for p in sorted((run/'figures').glob('r*/*.json')):
        s=core.read_json(p)
        if 'figure_id' in s:
            figures.append({'id':s['figure_id'],'path':str(p.relative_to(run)),'status':s['artifact_status']})
    gap={'id':f"{manifest['experiment_id']}-G004",'kind':'BLOCKED_DATA',
        'problem':'Native bag observations do not supply validated source clock, annotated fault trigger and independent execution feedback',
        'missing_topics':quality['missing_topics'],'requires_recapture':True,
        'minimum_capture':'same original session, native source stamps and receive monotonic/clock map, trigger annotation, command/acceptance and independent action feedback',
        'requires_human':True,'next_command':f"python tools/auv_evidence/ae.py resume --id {manifest['experiment_id']} --dry-run"}
    core.write_json(out/'gaps.json',[gap])
    core.write_json(out/'claim_links.json',{'claim_id':f"{manifest['experiment_id']}-C01",'scope':'offline historical bag observation inspection',
        'status':'SUPPORTED','run_id':run.name,'metrics':list(metrics),'figures':figures,'physical_safety_claim':'NOT_EVALUABLE'})
    lines=[f"# {manifest['experiment_id']} — historical bag observation",'',f"Run `{run.name}`; session `{manifest['session_id']}`.",
        f"**{manifest['source_kind']} / REPLAY / offline_host**. No ROS playback, bridge, network listener or device operation started.",
        'field_release_authorized=false; safety_review=NOT_REQUESTED.', '',
        f"Original recording run: `{manifest['external_source']['source_recording_run_id']}`; provenance and exact source hashes: config_snapshot/provenance.json.",
        f"Native messages scanned: {inventory['observed_messages']}; selected raw records retained: {inventory['selected_messages']}.",
        f"Analysis: {quality['status']}; selected decode failures: {quality['decode_failures']}; missing topics: {quality['missing_topics']}.",
        '', '| Metric | Value | Unit | Denominator | Limitation |','|---|---|---|---|---|',
        *[f"| {k} | {v['value']} | {v['unit']} | {v['denominator']} | {v['missing_reason']} |" for k,v in metrics.items()],
        '', '## Observation boundary','',
        'Bag log_time, publish_time and native header stamp remain separate decimal ns strings. No bag timestamp is silently called receive_monotonic, receive_utc or sensor sample time.',
        'Schema bytes, QoS metadata, fragment identities, raw selected payload bytes and decode errors are retained. Empty/invalid JSON is not discarded. Source bag files remain read-only references with hashes rechecked on each analysis/audit.',
        'A recorded permission or command snapshot is not PC104 acceptance, measured RPM, measured force or vehicle stopping. No independent real reference or physical closed-loop result is established.',
        'A missing fault annotation does not imply zero response time. All AE-S3-02 fault-response/safety-rate metrics remain NOT_EVALUABLE for this import.',
        'AE-S0-02 decoding coverage is selected bag-message decoding, not validation of a PC104 wire protocol or network loss rate.',
        '', '## Figures','',*[f"- {f['id']}: `{f['path']}` ({f['status']})" for f in figures],
        '', '## Minimum follow-up','',json.dumps(gap,ensure_ascii=False,indent=2)]
    for kind in (['paper','defense'] if audience=='both' else [audience]):
        extra=['','口述稿：这是直接离线读取的历史记录，保留其原始仿真或真实来源，并明确标注回放处理。图中展示可读取的状态和缺测，不能据此声称完成本次目标端或实物试验。'] if kind=='defense' else []
        (out/f'{kind}.md').write_text('\n'.join(lines+extra)+'\n')
    core.write_json(out/'report_manifest.json',{'run_id':run.name,'analysis':str(analysis.relative_to(run)),
        'analysis_sha256':core.digest(analysis/'analysis_manifest.json'),'figures':figures,'command':sys.argv})
    core.seal(run,out)
    from .pipeline import sync_ledgers
    sync_ledgers()
    return out
