"""Read-only host discovery and tolerant tegrastats parsing. No tool execution."""
from __future__ import annotations

import platform
import re
import shutil
from pathlib import Path


def parse_tegrastats(line):
    result = {"raw": line.rstrip("\n"), "temperatures_c": {}, "power_w": {}, "unknown_fields_preserved": True}
    # Whole-label starts prevent quadratic retries inside an unknown long token.
    for label, value in re.findall(r"(?<![\w-])([A-Za-z][\w-]*)@(-?[\d.]+)C\b", line):
        result["temperatures_c"][label] = float(value)
    for label, value, average in re.findall(r"(?<![\w-])([A-Za-z][\w-]*)\s+(\d+)mW/(\d+)mW", line):
        result["power_w"][label] = {"instant_w": int(value)/1000, "average_w": int(average)/1000}
    ram = re.search(r"RAM\s+(\d+)/(\d+)MB", line)
    result["ram_mb"] = {"used": int(ram[1]), "total": int(ram[2])} if ram else None
    cpu = re.search(r"CPU\s+\[([^]]+)\]", line)
    result["cpu_cores"] = []
    if cpu:
        for core in cpu[1].split(","):
            match = re.fullmatch(r"(\d+)%@(\d+)", core.strip())
            result["cpu_cores"].append({"online": core.strip() != "off", "raw": core,
              "utilization_percent": int(match[1]) if match else None, "frequency_mhz": int(match[2]) if match else None})
    gpu = re.search(r"GR3D_FREQ\s+(\d+)%(?:@(?:\[([^]]+)\]|(\d+)))?", line)
    result["gpu"] = {"utilization_percent": int(gpu[1]), "frequency_raw": gpu[2] or gpu[3]} if gpu else None
    result["parse_status"] = "PASS" if ram or cpu or result["temperatures_c"] or result["power_w"] else "UNRECOGNIZED"
    result["missing"] = [key for key in ("ram_mb", "cpu_cores", "gpu", "temperatures_c", "power_w") if not result[key]]
    return result


def read_node(path):
    try:
        return {"status": "AVAILABLE", "path": str(path), "raw": path.read_text().strip()}
    except PermissionError:
        return {"status": "PERMISSION_DENIED", "path": str(path)}
    except OSError:
        return {"status": "UNAVAILABLE", "path": str(path)}


def capabilities(sysroot=Path("/sys")):
    model = read_node(Path("/proc/device-tree/model"))
    jetson = model.get("status") == "AVAILABLE" and any(s in model.get("raw", "").lower() for s in ("jetson", "orin"))
    thermal = [{"type": read_node(p / "type"), "temperature": read_node(p / "temp"),
                "temperature_native_unit": "millidegree_C (thermal sysfs)", "role": "label_only_not_assumed_cpu"}
               for p in sorted((sysroot / "class/thermal").glob("thermal_zone*"))]
    hwmon = []
    for path in sorted((sysroot / "class/hwmon").glob("hwmon*")):
        hwmon.append({"name": read_node(path / "name"),
                      "labels": [read_node(p) for p in sorted(path.glob("*_label"))],
                      "inputs": [read_node(p) for p in sorted(path.glob("*_input"))],
                      "conversion": "UNVERIFIED per-driver; native values retained"})
    return {"platform": platform.platform(), "architecture": platform.machine(), "device_model": model,
            "jetson": "AVAILABLE" if jetson else "UNAVAILABLE",
            "tegrastats_tool": "AVAILABLE" if shutil.which("tegrastats") else "UNAVAILABLE",
            "thermal": thermal, "hwmon": hwmon, "safety_review": "NOT_REQUESTED",
            "target_validation": "NOT_RUN", "HANDOFF": "AE-S3-04: verify model/carrier/BSP, labels/units, read-only profile, timing and recorder overhead on Jetson",
            "nvpmodel_query": "NOT_RUN", "jetson_clocks_query": "NOT_RUN",
            "field_release_authorized": False}
