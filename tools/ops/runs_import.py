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

from runs_common import make_manifest, next_run_id, read_manifest, runs_root, write_manifest

HERE = Path(__file__).resolve().parent
LOGS = HERE.parent / "logs"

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


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--execute", action="store_true", help="实际归档（默认 dry-run）")
    a = ap.parse_args()
    root = runs_root()
    root.mkdir(parents=True, exist_ok=True)
    for g in GROUPS:
        rid = next_run_id(root, g["stage"], g["tag"], g["when"])
        run_dir = root / rid
        existed = run_dir.is_dir() and (run_dir / "manifest.yaml").is_file()
        print(f"\n[{ 'SKIP(已存在)' if existed and not a.execute else ('EXISTS' if existed else 'PLAN') }] {rid}")
        for fn in g["files"]:
            src = LOGS / fn
            mark = "OK" if src.is_file() else "MISSING"
            print(f"    {mark}  logs/{fn}  ->  runs/{rid}/raw/{fn}")
        if existed or not a.execute:
            continue
        (run_dir / "raw").mkdir(parents=True)
        (run_dir / "config").mkdir()
        (run_dir / "derived").mkdir()
        raws = []
        for fn in g["files"]:
            src = LOGS / fn
            if src.is_file():
                shutil.copy2(src, run_dir / "raw" / fn)  # 只读复制，原件不动
                raws.append(run_dir / "raw" / fn)
        m = make_manifest(rid, g["stage"], g["purpose"], raws,
                          notes="runs_import 归档自 commissioning_u2/logs/（原件保留）；created 时间=证据文件时间",
                          gates=g["gates"], thesis_links=g["thesis"], tool="runs_import")
        m["created_utc"] = g["when"].strftime("%Y-%m-%dT%H:%M:%S+08:00")
        m["imported_utc"] = datetime.now().astimezone().isoformat(timespec="seconds")
        write_manifest(run_dir, m)
        print(f"    MANIFEST 写入 {run_dir/'manifest.yaml'}")
    if not a.execute:
        print("\n(dry-run；加 --execute 实际归档。原件永不移动/修改。)")


if __name__ == "__main__":
    main()
