# -*- coding: utf-8 -*-
"""runs_import: 把 commissioning_u2/logs/ 既有平铺证据归档为 runs/（原件只读复制，永不移动/修改）。

用法:
  python runs_import.py            # dry-run，打印将创建的 run 与文件映射
  python runs_import.py --execute  # 实际归档
分组表 = W1 裁定（2026-11-22）：L1 三腿 / L0 离线验证 / R4 固化轮 PC104 半腿。
"""
from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path

from runs_adapter import REAL_RE, describe_run
from runs_common import make_manifest, next_run_id, runs_root, write_manifest

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
LOGS = HERE.parent / "logs"
REAL_DEPLOYMENT = REPO / "log" / "real_deployment"

GROUPS = [
    {
        "stage": "L0", "when": datetime(2026, 11, 21, 0, 8), "tag": "离线验证",
        "purpose": "U2 脚本套件 L0 级离线验证：构帧字节等价 + 限幅路径 + 安全门负测试（规程 §10）",
        "files": ["send_ckth_20261121_000818.jsonl", "send_ckth_20261121_000819.jsonl", "send_ckth_20261121_000909.jsonl"],
        "gates": {"regime": "A(G6未应用)", "nonzero": "禁止", "note": "纯离线 dry-run/负测试"},
        "thesis": ["S2:协议构帧字节等价证据"],
    },
    {
        "stage": "L1", "when": datetime(2026, 11, 21, 13, 23), "tag": "三腿联动",
        "purpose": "L1 通信审计实测（Jetson 中心，仅零包）：LegA 遥测 $AUV 145B ~10Hz / LegB 零包 10/10 forward blocked=0 / LegC PySide6 remote_fanout 87 零帧",
        "files": ["telemetry_20261121_132337.jsonl", "send_ckth_20261121_132406.jsonl", "pyside6_remote_fanout.log"],
        "gates": {"regime": "A(G6未应用)", "nonzero": "禁止(全程零包)", "fanout_arbiter": "allow_nonzero=False",
                  "stm32": "G3.5在位(台架电OFF,ST-Link背电)", "pc104": "G5/G5b v2/G5c在位"},
        "thesis": ["S1:实机链路全链贯通证据", "S2:fan-out零仲裁行为证据"],
    },
    {
        "stage": "R4", "when": datetime(2026, 11, 22, 15, 52), "tag": "固化轮PC104半腿",
        "purpose": "freeze_01-05 烧录后固化验证轮②③ PC104 侧半腿：R4b 前段零包 16/16 forward + R4c latch 过期语义（并行会话，实操记录 §2.31）",
        "files": ["send_ckth_20261122_155257.jsonl", "send_ckth_20261122_155456.jsonl", "telemetry_20261122_155216.jsonl"],
        # identity_*.log 属并行会话在办证据（轮①待补 RD_FIRMWARE_ID），暂不归档以免快照半态；
        # 并行会话收口后由操作员决定追补（run 目录允许追加 raw 需重算 manifest SHA，见 runs_common）。
        "gates": {"regime": "A→B过渡(freeze_01-05已烧录,轮4未完)", "nonzero": "禁止",
                  "pc104": "freeze_01-05在镜像(轮①身份终确PASS)", "stm32": "SWD阻塞(DEV_USB_COMM_ERR)待复"},
        "thesis": ["S3:固化补丁在位性证据(身份符号)"],
    },
]


def real_deployment_groups() -> list[dict]:
    """Map flat real_deployment run directories without changing the originals."""
    groups = []
    if not REAL_DEPLOYMENT.is_dir():
        return groups
    for source in sorted(REAL_DEPLOYMENT.iterdir()):
        if not source.is_dir():
            continue
        desc = describe_run(source)
        match = REAL_RE.match(source.name)
        if desc is None or match is None:
            continue
        files = [p.name for p in sorted(source.iterdir()) if p.is_file() and p.name != "manifest.yaml"]
        groups.append({
            "stage": desc.stage.split("_", 1)[0],
            "when": datetime.strptime(match.group("stamp"), "%Y%m%d_%H%M%S"),
            "tag": desc.target or "legacy",
            "purpose": f"real_deployment {desc.detail} target={desc.target}",
            "files": files,
            "gates": {},
            "thesis": [],
            "source_dir": source,
            "source_kind": "real_deployment",
            "source_name": source.name,
        })
    return groups


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--execute", action="store_true", help="实际归档（默认 dry-run）")
    ap.add_argument("--source", choices=["all", "logs", "real_deployment"], default="all")
    ap.add_argument("--real-run", default="", help="仅映射指定 real_deployment 目录名")
    a = ap.parse_args()
    root = runs_root()
    groups = []
    if a.source in {"all", "logs"}:
        for item in GROUPS:
            groups.append(dict(item, source_dir=LOGS, source_kind="logs", source_name="logs"))
    if a.source in {"all", "real_deployment"}:
        groups.extend(g for g in real_deployment_groups()
                      if not a.real_run or g["source_name"] == a.real_run)
    if a.execute:
        root.mkdir(parents=True, exist_ok=True)
    reserved: set[str] = set()
    for g in groups:
        rid = next_run_id(root, g["stage"], g["tag"], g["when"], reserved)
        reserved.add(rid)
        run_dir = root / rid
        existed = run_dir.is_dir() and (run_dir / "manifest.yaml").is_file()
        print(f"\n[{ 'SKIP(已存在)' if existed and not a.execute else ('EXISTS' if existed else 'PLAN') }] {rid}")
        for fn in g["files"]:
            src = g["source_dir"] / fn
            mark = "OK" if src.is_file() else "MISSING"
            print(f"    {mark}  {g['source_name']}/{fn}  ->  runs/{rid}/raw/{fn}")
        if existed or not a.execute:
            continue
        (run_dir / "raw").mkdir(parents=True)
        (run_dir / "config").mkdir()
        (run_dir / "derived").mkdir()
        raws = []
        for fn in g["files"]:
            src = g["source_dir"] / fn
            if src.is_file():
                shutil.copy2(src, run_dir / "raw" / fn)  # 只读复制，原件不动
                raws.append(run_dir / "raw" / fn)
        notes = f"runs_import 归档自 {g['source_name']}/（原件保留）；created 时间=证据文件时间"
        if g["source_kind"] in {"logs", "real_deployment"}:
            notes += "；gates 为导入记录快照，须结合本次实测复核，不等同于当前状态"
        m = make_manifest(rid, g["stage"], g["purpose"], raws,
                          notes=notes, gates=g["gates"], thesis_links=g["thesis"], tool="runs_import")
        m["created_utc"] = g["when"].strftime("%Y-%m-%dT%H:%M:%S+08:00")
        m["imported_utc"] = datetime.now().astimezone().isoformat(timespec="seconds")
        m["source_kind"] = g["source_kind"]
        m["record_status"] = "IMPORTED_LEGACY_SNAPSHOT"
        m["source_path"] = str(g["source_dir"].resolve())
        write_manifest(run_dir, m)
        print(f"    MANIFEST 写入 {run_dir/'manifest.yaml'}")
    if not a.execute:
        print("\n(dry-run；加 --execute 实际归档。原件永不移动/修改。)")


if __name__ == "__main__":
    main()
