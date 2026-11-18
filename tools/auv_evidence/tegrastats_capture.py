"""Bounded read-only foreground collector; source sampling clocks stay unknown.

Only the fixed trusted producer is exercised on an offline host. A target launch
requires exact local model/BSP/tool bindings; this is not physical authorization.
"""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import time

from . import core
from .adapters import parse_tegrastats
from .recorder import interruption_handlers
from .tegrastats_fixture import SCENARIOS

ADAPTER = 'tegrastats_process_v1'
FIELDS = {'tegrastats_raw': 'text', 'solver_ms': 'ms', 'same_session_timing': 'bool'}
_GRANT = ContextVar('tegrastats_exact_launch', default=None)


class CaptureInterrupted(RuntimeError):
    """Signal termination must propagate through selectors' InterruptedError catch."""


def allowed_subprocess(executable, argv):
    """Narrow audit-hook grant, only active around this module's one Popen call."""
    grant = _GRANT.get()
    if not grant or str(executable) != grant['argv'][0] or tuple(argv) != grant['argv']:
        return False
    return all(p.is_file() and core.digest(p) == sha for p, sha in grant['files'])


@contextmanager
def _launch_grant(command, files):
    token = _GRANT.set({'argv': tuple(command), 'files': tuple(files)})
    try:
        yield
    finally:
        _GRANT.reset(token)


def limits(**overrides):
    out = dict(duration_s=5.0, idle_s=2.0, grace_s=.5, max_bytes=2_097_152,
               max_line_bytes=65_536, minimum_free_bytes=1_048_576, interval_ms=100)
    if set(overrides) - set(out):
        raise ValueError('unknown collector limit')
    out.update(overrides)
    for name in ('duration_s', 'idle_s', 'grace_s'):
        v = out[name]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not .02 <= v <= 3600:
            raise ValueError('invalid bounded time: ' + name)
    for name in ('max_bytes', 'max_line_bytes', 'minimum_free_bytes', 'interval_ms'):
        if type(out[name]) is not int or out[name] <= 0:
            raise ValueError('invalid integer limit: ' + name)
    if out['max_bytes'] > 67_108_864 or out['max_line_bytes'] > 1_048_576 or not 10 <= out['interval_ms'] <= 60_000:
        raise ValueError('collector bound exceeded')
    return out


def _target_identity():
    return Path('/proc/device-tree/model'), Path('/etc/nv_tegra_release')


def launch_contract(scenario=None, profile=None, interval_ms=100):
    limits(interval_ms=interval_ms)
    if os.name != 'posix' or platform.system() != 'Linux':
        raise PermissionError('NOT_RUN: process-group collector verified only on Linux; native macOS/Windows HANDOFF')
    exe = Path(sys.executable).resolve()
    if scenario is not None:
        if profile is not None or scenario not in SCENARIOS:
            raise ValueError('fixed fixture scenario required; no arbitrary executable or arguments')
        script = Path(__file__).with_name('tegrastats_fixture.py').resolve()
        return {'mode': 'fixture', 'source_kind': 'SYNTHETIC',
                'argv': [str(exe), '-I', '-u', str(script), '--scenario', scenario],
                'files': [(exe, core.digest(exe)), (script, core.digest(script))],
                'profile': {'scenario': scenario, 'cpu_label': 'cpu', 'input_power_label': 'VDD_IN',
                            'label_scope': 'fixed synthetic byte definitions; no real sensor verification'}}
    # Never execute a user-provided command to discover whether this is a Jetson.
    if profile is None or platform.machine().lower() not in {'aarch64', 'arm64'}:
        raise PermissionError('NOT_RUN / AE-S3-04-G001 HANDOFF: exact Jetson read-only profile unavailable on this host')
    p = core.read_json(profile)
    model, bsp = _target_identity()
    if (not model.is_file() or not bsp.is_file()
            or not any(x in model.read_text(errors='strict').lower() for x in ('jetson', 'orin'))
            or p.get('model_sha256') != core.digest(model) or p.get('bsp_sha256') != core.digest(bsp)
            or p.get('read_only') is not True or p.get('schema') != ADAPTER):
        raise PermissionError('NOT_RUN: target model/BSP/read-only binding unverified')
    tool = Path(p.get('executable', ''))
    if (not tool.is_absolute() or tool.name != 'tegrastats' or not tool.is_file()
            or not stat.S_ISREG(tool.stat().st_mode) or tool.stat().st_mode & (0o022 | stat.S_ISUID | stat.S_ISGID)
            or not os.access(tool, os.X_OK) or core.digest(tool) != p.get('executable_sha256')):
        raise PermissionError('NOT_RUN: trusted absolute tegrastats executable/hash required')
    for label, unit in (('cpu_label', 'degC'), ('input_power_label', 'W')):
        if not isinstance(p.get(label), str) or not p[label] or p.get(label + '_unit') != unit:
            raise PermissionError('NOT_RUN: explicit sensor label/unit bindings required')
    return {'mode': 'target_read_only', 'source_kind': 'REAL',
            'argv': [str(tool), '--interval', str(interval_ms)],
            'files': [(tool, core.digest(tool)), (model, core.digest(model)), (bsp, core.digest(bsp))],
            'profile': p}


def _append(stream, row):
    stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + '\n')
    stream.flush()
    os.fsync(stream.fileno())


def _signal_group(proc, sig, actions):
    try:
        os.killpg(proc.pid, sig)
        actions.append({'signal': int(sig), 'group': proc.pid, 'monotonic_ns': str(time.monotonic_ns()), 'status': 'SENT'})
    except ProcessLookupError:
        actions.append({'signal': int(sig), 'group': proc.pid, 'monotonic_ns': str(time.monotonic_ns()), 'status': 'ALREADY_GONE'})


def _cleanup(proc, grace_s):
    """Signal only our new session; reap the direct child even after group KILL."""
    actions = []
    _signal_group(proc, signal.SIGTERM, actions)
    deadline = time.monotonic() + grace_s
    while time.monotonic() < deadline:
        proc.poll()
        try:
            os.killpg(proc.pid, 0)
        except ProcessLookupError:
            break
        time.sleep(.01)
    # Parent may already have exited while another process retains its pipes.
    try:
        os.killpg(proc.pid, 0)
    except ProcessLookupError:
        pass
    else:
        _signal_group(proc, signal.SIGKILL, actions)
    try:
        code = proc.wait(timeout=max(grace_s, .2))
        reaped = True
    except subprocess.TimeoutExpired:
        code, reaped = None, False
    return {'actions': actions, 'returncode': code, 'direct_child_reaped': reaped,
            'descendant_scope': 'own process group only; escaped sessions and zombie reaping NOT_VERIFIED'}


def record_process(destination, contract, bounds, *, free_bytes=None):
    """Record bytes first, derive lines later. All limits include both pipes.

    Tests inject only the disk observation. Commands must originate from a frozen
    launch_contract; callers cannot smuggle a generic shell/producer through it.
    """
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    bounds = limits(**bounds)
    if contract['mode'] == 'fixture':
        expected = launch_contract(contract['profile']['scenario'])
        if contract != expected:
            raise PermissionError('fixed producer contract changed')
    elif contract['mode'] == 'target_read_only':
        # Target contracts are constructed by capture(), with profile frozen on disk.
        expected = launch_contract(profile=destination.parent/'config_snapshot/target_profile.json', interval_ms=bounds['interval_ms'])
        if contract != expected:
            raise PermissionError('target launch contract changed')
    else:
        raise PermissionError('unknown launch mode')
    free_bytes = free_bytes or (lambda: shutil.disk_usage(destination).free)
    start = time.monotonic_ns()
    cpu_start = time.process_time_ns()
    proc = None
    reason, error = 'NOT_STARTED', None
    counts = {'stdout': 0, 'stderr': 0}
    reads = 0
    last_stdout = start
    line_size = 0
    cleanup = {'actions': [], 'returncode': None, 'direct_child_reaped': False}
    selector = selectors.DefaultSelector()
    with (destination/'stdout.bin').open('xb') as stdout, (destination/'stderr.bin').open('xb') as stderr, (destination/'read_events.jsonl').open('x', encoding='utf-8') as events:
        streams = {'stdout': stdout, 'stderr': stderr}
        # A second terminating signal during cleanup cannot skip our own wait().
        with interruption_handlers(exception_type=CaptureInterrupted):
            try:
                if free_bytes() < bounds['minimum_free_bytes']:
                    raise OSError('LOW_DISK before launch')
                with _launch_grant(contract['argv'], contract['files']):
                    proc = subprocess.Popen(contract['argv'], stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=False,
                        start_new_session=True, env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})
                core.write_json(destination/'launch.json', {'pid': proc.pid, 'pgid': proc.pid,
                    'argv': contract['argv'], 'started_monotonic_ns': str(start), 'started_utc': core.utc(),
                    'files': {str(p): sha for p, sha in contract['files']}, 'shell': False})
                for name, pipe in (('stdout', proc.stdout), ('stderr', proc.stderr)):
                    os.set_blocking(pipe.fileno(), False)
                    selector.register(pipe, selectors.EVENT_READ, name)
                reason = 'RUNNING'
                while True:
                    now = time.monotonic_ns()
                    if now - start >= int(bounds['duration_s'] * 1e9):
                        reason = 'DURATION_LIMIT'
                        break
                    if now - last_stdout >= int(bounds['idle_s'] * 1e9):
                        reason = 'STDOUT_IDLE_TIMEOUT'
                        break
                    if not selector.get_map() and proc.poll() is not None:
                        reason = 'EOF' if proc.returncode == 0 else 'NONZERO_EXIT'
                        break
                    if not selector.get_map():
                        time.sleep(.01)
                        continue
                    ready = selector.select(timeout=.02)
                    stop = False
                    for key, _ in ready:
                        if free_bytes() < bounds['minimum_free_bytes']:
                            raise OSError('LOW_DISK during capture')
                        remaining = bounds['max_bytes'] - sum(counts.values())
                        if remaining <= 0:
                            reason, stop = 'BYTE_LIMIT', True
                            break
                        data = os.read(key.fileobj.fileno(), min(4096, remaining))
                        if not data:
                            selector.unregister(key.fileobj)
                            continue
                        mono, utc = time.monotonic_ns(), time.time_ns()
                        name = key.data
                        offset = counts[name]
                        streams[name].write(data)
                        streams[name].flush()
                        os.fsync(streams[name].fileno())
                        _append(events, {'read_id': reads, 'stream': name, 'offset': offset, 'length': len(data),
                            'sha256': hashlib.sha256(data).hexdigest(),
                            'receive_monotonic_ns': str(mono), 'receive_utc_ns': str(utc)})
                        reads += 1
                        counts[name] += len(data)
                        if name == 'stdout':
                            last_stdout = mono
                            segments = data.split(b'\n')
                            longest = max([line_size + len(segments[0])] + [len(x) for x in segments[1:]])
                            line_size = len(segments[-1]) if len(segments) > 1 else line_size + len(data)
                            if longest > bounds['max_line_bytes']:
                                reason, stop = 'LINE_LIMIT', True
                                break
                        if sum(counts.values()) == bounds['max_bytes']:
                            reason, stop = 'BYTE_LIMIT', True
                            break
                    if stop:
                        break
            except CaptureInterrupted as exc:
                reason, error = 'INTERRUPTED', str(exc)
            except (OSError, ValueError, PermissionError) as exc:
                reason, error = 'CAPTURE_ERROR', type(exc).__name__ + ': ' + str(exc)
            finally:
                prior = {s: signal.signal(s, signal.SIG_IGN) for s in (signal.SIGINT, signal.SIGTERM)}
                try:
                    if proc is not None:
                        cleanup = _cleanup(proc, bounds['grace_s'])
                        for pipe in (proc.stdout, proc.stderr):
                            if pipe:
                                pipe.close()
                finally:
                    for s, handler in prior.items():
                        signal.signal(s, handler)
                    selector.close()
    result = {'stop_reason': reason, 'error': error, 'pid': proc.pid if proc else None,
        'bytes': counts, 'reads': reads, 'started_monotonic_ns': str(start),
        'finished_monotonic_ns': str(time.monotonic_ns()), 'cleanup': cleanup,
        'collector_cpu_ns': str(time.process_time_ns() - cpu_start),
        'cpu_scope': 'host collector process only; excludes producer, target overhead comparison NOT_RUN',
        'unread_source_bytes': None, 'source_sample_count': None, 'source_loss_fraction': None,
        'unread_reason': 'only retained read bytes known; no native sample counter or pipe-drain guarantee',
        'target_validation': 'NOT_RUN' if contract['mode'] == 'fixture' else 'READ_ONLY_CAPTURE_ONLY',
        'field_release_authorized': False}
    core.write_json(destination/'capture_result.json', result)
    return result


def decode_records(run, manifest, config):
    """Validate exact byte/read bindings before exposing observation fields."""
    raw = run/'raw'
    blobs = {s: (raw/(s+'.bin')).read_bytes() for s in ('stdout', 'stderr')}
    events = core.read_records(raw/'read_events.jsonl')
    positions = {'stdout': 0, 'stderr': 0}
    last_mono = -1
    for index, e in enumerate(events):
        s = e['stream']
        if s not in blobs or e['read_id'] != index or e['offset'] != positions[s] or type(e['length']) is not int or e['length'] <= 0:
            raise ValueError('invalid read sequence or byte offset')
        chunk = blobs[s][e['offset']:e['offset']+e['length']]
        mono = int(e['receive_monotonic_ns'])
        if (len(chunk) != e['length'] or hashlib.sha256(chunk).hexdigest() != e['sha256']
                or mono < last_mono or not str(e['receive_utc_ns']).isdecimal()):
            raise ValueError('read bytes/hash/clock binding changed')
        last_mono = mono
        positions[s] += e['length']
    if positions != {s: len(b) for s, b in blobs.items()}:
        raise ValueError('unbound raw bytes')
    capture = core.read_json(raw/'capture_result.json')
    if positions != capture['bytes'] or len(events) != capture['reads']:
        raise ValueError('capture counters differ from original reads')
    out, offset, event_idx = [], 0, 0
    stdout_events = [e for e in events if e['stream'] == 'stdout']
    start = int(capture['started_monotonic_ns'])
    # splitlines() treats extra ASCII control bytes as delimiters; only LF is native here.
    parts = blobs['stdout'].split(b'\n')
    for part_idx, part in enumerate(parts):
        complete = part_idx < len(parts)-1
        if not complete and not part:
            break
        line = part + (b'\n' if complete else b'')
        while stdout_events[event_idx]['offset'] + stdout_events[event_idx]['length'] < offset + len(line):
            event_idx += 1
        receipt = stdout_events[event_idx]
        status, parsed, text = 'PASS', None, None
        try:
            text = line.decode('utf-8', errors='strict').rstrip('\n')
            # Retain incomplete/oversized bytes without invoking the parser.
            if complete and len(part) <= config['bounds']['max_line_bytes']:
                parsed = parse_tegrastats(text)
                status = parsed['parse_status']
                if any(not math.isfinite(v) for v in parsed['temperatures_c'].values()):
                    raise ValueError('nonfinite native temperature')
        except UnicodeError:
            status = 'INVALID_UTF8'
        except (ValueError, OverflowError):
            status = 'MALFORMED_NUMERIC'
        if not complete:
            status = 'UNTERMINATED_LINE'
        if len(part) > config['bounds']['max_line_bytes']:
            status = 'LINE_TOO_LONG'
        if status != 'PASS':
            parsed = None
        mono = int(receipt['receive_monotonic_ns'])
        elapsed = mono-start
        row = {'run_id': manifest['run_id'], 'session_id': manifest['session_id'], 'source_kind': manifest['source_kind'],
            'source_id': 'fixed_local_tegrastats_producer' if manifest['source_kind']=='SYNTHETIC' else 'profile_bound_tegrastats',
            'host_id': config['host_id'], 'boot_id': config['boot_id'], 'clock_id': 'host_monotonic_read_completion',
            'record_id': str(len(out)), 'source_seq': None, 'source_stamp_ns': None,
            'receive_monotonic_ns': str(mono), 'receive_utc_ns': receipt['receive_utc_ns'],
            'timestamp_kind': 'HOST_READ_COMPLETION_NOT_SOURCE_SAMPLE',
            'value_valid': True, 'missing_reason': None,
            'validity_scope': 'byte receipt integrity only; parsed measures gated separately',
            'source_file': 'raw/stdout.bin', 'source_offset': offset, 'source_length': len(line),
            'line_sha256': hashlib.sha256(line).hexdigest(), 'read_id': receipt['read_id'],
            'line_complete': complete, 'raw_parse_status': status, 'tegrastats_raw': text,
            'parsed_observation': parsed,
            't_ns': str(elapsed), 'time_s': elapsed/1e9, 'solver_ms': None, 'same_session_timing': False,
            'units': FIELDS, 'feedback_kind': 'NONE',
            'cpu_temperature': (parsed or {}).get('temperatures_c', {}).get(config['profile']['cpu_label']),
            'input_power': (parsed or {}).get('power_w', {}).get(config['profile']['input_power_label'], {}).get('instant_w'),
            'gpu_frequency': None, 'parse_missing': (parsed or {}).get('missing', ['unusable_line'])}
        freq = ((parsed or {}).get('gpu') or {}).get('frequency_raw')
        if freq and freq.isdecimal():
            value = float(freq)
            if math.isfinite(value):
                row['gpu_frequency'] = value
            else:
                row['parse_missing'] = row['parse_missing'] + ['nonfinite_gpu_frequency']
        out.append(row)
        offset += len(line)
    return out


def capture(*, scenario=None, profile=None, **overrides):
    bounds = limits(**overrides)
    contract = launch_contract(scenario, profile, bounds['interval_ms'])
    config = {'adapter': ADAPTER, 'bounds': bounds, 'profile': contract['profile'],
        'host_id': platform.node(), 'boot_id': Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
        'launch_files': {str(p): sha for p, sha in contract['files']},
        'measurement_scope': 'received foreground tegrastats bytes; native sample time/count unknown; no solver/physical association',
        'process_capture_environment': 'offline_host' if scenario is not None else 'profile_bound_jetson_read_only'}
    run = core.new_run('AE-S3-04', source_kind=contract['source_kind'], run_mode=contract['mode'],
                       config=config, feedback_kind='NONE')
    if profile is not None:
        core.write_json(run/'config_snapshot/target_profile.json', contract['profile'])
    core.write_json(run/'config_snapshot/launch_contract.json', {k: v for k,v in contract.items() if k!='files'})
    result = record_process(run/'raw', contract, bounds)
    manifest = core.read_json(run/'manifest.initial.yaml')
    from .pipeline import jsonl
    jsonl(run/'raw/records.jsonl', decode_records(run, manifest, config))
    jsonl(run/'events.jsonl', [])
    complete = result['stop_reason'] == 'EOF' and result['cleanup']['returncode'] == 0 and result['cleanup']['direct_child_reaped']
    core.finish_run(run, status='COMPLETE' if complete else 'PARTIAL', reason=result['stop_reason'])
    return run


def analyze_rows(run, records, config):
    from .metrics import metric
    manifest = core.read_json(run/'manifest.initial.yaml')
    expected = decode_records(run, manifest, config)
    if [{k:v for k,v in r.items() if k!='analysis_valid'} for r in records] != expected:
        raise ValueError('normalized receipt records differ from original byte/clock bindings')
    temp = [r['cpu_temperature'] for r in records if r['cpu_temperature'] is not None]
    metrics = {'M01': metric(max(temp) if temp else None, 'degC', len(temp),
                  None if temp else 'PROFILE_CPU_LABEL_ABSENT', observed_lines=len(records),
                  scope='maximum available profile-labelled chip observations; not complete-window/native peak'),
        'M02': metric(None, 'Wh', len(records), 'NATIVE_SAMPLE_TIME_UNKNOWN_RECEIPT_NOT_INTEGRATION_CLOCK'),
        'M03': metric(None, 'ms', len(records), 'NO_SAME_SESSION_COMPUTE_CLOCK_ASSOCIATION')}
    result = core.read_json(run/'raw/capture_result.json')
    statuses = {}
    for r in records:
        statuses[r['raw_parse_status']] = statuses.get(r['raw_parse_status'], 0)+1
    summary = {'retained_lines': len(records), 'parse_status_counts': statuses, 'capture': result,
        'usable_temperature_lines': len(temp), 'source_sample_count': None, 'native_sample_rate_hz': None,
        'sampling_loss_fraction': None, 'physical_feedback': None,
        'observation_status': 'PASS' if records and statuses=={'PASS':len(records)} and result['stop_reason']=='EOF' else 'PARTIAL',
        'clock_scope': 'actual host read completion; batched lines can share a receipt; source/receipt mapping NOT_VERIFIED',
        'source_kind': manifest['source_kind'], 'target_validation': 'NOT_RUN' if manifest['source_kind']=='SYNTHETIC' else 'READ_ONLY_CAPTURE_ONLY',
        'field_release_authorized': False}
    return records, metrics, summary


def render(rows, config, figure, source_kind):
    from tools import thesis_plot_style as style
    import matplotlib.pyplot as plt
    style.apply_thesis_style(layout='full')
    t = [r['time_s'] for r in rows]
    fields = [('cpu_temperature','CPU标签温度 / ℃'), ('gpu_frequency','GPU标量频率 / MHz')] if figure.endswith('F01') else [('input_power','模块输入功率 / W'),('cpu_temperature','CPU标签温度 / ℃'),('solver_ms','同次求解 / ms')]
    fig, axes = plt.subplots(len(fields), 1, figsize=(6.8, 6.5), sharex=True)
    for i, (ax, (field, label)) in enumerate(zip(axes, fields)):
        values = [r[field] if r[field] is not None else float('nan') for r in rows]
        # Receipt batching is not native sample ordering/interval; use points only.
        ax.plot(t, values, linestyle='none', marker='o', ms=3)
        ax.set_ylabel(label)
        ax.grid(alpha=.2)
        ax.text(-.12, 1.02, f'({chr(97+i)})', transform=ax.transAxes)
        if not any(r[field] is not None for r in rows):
            ax.text(.5,.5,'缺少可核观察；保持空缺',ha='center',transform=ax.transAxes)
            ax.set_yticks([])
    axes[-1].set_xlabel('本机读取完成相对时间 / s')
    fig.suptitle(figure+'：只读进程原文观察 / '+source_kind,fontsize=10)
    fig.subplots_adjust(left=.19,right=.97,top=.91,bottom=.18,hspace=.38)
    fig.text(.10,.045,'每行保留；接收时间不代表源采样时间，点间不补线。\n源能量与同次求解不可评价；Jetson实采及物理反馈未验证。',fontsize=8)
    return fig, {'input_columns':list(FIELDS)+[x[0] for x in fields], 'export_formats':['pdf','png'],
        'export_dpi':600, 'recipe_script':'tools/auv_evidence/tegrastats_capture.py',
        'recipe_sha256':core.digest(__file__), 'style_sha256':core.digest(core.ROOT/'tools/thesis_plot_style.py'),
        'selection':'all retained byte lines; only parsed/profile-labelled fields shown; no source-time interpolation',
        'physical_trials':0,'field_release_authorized':False}
