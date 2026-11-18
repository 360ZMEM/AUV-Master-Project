"""Independent numeric oracles and negative evidence tests, no hardware/network."""
import copy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from tools.auv_evidence import core, pipeline
from tools.auv_evidence.adapters import capabilities, parse_tegrastats
from tools.auv_evidence.metrics import (deadline_metrics, energy_wh, independent_rmse,
                                       integer_ns, safety_metrics, validate, wrapped_error_rad)
from tools.auv_evidence.safety import fixture


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("AUV_EVIDENCE_ROOT", str(tmp_path / "runs"))
    return tmp_path


def test_ot01_registry_and_exclusive_create(isolated):
    registry = core.registry()
    assert len(registry["experiments"]) == 31
    all_assets = [a["id"] for e in registry["experiments"] for a in e["assets"]]
    assert len(all_assets) == len(set(all_assets))
    p = isolated / "file.json"
    core.write_json(p, {"a": 1})
    with pytest.raises(FileExistsError):
        core.write_json(p, {"a": 2})
    assert core.read_json(p) == {"a": 1}
    with pytest.raises(StopIteration):
        core.new_run("AE-S9-99")


def test_ot01_unique_runs_and_revision(isolated):
    a = core.new_run("AE-S3-02")
    b = core.new_run("AE-S3-02")
    assert a != b
    assert core.revision(a, "derived").name == "r001"
    assert core.revision(a, "derived").name == "r002"
    with pytest.raises(ValueError):
        core.find_run("../outside")


def test_ot03_nanosecond_precision():
    assert integer_ns("1800000000000000001") == 1800000000000000001
    with pytest.raises(ValueError):
        integer_ns(float(1800000000000000001))


def test_ot05_stale_numbers_and_no_auto_recovery():
    rows, events = fixture("stale_then_recover")
    metrics, responses = safety_metrics(rows, events)
    # Fault begins at 1s, last valid telemetry is .99s; guard threshold is >=200ms.
    assert metrics["M01"]["value"] == 190
    assert metrics["M02"]["value"] == 190
    assert metrics["M03"]["value"] == 190
    assert metrics["M04"]["value"] is None
    assert metrics["M06"]["value"] == 0
    assert len(rows) == 321
    assert all(not r["autonomy_allowed"] for r in rows[270:290])


def test_ot05_frozen_packets_are_not_sample_freshness():
    rows, events = fixture("frozen_source_live_packets")
    m, _ = safety_metrics(rows, events)
    assert all(r["receive_age_ms"] == 0 for r in rows)
    assert rows[150]["sample_age_ms"] == 510
    assert m["M01"]["value"] is None
    assert m["M05"]["value"] == 151  # ticks 119..269, both inclusive
    assert m["M06"]["value"] == 20


@pytest.mark.parametrize("scenario", ["disconnect", "solver_timeout", "no_packets", "reordered_duplicate"])
def test_ot05_other_faults_keep_all_samples(scenario):
    rows, events = fixture(scenario)
    m, _ = safety_metrics(rows, events)
    assert len(rows) == 321
    assert m["M04"]["value"] is None
    if scenario == "no_packets":
        assert all(not r["autonomy_allowed"] for r in rows)


def test_ot06_command_zero_is_not_physical_stop():
    rows, events = fixture()
    for r in rows:
        r["feedback_value"] = 100  # Deliberate contradictory values; no measured provenance.
    m, _ = safety_metrics(rows, events)
    assert m["M04"]["value"] is None


def test_ot07_full_deadline_denominator():
    m = deadline_metrics([{"cycle_id": i, "status": s, "elapsed_ms": v, "deadline_ms": 50}
                          for i,(s,v) in enumerate([("ok",10),("ok",60),("timeout",None),("empty",None),("not_scheduled",None)])])
    assert m["denominator"] == 5 and m["missed"] == 4 and m["value"] == .8
    with pytest.raises(ValueError):
        deadline_metrics([{"cycle_id": 1}, {"cycle_id": 1}])


def test_ot08_no_reference_no_absolute_error():
    for kind in ("NONE", "INTERNAL_ESTIMATE"):
        assert independent_rmse([1], [1], reference_kind=kind, reference_valid=[True], frame_verified=True)["value"] is None
    m = independent_rmse([3,4], [0,0], reference_kind="EXTERNAL_REFERENCE", reference_valid=[True,True], frame_verified=True)
    assert m["value"] == pytest.approx((12.5)**.5)


def test_ot04_energy_and_angle():
    import math
    assert wrapped_error_rad(-math.pi+.1, math.pi-.1) == pytest.approx(.2)
    assert energy_wh([0,1,2,20], [3600,3600,3600,3600], maximum_gap_s=2)["value"] == 2
    assert energy_wh([0,1,2,20], [3600,3600,3600,3600], maximum_gap_s=2)["coverage_s"] == 2
    with pytest.raises(ValueError):
        energy_wh([1,0], [1,1], maximum_gap_s=1)


def test_ot10_tegrastats_variants():
    a = parse_tegrastats("RAM 1/20MB CPU [off,12%@729] gpu@40C cpu@41.25C GR3D_FREQ 50%@[300,600] VDD_IN 10000mW/9000mW EXTRA x")
    assert a["power_w"]["VDD_IN"]["instant_w"] == 10
    assert a["temperatures_c"]["cpu"] == 41.25
    assert a["cpu_cores"][0]["online"] is False
    assert a["gpu"]["frequency_raw"] == "300,600"
    assert parse_tegrastats("CPU [off] RAM 0/1MB")["temperatures_c"] == {}
    assert parse_tegrastats("not a tegrastats line")["parse_status"] == "UNRECOGNIZED"


def test_ot10_dynamic_labels(isolated):
    root = isolated / "sys"
    p = root / "class/thermal/thermal_zone9"
    p.mkdir(parents=True)
    (p / "type").write_text("unfamiliar_sensor")
    (p / "temp").write_text("41500")
    c = capabilities(root)
    assert c["thermal"][0]["type"]["raw"] == "unfamiliar_sensor"
    assert c["thermal"][0]["role"] == "label_only_not_assumed_cpu"


def test_ot12_corruption_keeps_raw_and_rejects_analysis(isolated):
    run = pipeline.create_fixture("AE-S3-02", "default", 42)
    raw = run / "raw/safety.jsonl"
    with raw.open("a") as f:
        f.write("{}\n")
    with pytest.raises(ValueError, match="hash mismatch"):
        pipeline.analyze(run)
    assert raw.exists()


def test_ot13_mixed_provenance_and_clock_reject(isolated):
    run = pipeline.create_fixture("AE-S3-02", "default", 42)
    manifest = core.read_json(run / "manifest.initial.yaml")
    rows = core.read_records(run / "raw/safety.jsonl")
    rows[0]["session_id"] = "another_session"
    rows[1]["source_kind"] = "REAL"
    rows[2]["receive_monotonic_ns"] = "0"
    rows[3]["command_unit"] = "PWM"
    _, q = validate(rows, manifest)
    assert q["status"] == "FAIL" and len(q["issues"]) >= 4


def test_ot17_reanalysis_numbers_identical_raw_unchanged(isolated):
    run = pipeline.create_fixture("AE-S3-02", "default", 42)
    before = core.digest(run / "raw/safety.jsonl")
    a = pipeline.analyze(run)
    b = pipeline.analyze(run)
    assert core.read_json(a / "metrics.json") == core.read_json(b / "metrics.json")
    assert core.digest(run / "raw/safety.jsonl") == before
    assert not core.verify(run)


def test_ot13_reimport_keeps_source_level_and_session(isolated):
    run = pipeline.create_fixture("AE-S3-02", "default", 42)
    imported = pipeline.import_file("AE-S3-02", run / "raw/safety.jsonl")
    a = core.read_json(run / "manifest.initial.yaml")
    b = core.read_json(imported / "manifest.initial.yaml")
    assert b["source_kind"] == "SYNTHETIC" and b["processing_mode"] == "REPLAY"
    assert b["session_id"] == a["session_id"]
    assert b["actuation_state"] == "NONE"
    pipeline.analyze(imported)


def test_ot18_process_audit_hook_blocks_network_and_bridge():
    script = """
from tools.auv_evidence.core import offline_guard
import socket, subprocess
offline_guard()
for call in (lambda: socket.socket().bind(('127.0.0.1',0)), lambda: socket.socket().connect(('127.0.0.1',1)), lambda: socket.socket(socket.AF_INET,socket.SOCK_DGRAM).sendto(b'x',('127.0.0.1',1)), lambda: subprocess.run(['bash','scripts/start_lin_brain.sh'])):
    try: call()
    except PermissionError: pass
    else: raise AssertionError('isolation failure')
"""
    p = subprocess.run([sys.executable, "-c", script], cwd=core.ROOT, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr


def test_ot15_empty_input_not_drawn(isolated):
    run = core.new_run("AE-S3-02")
    pipeline.jsonl(run / "raw/safety.jsonl", [])
    pipeline.jsonl(run / "events.jsonl", [])
    core.finish_run(run)
    pipeline.analyze(run)
    with pytest.raises(ValueError, match="BLOCKED_DATA"):
        pipeline.plot(run, "AE-S3-02-F01")
