#!/usr/bin/env python3
"""Run offline desktop checks on the current host, using loopback UDP only."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import runpy
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
CONSOLE = ROOT / "console_soft/auv_console_pyside6"
ADC = ROOT / "hardware_wrappers/fangkong_adc"


def gui_check(mode: str, output: Path) -> None:
    if mode == "adc":
        sys.path.insert(0, str(ADC))
        from PySide6.QtWidgets import QApplication
        from config.config_manager import load_merged_config
        from core.acquisition_controller import AcquisitionController
        from gui.main_window import MainWindow

        app = QApplication([])
        config = load_merged_config(ADC / "config/default_config.yaml")
        config.network.host = "127.0.0.1"
        config.runtime.auto_start = False
        config.storage.enabled = False
        controller = AcquisitionController(config)
        window = MainWindow(controller)
        try:
            window.resize(1280, 800)
            window.show()
            for _ in range(5):
                app.processEvents()
                window.refresh()
            assert window.grab().save(str(output / "adc.png"))
        finally:
            window.close()
            controller.shutdown()
        print("PASS: ADC window; acquisition was not started")
    elif mode == "pcap":
        sys.path.insert(0, str(CONSOLE))
        from PySide6.QtCore import QCoreApplication
        from src.utils.offline_replay import PcapReplayWorker

        app = QCoreApplication([])
        counts = {}
        for name in ["PC104.pcapng", "PC104抓包结果.pcapng"]:
            worker = PcapReplayWorker(str(CONSOLE / name), 0)
            assert worker.get_packet_count() > 0
            received = []
            worker.packet_received.connect(received.append)
            worker.run()
            assert len(received) == worker.get_packet_count()
            assert all(packet.startswith(b"$AUV\x91") for packet in received)
            counts[name] = len(received)
        (output / "pcap-result.json").write_text(
            json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8")
        print("PASS: local PCAP in-process replay", counts)
    else:
        path = CONSOLE / "tests/test_button_udp_smoke.py"
        spec = importlib.util.spec_from_file_location("button_smoke", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.MainWindow.load_console_config = lambda self: {}
        module._patch_configuration({
            "console_ip": "127.0.0.1", "console_port": 55365,
            "auv_ip": "127.0.0.1", "auv_port": 55364,
        })
        if mode == "buttons":
            sys.argv = [str(path), "--console-ip", "127.0.0.1",
                        "--auv-ip", "127.0.0.1", "--console-port", "55365",
                        "--auv-port", "55364"]
            raise SystemExit(module.main())
        sys.argv = ["gui_console_dlt_probe.py", "--output-dir",
                    str(output / mode), "--theme", mode]
        runpy.run_path(str(ROOT / "tools/gui_console_dlt_probe.py"), run_name="__main__")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--desktop", action="store_true",
                        help="Use native Qt windows (default: offscreen)")
    parser.add_argument("--output-dir", type=Path,
                        help="New output directory; existing directories are refused")
    parser.add_argument("--worker", choices=["light", "dark", "buttons", "adc", "pcap"],
                        help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        gui_check(args.worker, args.output_dir.resolve())
        return 0
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = (args.output_dir or ROOT / ".auv_data" / ("desktop-smoke-" + stamp)).resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "data").mkdir()
    env = dict(os.environ, QT_API="pyside6", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONUTF8="1",
               MPLBACKEND="Agg", AUV_DATA_ROOT=str(output / "data"),
               PYTHONPATH=os.pathsep.join([str(ROOT), str(CONSOLE)]))
    env["QT_QPA_PLATFORM"] = (
        {"win32": "windows", "darwin": "cocoa"}.get(sys.platform, "xcb")
        if args.desktop else "offscreen")
    commands = [
        ("dependencies", [sys.executable, "-m", "pip", "check"], ROOT),
        ("portable-tests", [sys.executable, "-m", "pytest", "-q",
                            "tests/test_protocol_contract.py",
                            "tests/test_inspection_defense_layout.py",
                            "tests/test_tmr_headless_analysis.py",
                            "console_soft/auv_console_pyside6/tests/test_inspection_operational_view.py",
                            "--junitxml=" + str(output / "portable-tests.xml")], ROOT),
        ("adc-tests", [sys.executable, "-m", "pytest", "-q", "tests",
                       "--junitxml=" + str(output / "adc-tests.xml")], ADC),
    ]
    commands += [("gui-" + mode, [sys.executable, str(Path(__file__).resolve()),
                                  "--worker", mode, "--output-dir", str(output)], ROOT)
                 for mode in ["light", "dark", "buttons", "adc", "pcap"]]
    records = []
    versions = {}
    for name in ["PySide6", "numpy", "pyqtgraph", "pytest", "mcap", "eclipse-zenoh"]:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    result = dict(host=platform.platform(), python=sys.executable, versions=versions,
                  started_utc=stamp, qt_platform=env["QT_QPA_PLATFORM"],
                  scope="Current-host offline tests, synthetic GUI and loopback UDP only",
                  field_release_authorized=False, commands=records)
    for name, command, cwd in commands:
        start = time.monotonic()
        with (output / (name + ".log")).open("w", encoding="utf-8") as log:
            try:
                proc = subprocess.run(command, cwd=cwd, env=env, stdout=log,
                                      stderr=subprocess.STDOUT, timeout=120)
                code = proc.returncode
            except subprocess.TimeoutExpired:
                log.write("\nFAILED: command exceeded 120 seconds\n")
                code = 124
        record = dict(name=name, command=command, cwd=str(cwd), exit_code=code,
                      seconds=round(time.monotonic() - start, 3))
        records.append(record)
        result["status"] = "RUNNING"
        (output / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(record), flush=True)
    failed = any(record["exit_code"] for record in records)
    result["status"] = "FAIL" if failed else "PASS"
    (output / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(str(output / "result.json"))
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
