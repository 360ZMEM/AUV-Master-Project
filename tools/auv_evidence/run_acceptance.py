#!/usr/bin/env python3
"""Run only enumerated offline checks; persist commands, exit codes and output."""
from __future__ import annotations

import json
import argparse
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all-stages", action="store_true")
    parser.add_argument("--reuse", action="store_true", help="reuse sealed raw; create new derived revisions")
    parser.add_argument("--plots-only", action="store_true", help="re-render existing analysis and reports; still audit, no new raw")
    args = parser.parse_args()
    destination = core.data_root() / "acceptance" / core.uid("offline")
    destination.mkdir(parents=True)
    core.write_json(destination / "environment.json", core.snapshot())
    commands = []
    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", MPLBACKEND="Agg")
    def execute(args, *, expected=0):
        start = time.monotonic()
        proc = subprocess.run(args, cwd=core.ROOT, env=env, text=True, capture_output=True)
        index = len(commands)
        (destination / f"{index:03d}.stdout.log").write_text(proc.stdout)
        (destination / f"{index:03d}.stderr.log").write_text(proc.stderr)
        entry = {"argv": args, "cwd": str(core.ROOT), "utc": core.utc(), "duration_s": time.monotonic()-start,
                 "exit_code": proc.returncode, "expected_exit_code": expected, "passed": proc.returncode == expected,
                 "stdout": f"{index:03d}.stdout.log", "stderr": f"{index:03d}.stderr.log"}
        commands.append(entry)
        with (destination / "commands.jsonl").open("a") as stream:
            stream.write(json.dumps(entry)+"\n")
            stream.flush()
        print(json.dumps(entry), flush=True)
        if proc.returncode != expected:
            print(proc.stderr[-3000:], flush=True)
        return proc
    cli = [sys.executable, "tools/auv_evidence/ae.py"]
    def fixture_run(eid,scenario):
        if args.reuse:
            from tools.auv_evidence.pipeline import runs
            candidates = [r for r in runs() if r.name.startswith(eid+"__") and (r/"manifest.final.yaml").is_file()
                          and core.read_json(r/"manifest.final.yaml")["status"]=="COMPLETE"
                          and core.read_json(r/"config_snapshot/config.json").get("scenario")==scenario]
            if candidates:
                return candidates[-1].name
        proc=execute(cli+["fixture","--id",eid,"--scenario",scenario,"--seed","42"])
        return json.loads(proc.stdout)["run_id"] if proc.returncode==0 else None
    execute(cli + ["init"])
    execute(cli + ["doctor", "--offline"])
    execute(cli + ["prepare", "--id", "AE-S3-02", "--mode", "offline"])
    run_ids = []
    def process_run(rid):
        if args.plots_only:
            from tools.auv_evidence.pipeline import raw_path
            run=core.find_run(rid)
            eid=core.read_json(run/'manifest.initial.yaml')['experiment_id']
            for asset in core.experiment(eid)['assets']:
                if asset['kind']=='F':
                    execute(cli+['plot','--run',rid,'--figure',asset['id']])
            execute(cli+['report','--run',rid,'--audience','both'])
        else:
            execute(cli+['run','--run',rid])
    for scenario in ("stale_then_recover", "frozen_source_live_packets", "disconnect", "reordered_duplicate", "solver_timeout", "no_packets"):
        rid = fixture_run("AE-S3-02",scenario)
        if rid is None:
            continue
        run_ids.append(rid)
        process_run(rid)
    if args.all_stages:
        from tools.auv_evidence.stages import CONTRACTS
        for eid in CONTRACTS:
            execute(cli+["prepare","--id",eid,"--mode","offline"])
            rid=fixture_run(eid,"default")
            if rid is not None:
                run_ids.append(rid)
                process_run(rid)
    execute([sys.executable, "-m", "pytest", "-q", "tools/auv_evidence/tests", "tests/test_protocol_contract.py",
             "brain_linux/src/auv_bridge/test/test_arbiter.py", "--junitxml=" + str(destination / "pytest.xml")])
    execute(cli + ["audit", "--id", core.PROJECT])
    execute(cli + ["collect", "--id", "AE-S3-04", "--live-passive"], expected=2)
    result = {"commands": commands, "run_ids": run_ids, "status": "PASS" if all(c["passed"] for c in commands) else "FAIL",
              "target_tests": "NOT_RUN", "physical_tests": "NOT_RUN", "field_release_authorized": False}
    core.write_json(destination / "acceptance.json", result)
    core.seal(destination,destination)
    print(json.dumps({"output": str(destination), "status": result["status"]}))
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
