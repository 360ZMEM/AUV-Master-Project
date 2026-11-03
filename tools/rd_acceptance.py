#!/usr/bin/env python3
"""Offline record and admission checks for real_deployment stages.

This is an administrative evidence gate. It does not prove physical safety or
authenticate reviewers. A PASSED record must be written after independent
review; this program never promotes a run to PASSED.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def git_output(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def context(root: Path, params: Path, target: str, device: str, firmware: str) -> dict:
    if not params.is_file():
        raise ValueError(f"missing config: {params}")
    submodules = {}
    for line in git_output(root, "submodule", "status").splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            # A leading + or - means the checkout differs from the recorded pin.
            submodules[parts[1]] = parts[0]
    return {
        "target": target,
        "git_commit": git_output(root, "rev-parse", "HEAD"),
        "submodule_commits": submodules,
        "config_hash": hashlib.sha256(params.read_bytes()).hexdigest(),
        "physical_device_id": device or None,
        "firmware_identity": firmware or None,
    }


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def reviewed(record: dict) -> bool:
    reviewers = []
    for field in ("operator_review", "safety_review"):
        review = record.get(field)
        if not isinstance(review, dict) or not all(review.get(k) for k in ("reviewer", "reviewed_at", "decision")):
            return False
        if review["decision"] != "approved":
            return False
        reviewers.append(review["reviewer"])
    return reviewers[0] != reviewers[1]


def evidence_valid(record: dict, run_dir: Path) -> bool:
    evidence = record.get("test_evidence")
    if not isinstance(evidence, list) or not evidence:
        return False
    for item in evidence:
        if not isinstance(item, dict) or not item.get("path") or not item.get("sha256"):
            return False
        path = (run_dir / item["path"]).resolve()
        if not path.is_relative_to(run_dir.resolve()) or not path.is_file() or path.stat().st_size == 0:
            return False
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            return False
    return True


def approved_previous(runs_dir: Path, stage: str, expected: dict, required_run_id: str | None = None) -> Path | None:
    for path in sorted(runs_dir.glob(f"*_{stage}_{expected['target']}/acceptance.json"), reverse=True):
        try:
            record = read_json(path)
            if required_run_id is not None and path.parent.name != required_run_id:
                continue
            if record.get("run_id") != path.parent.name or record.get("stage_id") != stage or record.get("status") != "PASSED":
                continue
            if any(record.get(key) != value for key, value in expected.items()):
                continue
            if record.get("dry_run") or record.get("blocking_failures"):
                continue
            if reviewed(record) and evidence_valid(record, path.parent):
                return path
        except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError):
            continue
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "complete", "abort", "check-prev", "authorize"))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--params", type=Path, required=True)
    parser.add_argument("--target", choices=("mock", "vxsim", "real"), required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--run-dir", type=Path)
    parser.add_argument("--runs-dir", type=Path)
    parser.add_argument("--authorization-file", type=Path)
    parser.add_argument("--device-id", default="")
    parser.add_argument("--firmware-id", default="")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--exit-code", type=int, default=1)
    args = parser.parse_args()
    try:
        expected = context(args.root, args.params, args.target, args.device_id, args.firmware_id)
        if args.action == "start":
            if not args.run_dir:
                raise ValueError("--run-dir required")
            write_json(args.run_dir / "acceptance.json", {
                "run_id": args.run_dir.name, "stage_id": args.stage,
                **expected, "dry_run": args.dry_run, "status": "RUNNING",
                "test_evidence": [], "operator_review": None, "safety_review": None,
                "blocking_failures": [],
            })
        elif args.action in ("complete", "abort"):
            if not args.run_dir:
                raise ValueError("--run-dir required")
            path = args.run_dir / "acceptance.json"
            record = read_json(path)
            if record.get("stage_id") != args.stage:
                raise ValueError("run record has unexpected stage or status")
            if record.get("status") == "RUNNING":
                record["status"] = "COMPLETED_UNVERIFIED" if args.action == "complete" else "BLOCKED"
                if args.action == "abort":
                    record["blocking_failures"] = [f"script exited without completion (code {args.exit_code})"]
                write_json(path, record)
            elif args.action == "complete":
                raise ValueError("run already completed")
        elif args.action == "check-prev":
            if not args.runs_dir:
                raise ValueError("--runs-dir required")
            required_run_id = None
            if args.target == "real":
                if not args.authorization_file:
                    raise ValueError("real stage requires authorization bound to previous run")
                required_run_id = read_json(args.authorization_file).get("previous_run_id")
                if not required_run_id:
                    raise ValueError("authorization lacks previous_run_id")
            result = approved_previous(args.runs_dir, args.stage, expected, required_run_id)
            if result is None:
                raise ValueError(f"no matching reviewed PASSED record for {args.stage} / {args.target}")
            print(result)
        else:
            if not args.authorization_file or not args.authorization_file.is_file():
                raise ValueError("real target requires --authorization-file")
            record = read_json(args.authorization_file)
            if args.target != "real" or record.get("target") != "real" or record.get("stage_id") != args.stage:
                raise ValueError("authorization target/stage mismatch")
            if any(record.get(key) != value for key, value in expected.items()):
                raise ValueError("authorization git/config/device/firmware mismatch")
            if not args.device_id or not args.firmware_id or not reviewed(record):
                raise ValueError("device, firmware and two independent reviews required")
            if not record.get("previous_run_id"):
                raise ValueError("authorization must bind a previous_run_id")
            if record.get("field_release_authorized") is not True:
                raise ValueError("field_release_authorized is not true")
            expires = datetime.fromisoformat(record["expires_at"].replace("Z", "+00:00"))
            if expires.tzinfo is None or expires <= datetime.now(timezone.utc):
                raise ValueError("authorization expired or lacks timezone")
            print(args.authorization_file)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        print(f"[rd_acceptance] BLOCKED: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
