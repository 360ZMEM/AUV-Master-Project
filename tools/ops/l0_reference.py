# -*- coding: utf-8 -*-
"""l0_reference: 用仓库权威 common/protocol.py 生成 $CKTH 参考帧 hex（L0 向导的对照组）。

用法:
  python l0_reference.py --repo <仓库根> --case zero
  python l0_reference.py --repo <仓库根> --case clamped999
输出: 单行 72 字节帧 hex（大写）。无仓库则拒绝运行（L0 权威对照不允许内置回退，防双源漂移）。
case 定义与 U2 §10 L0 验证记录一致:
  zero        = 五路全零, depth protect (0,50), bottom (0,5), preset 0
  clamped999  = 输入 999RPM/99° → 截断 300raw(thrust=20%)/5°(50raw), 四舵同 +5°
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

CASES = {
    "zero": dict(payload={"right": 0.0, "top": 0.0, "left": 0.0, "bottom": 0.0, "thrust": 0.0}),
    "clamped999": dict(payload={"right": 5.0, "top": 5.0, "left": 5.0, "bottom": 5.0, "thrust": 20.0}),
}


def build(repo: str, case: str, depth_protect: tuple[int, int], bottom_protect: tuple[int, int]) -> str:
    root = Path(repo)
    if not (root / "common" / "protocol.py").is_file():
        raise SystemExit(f"[l0_reference] 仓库路径无效: {repo}")
    sys.path.insert(0, str(root))
    from common import protocol as P  # noqa: PLC0415

    if case not in CASES:
        raise SystemExit(f"[l0_reference] 未知 case: {case}")
    packet = P.build_downlink_packet(
        CASES[case]["payload"],
        frame_counter=0,
        depth_protect_params=depth_protect,
        bottom_protect_params=bottom_protect,
    )
    return packet.hex().upper()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--case", choices=sorted(CASES), default="zero")
    ap.add_argument("--depth-protect", default="0,50")
    ap.add_argument("--bottom-protect", default="0,5")
    a = ap.parse_args()
    dp = tuple(int(x) for x in a.depth_protect.split(","))
    bp = tuple(int(x) for x in a.bottom_protect.split(","))
    print(build(a.repo, a.case, dp, bp))


if __name__ == "__main__":
    main()
