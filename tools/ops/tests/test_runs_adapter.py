# -*- coding: utf-8 -*-
"""Stdlib-only regression tests for Jetson evidence adapters."""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

OPS = Path(__file__).resolve().parents[1]
if str(OPS) not in sys.path:
    sys.path.insert(0, str(OPS))

import runs_adapter as adapter  # noqa: E402
import runs_common as common  # noqa: E402
import runs_import as importer  # noqa: E402
import runs_report as report  # noqa: E402


class AdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo_patch = mock.patch.object(adapter, "REPO_ROOT", self.root)
        self.repo_patch.start()
        self.env_patch = mock.patch.dict(os.environ, {"AUV_RUNS": str(self.root / "runs")})
        self.env_patch.start()

    def tearDown(self) -> None:
        self.env_patch.stop()
        self.repo_patch.stop()
        self.tmp.cleanup()

    def _write(self, path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _probe_run(self) -> Path:
        run = self.root / ".runtime/auv/runs/L2J-20261201-001_probe"
        records = [
            {"ts": 1.0, "kind": "start", "stage": "L2", "channel": "main", "hz": 10.0},
            {"ts": 1.1, "kind": "command", "command": {"linear_x": 0.5, "linear_z": 0.0}},
            {"ts": 1.2, "kind": "zero", "command": {"linear_x": 0.0, "linear_z": 0.0}},
            {"ts": 1.3, "kind": "sim_feedback", "channel": "main", "value": 0.4},
            {"ts": 1.4, "kind": "summary", "stage": "L2", "channel": "main", "status": "PASS_SIM", "frames": 1},
        ]
        self._write(run / "probe.jsonl", "".join(json.dumps(r) + "\n" for r in records))
        self._write(run / "probe.summary.json", json.dumps(records[-1]))
        return run

    def test_probe_manifest_is_in_place_and_loads_all_kinds(self) -> None:
        run = self._probe_run()
        before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in run.iterdir()}
        manifest = adapter.ensure_manifest(run)
        self.assertTrue(manifest.is_file())
        self.assertFalse((run / "raw").exists())
        after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in run.iterdir() if p.name != "manifest.yaml"}
        self.assertEqual(before, after)
        data = adapter.load_adapted_data(run)
        self.assertEqual(data.summary["status"], "PASS_SIM")
        self.assertEqual([v for _, v in data.channels["probe_command"]], [0.5])
        self.assertEqual([v for _, v in data.channels["probe_zero"]], [0.0])
        self.assertEqual([v for _, v in data.channels["probe_sim_feedback"]], [0.4])
        self.assertEqual(data.metrics["probe_record_counts"]["summary"], 1)
        self.assertEqual(adapter.find_run(run.name), run)

    def test_real_s0_s1_and_s2_adapters(self) -> None:
        base = self.root / "log/real_deployment"
        s0 = base / "20261201_010101_123456789_S0_static_preflight_mock"
        self._write(s0 / "metadata.txt", "stage=S0_static_preflight\ntarget=mock\nstarted_at=2026-12-01T01:01:01+08:00\nduration_s=1\n")
        self._write(s0 / "02_pytest_bridge.log", "39 passed in 0.56s\n")
        self._write(s0 / "03_protocol_roundtrip.log", "ok: roundtrip 72B and parsed.\n")
        adapter.ensure_manifest(s0)
        data0 = adapter.load_adapted_data(s0)
        self.assertEqual(data0.channels["s0_passed_tests"][0][1], 39.0)
        self.assertEqual(data0.channels["s0_roundtrip_ok"][0][1], 1.0)

        s1 = base / "20261201_010102_123456789_S1_link_audit_mock"
        self._write(s1 / "metadata.txt", "stage=S1_link_audit\ntarget=mock\nstarted_at=2026-12-01T01:01:02+08:00\nduration_s=5\n")
        self._write(s1 / "vxworks.log", "Main_Ctrl_Task_Count_No:10\nWD_Depth:12.500000\n")
        adapter.ensure_manifest(s1)
        data1 = adapter.load_adapted_data(s1)
        self.assertEqual(data1.channels["s1_depth_m"][0][1], 12.5)
        self.assertEqual(data1.metrics["s1_timebase"], "metadata_duration")

        s2 = base / "20261201_010103_123456789_S2_static_actuator_mock"
        self._write(s2 / "metadata.txt", "stage=S2_static_actuator\ntarget=mock\n")
        self._write(s2 / "polarity_samples.csv", "t,ctrl_mode,motor1_rpm,motor2_rpm,depth_m,heading_deg,pitch_deg,roll_deg\n100,238,10,0,12,1,2,3\n101,238,20,0,12,2,3,4\n")
        adapter.ensure_manifest(s2)
        data2 = adapter.load_adapted_data(s2)
        self.assertEqual(data2.metrics["polarity_motor1_rpm_span"], 10.0)
        self.assertEqual(len(data2.channels["polarity_heading_deg"]), 2)

    def test_unsupported_logs_fail_explicitly(self) -> None:
        run = self.root / "log/real_deployment/20261201_010101_123456789_S1_link_audit_mock"
        self._write(run / "metadata.txt", "stage=S1_link_audit\ntarget=mock\n")
        self._write(run / "vxworks.log", "nothing recognizable here\n")
        adapter.ensure_manifest(run)
        with self.assertRaises(adapter.UnsupportedRun):
            adapter.load_adapted_data(run)

    def test_external_derived_registration_does_not_crash(self) -> None:
        run = self._probe_run()
        adapter.ensure_manifest(run)
        external = self.root / "outside/metrics.json"
        external.parent.mkdir()
        external.write_text('{"frames": 1}\n', encoding="utf-8")
        inside = run / "derived/panel_probe.png"
        inside.parent.mkdir()
        inside.write_bytes(b"png")
        common.append_derived(run, [external, inside], "test")
        derived = common.read_manifest(run)["derived"]
        entries = {item["file"]: item for item in derived}
        self.assertTrue(entries[str(external.resolve())]["external"])
        self.assertEqual(entries[str(external.resolve())]["sha256"], common.sha256_file(external))
        self.assertFalse(entries["derived/panel_probe.png"].get("external", False))

    def test_report_creates_derived_and_rejects_unknown_without_manifest(self) -> None:
        run = self._probe_run()
        with mock.patch.object(sys, "argv", ["runs_report.py", str(run)]), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                report.main()
        self.assertFalse((run / "derived").exists())
        adapter.ensure_manifest(run)
        common.append_derived(run, [], "test")
        self.assertIsInstance(common.read_manifest(run).get("gates"), dict)
        with mock.patch.object(sys, "argv", ["runs_report.py", str(run)]), contextlib.redirect_stdout(io.StringIO()):
            report.main()
        self.assertTrue((run / "derived/report.html").is_file())
        self.assertIn("derived/report.html", [d["file"] for d in common.read_manifest(run)["derived"]])
        unknown = self.root / "unknown"
        unknown.mkdir()
        with mock.patch.object(sys, "argv", ["runs_report.py", str(unknown)]), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                report.main()
        self.assertFalse((unknown / "derived").exists())

    def test_import_real_deployment_copies_originals(self) -> None:
        source = self.root / "log/real_deployment/20261201_010101_123456789_S0_static_preflight_mock"
        self._write(source / "metadata.txt", "stage=S0_static_preflight\ntarget=mock\n")
        log = self._write(source / "02_pytest_bridge.log", "1 passed\n")
        canonical = self.root / "runs"
        with mock.patch.object(importer, "REAL_DEPLOYMENT", source.parent), \
                mock.patch.object(importer, "runs_root", return_value=canonical), \
                mock.patch.object(sys, "argv", ["runs_import.py", "--execute", "--source", "real_deployment"]), \
                contextlib.redirect_stdout(io.StringIO()):
            importer.main()
        imported = list(canonical.glob("S0-*/manifest.yaml"))
        self.assertEqual(len(imported), 1)
        run = imported[0].parent
        self.assertTrue((run / "raw/02_pytest_bridge.log").is_file())
        self.assertTrue(log.is_file())
        manifest = common.read_manifest(run)
        self.assertEqual(manifest["source_kind"], "real_deployment")
        self.assertNotIn("verdict", manifest)

    @unittest.skipUnless(importlib.util.find_spec("matplotlib") and importlib.util.find_spec("numpy"),
                         "plot CLI test requires optional matplotlib/numpy")
    def test_plot_cli_external_out_and_no_data_failure(self) -> None:
        run = self.root / "log/real_deployment/20261201_010101_123456789_S1_link_audit_mock"
        self._write(run / "metadata.txt", "stage=S1_link_audit\ntarget=mock\nduration_s=1\n")
        self._write(run / "vxworks.log", "WD_Depth:12.0\nWD_Depth:12.5\n")
        out = self.root / "outside_plot"
        env = dict(os.environ, AUV_RUNS=str(self.root / "runs"), MPLBACKEND="Agg")
        result = subprocess.run([sys.executable, str(OPS / "runs_plot.py"), str(run), "--out", str(out)],
                                cwd=OPS.parents[1], env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((out / "metrics.json").is_file())
        self.assertTrue(list(out.glob("panel_*.png")))
        derived = common.read_manifest(run)["derived"]
        self.assertTrue(any(d.get("external") and d["file"].endswith("metrics.json") for d in derived))

        empty = self.root / "log/real_deployment/20261201_010102_123456789_S1_link_audit_mock"
        self._write(empty / "metadata.txt", "stage=S1_link_audit\ntarget=mock\n")
        self._write(empty / "vxworks.log", "unsupported text\n")
        empty_out = self.root / "empty_plot"
        result = subprocess.run([sys.executable, str(OPS / "runs_plot.py"), str(empty), "--out", str(empty_out)],
                                cwd=OPS.parents[1], env=env, text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("UNSUPPORTED", result.stdout + result.stderr)
        self.assertFalse((empty_out / "metrics.json").exists())


if __name__ == "__main__":
    unittest.main()
