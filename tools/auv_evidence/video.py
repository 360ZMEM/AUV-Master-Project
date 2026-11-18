"""Local-file ffprobe evidence, exact PTS conversion, no capture-time inference."""
from __future__ import annotations

from fractions import Fraction
import json
import math
from pathlib import Path
import re
import shutil
import stat
import subprocess
import time

from . import core

# The audit hook allows only these exact argument shapes, never arbitrary ffprobe.
# Restrict both protocols and demuxers; playlists/devices/network inputs are absent.
BASE_ARGS = ('-hide_banner', '-v', 'error', '-protocol_whitelist', 'file',
             '-format_whitelist', 'mov,matroska,webm,avi,mpegts,mpegvideo,ogg',
             '-err_detect', 'explode', '-of', 'json')
METADATA_ARGS = (*BASE_ARGS, '-show_streams', '-show_format')
FRAMES_ARGS = (*BASE_ARGS, '-select_streams', 'v:0', '-show_frames', '-show_entries',
               'frame=media_type,stream_index,pts,pkt_pts,pkt_dts,best_effort_timestamp,pkt_duration,key_frame,pict_type')


def allowed_subprocess(executable, argv):
    if not isinstance(argv, (list, tuple)) or not argv or str(argv[0]) != str(executable):
        return False
    binary = Path(str(executable))
    if not binary.is_absolute() or binary.name.lower() not in {'ffprobe', 'ffprobe.exe'}:
        return False
    if tuple(argv[1:]) == ('-version',):
        return True
    for options in (METADATA_ARGS, FRAMES_ARGS):
        if tuple(argv[1:-2]) == options and argv[-2] == '-i':
            source = Path(str(argv[-1]))
            try:
                return source.is_absolute() and stat.S_ISREG(source.stat().st_mode)
            except OSError:
                return False
    return False


def integer(value):
    if isinstance(value, bool) or not isinstance(value, (int, str)) or not re.fullmatch(r'-?\d+', str(value)):
        raise ValueError('native PTS/time ticks must be an integer, never float')
    return int(value)


def normalize(metadata, decoded):
    """Retain every decoded record; invalid PTS stays null with a specific reason."""
    videos = [s for s in metadata.get('streams', []) if s.get('codec_type') == 'video']
    if not videos:
        raise ValueError('no video stream')
    stream = videos[0]
    if stream.get('disposition', {}).get('attached_pic'):
        raise ValueError('first video stream is attached cover art, not motion footage')
    try:
        if not isinstance(stream['time_base'], str) or not re.fullmatch(r'-?\d+/\d+', stream['time_base']):
            raise ValueError('time_base must be a native rational string')
        time_base = Fraction(stream['time_base'])
        stream_index = integer(stream['index'])
    except (KeyError, TypeError, ZeroDivisionError, ValueError) as exc:
        raise ValueError('video stream requires explicit valid time_base and index') from exc
    if time_base <= 0:
        raise ValueError('video time_base must be positive')
    frames = decoded.get('frames')
    if not isinstance(frames, list):
        raise ValueError('decoder did not return a frames list')
    origin = previous_native = previous_ns = None
    rows, issues = [], []
    for number, frame in enumerate(frames):
        reasons = []
        pts = stamp_ns = None
        rounding = None
        field = 'pts' if frame.get('pts') not in (None, 'N/A') else 'pkt_pts'
        if integer(frame.get('stream_index', -1)) != stream_index:
            reasons.append('WRONG_STREAM')
        if frame.get('media_type', 'video') != 'video':
            reasons.append('NON_VIDEO_FRAME')
        try:
            pts = integer(frame.get(field))
        except ValueError:
            reasons.append('NO_NATIVE_PTS')
        if pts is not None:
            if origin is None:
                origin = pts
            exact_ns = (pts - origin) * time_base * 1_000_000_000
            stamp_ns = round(exact_ns)  # Fraction.__round__: exact ties-to-even, no float epoch.
            rounding = str(Fraction(stamp_ns) - exact_ns)
            if previous_native is not None and pts <= previous_native:
                reasons.append('NONINCREASING_NATIVE_PTS')
            if previous_ns is not None and stamp_ns <= previous_ns:
                reasons.append('NONINCREASING_ROUNDED_NS')
            if stamp_ns < 0:
                reasons.append('PTS_RESET_BEFORE_ORIGIN')
            previous_native, previous_ns = pts, stamp_ns
        if reasons:
            issues.append({'frame_number': number, 'reasons': reasons})
        rows.append({'frame_number': number, 'stream_index': stream_index,
                     'native_pts': str(pts) if pts is not None else None, 'pts_field': field if pts is not None else None,
                     'time_base': str(time_base), 'origin_pts': None,
                     'media_ns': str(stamp_ns) if stamp_ns is not None else None,
                     'rounding_error_ns': rounding, 'rounding_bound_ns': '1/2',
                     'pkt_dts': str(frame['pkt_dts']) if frame.get('pkt_dts') is not None else None,
                     'best_effort_timestamp': str(frame['best_effort_timestamp']) if frame.get('best_effort_timestamp') is not None else None,
                     'value_valid': not reasons, 'missing_reason': ';'.join(reasons) or None})
    for row in rows:
        row['origin_pts'] = str(origin) if origin is not None else None
    if not rows:
        issues.append({'frame_number': None, 'reasons': ['NO_DECODED_FRAMES']})
    count_declared = stream.get('nb_frames')
    if count_declared not in (None, 'N/A'):
        try:
            if integer(count_declared) != len(rows):
                issues.append({'frame_number': None, 'reasons': ['CONTAINER_FRAME_COUNT_MISMATCH']})
        except ValueError:
            issues.append({'frame_number': None, 'reasons': ['INVALID_CONTAINER_FRAME_COUNT']})
    result = {'status': 'PARTIAL' if issues else 'PASS', 'decoded_frame_count': len(rows),
              'valid_pts_count': sum(row['value_valid'] for row in rows), 'issues': issues,
              'stream_index': stream_index, 'time_base': str(time_base), 'origin_pts': str(origin) if origin is not None else None,
              'width_px': stream.get('width'), 'height_px': stream.get('height'), 'codec_name': stream.get('codec_name'),
              'container_reported_frame_count': count_declared,
              'container_reported_avg_frame_rate': stream.get('avg_frame_rate'),
              'container_reported_r_frame_rate': stream.get('r_frame_rate'),
              'indexed_pts_span_ns': str(max(int(r['media_ns']) for r in rows if r['media_ns'] is not None) -
                                         min(int(r['media_ns']) for r in rows if r['media_ns'] is not None)) if origin is not None else None,
              'timestamp_basis': 'native PTS minus first valid PTS, exact time_base, rounded to integer ns',
              'capture_time': 'UNKNOWN', 'camera_dropped_frame_count': None,
              'limits': 'Decoded local file only; container rates/counts are declarations, PTS is not capture UTC or independent physical feedback'}
    return rows, result


def probe(source, *, timeout_s=60):
    source = Path(source).resolve()
    if not source.is_file() or not stat.S_ISREG(source.stat().st_mode):
        raise ValueError('probe-video requires an existing regular local file')
    with source.open('rb') as stream:
        if stream.read(100).startswith(b'version https://git-lfs.github.com/spec/v1'):
            raise ValueError('video is an LFS pointer, not actual media')
    if not isinstance(timeout_s, (float, int)) or not math.isfinite(timeout_s) or not 0 < timeout_s <= 600:
        raise ValueError('video probe timeout must be finite, >0 and <=600s')
    binary = shutil.which('ffprobe')
    if binary is None:
        raise ValueError('BLOCKED_TOOL: ffprobe unavailable; signature-only media index remains usable')
    binary = str(Path(binary).resolve())
    if Path(binary).name.lower() not in {'ffprobe', 'ffprobe.exe'}:
        raise ValueError('ffprobe resolved to an unsupported executable name')
    out = core.data_root() / 'video_probe' / core.uid('video')
    out.mkdir(parents=True)
    sha = core.digest(source)
    commands = []

    def execute(label, options, *, version=False):
        argv = [binary, *options] if version else [binary, *options, '-i', str(source)]
        stdout, stderr = out / f'{label}.stdout.json', out / f'{label}.stderr.log'
        start = time.monotonic()
        timed_out = False
        with stdout.open('xb') as dst, stderr.open('xb') as err:
            try:
                p = subprocess.run(argv, stdout=dst, stderr=err, timeout=timeout_s, stdin=subprocess.DEVNULL)
                code = p.returncode
            except subprocess.TimeoutExpired:
                timed_out, code = True, None
        entry = {'argv': argv, 'created_utc': core.utc(), 'exit_code': code, 'timed_out': timed_out,
                 'duration_s': time.monotonic() - start, 'stdout': stdout.name, 'stderr': stderr.name}
        commands.append(entry)
        core.write_json(out / f'{label}.command.json', entry)
        if timed_out or code != 0:
            raise ValueError(f'ffprobe {label} failed/timeout; original and partial outputs retained')
        return stdout, stderr

    result = None
    failure = None
    try:
        execute('version', ('-version',), version=True)
        metadata, metadata_errors = execute('metadata', METADATA_ARGS)
        frames, frame_errors = execute('frames', FRAMES_ARGS)
        rows, result = normalize(core.read_json(metadata), core.read_json(frames))
        if metadata_errors.stat().st_size or frame_errors.stat().st_size:
            result['issues'].append({'frame_number': None, 'reasons': ['DECODER_STDERR_ERRORS']})
            result['status'] = 'PARTIAL'
        if core.digest(source) != sha:
            raise ValueError('source media changed during probe')
        with (out / 'frame_pts.jsonl').open('x', encoding='utf-8') as stream:
            for row in rows:
                stream.write(json.dumps(row, allow_nan=False) + '\n')
        core.write_csv(out / 'frame_pts.csv', rows, list(rows[0]) if rows else ['frame_number', 'media_ns', 'missing_reason'])
        core.write_json(out / 'quality.json', result)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        failure = str(exc)
    manifest = {'schema_version': 1, 'probe_type': 'ffprobe_local_file', 'created_utc': core.utc(),
                'status': 'ABORTED' if failure else result['status'], 'error': failure,
                'source': {'path': str(source), 'sha256': sha}, 'source_kind': 'UNVERIFIED',
                'tool': {'path': binary, 'sha256': core.digest(binary)}, 'commands': commands,
                'quality': result, 'field_release_authorized': False,
                'limits': 'File decode/PTS evidence only; no original source classification, capture clock or physical validation'}
    core.write_json(out / 'probe_manifest.json', manifest)
    environment = core.snapshot()
    core.write_json(out / 'environment.json', environment)
    core.archive_sources(out / 'source_snapshot', environment)
    core.seal(out, out)
    if failure:
        raise ValueError(f'{failure}; preserved {out}')
    return out


def read_probe(base, spec, original):
    """Validate the complete frozen decode evidence before attaching it to a run."""
    from .media import reference
    manifest_ref = reference(base, spec)
    path = Path(manifest_ref['path'])
    data = core.read_json(path)
    if data.get('probe_type') != 'ffprobe_local_file' or data.get('schema_version') != 1 or data.get('status') != 'PASS':
        raise ValueError('video probe must be a completed PASS decode/PTS record; partial frames retained but not upgraded')
    if data['source']['sha256'] != original['sha256']:
        raise ValueError('video probe source hash mismatch')
    folder = path.parent
    seal = folder / 'checksums.sha256'
    if not seal.is_file():
        raise ValueError('unsealed video probe')
    refs = [manifest_ref, {'path': str(seal), 'sha256': core.digest(seal)}]
    sealed = set()
    for line in seal.read_text().splitlines():
        sha, relative = line.split('  ', 1)
        target = (folder / relative).resolve()
        if not target.is_relative_to(folder.resolve()):
            raise ValueError('video probe checksum path escapes its evidence folder')
        sealed.add(relative)
        refs.append(reference(folder, {'path': str(target), 'sha256': sha}))
    required = {'probe_manifest.json', 'quality.json', 'frame_pts.jsonl', 'frame_pts.csv',
                *(f'{label}.{suffix}' for label in ('version', 'metadata', 'frames')
                  for suffix in ('stdout.json', 'stderr.log', 'command.json'))}
    if not required <= sealed:
        raise ValueError('video probe seal omits required decode/PTS evidence')
    expected_commands = [[data['tool']['path'], '-version'],
                         [data['tool']['path'], *METADATA_ARGS, '-i', data['source']['path']],
                         [data['tool']['path'], *FRAMES_ARGS, '-i', data['source']['path']]]
    if len(data['commands']) != 3 or any(c['argv'] != expected or c['exit_code'] != 0 or c['timed_out']
                                       for c, expected in zip(data['commands'], expected_commands)):
        raise ValueError('video probe command/exit contract mismatch')
    if any((folder / f'{label}.stderr.log').stat().st_size for label in ('metadata', 'frames')):
        raise ValueError('decoder stderr contains errors')
    rows, summary = normalize(core.read_json(folder / 'metadata.stdout.json'), core.read_json(folder / 'frames.stdout.json'))
    actual_rows = core.read_records(folder / 'frame_pts.jsonl')
    if summary['status'] != 'PASS' or rows != actual_rows or summary != data['quality']:
        raise ValueError('video PTS derivation disagrees with frozen decoder output')
    # No partial/filtered frame list is passed off as the whole decoded sequence.
    frame_spec = {'path': str(folder / 'frame_pts.jsonl'), 'sha256': core.digest(folder / 'frame_pts.jsonl'),
                  'timing_basis': 'DECODED_VIDEO_PTS_NS', 'coverage': 'ALL_DECODED_FRAMES',
                  'extraction_description': 'Frozen ffprobe v:0 native PTS/time_base; subtract first valid PTS, exact rational ns conversion, <=0.5ns rounding'}
    return {'summary': summary, 'frame_spec': frame_spec, 'references': refs, 'manifest_reference': manifest_ref}


def render_acceptance_preview(acceptance_dir):
    """Reproducible diagnostic from the frozen synthetic acceptance inputs."""
    from .media import reference
    import sys
    acceptance_dir = Path(acceptance_dir).resolve()
    input_path = acceptance_dir / 'media.input.json'
    spec = core.read_json(input_path)
    items, hashes = [], {str(input_path): core.digest(input_path)}
    for entry in spec['entries']:
        if entry['source_kind']!='SYNTHETIC' or entry['media_kind']!='layout_fixture_video':
            raise ValueError('this preview recipe is for explicit synthetic video acceptance only')
        original = reference(acceptance_dir, entry['original'])
        proof = read_probe(acceptance_dir, entry['video_probe'], original)
        rows = core.read_records(proof['frame_spec']['path'])
        items.append((entry['media_id'], rows))
        hashes.update({ref['path']: ref['sha256'] for ref in [original, *proof['references']]})
    out = core.data_root()/'checks'/core.uid('video-pts-preview')
    out.mkdir(parents=True)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(10,6),constrained_layout=True)
    for i,(name,rows) in enumerate(items):
        frame=[r['frame_number'] for r in rows];seconds=[int(r['media_ns'])/1e9 for r in rows]
        style='-' if i%2==0 else '--'
        axes[0].plot(frame,seconds,marker='o',ls=style,label=name)
        axes[1].plot(frame[1:],[(b-a)*1000 for a,b in zip(seconds,seconds[1:])],marker='o',ls=style,label=name)
    for ax in axes:ax.grid(alpha=.25);ax.legend(fontsize=8)
    axes[0].set_ylabel('PTS since first frame (s)')
    axes[1].set_ylabel('Native inter-frame interval (ms)')
    axes[1].set_xlabel('Decoded presentation-order frame index')
    fig.suptitle('AE-C09 | SYNTHETIC CFR / VFR B-frame fixtures\nNative PTS, not camera UTC or nominal-FPS reconstruction')
    for ext in ('png','svg'):fig.savefig(out/('video_pts_preview.'+ext),dpi=150)
    plt.close(fig)
    environment=core.snapshot()
    core.archive_sources(out/'source_snapshot',environment)
    core.write_json(out/'sidecar.json',{'module_id':'AE-C09','logical_experiment_figure_id':None,
        'created_utc':core.utc(),'source_kind':'SYNTHETIC','review_status':'NEEDS_REVIEW',
        'source_hashes':hashes,'columns':['frame_number','media_ns'], 'parameters':{'acceptance_dir':str(acceptance_dir),'dpi':150},
        'command':sys.argv,'generator':'tools.auv_evidence.video.render_acceptance_preview',
        'environment':environment,'exclusion':'none; only PASS verified decoded streams accepted',
        'limits':'diagnostic software fixture only; no registered physical media, strict synchronization or camera capture-time claim'})
    core.seal(out,out)
    return out
