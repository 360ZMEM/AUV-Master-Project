#!/usr/bin/env python3
"""Actual ffmpeg synthetic CFR/VFR -> offline ffprobe -> media index -> audit."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core, pipeline


def main():
    out = core.data_root() / 'video_acceptance' / core.uid('video-offline')
    out.mkdir(parents=True)
    environment = core.snapshot()
    core.write_json(out / 'environment.json', environment)
    core.archive_sources(out / 'source_snapshot', environment)
    commands, sources, assertions = [], [], []
    cli = [sys.executable, 'tools/auv_evidence/ae.py']

    def execute(argv, expected=0):
        start = time.monotonic()
        p = subprocess.run(argv, cwd=core.ROOT,
                           env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', MPLBACKEND='Agg'),
                           text=True, capture_output=True)
        i = len(commands)
        (out / f'{i:03d}.stdout.log').write_text(p.stdout)
        (out / f'{i:03d}.stderr.log').write_text(p.stderr)
        item = {'argv': argv, 'created_utc': core.utc(), 'duration_s': time.monotonic()-start,
                'exit_code': p.returncode, 'expected_exit_code': expected, 'passed': p.returncode == expected,
                'stdout': f'{i:03d}.stdout.log', 'stderr': f'{i:03d}.stderr.log'}
        commands.append(item)
        with (out / 'commands.jsonl').open('a') as stream:
            stream.write(json.dumps(item)+'\n')
        print(json.dumps({'step': i, 'exit_code': p.returncode, 'command': argv[1:]}), flush=True)
        if p.returncode != expected:
            print(p.stderr[-1500:], flush=True)
        return p

    ffmpeg = shutil.which('ffmpeg')
    if ffmpeg is None or shutil.which('ffprobe') is None:
        core.write_json(out/'acceptance.json', {'status':'BLOCKED_TOOL', 'commands':[], 'run_ids':[],
                                               'reason':'ffmpeg/ffprobe not installed; no implicit installation'})
        print(out);return 2
    for name, expected in (('cfr', [0, 200000000, 400000000, 600000000, 800000000]),
                           ('vfr', [0, 200000000, 600000000, 800000000])):
        source = out / f'SYNTHETIC_{name}_bframes.mp4'
        generator = [ffmpeg, '-nostdin', '-hide_banner', '-v', 'error', '-f', 'lavfi',
                     '-i', 'testsrc=size=64x48:rate=5:duration=1']
        if name == 'vfr':
            generator += ['-vf', r'select=not(eq(n\,2))', '-vsync', 'vfr']
        generator += ['-c:v', 'mpeg4', '-bf', '2', '-q:v', '4', '-threads', '1', str(source)]
        if execute(generator).returncode:
            continue
        p = execute(cli + ['probe-video', '--source', str(source)])
        if p.returncode:
            continue
        dest = Path(json.loads(p.stdout)['output'])
        rows = core.read_records(dest / 'frame_pts.jsonl')
        native = core.read_json(dest / 'frames.stdout.json')['frames']
        check = {'dataset': name, 'expected_media_ns': list(map(str,expected)),
                 'actual_media_ns': [r['media_ns'] for r in rows],
                 'has_B_frame': any(r.get('pict_type')=='B' for r in native),
                 'source_sha256': core.digest(source)}
        check['passed'] = check['expected_media_ns']==check['actual_media_ns'] and check['has_B_frame']
        assertions.append(check)
        sources.append({'name':name, 'source':source, 'probe':dest})
    core.write_json(out / 'pts_assertions.json', assertions)
    origin = out / 'synthetic_origin.json'
    core.write_json(origin, {'source_kind':'SYNTHETIC', 'created_utc':core.utc(),
                            'generation':'ffmpeg lavfi numerical test pattern, CFR/VFR selection; commands.jsonl',
                            'limits':'not camera footage, actuator mapping or synchronized physical response'})
    run_ids = []
    candidates = [r for r in pipeline.runs() if r.name.startswith('AE-S1-01__') and
                  core.read_json(r/'manifest.initial.yaml')['source_kind']=='SYNTHETIC' and
                  core.read_json(r/'manifest.final.yaml')['status']=='COMPLETE']
    if sources and candidates:
        run = candidates[-1]
        run_ids.append(run.name)
        initial = core.read_json(run/'manifest.initial.yaml')
        media_spec = {'schema_version':1, 'run_id':run.name, 'session_id':initial['session_id'], 'entries':[]}
        for data in sources:
            media_spec['entries'].append({'media_id':f"synthetic-{data['name']}-test-pattern", 'asset_id':'AE-S1-01-V01',
                'media_kind':'layout_fixture_video', 'source_kind':'SYNTHETIC',
                'original':{'path':str(data['source']), 'sha256':core.digest(data['source'])},
                'video_probe':{'path':str(data['probe']/'probe_manifest.json'), 'sha256':core.digest(data['probe']/'probe_manifest.json')},
                'origin_evidence':[{'path':str(origin), 'sha256':core.digest(origin)}],
                'captured_utc':None, 'capture_time_confidence':'UNVERIFIED',
                'description':f"Generated {data['name']} numerical video pattern; no actuator/scene footage",
                'can_support':'Decode and native PTS software contract only; no same-event motion or capture synchronization'})
        spec = out / 'media.input.json';core.write_json(spec, media_spec)
        before = {str(p.relative_to(run)):core.digest(p) for p in run.rglob('*') if p.is_file() and
                  (p.relative_to(run).parts[0] in {'raw','config_snapshot'} or p.name.startswith('manifest.'))}
        execute(cli + ['index-media','--run',run.name,'--manifest',str(spec)])
        core.write_json(out/'preservation.json', {'status':'PASS' if all(core.digest(run/k)==v for k,v in before.items()) else 'FAIL',
                        'frozen_files_checked':len(before), 'independent_new_trials':0})
    corrupt = out/'SYNTHETIC_invalid.mp4';corrupt.write_bytes(b'\x00\x00\x00\x18ftypisom'+bytes(32))
    execute(cli + ['probe-video','--source',str(corrupt)], expected=2)
    # A playlist is a regular file but an explicitly excluded demuxer/protocol source.
    playlist = out/'SYNTHETIC_denied_playlist.m3u8'
    playlist.write_text('#EXTM3U\n#EXT-X-TARGETDURATION:1\n#EXTINF:1,\nhttp://127.0.0.1:9/denied.ts\n#EXT-X-ENDLIST\n')
    execute(cli + ['probe-video','--source',str(playlist)], expected=2)
    execute([sys.executable,'-m','pytest','-q','tools/auv_evidence/tests/test_video.py',
             'tools/auv_evidence/tests/test_media.py','tools/auv_evidence/tests/test_ledger.py',
             'tools/auv_evidence/tests/test_offline.py','--junitxml='+str(out/'pytest.xml')])
    execute(cli + ['audit','--id',core.PROJECT])
    preview = None
    if run_ids and len(assertions)==2 and all(a['passed'] for a in assertions):
        from tools.auv_evidence.video import render_acceptance_preview
        preview = str(render_acceptance_preview(out))
    status = 'PASS' if len(assertions)==2 and all(a['passed'] for a in assertions) and all(c['passed'] for c in commands) and run_ids else 'FAIL'
    core.write_json(out/'acceptance.json', {'status':status,'commands':commands,'run_ids':run_ids,
        'scope':'actual ffprobe CFR/VFR B-frame decode, native PTS, synthetic media attachment and targeted offline regression',
        'preview':preview,
        'data_source':'SYNTHETIC; standalone probe remains UNVERIFIED until indexed provenance',
        'field_release_authorized':False})
    core.seal(out,out)
    print(json.dumps({'output':str(out),'status':status}))
    return 0 if status=='PASS' else 2


if __name__=='__main__':
    raise SystemExit(main())
