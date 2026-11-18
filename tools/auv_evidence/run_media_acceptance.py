#!/usr/bin/env python3
"""Reproduce media indexing with an explicit synthetic table preview, no photos."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import time
import textwrap

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core, pipeline


def render_preview(table, image):
    """Render selected semantic inventory columns, preserving the full CSV separately."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = core.read_records(table)
    columns = ['feature', 'attribution', 'evidence_path', 'confirmed']
    widths = [22, 28, 49, 8]
    cells = [['\n'.join(textwrap.wrap(r.get(k, '') or '(not recorded)', width=width))
              for k, width in zip(columns, widths)] for r in rows]
    fig, ax = plt.subplots(figsize=(13, 4.5))
    ax.axis('off')
    ax.set_title('SYNTHETIC / TABLE PREVIEW\nAE-S0-01 software inventory; NOT a physical photograph', pad=18)
    drawing = ax.table(cellText=cells, colLabels=columns, loc='center',
                       colWidths=[.20, .25, .45, .10], bbox=[0, .05, 1, .85])
    drawing.auto_set_font_size(False); drawing.set_fontsize(10)
    fig.tight_layout(); fig.savefig(image, dpi=140); plt.close(fig)
    return columns


def main():
    out = core.data_root() / 'media_acceptance' / core.uid('media-offline')
    out.mkdir(parents=True)
    environment = core.snapshot()
    core.write_json(out / 'environment.json', environment)
    core.archive_sources(out / 'source_snapshot', environment)
    commands = []
    cli = [sys.executable, 'tools/auv_evidence/ae.py']

    def execute(argv, expected=0):
        start = time.monotonic()
        p = subprocess.run(argv, cwd=core.ROOT,
                           env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', MPLBACKEND='Agg'),
                           text=True, capture_output=True)
        number = len(commands)
        (out / f'{number:03d}.stdout.log').write_text(p.stdout)
        (out / f'{number:03d}.stderr.log').write_text(p.stderr)
        item = {'argv': argv, 'cwd': str(core.ROOT), 'created_utc': core.utc(),
                'duration_s': time.monotonic() - start, 'exit_code': p.returncode,
                'expected_exit_code': expected, 'passed': p.returncode == expected,
                'stdout': f'{number:03d}.stdout.log', 'stderr': f'{number:03d}.stderr.log'}
        commands.append(item)
        with (out / 'commands.jsonl').open('a') as stream:
            stream.write(json.dumps(item) + '\n')
        print(json.dumps({'step': number, 'exit_code': p.returncode, 'command': argv[1:]}), flush=True)
        if p.returncode != expected:
            print(p.stderr[-1800:], flush=True)
        return p

    # Reuse a COMPLETE synthetic run, never create another purported independent trial.
    candidates = [r for r in pipeline.runs() if r.name.startswith('AE-S0-01__') and
                  core.read_json(r / 'manifest.final.yaml')['status'] == 'COMPLETE' and
                  core.read_json(r / 'manifest.initial.yaml')['source_kind'] == 'SYNTHETIC']
    if not candidates:
        created = execute(cli + ['fixture', '--id', 'AE-S0-01'])
        run = core.find_run(json.loads(created.stdout)['run_id'])
        execute(cli + ['run', '--run', run.name])
    else:
        run = candidates[-1]
    manifest = core.read_json(run / 'manifest.initial.yaml')
    derived = core.latest(run, 'derived', 'analysis_manifest.json')
    table = derived / 'AE-S0-01-T01.csv'
    # Render a scientific table preview, explicitly labelled SYNTHETIC, not a scene/photo.
    image = out / 'synthetic_inventory_preview.png'
    columns = render_preview(table, image)
    core.write_json(out / 'preview_source.json', {'source_table': str(table), 'sha256': core.digest(table),
                    'run_id': run.name, 'source_kind': 'SYNTHETIC', 'columns': columns,
                    'limits': 'Table preview only; no original physical media available'})
    input_path = out / 'media.input.json'
    core.write_json(input_path, {'schema_version': 1, 'run_id': run.name, 'session_id': manifest['session_id'],
        'entries': [{'media_id': 'synthetic-inventory-table', 'asset_id': 'AE-S0-01-P01',
            'media_kind': 'layout_fixture_image', 'source_kind': 'SYNTHETIC',
            'original': {'path': str(image), 'sha256': core.digest(image)},
            'origin_evidence': [{'path': str(out / 'preview_source.json'), 'sha256': core.digest(out / 'preview_source.json')},
                                {'path': str(table), 'sha256': core.digest(table)}],
            'captured_utc': None, 'capture_time_confidence': 'UNVERIFIED',
            'description': 'Generated inventory table preview; not a camera photo or original equipment record',
            'can_support': 'Media index/hash/layout contract only; planned physical photo remains BLOCKED_DATA'}]})
    before = {str(p.relative_to(run)): core.digest(p) for p in run.rglob('*') if p.is_file() and
              (p.relative_to(run).parts[0] in {'raw', 'config_snapshot'} or p.name.startswith('manifest.'))}
    indexed = execute(cli + ['index-media', '--run', run.name, '--manifest', str(input_path)])
    dest = Path(json.loads(indexed.stdout)['output']) if indexed.returncode == 0 else None
    preservation = {'status': 'PASS' if all(core.digest(run / name) == sha for name, sha in before.items()) else 'FAIL',
                    'frozen_files_checked': len(before), 'independent_new_trials': 0, 'original_physical_media': 'NOT_AVAILABLE'}
    core.write_json(out / 'preservation.json', preservation)
    execute([sys.executable, '-m', 'pytest', '-q', 'tools/auv_evidence/tests', 'tests/test_protocol_contract.py',
             'brain_linux/src/auv_bridge/test/test_arbiter.py', '--junitxml=' + str(out / 'pytest.xml')])
    execute(cli + ['audit', '--id', core.PROJECT])
    execute(cli + ['collect', '--id', 'AE-S3-04', '--live-passive'], expected=2)
    result = {'status': 'PASS' if all(c['passed'] for c in commands) and preservation['status'] == 'PASS' else 'FAIL',
              'commands': commands, 'run_ids': [run.name], 'media_revision': str(dest) if dest else None,
              'scope': 'synthetic media index + offline regression; physical media and video decode NOT_RUN',
              'field_release_authorized': False}
    core.write_json(out / 'acceptance.json', result)
    core.seal(out, out)
    print(json.dumps({'output': str(out), 'status': result['status']}))
    return 0 if result['status'] == 'PASS' else 2


if __name__ == '__main__':
    raise SystemExit(main())
