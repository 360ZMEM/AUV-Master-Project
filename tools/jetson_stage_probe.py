#!/usr/bin/env python3
"""Jetson-side L2-L6 command probe with deterministic simulation and JSONL evidence."""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path


def _json_line(handle, record: dict) -> None:
    handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    handle.flush()


def _clamp(value: float, limit: float) -> float:
    return max(-limit, min(limit, value))


def _twist_for(channel: str, value: float) -> dict[str, float]:
    result = {"linear_x": 0.0, "linear_z": 0.0, "angular_x": 0.0, "angular_y": 0.0, "angular_z": 0.0}
    if channel == "main":
        result["linear_x"] = _clamp(value, 2.0)
    elif channel == "rudder1":
        result["angular_z"] = _clamp(value, 5.0)
    elif channel == "rudder3":
        result["angular_y"] = _clamp(value, 5.0)
    return result


def _setpoint_for(stage: str, channel: str, value: float, skip_depth: bool) -> dict:
    depth = 0.0 if skip_depth else (value if channel == "depth" else 0.0)
    heading = math.radians(value) if channel == "heading" else 0.0
    speed = value if channel == "main" else 0.0
    if stage == "L4":
        mode, control = "SHADOW", 0xEE
    elif stage == "L5":
        mode, control = "CLOSED_LOOP", 0xEE
    else:
        mode, control = "AUTONOMOUS", 0xEE
    return {
        "mode": mode,
        "bridge_backend": "protocol_udp",
        "control_mode_byte": control,
        "target_depth_m": _clamp(depth, 2.0),
        "target_heading_rad": heading,
        "target_speed_mps": _clamp(speed, 2.0),
        "track_cable": False,
        "sine_amplitude": 0.0,
        "sine_period_s": 0.0,
        "high_priority": stage == "L6",
        "note": f"{stage} probe; depth_skipped={skip_depth}",
    }


def _quaternion_yaw(q: dict[str, float]) -> float:
    x, y, z, w = q["x"], q["y"], q["z"], q["w"]
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def _simulate(args: argparse.Namespace, handle, summary: dict) -> None:
    command = _twist_for(args.channel, args.value) if args.stage in {"L2", "L3"} else _setpoint_for(
        args.stage, args.channel, args.value, args.skip_depth
    )
    frames = max(1, math.ceil(args.duration * args.hz))
    responses: list[float] = []
    for cycle in range(args.cycles):
        for index in range(frames):
            elapsed = (cycle * frames + index) / args.hz
            _json_line(handle, {
                "ts": time.time(), "kind": "sim_command", "stage": args.stage,
                "cycle": cycle, "index": index, "elapsed_s": elapsed, "command": command,
            })
            if args.stage == "L5":
                response = args.value * (1.0 - math.exp(-3.0 * elapsed)) + 0.04 * args.value * math.sin(2.0 * elapsed)
                responses.append(response)
                _json_line(handle, {"ts": time.time(), "kind": "sim_feedback", "channel": args.channel, "value": response})
        _json_line(handle, {
            "ts": time.time(), "kind": "sim_zero", "stage": args.stage,
            "cycle": cycle, "command": _twist_for(args.channel, 0.0) if args.stage in {"L2", "L3"} else _setpoint_for(
                args.stage, args.channel, 0.0, args.skip_depth
            ),
        })
    metrics = {"synthetic_feedback_samples": len(responses)}
    status = "PASS_SIM"
    if args.stage == "L5" and responses:
        errors = [abs(args.value - value) for value in responses]
        mae = sum(errors) / len(errors)
        metrics.update({"mae": mae, "max_error": max(errors), "target": args.value})
        if mae > max(0.1, abs(args.value) * 0.1):
            status = "FAIL_SIM"
    summary.update({
        "status": status,
        "frames": frames * args.cycles,
        "delivery": "simulated",
        "depth_skipped": bool(args.skip_depth),
        "actuator_feedback": "not_required_in_simulation",
        "metrics": metrics,
    })


def _live(args: argparse.Namespace, handle, summary: dict) -> None:
    import rclpy
    from geometry_msgs.msg import Twist
    from auv_interfaces.msg import Setpoint
    from sensor_msgs.msg import Imu
    from std_msgs.msg import Float32, String

    rclpy.init()
    node = rclpy.create_node(f"auv_stage_probe_{args.stage.lower()}")
    cmd_pub = node.create_publisher(Twist, "/cmd_vel", 20)
    setpoint_pub = node.create_publisher(Setpoint, "/auv/control/setpoint", 20)
    telemetry: list[dict] = []
    depth_values: list[float] = []
    headings: list[float] = []

    def on_shadow(msg: String) -> None:
        try:
            telemetry.append(json.loads(msg.data))
        except json.JSONDecodeError:
            telemetry.append({"raw": msg.data})

    def on_depth(msg: Float32) -> None:
        depth_values.append(float(msg.data))

    def on_imu(msg: Imu) -> None:
        q = msg.orientation
        headings.append(_quaternion_yaw({"x": q.x, "y": q.y, "z": q.z, "w": q.w}))

    node.create_subscription(String, "/auv/bridge/shadow_telemetry", on_shadow, 20)
    node.create_subscription(Float32, "/auv/sensors/depth", on_depth, 20)
    node.create_subscription(Imu, "/auv/sensors/imu", on_imu, 20)

    def publish_twist(values: dict[str, float]) -> None:
        msg = Twist()
        msg.linear.x = values["linear_x"]
        msg.linear.z = values["linear_z"]
        msg.angular.x = values["angular_x"]
        msg.angular.y = values["angular_y"]
        msg.angular.z = values["angular_z"]
        cmd_pub.publish(msg)

    def publish_setpoint(values: dict) -> None:
        msg = Setpoint()
        msg.mode = values["mode"]
        msg.bridge_backend = values["bridge_backend"]
        msg.control_mode_byte = values["control_mode_byte"]
        msg.target_depth_m = values["target_depth_m"]
        msg.target_heading_rad = values["target_heading_rad"]
        msg.target_speed_mps = values["target_speed_mps"]
        msg.track_cable = values["track_cable"]
        msg.sine_amplitude = values["sine_amplitude"]
        msg.sine_period_s = values["sine_period_s"]
        msg.high_priority = values["high_priority"]
        msg.note = values["note"]
        setpoint_pub.publish(msg)

    try:
        time.sleep(0.5)
        baseline_deadline = time.monotonic() + 2.0
        while args.stage == "L5" and time.monotonic() < baseline_deadline:
            if args.channel == "heading" and headings:
                break
            if args.channel == "depth" and depth_values:
                break
            rclpy.spin_once(node, timeout_sec=0.1)
        heading_baseline = headings[-1] if headings else None
        depth_baseline = depth_values[-1] if depth_values else None
        if args.stage == "L5" and ((args.channel == "heading" and heading_baseline is None) or (args.channel == "depth" and depth_baseline is None)):
            summary.update({"status": "BLOCKED_NO_BASELINE", "reason": "no_feedback_before_command"})
            _json_line(handle, {"ts": time.time(), "kind": "blocked", **summary})
            return
        if args.stage == "L6":
            names = set(node.get_node_names())
            required = {"/auv_decision_node", "/auv_controller_node", "/auv_localization_node"}
            missing = sorted(required - names)
            if missing:
                summary.update({"status": "BLOCKED", "reason": "missing_nodes", "missing_nodes": missing})
                _json_line(handle, {"ts": time.time(), "kind": "blocked", **summary})
                return

        command = _twist_for(args.channel, args.value) if args.stage in {"L2", "L3"} else _setpoint_for(
            args.stage, args.channel, args.value, args.skip_depth
        )
        zero = _twist_for(args.channel, 0.0) if args.stage in {"L2", "L3"} else _setpoint_for(
            args.stage, args.channel, 0.0, args.skip_depth
        )
        frames = max(1, math.ceil(args.duration * args.hz))
        published = 0
        for cycle in range(args.cycles):
            for index in range(frames):
                if args.stage in {"L2", "L3"}:
                    publish_twist(command)
                else:
                    publish_setpoint(command)
                published += 1
                _json_line(handle, {
                    "ts": time.time(), "kind": "command", "stage": args.stage,
                    "cycle": cycle, "index": index, "command": command,
                })
                rclpy.spin_once(node, timeout_sec=1.0 / args.hz)
            if args.stage in {"L2", "L3"}:
                publish_twist(zero)
            else:
                publish_setpoint(zero)
            _json_line(handle, {"ts": time.time(), "kind": "zero", "stage": args.stage, "cycle": cycle, "command": zero})

        settle_end = time.monotonic() + args.settle
        while time.monotonic() < settle_end:
            rclpy.spin_once(node, timeout_sec=0.1)

        metrics = {"shadow_messages": len(telemetry), "depth_samples": len(depth_values), "imu_samples": len(headings)}
        if args.stage == "L5" and args.channel == "heading" and headings:
            target = math.radians(args.value)
            errors = [abs(math.atan2(math.sin(target - h), math.cos(target - h))) for h in headings]
            baseline_error = abs(math.atan2(math.sin(target - heading_baseline), math.cos(target - heading_baseline))) if heading_baseline is not None else None
            metrics.update({
                "heading_target_rad": target,
                "heading_baseline_rad": heading_baseline,
                "heading_baseline_error_rad": baseline_error,
                "heading_mae_rad": sum(errors) / len(errors),
                "heading_max_error_rad": max(errors),
            })
        if args.stage == "L5" and args.channel == "depth" and depth_values:
            errors = [abs(args.value - value) for value in depth_values]
            baseline_error = abs(args.value - depth_baseline) if depth_baseline is not None else None
            metrics.update({
                "depth_target_m": args.value,
                "depth_baseline_m": depth_baseline,
                "depth_baseline_error_m": baseline_error,
                "depth_mae_m": sum(errors) / len(errors),
                "depth_max_error_m": max(errors),
            })

        status = "PASS_SENT" if published else "FAIL"
        if args.stage == "L5":
            if args.channel == "heading" and "heading_mae_rad" in metrics:
                mae = metrics["heading_mae_rad"]
                baseline_error = metrics["heading_baseline_error_rad"]
                if mae > max(0.02, abs(math.radians(args.value)) * 0.1) or (baseline_error is not None and baseline_error > max(0.02, abs(math.radians(args.value)) * 0.1) and mae >= baseline_error * 0.95):
                    status = "FAIL_METRIC"
            elif args.channel == "depth" and "depth_mae_m" in metrics:
                mae = metrics["depth_mae_m"]
                baseline_error = metrics["depth_baseline_error_m"]
                if mae > max(0.05, abs(args.value) * 0.1) or (baseline_error is not None and baseline_error > max(0.05, abs(args.value) * 0.1) and mae >= baseline_error * 0.95):
                    status = "FAIL_METRIC"
            else:
                status = "BLOCKED_NO_FEEDBACK"
        summary.update({
            "status": status,
            "frames": published,
            "delivery": "ros2_published",
            "depth_skipped": bool(args.skip_depth),
            "actuator_feedback": "unverified",
            "metrics": metrics,
        })
        _json_line(handle, {"ts": time.time(), "kind": "summary", **summary})
    finally:
        try:
            if args.stage in {"L2", "L3"}:
                publish_twist(_twist_for(args.channel, 0.0))
            else:
                publish_setpoint(_setpoint_for(args.stage, args.channel, 0.0, args.skip_depth))
            rclpy.spin_once(node, timeout_sec=0.2)
        finally:
            node.destroy_node()
            rclpy.shutdown()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=["L2", "L3", "L4", "L5", "L6"])
    parser.add_argument("--mode", choices=["simulate", "live"], default="simulate")
    parser.add_argument("--channel", choices=["main", "rudder1", "rudder3", "heading", "depth"], default="main")
    parser.add_argument("--value", type=float, default=0.0)
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--hz", type=float, default=5.0)
    parser.add_argument("--cycles", type=int, default=1)
    parser.add_argument("--settle", type=float, default=1.0)
    parser.add_argument("--skip-depth", action="store_true")
    parser.add_argument("--allow-live", action="store_true")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    if args.duration <= 0.0 or args.duration > 10.0 or args.hz <= 0.0 or args.hz > 20.0 or args.cycles < 1 or args.cycles > 10:
        parser.error("duration 0..10s, hz 0..20, cycles 1..10")
    if args.mode == "live":
        parser.error("live probe is disabled; use ./auv Lx --mode live with the real acceptance path")
    if args.stage in {"L2", "L3"} and args.channel not in {"main", "rudder1", "rudder3"}:
        parser.error("L2/L3 channel must be main, rudder1 or rudder3")
    if args.stage in {"L4", "L5", "L6"} and args.channel not in {"main", "heading", "depth"}:
        parser.error("L4/L5/L6 channel must be main, heading or depth")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "stage": args.stage, "mode": args.mode, "channel": args.channel,
        "value": args.value, "duration_s": args.duration, "hz": args.hz,
        "cycles": args.cycles, "skip_depth": bool(args.skip_depth),
    }
    with output.open("w", encoding="utf-8") as handle:
        _json_line(handle, {"ts": time.time(), "kind": "start", **summary})
        if args.mode == "simulate":
            _simulate(args, handle, summary)
        else:
            _live(args, handle, summary)
    summary_path = output.with_suffix(".summary.json")
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0 if summary.get("status") in {"PASS_SIM", "PASS_SENT"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
