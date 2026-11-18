#!/usr/bin/env python3
"""Offline checks for the proposed real-hardware IP contract.

This script reads repository files and (optionally) local interface addresses.
It never opens a network connection or sends a control packet.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "config/real_network_contract.json"


def contains(path: str, expected: str, errors: list[str]) -> None:
    content = (ROOT / path).read_text(encoding="utf-8", errors="replace")
    if expected not in content:
        errors.append(f"{path}: missing {expected!r}")


def check_host_ip(role: str, address: str, subnet: ipaddress.IPv4Network, errors: list[str]) -> None:
    try:
        if sys.platform == "linux":
            result = subprocess.run(
                ["ip", "-j", "-4", "addr", "show"],
                check=True, capture_output=True, text=True,
            )
            records = [
                (item.get("local"), item.get("prefixlen"), interface.get("ifname"), interface.get("operstate"))
                for interface in json.loads(result.stdout)
                for item in interface.get("addr_info", [])
            ]
        elif sys.platform == "win32":
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command",
                 "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
                 "Get-NetIPAddress -AddressFamily IPv4 | Select-Object IPAddress,PrefixLength,InterfaceAlias,AddressState | ConvertTo-Json -Compress"],
                check=True, capture_output=True,
            )
            items = json.loads(result.stdout.decode("utf-8-sig"))
            if isinstance(items, dict):
                items = [items]
            records = [(item.get("IPAddress"), item.get("PrefixLength"), item.get("InterfaceAlias"), item.get("AddressState")) for item in items]
        else:
            errors.append(f"--check-host-role is unsupported on {sys.platform}")
            return
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        errors.append(f"cannot inspect local IPv4 addresses: {exc}")
        return
    if not any(ip == address and prefix == 24 and name not in {"lo", "Loopback Pseudo-Interface 1"}
               and state in {"UP", "Preferred", 4} for ip, prefix, name, state in records):
        matching = [(ip, prefix, state) for ip, prefix, _, state in records if ip == address]
        errors.append(f"{role} must own active {address}/24 on a non-loopback interface; matching={matching or 'none'}")
    overlapping = [ip for ip, _, _, _ in records if ip and ip != address and ipaddress.ip_address(ip) in subnet]
    if overlapping:
        errors.append(f"additional local addresses in {subnet} may create ambiguous routing: {overlapping}")


def check_contract(host_role: str | None = None) -> list[str]:
    data = json.loads(CONTRACT.read_text(encoding="utf-8"))
    hosts = data["hosts"]
    ports = data["ports"]
    errors: list[str] = []
    subnet = ipaddress.ip_network(data["subnet"])
    if len(set(hosts.values())) != len(hosts):
        errors.append("host addresses are not unique")
    for role, address in hosts.items():
        if ipaddress.ip_address(address) not in subnet:
            errors.append(f"{role}={address} is outside {subnet}")

    pc, jetson, adc, pc104, stm32 = (
        hosts[key] for key in ("pc", "jetson", "adc", "pc104", "stm32")
    )
    checks = [
        ("console_soft/auv_console_pyside6/console_config.yaml", 'local_ip: "127.0.0.1"'),
        ("console_soft/auv_console_pyside6/console_config.yaml", 'amd_ip: "127.0.0.1"'),
        ("console_soft/auv_console_pyside6/console_config.pc104_remote_fanout.yaml", f'local_ip: "{pc}"'),
        ("console_soft/auv_console_pyside6/console_config.pc104_remote_fanout.yaml", f'router_ip: "{jetson}"'),
        ("console_soft/auv_console_pyside6/console_config.pc104_remote_fanout.yaml", f'amd_ip: "{jetson}"'),
        ("console_soft/auv_console_pyside6/console_config.pc104_remote_fanout.yaml", f"local_port: {ports['pc_console_udp']}"),
        ("console_soft/auv_console_pyside6/console_config.pc104_remote_fanout.yaml", f"amd_port: {ports['jetson_console_ingress']}"),
        ("console_soft/auv_console_pyside6/src/utils/config_manager.py", f"'console_ip': '{pc}'"),
        ("console_soft/auv_console_pyside6/src/utils/config_manager.py", f"'auv_ip': '{jetson}'"),
        ("scripts/start_pc104_fanout_concurrent.sh", f"--listen-host {jetson}"),
        ("scripts/start_pc104_fanout_concurrent.sh", "--cmd-host 127.0.0.1"),
        ("scripts/start_pc104_fanout_concurrent.sh", f"--remote-cmd-host {jetson}"),
        ("scripts/start_pc104_fanout_concurrent.sh", f"--remote-console-host {pc}"),
        ("scripts/start_pc104_fanout_concurrent.sh", f"--subscriber remote-console={pc}:{ports['pc_console_udp']}"),
        ("scripts/start_pc104_fanout_concurrent.sh", f"--pc104-host {pc104}"),
        ("brain_linux/config/magnetic_wrapper_fangkong.yaml", f"device_host: {adc}"),
        ("hardware_wrappers/fangkong_adc/config/default_config.yaml", f'host: "{adc}"'),
        ("hardware_wrappers/fangkong_adc/config/user_config.yaml", f"host: {adc}"),
        ("hardware_wrappers/fangkong_adc/config/runtime_paths.py", f'DEFAULT_DEVICE_HOST = "{adc}"'),
        ("brain_linux/src/auv_control/auv_decision_ros/fangkong_adc_client.py", f'DEFAULT_MAIN_REPO_DEVICE_HOST = "{adc}"'),
        ("csd_vx6.8_lastest/com.c", f'UIControllerIP "{jetson}"'),
        ("csd_vx6.8_lastest/com.c", f'FMCUIP "{stm32}"'),
    ]
    for path, expected in checks:
        contains(path, expected, errors)

    port_set = (ROOT / "console_soft/auv_console_pyside6/config/port_set.txt").read_text(encoding="utf-8").splitlines()
    if port_set[2:6] != [pc, str(ports["pc_console_udp"]), jetson, str(ports["jetson_console_ingress"])]:
        errors.append("console_soft/auv_console_pyside6/config/port_set.txt: PC/Jetson endpoint mismatch")
    if host_role:
        check_host_ip(host_role, hosts[host_role], subnet, errors)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-host-role", choices=("pc", "jetson"))
    args = parser.parse_args()
    errors = check_contract(args.check_host_role)
    if errors:
        for error in errors:
            print(f"IP CONTRACT FAIL: {error}", file=sys.stderr)
        return 1
    print("IP CONTRACT OK: PC .10 / Jetson .11 / ADC .12 / STM32 .30 / PC104 .101")
    if args.check_host_role:
        print(f"Local {args.check_host_role} IPv4 address verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
