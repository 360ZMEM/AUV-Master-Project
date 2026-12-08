# -*- coding: utf-8 -*-
"""runs_common: run 目录/manifest 公共层（第1层 raw 不可变制度的代码化）。

run 目录结构（U4 裁定 v0.2/v0.3）：
  runs/<ID>/manifest.yaml   元数据+raw SHA256（唯一允许追加 derived 记录的文件）
  runs/<ID>/raw/*.jsonl     原始证据，写入后永不修改
  runs/<ID>/config/         本次配置快照
  runs/<ID>/derived/        可重算产物（图/指标/报告），不算证据
ID 规则：<阶段>-<yyyymmdd>-<序号3位>[_标签]，例 L1-20261121-001_legA
manifest 为受限 YAML 子集（键: 值 / 列表 / 两级缩进），本模块自带读写，不依赖 pyyaml。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

RUN_ID_RE = re.compile(r"^[A-Za-z0-9]+-\d{8}-\d{3}(_[A-Za-z0-9\u4e00-\u9fff]+)?$")


def runs_root(here: Path | None = None) -> Path:
    env = os.environ.get("AUV_RUNS")
    if env:
        return Path(env)
    base = Path(here) if here else Path(__file__).resolve().parents[2]
    return base / "runs"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def next_run_id(root: Path, stage: str, tag: str = "", when: datetime | None = None,
                reserved: set[str] | None = None) -> str:
    when = when or datetime.now()
    date = when.strftime("%Y%m%d")
    reserved = reserved or set()
    seq = 1
    if root.is_dir():
        for d in root.iterdir():
            m = re.match(rf"^{re.escape(stage)}-{date}-(\d{{3}})", d.name)
            if m:
                seq = max(seq, int(m.group(1)) + 1)
    while True:
        rid = f"{stage}-{date}-{seq:03d}"
        if tag:
            rid += f"_{tag}"
        if rid not in reserved and not (root / rid).exists():
            return rid
        seq += 1


def count_jsonl(path: Path) -> int:
    n = 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.strip():
                n += 1
    return n


def make_manifest(run_id: str, stage: str, purpose: str, raw_files: list[Path],
                  operator: str = "", notes: str = "", gates: dict | None = None,
                  config_files: list[Path] | None = None, thesis_links: list[str] | None = None,
                  tool: str = "auv") -> dict:
    raws = []
    for p in raw_files:
        raws.append({
            "file": f"raw/{p.name}",
            "sha256": sha256_file(p),
            "bytes": p.stat().st_size,
            "frames": count_jsonl(p) if p.suffix == ".jsonl" else 0,
        })
    cfgs = [f"config/{p.name}" for p in (config_files or [])]
    return {
        "run_id": run_id,
        "stage": stage,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "operator": operator or "248910",
        "tool": tool,
        "purpose": purpose,
        "notes": notes,
        "gates": gates or {},
        "thesis_experiment_links": thesis_links or [],
        "raw": raws,
        "config": cfgs,
        "derived": [],
    }


def write_manifest(run_dir: Path, manifest: dict) -> Path:
    mp = run_dir / "manifest.yaml"
    lines = []

    def emit(v):
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, (int, float)):
            return str(v)
        s = str(v).replace('"', "'")
        return f'"{s}"'

    for k, v in manifest.items():
        if isinstance(v, dict):
            if not v:
                lines.append(f"{k}: {{}}")
            else:
                lines.append(f"{k}:")
                for k2, v2 in v.items():
                    lines.append(f"  {k2}: {emit(v2)}")
        elif isinstance(v, list):
            lines.append(f"{k}:")
            if not v:
                lines[-1] = f"{k}: []"
            for item in v:
                if isinstance(item, dict):
                    first = True
                    for k2, v2 in item.items():
                        prefix = "  - " if first else "    "
                        lines.append(f"{prefix}{k2}: {emit(v2)}")
                        first = False
                else:
                    lines.append(f"  - {emit(item)}")
        else:
            lines.append(f"{k}: {emit(v)}")
    mp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return mp


def read_manifest(run_dir: Path) -> dict:
    """解析受限 YAML 子集 manifest。"""
    mp = Path(run_dir) / "manifest.yaml"
    if not mp.is_file():
        return {}
    out: dict = {}
    cur_key = None
    cur_list_item = None
    for raw in mp.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        line = raw.strip()
        if indent == 0 and line.endswith(": []"):
            out[line[:-4]] = []
            cur_key = None
        elif indent == 0 and line.endswith(": {}"):
            out[line[:-4]] = {}
            cur_key = None
        elif indent == 0 and line.endswith(":"):
            cur_key = line[:-1]
            out[cur_key] = None
        elif indent == 0 and ":" in line:
            k, v = line.split(":", 1)
            out[k] = _scalar(v.strip())
            cur_key = None
        elif cur_key is not None:
            if out[cur_key] is None:
                out[cur_key] = {}
            if line.startswith("- "):
                if not isinstance(out[cur_key], list):
                    out[cur_key] = []
                body = line[2:]
                if body.startswith('"'):
                    out[cur_key].append(_scalar(body))
                    cur_list_item = None
                elif ":" in body:
                    cur_list_item = {}
                    out[cur_key].append(cur_list_item)
                    k, v = body.split(":", 1)
                    cur_list_item[k.strip()] = _scalar(v.strip())
                else:
                    out[cur_key].append(_scalar(body))
                    cur_list_item = None
            elif indent >= 4 and isinstance(out[cur_key], list) and cur_list_item is not None and ":" in line:
                k, v = line.split(":", 1)
                cur_list_item[k.strip()] = _scalar(v.strip())
            elif ":" in line:
                k, v = line.split(":", 1)
                out[cur_key][k.strip()] = _scalar(v.strip())
    return out


def _scalar(s: str):
    s = s.strip()
    if s.startswith('"') and s.endswith('"'):
        return s[1:-1]
    if s in ("true", "false"):
        return s == "true"
    if s == "[]":
        return []
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        return s


def append_derived(run_dir: Path, rel_paths: list[str], tool_version: str) -> None:
    """把第2/3层产物登记进 manifest.derived（唯一允许的 manifest 追加操作）。"""
    m = read_manifest(run_dir)
    if m.get("gates") is None:
        m["gates"] = {}
    derived = m.get("derived") or []
    if not isinstance(derived, list):
        derived = []
    run_dir = Path(run_dir)
    run_resolved = run_dir.resolve()
    for rp in rel_paths:
        p = Path(rp)
        if not p.is_absolute():
            p = run_dir / p
        p = p.resolve()
        try:
            entry = {"file": p.relative_to(run_resolved).as_posix()}
        except ValueError:
            # --out may deliberately point outside the run.  Register the real
            # absolute path instead of raising Path.relative_to().
            entry = {"file": str(p), "external": True}
        if p.is_file():
            entry["sha256"] = sha256_file(p)
            entry["bytes"] = p.stat().st_size
        # 去重：同一文件重复登记只保留最新（重算场景）
        derived = [d for d in derived if not (isinstance(d, dict) and d.get("file") == entry["file"])]
        derived.append(entry)
    m["derived"] = derived
    m["derived_tool_version"] = tool_version
    write_manifest(Path(run_dir), m)
