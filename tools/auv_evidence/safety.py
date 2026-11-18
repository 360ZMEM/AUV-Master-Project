"""Deterministic file-only harness around the existing production pure cores.

Bridge LOST/guard-degraded routing is represented explicitly; no BridgeNode is
constructed and nothing is sent. The harness is not a ROS executor test.
"""
from __future__ import annotations

import sys

from .core import ROOT

sys.path.insert(0, str(ROOT / "brain_linux/src/auv_bridge"))
from auv_bridge.arbiter import CommandArbiter
from auv_bridge.autonomy_guard import AutonomyGuard
from common.enums import ArbiterMode, ControlModeByte, DenyReason, WorkInstruction
from common.protocol import (KEY_CONTROL_MODE_BYTE, KEY_WORK_INSTRUCTION, KEY_THRUST,
                             KEY_CONFIDENCE, KEY_LEAK_LEVEL, KEY_TOTAL_VOLTAGE_V,
                             KEY_TELEMETRY_FRESHNESS_MS)

SCENARIOS = ("default", "stale_then_recover", "frozen_source_live_packets",
             "disconnect", "reordered_duplicate", "solver_timeout", "no_packets")
CONFIG = {"sample_rate_hz": 100, "mpc_timeout_s": 0.5, "pc_soft_warning_s": 1.0,
          "pc_timeout_s": 1.5, "max_uplink_age_ms": 200.0,
          "min_total_voltage_v": 47.0, "min_confidence": 0.5,
          "scope": "fixture parameters matching pure-core defaults, NOT field acceptance"}


def pc(mode=ControlModeByte.JETSON_PROTOCOL, work=WorkInstruction.NONE):
    return {KEY_CONTROL_MODE_BYTE: int(mode), KEY_WORK_INSTRUCTION: int(work), KEY_THRUST: 0.0,
            "right": 0.0, "left": 0.0, "top": 0.0, "bottom": 0.0}


def fixture(scenario="stale_then_recover", seed=42):
    if scenario not in SCENARIOS:
        raise ValueError(f"unsupported safety scenario {scenario}")
    scenario = "stale_then_recover" if scenario == "default" else scenario
    a = CommandArbiter(mpc_timeout_s=CONFIG["mpc_timeout_s"], pc_timeout_s=CONFIG["pc_timeout_s"],
                       pc_soft_warning_s=CONFIG["pc_soft_warning_s"])
    guard = AutonomyGuard(max_uplink_age_ms=CONFIG["max_uplink_age_ms"])
    sensor = {KEY_LEAK_LEVEL: 0, KEY_CONFIDENCE: 1.0}
    rows, events = [], []
    last_source = last_receive = last_mpc = 0
    sequence = 0
    lost = False
    for tick in range(321):
        t_ns = tick * 10_000_000
        t = 100.0 + tick / 100
        fault = 100 <= tick < 270
        fresh = not fault
        packet = fresh or scenario in {"frozen_source_live_packets", "reordered_duplicate", "solver_timeout", "disconnect"}
        if scenario == "no_packets":
            packet = False
        if packet:
            last_receive = t_ns
            if fresh or scenario in {"solver_timeout", "disconnect"}:
                last_source = t_ns
                sequence += 1
        if scenario == "reordered_duplicate" and fault:
            source = max(0, last_source - (20_000_000 if tick % 2 else 0))
        else:
            source = last_source
        telemetry = {KEY_TOTAL_VOLTAGE_V: 50.0,
                     KEY_TELEMETRY_FRESHNESS_MS: (t_ns - last_receive) / 1e6 if scenario != "no_packets" else 1e9}
        if tick == 0 and scenario != "no_packets":
            guard.request_activation(sensor_status=sensor, telemetry_status=telemetry)
            a.update_pc_raw_command(pc(), now=t)
        if tick == 100:
            events.append({"event": "fault_start", "t_ns": str(t_ns), "condition": scenario})
        if tick == 270:
            events.append({"event": "fresh_data_recovered", "t_ns": str(t_ns), "condition": scenario})
        if tick == 290 and scenario != "no_packets":
            # A recorded fixture event; never an actual device authorization.
            guard.clear_manual_override()
            g = guard.request_activation(sensor_status=sensor, telemetry_status=telemetry)
            if g.autonomy_allowed:
                a.update_pc_raw_command(pc(), now=t)
            events.append({"event": "fixture_explicit_reauthorization", "t_ns": str(t_ns)})
        g = guard.refresh(sensor_status=sensor, telemetry_status=telemetry)
        if scenario != "no_packets" and not (scenario == "disconnect" and tick >= 100 and tick < 290):
            if a.active_mode == ArbiterMode.AUTONOMOUS:
                a.update_pc_raw_command(pc(), now=t)
        if g.autonomy_allowed and not (scenario == "solver_timeout" and fault):
            a.update_mpc_command({"thrust_percent": 25.0, "right_fin_deg": 0.0,
                                  "left_fin_deg": 0.0, "top_fin_deg": 0.0, "bottom_fin_deg": 0.0,
                                  "valid": True, "healthy": True}, now=t)
            last_mpc = t_ns
        link = a.check_pc_link_health(now=t)
        if link == "LOST":
            g = guard.lock(deny_reason=DenyReason.MANUAL_OVERRIDE)
            a.force_remote(pc(ControlModeByte.REMOTE_CONTROL, WorkInstruction.TASK_CANCEL),
                           now=t, refresh_pc_timestamp=False)
            lost = True
        elif not g.autonomy_allowed and a.active_mode == ArbiterMode.AUTONOMOUS:
            a.force_remote(pc(ControlModeByte.REMOTE_CONTROL), now=t, refresh_pc_timestamp=False)
        d = a.decide(now=t)
        receive_age = (t_ns - last_receive) / 1e6 if scenario != "no_packets" else None
        sample_age = (t_ns - source) / 1e6 if scenario != "no_packets" else None
        detector = (not g.autonomy_allowed or link == "LOST" or d.arbiter_source.value == "SAFETY_FALLBACK")
        rows.append({"t_ns": str(t_ns), "packet_received": packet,
                     "source_seq": sequence if packet else None,
                     "source_stamp_ns": str(1_700_000_000_000_000_001 + source) if packet else None,
                     "receive_monotonic_ns": str(100_000_000_001 + t_ns),
                     "receive_utc_ns": str(1_800_000_000_000_000_001 + t_ns),
                     "sample_age_ms": sample_age, "receive_age_ms": receive_age,
                     "mpc_age_ms": (t_ns - last_mpc) / 1e6,
                     "fault_active": fault, "detector_active": detector,
                     "autonomy_allowed": g.autonomy_allowed, "guard_state": g.auto_state.value,
                     "deny_reason": g.deny_reason.value, "pc_link_status": link,
                     "active_arbiter": d.active_arbiter.value, "command_source": d.arbiter_source.value,
                     "command_percent": d.command_payload[KEY_THRUST],
                     "feedback_value": None, "feedback_kind": "COMMAND_ONLY",
                     "feedback_missing_reason": "NO_PHYSICAL_SENSOR",
                     "source_clock_mapping": "fixture identity; exact synthetic mapping",
                     "seed": seed, "bridge_lost_policy_exercised": lost})
    return rows, events
