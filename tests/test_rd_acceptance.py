"""Offline negative cases for real-deployment administrative admission."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path


SPEC = importlib.util.spec_from_file_location(
    "rd_acceptance", Path(__file__).resolve().parents[1] / "tools/rd_acceptance.py"
)
rd = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(rd)


def record_for(runs: Path, target: str = "mock") -> tuple[Path, dict]:
    run = runs / f"20261103_S0_static_preflight_{target}"
    run.mkdir(parents=True)
    evidence = run / "protocol.log"
    evidence.write_text("roundtrip ok\n", encoding="utf-8")
    expected = {
        "target": target, "git_commit": "a" * 40,
        "submodule_commits": {"AUV-Master-Mag": "c" * 40},
        "config_hash": "b" * 64, "physical_device_id": None,
        "firmware_identity": None,
    }
    record = {
        "run_id": run.name, "stage_id": "S0_static_preflight",
        **expected, "dry_run": False, "status": "PASSED",
        "test_evidence": [{"path": "protocol.log", "sha256": hashlib.sha256(evidence.read_bytes()).hexdigest()}],
        "operator_review": {"reviewer": "operator", "reviewed_at": "2026-11-03T10:00:00+08:00", "decision": "approved"},
        "safety_review": {"reviewer": "safety", "reviewed_at": "2026-11-03T10:01:00+08:00", "decision": "approved"},
        "blocking_failures": [],
    }
    (run / "acceptance.json").write_text(json.dumps(record), encoding="utf-8")
    return run, expected


def test_legacy_flag_does_not_admit(tmp_path: Path) -> None:
    run, expected = record_for(tmp_path)
    (run / "acceptance.json").unlink()
    (run / "passed.flag").write_text("forged\n", encoding="utf-8")
    assert rd.approved_previous(tmp_path, "S0_static_preflight", expected) is None


def test_provenance_and_review_fail_closed(tmp_path: Path) -> None:
    run, expected = record_for(tmp_path)
    path = run / "acceptance.json"
    assert rd.approved_previous(tmp_path, "S0_static_preflight", expected) == path
    record = rd.read_json(path)
    for changed in (
        {"target": "real"}, {"config_hash": "old"}, {"git_commit": "old"},
        {"firmware_identity": "old"}, {"dry_run": True},
        {"operator_review": None}, {"test_evidence": []},
        {"safety_review": record["operator_review"]},
        {"status": "COMPLETED_UNVERIFIED"},
    ):
        candidate = dict(record, **changed)
        rd.write_json(path, candidate)
        assert rd.approved_previous(tmp_path, "S0_static_preflight", expected) is None, changed
    rd.write_json(path, record)
    (run / "protocol.log").write_text("tampered\n", encoding="utf-8")
    assert rd.approved_previous(tmp_path, "S0_static_preflight", expected) is None


def test_mock_acceptance_cannot_admit_real(tmp_path: Path) -> None:
    _, expected = record_for(tmp_path)
    assert rd.approved_previous(tmp_path, "S0_static_preflight", dict(expected, target="real")) is None


def test_previous_run_binding(tmp_path: Path) -> None:
    run, expected = record_for(tmp_path)
    assert rd.approved_previous(tmp_path, "S0_static_preflight", expected, run.name) == run / "acceptance.json"
    assert rd.approved_previous(tmp_path, "S0_static_preflight", expected, "older-run") is None


def test_real_authorization_requires_current_context_and_release(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    params = tmp_path / "params.yaml"
    params.write_text("test: true\n", encoding="utf-8")
    authorization = tmp_path / "authorization.json"
    base = {
        **rd.context(root, params, "real", "device-1", "firmware-1"),
        "stage_id": "S1_link_audit", "field_release_authorized": True,
        "previous_run_id": "reviewed-s0-run",
        "expires_at": "2099-01-01T00:00:00+00:00",
        "operator_review": {"reviewer": "operator", "reviewed_at": "2026-11-03T10:00:00+08:00", "decision": "approved"},
        "safety_review": {"reviewer": "safety", "reviewed_at": "2026-11-03T10:01:00+08:00", "decision": "approved"},
    }
    command = [sys.executable, str(root / "tools/rd_acceptance.py"), "authorize",
               "--root", str(root), "--params", str(params), "--target", "real",
               "--stage", "S1_link_audit", "--device-id", "device-1",
               "--firmware-id", "firmware-1", "--authorization-file", str(authorization)]
    for change in ({"field_release_authorized": False}, {"config_hash": "stale"},
                   {"expires_at": "2020-01-01T00:00:00+00:00"},
                   {"previous_run_id": None},
                   {"safety_review": base["operator_review"]}):
        rd.write_json(authorization, dict(base, **change))
        assert subprocess.run(command, capture_output=True).returncode != 0
    rd.write_json(authorization, base)
    assert subprocess.run(command, capture_output=True).returncode == 0
