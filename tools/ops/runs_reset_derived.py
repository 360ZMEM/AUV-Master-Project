# -*- coding: utf-8 -*-
"""runs_reset_derived: 清空 run 的 derived/ 并从 manifest 摘除 derived 登记（重算前复位用）。

raw/ 与 config/ 永不触碰。用法: python runs_reset_derived.py <runID|目录>
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from runs_common import read_manifest, write_manifest  # noqa: E402
from runs_review import find_run  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run")
    a = ap.parse_args()
    run = find_run(a.run)
    if run is None:
        sys.exit(f"[reset] 找不到 run: {a.run}")
    der = run / "derived"
    if der.is_dir():
        shutil.rmtree(der)
    der.mkdir()
    m = read_manifest(run)
    m["derived"] = []
    m.pop("derived_tool_version", None)
    write_manifest(run, m)
    print(f"[reset] {run.name}: derived/ 已清空并复位 manifest 登记（raw 未动，SHA 不变）")


if __name__ == "__main__":
    main()
