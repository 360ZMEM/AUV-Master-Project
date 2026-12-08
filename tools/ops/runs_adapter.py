# -*- coding: utf-8 -*-
"""Compatibility adapters for Jetson probe and real-deployment evidence.

The adapters never move or rewrite evidence.  A recognized legacy directory gets
only a sidecar ``manifest.yaml`` on first use; all original files stay in place.
"""
from __future__ import annotations

import csv
import json
import math
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from runs_common import count_jsonl, read_manifest, sha256_file, write_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
PROBE_RE = re.compile(r"^L(?P<num>\d)J-\d{8}-\d{3}(?:_[A-Za-z0-9\u4e00-\u9fff]+)?$")
REAL_RE = re.compile(
    r"^(?P<stamp>\d{8}_\d{6})_\d+_(?P<stage>S\d+)_(?P<target>[A-Za-z0-9][A-Za-z0-9_-]*)$"
)


class UnsupportedRun(ValueError):
    """The evidence exists but no supported adapter can interpret it."""


@dataclass(frozen=True)
class RunDescription:
    path: Path
    source_kind: str
    stage: str
    target: str = ""
    created_utc: str = ""
    detail: str = ""


@dataclass
class AdaptedData:
    channels: dict[str, list[tuple[float, float]]] = field(default_factory=dict)
    metrics: dict = field(default_factory=dict)
    summary: dict = field(default_factory=dict)
    loaded_files: list[str] = field(default_factory=list)
    bad_records: int = 0
    source_kind: str = ""

    def add(self, channel: str, t: float, value: float) -> None:
        if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
            self.channels.setdefault(channel, []).append((float(t), float(value)))


def candidate_roots() -> list[Path]:
    """Return canonical, probe and real-deployment roots in lookup order."""
    roots = [REPO_ROOT / "runs", REPO_ROOT / ".runtime" / "auv" / "runs",
             REPO_ROOT / "log" / "real_deployment"]
    import os
    if os.environ.get("AUV_RUNS"):
        roots.insert(0, Path(os.environ["AUV_RUNS"]))
    return roots


def describe_run(path: Path) -> RunDescription | None:
    path = Path(path)
    if PROBE_RE.match(path.name):
        stage = f"L{PROBE_RE.match(path.name).group('num')}J"
        return RunDescription(path, "probe", stage)
    if REAL_RE.match(path.name) or path.parent.name == "real_deployment":
        match = REAL_RE.match(path.name)
        metadata = _read_metadata(path / "metadata.txt")
        stage = metadata.get("stage", match.group("stage") if match else "?")
        target = metadata.get("target", match.group("target") if match else "")
        created = metadata.get("started_at", "")
        detail = stage
        return RunDescription(path, "real_deployment", stage, target, created, detail)
    return None


def _read_metadata(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            result[key.strip()] = value.strip()
    return result


def iter_run_dirs() -> list[Path]:
    found: list[Path] = []
    seen: set[Path] = set()
    for root in candidate_roots():
        if not root.is_dir():
            continue
        for path in sorted(root.iterdir()):
            if not path.is_dir():
                continue
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                found.append(path)
    return found


def find_run(arg: str) -> Path | None:
    """Find canonical, LxJ probe, or real-deployment runs, including legacy ones."""
    direct = Path(arg).expanduser()
    if direct.is_dir() and ((direct / "manifest.yaml").is_file() or describe_run(direct)):
        return direct
    for root in candidate_roots():
        exact = root / arg
        if exact.is_dir() and ((exact / "manifest.yaml").is_file() or describe_run(exact)):
            return exact
    hits = [p for p in iter_run_dirs() if p.name.startswith(arg)]
    return hits[0] if len(hits) == 1 else None


def _raw_record(run_dir: Path, path: Path) -> dict:
    return {
        "file": path.resolve().relative_to(run_dir.resolve()).as_posix(),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "frames": count_jsonl(path) if path.suffix == ".jsonl" else 0,
    }


def ensure_manifest(run_dir: Path) -> Path:
    """Create a compatible manifest for recognized legacy evidence, in place."""
    run_dir = Path(run_dir)
    manifest = run_dir / "manifest.yaml"
    if manifest.is_file():
        return manifest
    desc = describe_run(run_dir)
    if desc is None:
        raise UnsupportedRun(f"unrecognized legacy run directory: {run_dir}")
    files = sorted(p for p in run_dir.rglob("*") if p.is_file() and p.name != "manifest.yaml")
    if not files:
        raise UnsupportedRun(f"legacy run has no evidence files: {run_dir}")
    created = desc.created_utc or datetime.fromtimestamp(
        max(p.stat().st_mtime for p in files)
    ).astimezone().isoformat(timespec="seconds")
    manifest_data = {
        "run_id": run_dir.name,
        "stage": desc.stage,
        "created_utc": created,
        "operator": "248910",
        "tool": "runs_adapter",
        "purpose": desc.detail or f"{desc.stage} evidence",
        "notes": "compatibility manifest generated in place; original evidence was not moved or modified",
        "gates": {},
        "thesis_experiment_links": [],
        "raw": [_raw_record(run_dir, p) for p in files],
        "config": [],
        "derived": [],
        "source_kind": desc.source_kind,
        "source_path": str(run_dir.resolve()),
        "compatibility_manifest": True,
    }
    if desc.target:
        manifest_data["target"] = desc.target
    write_manifest(run_dir, manifest_data)
    return manifest


def _raw_paths(run_dir: Path, manifest: dict) -> list[Path]:
    paths: list[Path] = []
    for item in manifest.get("raw") or []:
        if isinstance(item, dict) and item.get("file"):
            path = run_dir / item["file"]
            if path.is_file():
                paths.append(path)
    return paths


def load_adapted_data(run_dir: Path) -> AdaptedData:
    """Load probe JSONL, S2 polarity CSV, or S0/S1 text logs into channels."""
    manifest = read_manifest(run_dir)
    desc = describe_run(run_dir)
    source = manifest.get("source_kind") or (desc.source_kind if desc else "")
    stage = str(manifest.get("stage") or (desc.stage if desc else ""))
    paths = _raw_paths(run_dir, manifest)
    if source == "probe":
        return _load_probe(paths)
    if source == "real_deployment":
        if stage.startswith("S0"):
            return _load_s0(paths)
        if stage.startswith("S1"):
            return _load_s1(paths)
        if stage.startswith("S2"):
            return _load_s2(paths)
    return AdaptedData(source_kind=source or "legacy")


def _load_probe(paths: list[Path]) -> AdaptedData:
    data = AdaptedData(source_kind="probe")
    records: list[tuple[float, dict]] = []
    sequence = 0
    hz = 1.0
    for path in paths:
        if path.suffix != ".jsonl":
            continue
        data.loaded_files.append(path.name)
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                data.bad_records += 1
                continue
            if not isinstance(obj, dict):
                data.bad_records += 1
                continue
            if obj.get("kind") == "start":
                try:
                    hz = float(obj.get("hz") or hz)
                except (TypeError, ValueError):
                    pass
            ts = obj.get("ts")
            t = float(ts) if isinstance(ts, (int, float)) and math.isfinite(ts) else sequence / max(hz, 1e-9)
            records.append((t, obj))
            sequence += 1
    if not records:
        raise UnsupportedRun("probe run has no readable JSONL records")
    base = records[0][0]
    kinds = {"command", "zero", "summary", "sim_feedback", "sim_command", "sim_zero", "blocked"}
    if not any(obj.get("kind") in kinds for _, obj in records):
        raise UnsupportedRun("probe JSONL has no command/zero/summary/sim_feedback records")
    channel = ""
    stage = ""
    counts: dict[str, int] = {}
    nonzero_commands = 0
    for t, obj in records:
        kind = str(obj.get("kind") or "")
        if kind == "start":
            channel = str(obj.get("channel") or channel)
            stage = str(obj.get("stage") or stage)
        if kind == "summary":
            data.summary.update(obj)
            channel = str(obj.get("channel") or channel)
            stage = str(obj.get("stage") or stage)
        if kind not in kinds:
            continue
        counts[kind] = counts.get(kind, 0) + 1
        rel = t - base
        command = obj.get("command") if isinstance(obj.get("command"), dict) else {}
        if kind in {"command", "sim_command", "zero", "sim_zero"}:
            target = "probe_zero" if kind in {"zero", "sim_zero"} else "probe_command"
            value = _primary_command_value(command, channel)
            if value is not None:
                data.add(target, rel, value)
                if target == "probe_command" and abs(value) > 1e-12:
                    nonzero_commands += 1
            for key, value in command.items():
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    data.add(f"probe_{key}", rel, value)
        elif kind == "sim_feedback" and "value" in obj:
            try:
                value = float(obj["value"])
            except (TypeError, ValueError):
                data.bad_records += 1
                continue
            data.add("probe_sim_feedback", rel, value)
        elif kind == "summary":
            for key in ("frames", "cycles", "duration_s", "hz", "value"):
                if isinstance(obj.get(key), (int, float)):
                    data.add(f"probe_summary_{key}", rel, float(obj[key]))
        elif kind == "blocked":
            data.add("probe_blocked", rel, 1.0)
    data.metrics.update({
        "probe_stage": stage,
        "probe_channel": channel,
        "probe_record_counts": counts,
        "probe_bad_records": data.bad_records,
        "probe_nonzero_commands": nonzero_commands,
    })
    for key, value in data.summary.items():
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            data.metrics[f"probe_{key}"] = value
        elif key == "status":
            data.metrics["probe_status"] = value
    return data


def _primary_command_value(command: dict, channel: str) -> float | None:
    keys = {
        "depth": ("target_depth_m",),
        "heading": ("target_heading_rad",),
        "main": ("target_speed_mps", "linear_x"),
        "rudder1": ("angular_z",),
        "rudder3": ("angular_y",),
    }
    for key in keys.get(channel, ()):
        value = command.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
    return None


def _load_s2(paths: list[Path]) -> AdaptedData:
    data = AdaptedData(source_kind="real_deployment")
    csv_paths = [p for p in paths if p.name == "polarity_samples.csv" or p.suffix == ".csv"]
    if not csv_paths:
        raise UnsupportedRun("S2 run has no polarity_samples.csv")
    columns = ["motor1_rpm", "motor2_rpm", "depth_m", "heading_deg", "pitch_deg", "roll_deg"]
    for path in csv_paths:
        data.loaded_files.append(path.name)
        with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or not any(c in reader.fieldnames for c in columns):
                raise UnsupportedRun(f"unsupported polarity CSV header: {path.name}")
            base = None
            rows = 0
            for row in reader:
                try:
                    raw_t = float(row.get("t") or rows)
                except (TypeError, ValueError):
                    data.bad_records += 1
                    continue
                if base is None:
                    base = raw_t
                valid = False
                for column in columns:
                    try:
                        value = float(row.get(column, ""))
                    except (TypeError, ValueError):
                        continue
                    data.add(f"polarity_{column}", raw_t - base, value)
                    valid = True
                if valid:
                    rows += 1
                else:
                    data.bad_records += 1
            data.metrics[f"polarity_rows_{path.name}"] = rows
    if not data.channels:
        raise UnsupportedRun("polarity CSV contains no numeric samples")
    data.metrics["polarity_bad_rows"] = data.bad_records
    for name, points in data.channels.items():
        values = [v for _, v in points]
        data.metrics[f"{name}_min"] = min(values)
        data.metrics[f"{name}_max"] = max(values)
        data.metrics[f"{name}_span"] = max(values) - min(values)
    return data


def _log_paths(paths: list[Path]) -> list[Path]:
    return [p for p in paths if p.suffix in {".log", ".txt"} and p.name != "metadata.txt"]


def _line_time(index: int, total: int, duration: float) -> float:
    return duration * index / max(total - 1, 1) if duration > 0 else float(index)


def _load_s0(paths: list[Path]) -> AdaptedData:
    data = AdaptedData(source_kind="real_deployment")
    logs = _log_paths(paths)
    if not logs:
        raise UnsupportedRun("S0 run has no readable logs")
    duration = 0.0
    for path in paths:
        if path.name == "metadata.txt":
            try:
                duration = float(_read_metadata(path).get("duration_s") or 0)
            except ValueError:
                duration = 0.0
    total_lines = sum(max(len(p.read_text(encoding="utf-8", errors="replace").splitlines()), 1) for p in logs)
    ordinal = 0
    recognized = 0
    for path in logs:
        data.loaded_files.append(path.name)
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        for line in lines:
            t = _line_time(ordinal, total_lines, duration)
            ordinal += 1
            passed = re.search(r"\b(\d+)\s+passed\b", line, re.I)
            failed = re.search(r"\b(\d+)\s+(?:failed|errors?)\b", line, re.I)
            if passed:
                data.add("s0_passed_tests", t, float(passed.group(1)))
                recognized += 1
            if failed:
                data.add("s0_failed_tests", t, float(failed.group(1)))
                recognized += 1
            if re.search(r"\bok\s*:\s*roundtrip\b", line, re.I):
                data.add("s0_roundtrip_ok", t, 1.0)
                recognized += 1
            if "Built target" in line:
                data.add("s0_built_targets", t, 1.0)
                recognized += 1
    if not recognized or not data.channels:
        raise UnsupportedRun("S0 logs contain no recognized build/test/roundtrip records")
    data.metrics.update({
        "s0_recognized_records": recognized,
        "s0_timebase": "metadata_duration" if duration > 0 else "line_index",
    })
    return data


def _load_s1(paths: list[Path]) -> AdaptedData:
    data = AdaptedData(source_kind="real_deployment")
    logs = _log_paths(paths)
    if not logs:
        raise UnsupportedRun("S1 run has no readable logs")
    duration = 0.0
    for path in paths:
        if path.name == "metadata.txt":
            try:
                duration = float(_read_metadata(path).get("duration_s") or 0)
            except ValueError:
                duration = 0.0
    total_lines = sum(max(len(p.read_text(encoding="utf-8", errors="replace").splitlines()), 1) for p in logs)
    ordinal = 0
    recognized = 0
    for path in logs:
        data.loaded_files.append(path.name)
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            t = _line_time(ordinal, total_lines, duration)
            ordinal += 1
            depth = re.search(r"\bWD_Depth\s*:\s*([-+]?\d+(?:\.\d+)?)", line)
            if not depth:
                depth = re.search(r"\bDepth\s*=\s*([-+]?\d+(?:\.\d+)?)\s*m\b", line, re.I)
            if depth:
                data.add("s1_depth_m", t, float(depth.group(1)))
                recognized += 1
            count = re.search(r"\bMain_Ctrl_Task_Count_No\s*:\s*(\d+)", line)
            if count:
                data.add("s1_task_count", t, float(count.group(1)))
                recognized += 1
    if not recognized or not data.channels:
        raise UnsupportedRun("S1 logs contain no recognized depth/task-count records")
    data.metrics.update({
        "s1_recognized_records": recognized,
        "s1_timebase": "metadata_duration" if duration > 0 else "line_index",
    })
    return data
