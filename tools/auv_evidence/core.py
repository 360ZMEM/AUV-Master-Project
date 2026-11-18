"""Versioned files, immutable inputs and explicit provenance, without ROS."""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = "AUV-EVID-S0S6"
CONFIG = ROOT / "configs/auv_evidence"
NS_FIELDS = ("source_stamp_ns", "receive_monotonic_ns", "receive_utc_ns")
COMMON = ("run_id", "session_id", "source_id", "host_id", "boot_id", "clock_id",
          "record_id", "source_seq", *NS_FIELDS, "timestamp_kind", "value_valid",
          "missing_reason", "source_file", "source_offset", "source_kind")


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def uid(prefix):
    return f"{prefix}__{dt.datetime.now(dt.timezone.utc):%Y%m%dT%H%M%S%fZ}__{uuid.uuid4().hex[:12]}"


def digest(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def write_json(path, value):
    """Exclusive create, then fsync: existing evidence is never overwritten."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def registry():
    data = read_json(CONFIG / "registry.yaml")  # JSON is a YAML 1.2 subset.
    ids = [e["id"] for e in data["experiments"]]
    assets = [a["id"] for e in data["experiments"] for a in e["assets"]]
    if len(ids) != 31 or len(set(ids)) != len(ids) or len(set(assets)) != len(assets):
        raise ValueError("registry ID collision or missing experiment")
    return data


def experiment(eid):
    return next(e for e in registry()["experiments"] if e["id"] == eid)


def data_root():
    # The dedicated variable cannot accidentally inherit an AUV transport profile.
    return Path(os.environ.get("AUV_EVIDENCE_ROOT", ROOT / "artifacts/auv-evidence")).resolve()


def git(*args, cwd=ROOT):
    result = subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True,
                            env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
    return {"command": ["git", *args], "exit_code": result.returncode,
            "stdout": result.stdout, "stderr": result.stderr}


def snapshot():
    versions = {}
    for name in ("numpy", "scipy", "matplotlib", "pytest", "PyYAML", "Pillow", "mcap", "mcap-ros2-support", "rosbags", "lz4", "casadi", "py_trees"):
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = "UNAVAILABLE"
    files = [*Path(__file__).parent.rglob("*.py"), *CONFIG.rglob("*")]
    files += [ROOT / p for p in ("common/protocol.py", "common/enums.py", "common/physics.py",
              "brain_linux/src/auv_bridge/auv_bridge/arbiter.py",
              "brain_linux/src/auv_bridge/auv_bridge/autonomy_guard.py",
              "brain_linux/src/auv_bridge/auv_bridge/bridge_node.py",
              "brain_linux/src/auv_interfaces/msg/ArbiterStatus.msg",
              "AUV-Master-Mag/src/auv_mag_tracking/v2/fwhm.py",
              "AUV-Master-Mag/src/auv_mag_tracking/v2/config.py",
              "AUV-Master-Mag/src/auv_mag_tracking/v2/types.py")]
    files += [ROOT/'AUV-Master-Mag/src/auv_mag_tracking'/p for p in ('math_utils.py','__init__.py')]
    files += [ROOT/'common/sensor_extrinsics.py']
    return {"captured_utc": utc(), "platform": platform.platform(),
            "architecture": platform.machine(), "python": sys.version,
            "dependencies": versions, "head": git("rev-parse", "HEAD"),
            "status": git("status", "--short", "--branch"),
            "diff_stat": git("diff", "--stat"),
            "task_diff": git("diff","--",".gitignore","tools/README.md"),
            "submodule_gitlinks":{p:git("rev-parse",f"HEAD:{p}") for p in ('AUV-Master-Mag','hardware_wrappers/fangkong_adc')},
            "source_hashes": {str(p.relative_to(ROOT)): digest(p) for p in files if p.is_file()}}


def archive_sources(destination, environment):
    for relative in environment["source_hashes"]:
        source=ROOT/relative
        target=Path(destination)/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        with source.open('rb') as src,target.open('xb') as dst:
            dst.write(src.read())


def new_run(eid, *, source_kind="SYNTHETIC", run_mode="fixture", processing="DIRECT",
            session=None, config=None, external_source=None, feedback_kind=None):
    experiment(eid)
    if source_kind not in {"SYNTHETIC", "SIMULATION", "REAL"}:
        raise ValueError("mixed sources require separate runs, never implicit merging")
    rid = uid(eid)
    session = session or uid("AES")
    if not re.fullmatch(r"AES__[A-Za-z0-9_]+", session):
        raise ValueError("invalid session_id")
    category='host_measurements' if (config or {}).get('adapter')=='host_overhead' else {"SYNTHETIC": "synthetic", "SIMULATION": "simulation", "REAL": "historical"}[source_kind]
    if source_kind=='REAL' and (config or {}).get('adapter')=='tegrastats_process_v1':
        category='read_only_measurements'
    run = data_root() / category / rid
    run.mkdir(parents=True, exist_ok=False)
    for name in ("raw", "config_snapshot", "derived", "figures", "reports", "media"):
        (run / name).mkdir()
    environment = snapshot()
    write_json(run / "config_snapshot/environment.json", environment)
    # Uncommitted tooling must remain reproducible after later worktree edits.
    archive_sources(run/"config_snapshot/source",environment)
    write_json(run / "config_snapshot/config.json", config or {})
    write_json(run / "config_snapshot/registry.json", experiment(eid))
    write_json(run / "manifest.initial.yaml", {
        "schema_version": 1, "project_id": PROJECT, "experiment_id": eid,
        "run_id": rid, "session_id": session, "created_utc": utc(),
        "local_timezone": str(dt.datetime.now().astimezone().tzinfo),
        "operator_role": "offline_analyst", "run_mode": run_mode,
        "source_kind": source_kind, "processing_mode": processing,
        "execution_environment": (config or {}).get('process_capture_environment', 'offline_host'), "actuation_state": "NONE",
        "measurement_scope":(config or {}).get('measurement_scope','as declared source/experiment contract'),
        "feedback_kind": feedback_kind or ("UNKNOWN" if (external_source or {}).get('type') in {'rosbag_readonly_reference','csv_frozen_copy'} else "COMMAND_ONLY"), "reference_kind": "NONE",
        "field_release_authorized": False, "safety_review": "NOT_REQUESTED",
        "external_source": external_source, "firmware": "UNVERIFIED",
        "calibration": "UNVERIFIED", "devices": [], "interfaces": "OWN_PROCESS_STDOUT_STDERR_ONLY" if (config or {}).get('adapter')=='tegrastats_process_v1' else "FILES_ONLY",
        "site": (config or {}).get('process_capture_environment', 'offline_host'), "medium": "NOT_APPLICABLE", "fixture": "software_only" if run_mode=='fixture' else "NOT_APPLICABLE",
        "expected_sample_rate_hz": (config or {}).get("sample_rate_hz"),
        "threshold_source": "config_snapshot/config.json; fixture-only unless reviewed",
        "independent_reference": None, "interventions": [],
        "unavailable": ["physical_feedback", "target_timing", "human_safety_approval"]})
    return run


def seal(run, directory, name="checksums.sha256"):
    directory = Path(directory)
    paths = sorted(p for p in directory.rglob("*") if p.is_file() and p.name != name)
    with (directory / name).open("x") as stream:
        for p in paths:
            stream.write(f"{digest(p)}  {p.relative_to(run)}\n")


def finish_run(run, *, status="COMPLETE", reason=None):
    files = [p for p in (run / "raw").rglob("*") if p.is_file()]
    write_json(run / "manifest.final.yaml", {
        "status": status, "finished_utc": utc(), "exit_reason": reason,
        "raw_hashes": {str(p.relative_to(run)): digest(p) for p in files},
        "raw_files": len(files), "field_coverage": "validated in derived/quality.json",
        "actual_sample_rate_hz": None, "sample_rate_reason": "derive per stream; never assume",
        "physical_result": "NOT_RUN"})
    seal(run, run)


def verify(run):
    errors = []
    from . import media
    errors.extend(media.verify(run))
    external=read_json(run/'manifest.initial.yaml').get('external_source') or {}
    if external.get('type')=='pcap_frozen_copy':
        frozen=(run/external['frozen_path']).resolve()
        if not frozen.is_relative_to(run/'raw') or not frozen.is_file() or digest(frozen)!=external['sha256']:
            errors.append('PCAP frozen original differs from declared source hash')
    if external.get('type')=='csv_frozen_copy':
        frozen=run/external['frozen_path']
        if not frozen.is_file() or digest(frozen)!=external['sha256']:
            errors.append('CSV frozen original differs from source hash')
    if external.get('type')=='instrument_npz_frozen_copy':
        inventory_path=run/'raw/instrument_inventory.json'
        try:
            inventory=read_json(inventory_path) if inventory_path.exists() or read_json(run/'manifest.final.yaml')['status']=='COMPLETE' else {'frozen_paths':{}}
            for source,frozen_path in inventory['frozen_paths'].items():
                frozen=(run/frozen_path).resolve()
                if (not frozen.is_relative_to((run/'raw/originals').resolve()) or not frozen.is_file()
                        or digest(frozen)!=inventory['source_hashes'][source]):
                    errors.append('NPZ frozen original differs from declared source hash: '+source)
        except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
            errors.append('NPZ frozen inventory invalid: '+str(exc))
    if external.get('type')=='rosbag_readonly_reference':
        for reference in external['files']:
            p=Path(reference['path'])
            if not p.is_file() or digest(p)!=reference['sha256']:
                errors.append(f'external raw bag missing/changed: {p}')
    expected = read_json(run / "manifest.final.yaml")["raw_hashes"]
    for name, sha in expected.items():
        p = run / name
        if not p.is_file() or digest(p) != sha:
            errors.append(f"raw hash mismatch: {name}")
    current = {str(p.relative_to(run)) for p in (run / "raw").rglob("*") if p.is_file()}
    if current != set(expected):
        errors.append("raw inventory changed")
    for checksums in run.rglob("checksums.sha256"):
        for line in checksums.read_text().splitlines():
            sha, name = line.split("  ", 1)
            p = run / name
            if not p.is_file() or digest(p) != sha:
                errors.append(f"sealed hash mismatch: {name}")
    return errors


def find_run(rid):
    if not re.fullmatch(r"AE-S[0-6]-\d\d__[A-Za-z0-9_]+", rid):
        raise ValueError("invalid run_id")
    matches = list(data_root().glob(f"*/{rid}"))
    if len(matches) != 1:
        raise ValueError(f"run must resolve uniquely: {rid} ({len(matches)} matches)")
    return matches[0]


def revision(run, category):
    parent = run / category
    parent.mkdir(exist_ok=True)
    for index in range(1, 100000):
        path = parent / f"r{index:03d}"
        try:
            path.mkdir()
            return path
        except FileExistsError:
            continue
    raise ValueError("revision limit")


def latest(run, category, required):
    paths = sorted(p for p in (run / category).glob("r*") if (p / required).is_file())
    if not paths:
        raise ValueError(f"missing completed {category}/{required}")
    return paths[-1]


def write_csv(path, rows, fields=None):
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with Path(path).open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def read_records(path):
    path = Path(path)
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    if path.suffix == ".csv":
        with path.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        # CSV timestamps stay decimal strings; conversion never uses float.
        return rows
    raise ValueError("supported normalized inputs: .jsonl or .csv")


def offline_guard():
    """Process-wide audit hook. No sockets, shell, bridges or hardware subprocesses."""
    allowed_git = {"rev-parse", "status", "diff", "log", "submodule"}
    def guard(event, args):
        if event in {"socket.connect", "socket.bind", "socket.sendto", "socket.getaddrinfo", "os.system"}:
            raise PermissionError(f"OFFLINE denies {event}")
        if event == "subprocess.Popen":
            executable, argv = Path(str(args[0])).name, args[1]
            if executable.lower() in {'ffprobe', 'ffprobe.exe'}:
                from .video import allowed_subprocess
                if allowed_subprocess(args[0], argv):
                    return
            if executable in {"fc-list", "fc-match"}:
                return
            if executable == "git" and len(argv) > 1 and argv[1] in allowed_git:
                return
            from .tegrastats_capture import allowed_subprocess as allowed_capture
            if allowed_capture(args[0], argv):
                return
            raise PermissionError(f"OFFLINE denies subprocess {executable}")
    sys.addaudithook(guard)
