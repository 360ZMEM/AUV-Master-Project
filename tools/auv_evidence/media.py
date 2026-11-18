"""Read-only media inventory and bounded manual-marker clock association.

File timestamps and nominal FPS are never used to invent capture/event times.
Attachments are versioned separately from the sealed run and remain unreviewed.
"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

from . import clocks, core
from .metrics import integer_ns

KINDS = {
    'physical_photo': 'P', 'physical_video': 'V', 'screenshot': 'P',
    'screen_recording': 'V', 'data_replay_image': 'P', 'data_replay_video': 'V',
    'layout_fixture_image': 'P', 'layout_fixture_video': 'V', 'historical_figure': 'P',
}


def ns(value, *, nonnegative=True):
    # Reject float/bool before integer conversion: nanosecond rounding is evidence loss.
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError('nanoseconds require integer or decimal string')
    if isinstance(value, str) and not re.fullmatch(r'-?\d+', value):
        raise ValueError('nanoseconds require decimal string')
    result = integer_ns(value)
    if nonnegative and result < 0:
        raise ValueError('negative media time/error bound')
    return result


def reference(base, value):
    if not isinstance(value, dict) or not value.get('path') or not re.fullmatch(r'[0-9a-f]{64}', value.get('sha256', '')):
        raise ValueError('file reference requires path and SHA-256')
    path = Path(value['path'])
    path = (base / path).resolve() if not path.is_absolute() else path.resolve()
    if not path.is_file() or core.digest(path) != value['sha256']:
        raise ValueError(f'file missing/changed: {path}')
    with path.open('rb') as stream:
        if stream.read(100).startswith(b'version https://git-lfs.github.com/spec/v1'):
            raise ValueError(f'LFS pointer is not media/evidence: {path}')
    return {'path': str(path), 'sha256': value['sha256']}


def probe(path, kind):
    path = Path(path)
    if KINDS[kind] == 'P':
        from PIL import Image
        # Verify the real container, not the extension; never rewrite pixels/EXIF.
        try:
            with Image.open(path) as image:
                result = {'format': image.format, 'width_px': image.width, 'height_px': image.height,
                          'container_validation': 'PASS', 'pixel_semantics_review': 'NOT_RUN'}
                image.verify()
        except (OSError, SyntaxError, ValueError) as exc:
            raise ValueError(f'invalid image container: {path}: {exc}') from exc
        return result
    with path.open('rb') as stream:
        head = stream.read(32)
    container = ('ISO_BMFF' if head[4:8] == b'ftyp' else 'AVI' if head[:4] == b'RIFF' and head[8:12] == b'AVI '
                 else 'EBML' if head[:4] == b'\x1aE\xdf\xa3' else None)
    if container is None:
        raise ValueError('unknown video signature; retain original, provide supported MP4/MOV/AVI/Matroska file')
    return {'format': container, 'container_validation': 'SIGNATURE_ONLY',
            'decode_validation': 'NOT_RUN', 'fps': None, 'duration_ns': None,
            'reason': 'No video decoder invoked; nominal FPS is not a per-frame clock'}


def frame_index(base, spec, *, decoded_probe=False):
    if spec is None:
        return [], None
    allowed_basis = {'DECLARED_MEDIA_PTS_NS', 'DECODED_VIDEO_PTS_NS'} if decoded_probe else {'DECLARED_MEDIA_PTS_NS'}
    if spec.get('timing_basis') not in allowed_basis or spec.get('coverage') not in {'ALL_DECODED_FRAMES', 'SELECTED_FRAMES'} or not spec.get('extraction_description'):
        raise ValueError('frame index requires declared PTS basis, coverage and extraction description')
    ref = {**reference(base, spec), **{k: spec[k] for k in ('timing_basis', 'coverage', 'extraction_description')}}
    rows = core.read_records(ref['path'])
    if not rows:
        raise ValueError('empty frame timestamp index')
    previous = None
    normalized = []
    for row in rows:
        number, stamp = ns(row['frame_number']), ns(row['media_ns'])
        if previous and (number <= previous[0] or stamp <= previous[1]):
            raise ValueError('frame numbers/PTS must increase; segment reset streams first')
        normalized.append({'frame_number': number, 'media_ns': str(stamp),
                           'media_time_error_bound_ns': .5 if decoded_probe else 0})
        previous = (number, stamp)
    return normalized, ref


def synchronization(base, entry, manifest, frames):
    sync = entry.get('synchronization')
    if not sync:
        return {'status': 'UNVERIFIED', 'reason': 'NO_SYNC_MARKS', 'mapping': None,
                'marks': [], 'mapped_frames': [], 'references': []}
    required = ('media_clock_id', 'media_boot_id', 'reference_clock_id', 'reference_boot_id', 'reference_host_id')
    if any(not isinstance(sync.get(k), str) or not sync[k].strip() for k in required):
        raise ValueError('sync requires explicit media/reference clock, boot and reference host')
    marks = sync.get('marks', [])
    if len(marks) < 2:
        raise ValueError('sync needs at least two independently identified marks; one mark cannot estimate drift')
    pairs, refs, saved, bounds = [], [], [], []
    identities = set()
    for mark in marks:
        ref = reference(base, mark['reference'])
        candidates = [r for r in core.read_records(ref['path']) if r.get('record_id') == mark['reference_record_id']]
        if len(candidates) != 1:
            raise ValueError('sync reference record must resolve uniquely')
        record = candidates[0]
        for field, expected in (('session_id', manifest['session_id']), ('source_kind', manifest['source_kind']),
                                ('clock_id', sync['reference_clock_id']), ('boot_id', sync['reference_boot_id']),
                                ('host_id', sync['reference_host_id'])):
            if record.get(field) != expected:
                raise ValueError(f'sync reference {field} mismatch; no cross-session/source clock association')
        identity = (ref['sha256'], mark['reference_record_id'])
        if identity in identities:
            raise ValueError('duplicate synchronization event is not an independent mark')
        identities.add(identity)
        field = mark['reference_time_field']
        if field not in {'source_stamp_ns', 'receive_monotonic_ns'}:
            raise ValueError('reference time must identify source or receive-monotonic domain, never file mtime')
        # Field choice must be identical across marks: source and receive clocks differ.
        if saved and field != saved[0]['reference_time_field']:
            raise ValueError('sync mixes source and receive timestamp kinds')
        if record.get('value_valid') is not True:
            raise ValueError('invalid reference event cannot establish synchronization')
        stamp = ns(record[field], nonnegative=False)
        media_stamp, bound = ns(mark['media_ns']), ns(mark['pair_error_bound_ns'])
        if not str(mark.get('visible_mark_description', '')).strip():
            raise ValueError('sync requires a description of the visible marker')
        pairs.append({'device_ns': str(media_stamp), 'reference_ns': str(stamp),
                      # A monotonic reference is required; UTC jumps are not fitted away.
                      'reference_monotonic_ns': str(ns(record['receive_monotonic_ns'])),
                      'clock_id': sync['media_clock_id'], 'boot_id': sync['media_boot_id']})
        refs.append(ref)
        bounds.append(bound)
        saved.append({**mark, 'reference': ref, 'reference_ns': str(stamp)})
    mapping = clocks.fit_map(pairs, pair_error_bound_ns=max(bounds))
    pts_bound = max((f.get('media_time_error_bound_ns',0) for f in frames), default=0)
    mapping['declared_pair_error_bound_ns'] = max(bounds)
    mapping['media_pts_rounding_bound_ns'] = pts_bound
    # The fit pairs and each converted frame can both carry PTS->ns rounding.
    # Preserve the manual marker bound and add this numerical contribution.
    mapping['pair_error_bound_ns'] += abs(mapping['slope'])*pts_bound
    mapped = []
    for frame in frames:
        try:
            result = clocks.apply_map(frame['media_ns'], mapping, clock_id=sync['media_clock_id'], boot_id=sync['media_boot_id'])
            result['error_bound_ns'] += abs(mapping['slope'])*frame.get('media_time_error_bound_ns',0)
            mapped.append({**frame, **result, 'status': 'ESTIMATED_FROM_DECLARED_MARKS'})
        except ValueError:
            mapped.append({**frame, 'reference_ns': None, 'error_bound_ns': None,
                           'status': 'OUTSIDE_CALIBRATION_INTERVAL'})
    return {'status': 'ESTIMATED_FROM_DECLARED_MARKS', 'review_status': 'NEEDS_REVIEW',
            'mapping': mapping, 'reference_clock': {k: sync[k] for k in required if k.startswith('reference_')},
            'marks': saved, 'mapped_frames': mapped, 'references': refs,
            'limits': 'Declared marker error plus observed fit residual, within calibration interval only; no causal/physical proof'}


def validate(run, input_path):
    run, input_path = Path(run), Path(input_path).resolve()
    manifest = core.read_json(run / 'manifest.initial.yaml')
    spec = core.read_json(input_path)
    if spec.get('schema_version') != 1 or spec.get('run_id') != run.name or spec.get('session_id') != manifest['session_id']:
        raise ValueError('media manifest schema/run/session mismatch')
    assets = {a['id']: a for a in core.experiment(manifest['experiment_id'])['assets'] if a['kind'] in 'PV'}
    if not isinstance(spec.get('entries'), list) or not spec['entries']:
        raise ValueError('empty media inventory; use the planned capture checklist')
    entries, seen, sources = [], set(), set()
    for entry in spec['entries']:
        mid, aid, kind = entry.get('media_id'), entry.get('asset_id'), entry.get('media_kind')
        if not isinstance(mid, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', mid) or mid in seen:
            raise ValueError('invalid/duplicate media_id')
        if aid not in assets or kind not in KINDS or KINDS[kind] != assets[aid]['kind']:
            raise ValueError('unregistered or mismatched P/V asset/media kind')
        if entry.get('source_kind') != manifest['source_kind']:
            raise ValueError('media source kind differs from run; use its actual original session/run')
        if kind.startswith('physical_') and manifest['source_kind'] != 'REAL':
            raise ValueError('physical media cannot be declared for a synthetic/simulation run')
        if kind.startswith('layout_fixture_') and manifest['source_kind'] != 'SYNTHETIC':
            raise ValueError('layout fixtures cannot establish real/simulation capture')
        if not entry.get('description') or not entry.get('can_support'):
            raise ValueError('media requires description and bounded can_support statement')
        capture = entry.get('captured_utc')
        confidence = entry.get('capture_time_confidence')
        if confidence not in {'UNVERIFIED', 'DECLARED', 'CORROBORATED'}:
            raise ValueError('capture time confidence must be explicit')
        if capture is not None:
            if not isinstance(capture, str):
                raise ValueError('captured_utc requires an ISO-8601 string or null')
            parsed = dt.datetime.fromisoformat(capture.replace('Z', '+00:00'))
            if parsed.utcoffset() != dt.timedelta(0):
                raise ValueError('captured_utc requires explicit UTC zone; no local-time guessing')
        elif confidence != 'UNVERIFIED':
            raise ValueError('missing capture time cannot be declared/corroborated')
        original = reference(input_path.parent, entry['original'])
        if original['sha256'] in sources:
            raise ValueError('duplicate source media bytes; reuse one index entry, not independent trials')
        sources.add(original['sha256']); seen.add(mid)
        refs = [original]
        # Physical-source provenance and capture corroboration are files, not user-supplied approval booleans.
        origins = [reference(input_path.parent, r) for r in entry.get('origin_evidence', [])]
        if (kind.startswith('physical_') or confidence == 'CORROBORATED') and not origins:
            raise ValueError('physical/corroborated media needs original provenance evidence')
        refs += origins
        edits = []
        for edit in entry.get('edited_variants', []):
            if not edit.get('operations'):
                raise ValueError('edited media must describe crop/annotation operations')
            ref = reference(input_path.parent, edit['file'])
            if ref['sha256'] == original['sha256']:
                raise ValueError('edited variant must differ from preserved original')
            edits.append({'file': ref, 'operations': edit['operations']}); refs.append(ref)
        observed = (probe(original['path'], kind) if KINDS[kind]=='P' or not entry.get('video_probe') else
                    {'fps':None, 'duration_ns':None})
        video_evidence = None
        frame_spec = entry.get('frame_timestamps')
        if entry.get('video_probe'):
            if KINDS[kind] != 'V':
                raise ValueError('video probe evidence requires a video asset')
            from .video import read_probe
            video_evidence = read_probe(input_path.parent, entry['video_probe'], original)
            if frame_spec and reference(input_path.parent, frame_spec) != reference(input_path.parent, video_evidence['frame_spec']):
                raise ValueError('manual frame timestamps differ from verified decoded PTS')
            frame_spec = video_evidence['frame_spec']
            refs += video_evidence['references']
            frozen_metadata = core.read_json(Path(video_evidence['manifest_reference']['path']).parent/'metadata.stdout.json')
            observed.update({'decode_validation': 'DECODER_EXIT_ZERO_NO_ERRORS',
                             'format':frozen_metadata.get('format',{}).get('format_name','UNVERIFIED_CONTAINER_NAME'),
                             'container_validation':'FFPROBE_METADATA_AND_DECODE',
                             'container_reported_duration_s':frozen_metadata.get('format',{}).get('duration'),
                             **video_evidence['summary'], 'probe_manifest': video_evidence['manifest_reference'],
                             'reason': 'Frozen ffprobe first-video-stream decode; no capture-time or physical-response claim'})
        frames, frame_ref = frame_index(input_path.parent, frame_spec, decoded_probe=video_evidence is not None)
        if frames and KINDS[kind] != 'V':
            raise ValueError('frame timestamp index requires video')
        if frame_ref:
            refs.append(frame_ref)
        sync = synchronization(input_path.parent, entry, manifest, frames)
        refs += sync['references']
        entries.append({'media_id': mid, 'asset_id': aid, 'media_kind': kind, 'source_kind': entry['source_kind'],
                        'original': original, 'origin_evidence': origins, 'captured_utc': capture,
                        'capture_time_confidence': confidence, 'imported_utc': core.utc(),
                        'description': entry['description'], 'can_support': entry['can_support'],
                        'edited_variants': edits, 'observed_metadata': observed,
                        'declared_recording_metadata': entry.get('recording_metadata'),
                        'video_probe_reference': video_evidence['manifest_reference'] if video_evidence else None,
                        'frame_timestamp_count': len(frames), 'frame_timestamps_reference': frame_ref,
                        'indexed_frames': frames,
                        'frame_index_observations': {'indexed_frame_number_gaps': sum(b['frame_number'] - a['frame_number'] - 1 for a, b in zip(frames, frames[1:])),
                            'indexed_pts_span_ns': str(ns(frames[-1]['media_ns']) - ns(frames[0]['media_ns'])) if frames else None,
                            'limits': 'Index observations only; no decoder verification, dropped-capture-frame count or inferred uniform FPS'},
                        'synchronization': sync, 'references': refs,
                        'review_status': 'NEEDS_REVIEW', 'planned_physical_asset_status': 'BLOCKED_DATA'
                        if not kind.startswith('physical_') else 'NEEDS_REVIEW'})
    return manifest, entries


def index(run, input_path):
    run, input_path = Path(run), Path(input_path).resolve()
    errors = core.verify(run)
    if errors:
        raise ValueError(f'run integrity failed: {errors}')
    input_sha = core.digest(input_path)
    try:
        manifest, entries = validate(run, input_path)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f'incomplete/invalid media contract: {exc}') from exc
    # Validate all files before allocating a revision; failed requests leave the run untouched.
    revision = core.revision(run, 'media')
    try:
        environment = core.snapshot()
        core.archive_sources(revision / 'source_snapshot', environment)
        core.write_json(revision / 'environment.json', environment)
        with input_path.open('rb') as src, (revision / 'input_manifest.json').open('xb') as dst:
            dst.write(src.read())
        if core.digest(revision / 'input_manifest.json') != input_sha:
            raise ValueError('media input changed during indexing')
        core.write_json(revision / 'sync_marks.json', {e['media_id']: e['synchronization'] for e in entries})
        frame_rows = []
        for e in entries:
            mapped = {r['frame_number']: r for r in e['synchronization']['mapped_frames']}
            for frame in e['indexed_frames']:
                result = mapped.get(frame['frame_number'], {})
                frame_rows.append({'media_id': e['media_id'], **frame, 'reference_ns': result.get('reference_ns'),
                                   'error_bound_ns': result.get('error_bound_ns'),
                                   'status': result.get('status', 'UNVERIFIED_NO_SYNC_MARKS')})
        core.write_csv(revision / 'frame_index.csv', frame_rows,
                       ['media_id', 'frame_number', 'media_ns', 'media_time_error_bound_ns', 'reference_ns', 'error_bound_ns', 'status'])
        columns = ['media_id', 'asset_id', 'media_kind', 'source_kind', 'path', 'sha256', 'captured_utc',
                   'capture_time_confidence', 'imported_utc', 'description', 'can_support', 'sync_status', 'review_status']
        core.write_csv(revision / 'media_index.csv', [{**{k: e.get(k) for k in columns if k in e},
                          'path': e['original']['path'], 'sha256': e['original']['sha256'],
                          'sync_status': e['synchronization']['status']} for e in entries], columns)
        gaps = [{'asset_id': e['asset_id'], 'media_id': e['media_id'], 'missing': [
                    *(['PHYSICAL_ORIGINAL'] if not e['media_kind'].startswith('physical_') else []),
                    *(['CAPTURE_TIME'] if e['captured_utc'] is None else []),
                    *(['SYNC_MARKS'] if e['synchronization']['mapping'] is None else ['MARKER_REVIEW']),
                    *(['PER_FRAME_TIMESTAMPS'] if KINDS[e['media_kind']] == 'V' and not e['frame_timestamp_count'] else []),
                    'HUMAN_CONTENT_REVIEW']} for e in entries]
        core.write_json(revision / 'quality.json', {'analysis_status': 'PARTIAL', 'entries': len(entries), 'gaps': gaps,
                         'physical_validation': 'NOT_RUN', 'field_release_authorized': False})
        for audience in ('paper', 'defense'):
            text = [f"# {manifest['experiment_id']} media | {manifest['source_kind']} / {manifest['processing_mode']}",
                    '', f"Run: {run.name}; session: {manifest['session_id']}; audience: {audience}.", '',
                    'Read-only index; NEEDS_REVIEW. No physical response, capture-time, navigation or strict synchronization claim is established.', '']
            for e in entries:
                text += [f"- {e['asset_id']} / {e['media_id']}: {e['media_kind']}; SHA-256 {e['original']['sha256']}; "
                         f"sync={e['synchronization']['status']}; capture={e['captured_utc'] or 'UNKNOWN'}. {e['description']}"]
            (revision / f'{audience}.md').write_text('\n'.join(text) + '\n', encoding='utf-8')
        # Recheck every referenced byte after processing; retain an ABORTED revision on a race/write failure.
        for e in entries:
            for ref in e['references']:
                reference(input_path.parent, ref)
        core.write_json(revision / 'media_manifest.json', {'schema_version': 1, 'created_utc': core.utc(),
                        'run_id': run.name, 'session_id': manifest['session_id'], 'experiment_id': manifest['experiment_id'],
                        'source_kind': manifest['source_kind'], 'input_sha256': input_sha,
                        'entries': entries, 'status': 'INDEXED_NEEDS_REVIEW', 'field_release_authorized': False})
        core.seal(run, revision)
    except Exception as exc:
        core.write_json(revision / 'aborted.json', {'status': 'ABORTED', 'error': str(exc), 'created_utc': core.utc()})
        raise
    return revision


def inventory(run):
    """Return actual latest indexed attachments; never count them as experiment trials."""
    paths = sorted((Path(run) / 'media').glob('r*/media_manifest.json'))
    if not paths:
        return None
    try:
        data = core.read_json(paths[-1])
        for key in ('run_id', 'session_id', 'source_kind', 'status', 'entries'):
            data[key]
        for entry in data['entries']:
            for key in ('media_id', 'asset_id', 'media_kind', 'source_kind', 'review_status', 'planned_physical_asset_status'):
                entry[key]
        return data
    except (OSError, ValueError, KeyError, TypeError):
        # verify() reports corruption; the ledger must not invent a replacement or crash first.
        return None


def verify(run):
    errors = []
    initial = core.read_json(Path(run) / 'manifest.initial.yaml')
    assets = {a['id'] for a in core.experiment(initial['experiment_id'])['assets'] if a['kind'] in 'PV'}
    for directory in (Path(run) / 'media').glob('r*'):
        if directory.is_dir() and not (directory / 'media_manifest.json').is_file() and not (directory / 'aborted.json').is_file():
            errors.append(f'incomplete media revision: {directory.name}')
    for path in (Path(run) / 'media').glob('r*/*'):
        if path.name == 'aborted.json':
            errors.append(f'aborted media revision: {path.parent.name}')
        if path.name != 'media_manifest.json':
            continue
        try:
            data = core.read_json(path)
            references = [(entry['asset_id'], ref) for entry in data['entries'] for ref in entry['references']]
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f'invalid media manifest: {path}: {exc}')
            continue
        if data.get('run_id') != Path(run).name or data.get('session_id') != initial['session_id'] or data.get('source_kind') != initial['source_kind']:
            errors.append(f'media run/session/source mismatch: {path}')
        if not (path.parent / 'checksums.sha256').is_file():
            errors.append(f'unsealed media revision: {path.parent.name}')
        for aid, ref in references:
            if aid not in assets:
                errors.append(f'orphan media asset: {aid}')
            try:
                reference(path.parent, ref)
            except (OSError, ValueError, TypeError, KeyError) as exc:
                errors.append(str(exc))
    return errors
