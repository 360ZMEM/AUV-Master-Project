# -*- coding: utf-8 -*-
"""runs_review: run 目录 list/show（第1层 raw 的只读查看入口）。

用法:
  python runs_review.py list                 # 全部 run 一览表
  python runs_review.py show <runID|目录>     # 单 run 详情（manifest+raw 统计+SHA 复核）
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from runs_common import count_jsonl, read_manifest, runs_root, sha256_file


def find_run(arg: str) -> Path | None:
    p = Path(arg)
    if p.is_dir() and (p / "manifest.yaml").is_file():
        return p
    cand = runs_root() / arg
    if cand.is_dir():
        return cand
    root = runs_root()
    if root.is_dir():
        hits = [d for d in root.iterdir() if d.is_dir() and d.name.startswith(arg)]
        if len(hits) == 1:
            return hits[0]
    return None


def cmd_list() -> None:
    root = runs_root()
    if not root.is_dir():
        print("(runs/ 尚不存在——先跑 auv review import 或任一阶段向导)")
        return
    rows = []
    for d in sorted(root.iterdir()):
        if not d.is_dir():
            continue
        m = read_manifest(d)
        raws = m.get("raw") or []
        frames = sum(r.get("frames", 0) for r in raws if isinstance(r, dict))
        verdict = m.get("verdict", "")
        rows.append((d.name, m.get("stage", "?"), m.get("created_utc", "?"),
                     len(raws), frames, verdict, m.get("purpose", "")[:46]))
    if not rows:
        print("(runs/ 为空)")
        return
    w = max(len(r[0]) for r in rows)
    print(f"{'RUN ID':<{w}}  阶段  创建时间                     raw数  帧数   判定")
    print("-" * (w + 72))
    for r in rows:
        print(f"{r[0]:<{w}}  {r[1]:<4}  {r[2]:<28}  {r[3]:>4}  {r[4]:>6}  {r[5]}")
        print(f"{'':<{w}}  用途: {r[6]}")


def cmd_show(arg: str) -> None:
    run = find_run(arg)
    if run is None:
        sys.exit(f"[review] 找不到 run: {arg}")
    m = read_manifest(run)
    print(f"=== {run.name} ===")
    for k in ("stage", "created_utc", "operator", "tool", "purpose", "notes", "verdict"):
        if m.get(k):
            print(f"{k:>12}: {m[k]}")
    gates = m.get("gates") or {}
    if gates:
        print("        门状态:")
        for k, v in gates.items():
            print(f"          {k}: {v}")
    if m.get("thesis_experiment_links"):
        print("    论文链接:", ", ".join(str(x) for x in m["thesis_experiment_links"]))
    print("        raw（SHA 实时复核）:")
    ok_all = True
    for r in m.get("raw") or []:
        if not isinstance(r, dict):
            continue
        p = run / r["file"]
        if not p.is_file():
            print(f"          MISSING  {r['file']}")
            ok_all = False
            continue
        sha_now = sha256_file(p)
        match = "OK" if sha_now == r.get("sha256") else "!!SHA不符!!"
        if match != "OK":
            ok_all = False
        frames = count_jsonl(p) if p.suffix == ".jsonl" else "-"
        print(f"          {match:<10} {r['file']:<44} bytes={r.get('bytes','?'):<9} frames={frames}")
        print(f"                     sha256={sha_now[:32]}…")
    der = m.get("derived") or []
    if der:
        print("        derived（可重算，非证据）:")
        for r in der:
            if isinstance(r, dict):
                print(f"          {r.get('file')}")
    print(f"\n完整性判定: {'PASS（raw 与 manifest 一致）' if ok_all else 'FAIL（有缺失或 SHA 不符，禁止引用该 run）'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["list", "show"])
    ap.add_argument("run", nargs="?", default="")
    a = ap.parse_args()
    if a.cmd == "list":
        cmd_list()
    else:
        if not a.run:
            sys.exit("[review] show 需要 runID 或目录参数")
        cmd_show(a.run)


if __name__ == "__main__":
    main()
