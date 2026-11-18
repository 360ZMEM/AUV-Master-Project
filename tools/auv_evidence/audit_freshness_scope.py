#!/usr/bin/env python3
"""Hash/excerpt current source and exercise selected pure helpers without ROS.

This is a bounded source audit, not a BridgeNode/ROS/control-chain test.
"""
from __future__ import annotations

import ast
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core


def main():
    core.offline_guard()
    from tools.auv_evidence.safety import AutonomyGuard
    from common import protocol
    import numpy as np
    out = core.data_root() / 'freshness_scope' / core.uid('scope')
    bridge = core.ROOT / 'brain_linux/src/auv_bridge/auv_bridge/bridge_node.py'
    localization = core.ROOT / 'brain_linux/src/auv_localization/auv_localization/auv_localization_node.py'
    selections = {
        bridge: ['protocol_imu_packet_time_check', 'protocol_imu_stamp_fresh', '_current_telemetry_status',
                 'handle_protocol_telemetry', '_on_sensor_status', '_publish_protocol_imu'],
        localization: ['imu_anchor_fresh', '_on_timer', '_build_sensor_status']}
    executable = {'protocol_imu_packet_time_check', 'protocol_imu_stamp_fresh', '_current_telemetry_status', 'imu_anchor_fresh'}
    scope = {'math': math, 'np': np, 'Any': object,
             **{key: getattr(protocol, key) for key in ('KEY_TOTAL_VOLTAGE_V', 'KEY_TELEMETRY_FRESHNESS_MS')}}
    excerpts = []
    for path, names in selections.items():
        text = path.read_text(); tree = ast.parse(text)
        for name in names:
            nodes = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
            if len(nodes) != 1:
                raise ValueError(f'helper no longer resolves uniquely: {name}')
            node = nodes[0]
            excerpts.append({'path': str(path.relative_to(core.ROOT)), 'sha256': core.digest(path),
                             'symbol': name, 'start_line': node.lineno, 'end_line': node.end_lineno,
                             'source': '\n'.join(text.splitlines()[node.lineno - 1:node.end_lineno])})
            if name in executable:
                # Only these four pure function bodies, no module imports/node/timers/publishers.
                module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0), node], type_ignores=[])
                exec(compile(ast.fix_missing_locations(module), str(path), 'exec'), scope)
        destination = out / 'source_snapshot' / path.relative_to(core.ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open('xb') as stream:
            stream.write(path.read_bytes())
    cases = []

    def check(name, actual, expected):
        cases.append({'name': name, 'actual': actual, 'expected': expected, 'passed': actual == expected})

    packet = scope['protocol_imu_packet_time_check']
    check('repeated_PC104_packet', packet(pc104_time_valid=True, pc104_uptime_ms=1000, last_accepted_uptime_ms=1000),
          (False, 'pc104_packet_time_repeated'))
    check('regressed_PC104_packet', packet(pc104_time_valid=True, pc104_uptime_ms=900, last_accepted_uptime_ms=1000),
          (False, 'pc104_packet_time_regressed'))
    check('advancing_packet_is_not_sensor_native_acquisition_proof', packet(pc104_time_valid=True, pc104_uptime_ms=1010, last_accepted_uptime_ms=1000),
          (True, 'pc104_packet_time_advanced'))
    check('old_packet_stamp', scope['protocol_imu_stamp_fresh'](now_ros_s=10., stamp_s=9., maximum_age_s=.75), False)
    check('old_IMU_anchor_enabled', scope['imu_anchor_fresh'](now_wall_s=10., last_rx_wall_s=10., now_ros_s=20., last_stamp_s=18., maximum_age_s=.75), False)
    check('old_IMU_anchor_legacy_disabled', scope['imu_anchor_fresh'](now_wall_s=10., last_rx_wall_s=None, now_ros_s=20., last_stamp_s=18., maximum_age_s=0.), True)
    voltage, freshness = protocol.KEY_TOTAL_VOLTAGE_V, protocol.KEY_TELEMETRY_FRESHNESS_MS
    dummy = SimpleNamespace(latest_protocol_telemetry_ts=10., latest_bridge_telemetry_payload={voltage: 50.}, latest_pc104_fault_flags={})
    telemetry = scope['_current_telemetry_status'](dummy, now=10.)
    check('fresh_receipt_age_ms', telemetry[freshness], 0.)
    guard = AutonomyGuard()
    decision = guard.request_activation(sensor_status={protocol.KEY_CONFIDENCE: 1., protocol.KEY_LEAK_LEVEL: 0}, telemetry_status=telemetry)
    check('pure_guard_healthy_receipt_only_fixture', decision.autonomy_allowed, True)
    config_hits = []
    for folder in ('config', 'brain_linux/config'):
        for path in sorted((core.ROOT / folder).rglob('*.yaml')):
            hits = [{'line': n, 'text': line.strip()} for n, line in enumerate(path.read_text().splitlines(), 1)
                    if 'require_packet_time_for_imu' in line or 'navigation_imu_max_age_s' in line or 'max_packet_time_age_s' in line]
            if hits:
                config_hits.append({'path': str(path.relative_to(core.ROOT)), 'sha256': core.digest(path), 'lines': hits})
    result = {'status': 'PASS' if all(case['passed'] for case in cases) else 'FAIL', 'created_utc': core.utc(),
              'gap_id': 'AE-S3-02-G003', 'gap_status': 'OPEN', 'scope': 'source excerpts + four pure function bodies + pure guard only',
              'cases': cases, 'config_search_scope': ['config/**/*.yaml', 'brain_linux/config/**/*.yaml'], 'config_hits': config_hits,
              'effective_runtime_configuration': 'UNVERIFIED', 'ros_integration': 'NOT_RUN', 'physical_validation': 'NOT_RUN',
              'findings': ['Guard telemetry freshness comes from receipt time, not source sensor stamp.',
                           'Protocol IMU packet-time/age gate is optional and suppresses IMU publication; it does not prove sensor-native acquisition.',
                           'Localization IMU anchor gate is optional and suppresses filtered navigation/status publication when enabled.',
                           'Bridge caches confidence/leak fields from SensorStatus; end-to-end stale-state/command revocation needs separate integration evidence.'],
              'next_step': 'Inspect effective approved profile and nav/MPC/arbiter time gates, then isolated offline integration; no production policy change',
              'field_release_authorized': False}
    core.write_json(out / 'source_excerpts.json', excerpts)
    core.write_json(out / 'result.json', result)
    environment = core.snapshot()
    core.write_json(out / 'environment.json', environment)
    core.archive_sources(out / 'source_snapshot/tooling', environment)
    core.seal(out, out)
    print(json.dumps({'output': str(out), 'status': result['status'], 'cases': len(cases), 'gap_status': 'OPEN'}))
    return 0 if result['status'] == 'PASS' else 2


if __name__ == '__main__':
    raise SystemExit(main())
