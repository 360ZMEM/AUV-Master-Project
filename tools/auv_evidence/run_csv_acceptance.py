#!/usr/bin/env python3
"""Actual CSV CLI workflow from frozen synthetic health raw; no device I/O."""
from __future__ import annotations

import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core, pipeline

EPOCH = 1_800_000_000_000_000_001


def main():
    out = core.data_root()/'csv_acceptance'/core.uid('csv-offline')
    out.mkdir(parents=True)
    env = core.snapshot()
    core.write_json(out/'environment.json', env)
    core.archive_sources(out/'source_snapshot', env)
    commands, run_ids, checks = [], [], []
    cli = [sys.executable, 'tools/auv_evidence/ae.py']

    def execute(argv, expected=0):
        start = time.monotonic()
        p = subprocess.run(argv, cwd=core.ROOT,
                           env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', MPLBACKEND='Agg'),
                           text=True, capture_output=True)
        n = len(commands)
        (out/f'{n:03d}.stdout.log').write_text(p.stdout)
        (out/f'{n:03d}.stderr.log').write_text(p.stderr)
        item = {'argv': argv, 'created_utc': core.utc(), 'duration_s': time.monotonic()-start,
                'exit_code': p.returncode, 'expected_exit': expected, 'passed': p.returncode == expected}
        commands.append(item)
        with (out/'commands.jsonl').open('a') as stream:
            stream.write(json.dumps(item)+'\n')
        print(json.dumps({'step': n, **item}), flush=True)
        if not item['passed']:
            core.write_json(out/'acceptance.json', {'status': 'FAIL', 'commands': commands,
                            'run_ids': run_ids, 'scope': 'CSV acceptance interrupted by an unexpected command result',
                            'failed_step': n, 'independent_trials_added': 0,
                            'physical_validation': 'NOT_RUN', 'field_release_authorized': False})
            core.seal(out, out)
            raise RuntimeError(f'command {n} failed: {p.stderr[-2000:]}')
        return json.loads(p.stdout) if argv[:2] == cli and p.returncode == 0 else p

    origins = [r for r in pipeline.runs() if r.name.startswith('AE-S1-04__')
               and core.read_json(r/'manifest.initial.yaml')['run_mode'] == 'fixture'
               and core.read_json(r/'config_snapshot/config.json').get('scenario') == 'default'
               and (r/'manifest.final.yaml').is_file()
               and core.read_json(r/'manifest.final.yaml')['status'] == 'COMPLETE']
    if not origins:
        raise ValueError('Run run_health_acceptance.py first: a frozen default SYNTHETIC health fixture is required')
    origin = origins[-1]
    if core.verify(origin):
        raise ValueError('origin evidence integrity failure')
    manifest = core.read_json(origin/'manifest.initial.yaml')
    original = core.read_records(origin/'raw/records.jsonl')
    if len(original) != 4:
        raise ValueError('expected four-point analytical origin')
    protected = {str(p): core.digest(p) for p in origin.rglob('*') if p.is_file()}
    profile = core.CONFIG/'profiles/csv_health_fixture.yaml'
    inputs = out/'inputs'
    inputs.mkdir()
    witness = inputs/'generator.json'
    core.write_json(witness, {'source_kind': 'SYNTHETIC', 'original_run_id': origin.name,
                    'canonical_session': manifest['session_id'], 'generator_sha256': core.digest(Path(__file__)),
                    'clock_policy': 'arbitrary exact epoch + fixture relative t_ns; RELATIVE_COORDINATE only',
                    'purpose': 'instrument-format CSV export of an existing analytical fixture; no new physical/independent trial'})
    source_hashes = {}
    for case in ('bad_numeric', 'time_reset', 'syntax_error', 'missing_temperature', 'default'):
        stream = io.StringIO(newline='')
        writer = csv.writer(stream, lineterminator='\r\n')
        writer.writerow(['sample_ns', 'voltage_mV', 'current_mA', 'temperature_mC', 'load', 'note'])
        for i, row in enumerate(original):
            stamp = EPOCH + int(row['t_ns'])
            if case == 'time_reset' and i == 2:
                stamp = EPOCH
            voltage = 'bad' if case == 'bad_numeric' and i == 0 else row['voltage_native']
            temp = '' if case == 'missing_temperature' else row['temperature_native']
            writer.writerow([str(stamp), voltage, row['current_native'], temp,
                             'on' if row['load_active'] else 'off', '合成\n双行见证' if i == 1 else 'synthetic'])
        source = inputs/(case+'.csv')
        source.write_bytes(b'\xef\xbb\xbf'+stream.getvalue().encode('utf-8')+
                           (b'"unterminated,tail' if case == 'syntax_error' else b''))
        source_hashes[str(source)] = core.digest(source)
        proof = inputs/(case+'.provenance.json')
        core.write_json(proof, {'source_kind': 'SYNTHETIC', 'original_run_id': origin.name,
                        'session_id': manifest['session_id'], 'source_hashes': {str(source): core.digest(source)},
                        'origin_evidence': [{'path': str(p), 'sha256': core.digest(p)} for p in
                                            (origin/'manifest.final.yaml', origin/'raw/records.jsonl', witness)]})
        args = cli+['import', '--id', 'AE-S1-04', '--format', 'csv', '--source', str(source),
                    '--profile', str(profile), '--provenance', str(proof), '--mode', 'offline']
        if case == 'syntax_error':
            before = set(pipeline.runs())
            execute(args, expected=2)
            added = set(pipeline.runs())-before
            if len(added) != 1:
                raise AssertionError('one preserved ABORTED run required')
            run = added.pop()
            run_ids.append(run.name)
            raw = core.read_records(run/'raw/records.jsonl')
            checks.append({'case': case, 'run_id': run.name,
                           'passed': core.read_json(run/'manifest.final.yaml')['status'] == 'ABORTED'
                           and len(raw) == 5 and raw[-1]['csv_issues'][0]['reason'] == 'CSV_SYNTAX_ERROR'
                           and core.digest(run/'raw/source.original.csv') == core.digest(source)
                           and not core.verify(run)})
            continue
        rid = execute(args)['run_id']
        run_ids.append(rid)
        run = core.find_run(rid)
        if case == 'default':
            execute(cli+['run', '--run', rid])
        else:
            execute(cli+['analyze', '--run', rid])
            execute(cli+['plot', '--run', rid, '--figure', 'AE-S1-04-F02'],
                    expected=2 if case in {'bad_numeric', 'time_reset'} else 0)
            execute(cli+['report', '--run', rid, '--audience', 'both'])
        analysis = core.latest(run, 'derived', 'analysis_manifest.json')
        quality = core.read_json(analysis/'quality.json')
        metrics = core.read_json(analysis/'metrics.json')
        report = core.latest(run, 'reports', 'report_manifest.json')
        raw = core.read_records(run/'raw/records.jsonl')
        passed = (len(raw) == 4 and raw[0]['native_time_ns'] == str(EPOCH)
                  and all(r['receive_monotonic_ns'] is None and r['receive_utc_ns'] is None
                          and r['source_stamp_ns'] is None for r in raw)
                  and core.read_json(run/'manifest.initial.yaml')['session_id'] == manifest['session_id']
                  and not core.verify(run))
        item = {'case': case, 'run_id': rid, 'quality': quality['status']}
        if case in {'bad_numeric', 'time_reset'}:
            passed &= quality['status'] == 'FAIL' and not metrics
            passed &= core.read_json(report/'claim_links.json')['status'] == 'NOT_EVALUABLE'
            passed &= 'Analysis status: **FAIL**' in (report/'paper.md').read_text()
        else:
            energy = metrics['AE-S1-04-M03']['value']
            rise = metrics['AE-S1-04-M05']['value']
            item.update(signed_energy_Wh=energy, temperature_rise_degC=rise)
            passed &= quality['status'] == 'PASS' and abs(energy-294/3600) < 1e-12
            passed &= rise is None if case == 'missing_temperature' else rise == 3
            passed &= metrics['AE-S1-04-M07']['value'] is None
        item['passed'] = bool(passed)
        checks.append(item)
    historical = []
    for relative in ('.auv_data/bags/20260917_171838/pvs_control_trace.csv',
                     '.auv_data/defense_assurance/20260923_181425/fwhm_analysis/fwhm_live_samples.csv'):
        source = core.ROOT/relative
        if not source.is_file():
            historical.append({'source': relative, 'status': 'NOT_RUN', 'reason': 'local optional historical source absent'})
            continue
        source_hashes[str(source)] = core.digest(source)
        result = execute(cli+['inspect-csv', '--source', str(source)])
        inv = core.read_json(Path(result['output'])/'inventory.json')
        historical.append({'source': relative, 'inventory': result['output'], 'rows': inv['rows'],
                           'status': inv['status'], 'source_kind': inv['source_kind']})
        checks.append({'case': 'historical_inspection', 'source': relative,
                       'passed': inv['rows'] > 0 and inv['status'] == 'PASS' and inv['source_kind'] == 'UNVERIFIED'})
    core.write_json(out/'historical_inspections.json', historical)
    preservation = {p: core.digest(p) == h for p, h in {**protected, **source_hashes}.items()}
    core.write_json(out/'preservation.json', preservation)
    core.write_json(out/'assertions.json', checks)
    execute([sys.executable, '-m', 'pytest', '-q', 'tools/auv_evidence/tests/test_csv_input.py',
             'tools/auv_evidence/tests/test_health.py', 'tools/auv_evidence/tests/test_clocks.py',
             'tools/auv_evidence/tests/test_contract_edges.py', 'tools/auv_evidence/tests/test_offline.py',
             'tools/auv_evidence/tests/test_ledger.py', '--junitxml='+str(out/'pytest.xml')])
    execute(cli+['audit', '--id', core.PROJECT])
    status = 'PASS' if all(c['passed'] for c in commands+checks) and all(preservation.values()) else 'FAIL'
    core.write_json(out/'acceptance.json', {'status': status, 'commands': commands, 'run_ids': run_ids,
                    'scope': 'explicit CSV mapping of an existing synthetic health fixture; five variants, historical structure-only inspection, targeted regressions',
                    'origin_run_id': origin.name, 'independent_trials_added': 0, 'source_kind': 'SYNTHETIC',
                    'physical_validation': 'NOT_RUN', 'field_release_authorized': False})
    core.seal(out, out)
    print(json.dumps({'output': str(out), 'status': status}))
    return 0 if status == 'PASS' else 2


if __name__ == '__main__':
    raise SystemExit(main())
