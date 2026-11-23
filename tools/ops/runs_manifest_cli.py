# -*- coding: utf-8 -*-
"""runs_manifest_cli: 向导（PowerShell 层）调用的 manifest 生成器——保证与 python 侧同一实现。

用法:
  python runs_manifest_cli.py make-manifest --run-dir <目录> --stage L0 --purpose "..." \
      --raw <文件1> <文件2> ... [--config <文件>...] [--gates '{"k":"v"}'] [--thesis '["S2:..."]'] \
      [--operator 248910] [--notes "..."] [--verdict PASS] [--tool auv]
raw 文件若不在 <run-dir>/raw/ 下会被复制进去（原件不动）。
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from runs_common import make_manifest, write_manifest


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["make-manifest"])
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--stage", required=True)
    ap.add_argument("--purpose", default="")
    ap.add_argument("--operator", default="248910")
    ap.add_argument("--notes", default="")
    ap.add_argument("--gates", default="{}")
    ap.add_argument("--gates-file", default="", help="JSON 文件路径（规避 PS→native 引号剥离,K50）")
    ap.add_argument("--thesis", default="[]")
    ap.add_argument("--thesis-file", default="")
    ap.add_argument("--verdict", default="")
    ap.add_argument("--tool", default="auv")
    ap.add_argument("--raw", nargs="*", default=[])
    ap.add_argument("--config", nargs="*", default=[])
    a = ap.parse_args()

    run_dir = Path(a.run_dir)
    (run_dir / "raw").mkdir(parents=True, exist_ok=True)
    (run_dir / "config").mkdir(exist_ok=True)
    (run_dir / "derived").mkdir(exist_ok=True)

    raws = []
    for f in a.raw:
        p = Path(f)
        if not p.is_file():
            raise SystemExit(f"[manifest] raw 文件不存在: {f}")
        dst = run_dir / "raw" / p.name
        if p.resolve() != dst.resolve():
            shutil.copy2(p, dst)
        raws.append(dst)
    cfgs = []
    for f in a.config:
        p = Path(f)
        if p.is_file():
            dst = run_dir / "config" / p.name
            if p.resolve() != dst.resolve():
                shutil.copy2(p, dst)
            cfgs.append(dst)

    gates_json = Path(a.gates_file).read_text(encoding="utf-8") if a.gates_file else a.gates
    thesis_json = Path(a.thesis_file).read_text(encoding="utf-8") if a.thesis_file else a.thesis
    m = make_manifest(run_dir.name, a.stage, a.purpose, raws,
                      operator=a.operator, notes=a.notes,
                      gates=json.loads(gates_json), config_files=cfgs,
                      thesis_links=json.loads(thesis_json), tool=a.tool)
    if a.verdict:
        m["verdict"] = a.verdict
    write_manifest(run_dir, m)
    print(f"[manifest] {run_dir/'manifest.yaml'} 已生成（raw {len(raws)} 件，SHA256 已入档）")


if __name__ == "__main__":
    main()
