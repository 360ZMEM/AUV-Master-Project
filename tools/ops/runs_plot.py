# -*- coding: utf-8 -*-
"""runs_plot: 第2层独立出图脚本（U4 三层报告管线的中间层，可单独反复调用）。

读 run 目录 raw/*.jsonl → 解码 → 分面板出 PNG + metrics.json 到 derived/（raw 永不触碰）。

用法:
  python runs_plot.py <runID|目录> [--style screen|thesis] [--panels link,actuator]
                      [--channels depth_m,main_motor_rpm] [--repo <仓库根>] [--dpi N] [--out 目录]
  --channels 指定时只画这些通道（每通道一格）；缺省按 plot_style.yaml 面板分组，全零面板自动跳过（link 恒出）。
样式调整 = 改 tools/plot_style.yaml（figsize/dpi/字体/配色/画布），不改本代码。
"""
from __future__ import annotations

import argparse
import ast
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from auv_decode import decode_jsonl_uplink, load_authority  # noqa: E402
from runs_adapter import UnsupportedRun, ensure_manifest, load_adapted_data  # noqa: E402
from runs_common import append_derived, read_manifest  # noqa: E402
from runs_review import find_run  # noqa: E402

TOOL_VERSION = "runs_plot/0.2.0 (U4-W1+P1P2)"
HERE = Path(__file__).resolve().parent


# ---------- 受限 YAML 子集解析（plot_style.yaml 专用，支持一级内联 [..]） ----------
def load_style(path: Path, style: str) -> tuple[dict, dict, dict]:
    styles: dict = {}
    panels: dict = {}
    send_panels: dict = {}
    cur_top = None
    cur_sec = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        line = raw.strip()
        if indent == 0 and line.endswith(":"):
            cur_top = line[:-1]
            continue
        if cur_top == "styles":
            nocmt = line.split("#")[0].rstrip()
            if indent == 2 and nocmt.endswith(":"):
                cur_sec = nocmt[:-1]
                styles[cur_sec] = {}
            elif indent == 4 and cur_sec and ":" in line:
                k, v = line.split(":", 1)
                v = _strip_comment(v).strip()
                styles[cur_sec][k.strip()] = ast.literal_eval(v) if v.startswith("[") else _scalar(v)
        elif cur_top in ("panels", "send_panels"):
            m = re.match(r"(\w+):\s*\{(.+)\}", line)
            if m:
                (panels if cur_top == "panels" else send_panels)[m.group(1)] = _parse_inline_dict(m.group(2))
    tgt = styles.get(style)
    if tgt is None:
        sys.exit(f"[plot] 样式 '{style}' 不在 plot_style.yaml（可选: {list(styles)}）")
    return tgt, panels, send_panels


def _strip_comment(s: str) -> str:
    """引号感知地去掉行尾 # 注释（保护 "#RRGGBB" 这类引号内 #）。"""
    out, inq = [], None
    for c in s:
        if inq:
            out.append(c)
            if c == inq:
                inq = None
        elif c in "\"'":
            inq = c
            out.append(c)
        elif c == "#":
            break
        else:
            out.append(c)
    return "".join(out)


def _scalar(s: str):
    s = s.strip().strip('"')
    if s in ("true", "false"):
        return s == "true"
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        return s


def _parse_inline_dict(body: str) -> dict:
    """解析 plot_style.yaml 的内联 {key: value, ...}（值为字符串/数字/[列表]，裸词按字符串）。"""
    entries, buf, inq, depth = [], "", None, 0
    for c in body:
        if inq:
            buf += c
            if c == inq:
                inq = None
            continue
        if c in "\"'":
            inq = c
            buf += c
        elif c in "[(":
            depth += 1
            buf += c
        elif c in "])":
            depth -= 1
            buf += c
        elif c == "," and depth == 0:
            entries.append(buf)
            buf = ""
        else:
            buf += c
    if buf.strip():
        entries.append(buf)
    out = {}
    for e in entries:
        k, v = e.split(":", 1)
        v = v.strip()
        if v.startswith("["):
            try:
                out[k.strip()] = ast.literal_eval(v)
            except ValueError:
                out[k.strip()] = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
        elif v[:1] in "\"'" and v[-1:] == v[:1]:
            out[k.strip()] = v[1:-1]
        else:
            try:
                out[k.strip()] = int(v)
            except ValueError:
                try:
                    out[k.strip()] = float(v)
                except ValueError:
                    out[k.strip()] = v
    return out


# ---------- 数据装载 ----------
def load_run_data(run: Path, repo: str | None):
    """返回 (telemetry_rows, send_rows, bad_frames)。telemetry_rows=[(t_rel_s, dict)]。"""
    m = read_manifest(run)
    tel, snd, bad = [], [], 0
    t0 = None
    for r in m.get("raw") or []:
        if not isinstance(r, dict):
            continue
        p = run / r["file"]
        if not p.is_file() or p.suffix != ".jsonl":
            continue
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = _parse_ts(obj.get("ts"))
            if obj.get("tool") == "listen_telemetry" or obj.get("is_auv"):
                d = decode_jsonl_uplink(obj, repo)
                if d is None:
                    bad += 1
                    continue
                if t0 is None and ts is not None:
                    t0 = ts
                tel.append((ts, d))
            elif obj.get("tool") == "send_ckth" and "hex" in obj:
                snd.append((ts, obj))
    tel = [(0.0 if (ts is None or t0 is None) else (ts - t0).total_seconds(), d) for ts, d in tel]
    st0 = None
    snd2 = []
    for ts, obj in snd:
        if st0 is None and ts is not None:
            st0 = ts
        snd2.append((0.0 if (ts is None or st0 is None) else (ts - st0).total_seconds(), obj))
    return tel, snd2, bad


def _parse_ts(s):
    if not s:
        return None
    if isinstance(s, (int, float)):
        return datetime.fromtimestamp(s)
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None


# ---------- 派生通道 ----------
def derived_channels(tel):
    """由原始解码序列派生 rate_hz / frame_gap / 时统差等通道。"""
    out = {"rate_hz": [], "frame_gap": [], "checksum_err": [], "pc104_uptime_s": [], "dvl_bi_delta_s": []}
    times = [t for t, _ in tel]
    prev_fn = None
    for i, (t, d) in enumerate(tel):
        # 解码成功的帧校验和必对（坏帧已在装载层剔除并计入 metrics.bad_frames）
        out["checksum_err"].append((t, 0.0))
        if i > 0:
            dt = t - times[i - 1]
            out["rate_hz"].append((t, 1.0 / dt if dt > 1e-6 else float("nan")))
        fn = d.get("frame_number")
        if fn is not None:
            try:
                fn = int(fn)
            except (TypeError, ValueError):
                fn = None
        if fn is not None:
            gap = 0 if prev_fn is None else (fn - prev_fn - 1) & 0xFF
            out["frame_gap"].append((t, gap))
            prev_fn = fn
        up = d.get("pc104_uptime_ms")
        if isinstance(up, (int, float)):
            out["pc104_uptime_s"].append((t, up / 1000.0))
        bi = d.get("pc104_dvl_bi_uptime_ms")
        if isinstance(bi, (int, float)) and isinstance(up, (int, float)):
            out["dvl_bi_delta_s"].append((t, (up - bi) / 1000.0))
    return out


# 通道名 -> (来源, 字段)  来源: tel=上行解码, der=派生, snd=下行 send jsonl
CHANNEL_MAP = {
    "main_rpm": ("tel", "main_motor_rpm"), "side_rpm": ("tel", "side_motor_rpm"),
    "fin_left": ("tel", "left_fin_deg"), "fin_right": ("tel", "right_fin_deg"),
    "fin_top": ("tel", "top_fin_deg"), "fin_bottom": ("tel", "bottom_fin_deg"),
    "depth_m": ("tel", "depth_m"), "altitude_m": ("tel", "altitude_m"),
    "heading_deg": ("tel", "heading_deg"), "pitch_deg": ("tel", "pitch_deg"), "roll_deg": ("tel", "roll_deg"),
    "voltage_v": ("tel", "total_voltage_v"), "current_a": ("tel", "total_current_a"), "soc": ("tel", "soc"),
    "dvl_x": ("tel", "dvl_body_x_mps"), "dvl_y": ("tel", "dvl_body_y_mps"), "dvl_z": ("tel", "dvl_body_z_mps"),
    "gyro_x": ("tel", "gyro_x_rps"), "gyro_y": ("tel", "gyro_y_rps"), "gyro_z": ("tel", "gyro_z_rps"),
    "sonar_slope": ("tel", "forward_sonar_slope"),
    "temp_c": ("tel", "internal_temp_c"), "orientation_deg": ("tel", "orientation_deg"),
    "dvl_speed": ("tel", "dvl_speed_mps"), "gps_speed": ("tel", "gps_speed_mps"),
    "rate_hz": ("der", "rate_hz"), "frame_gap": ("der", "frame_gap"), "checksum_err": ("der", "checksum_err"),
    "pc104_uptime_s": ("der", "pc104_uptime_s"), "dvl_bi_delta_s": ("der", "dvl_bi_delta_s"),
    "main_raw": ("snd", "main_raw"), "side_raw": ("snd", "side_raw"), "depth_raw": ("snd", "depth_raw"),
    "rudder0": ("snd", ("rudder_raw", 0)), "rudder1": ("snd", ("rudder_raw", 1)),
    "rudder2": ("snd", ("rudder_raw", 2)), "rudder3": ("snd", ("rudder_raw", 3)),
}


def series_for(ch: str, tel, snd, der, extra=None):
    if extra and ch in extra:
        return extra[ch]
    if ch not in CHANNEL_MAP:
        return []
    src, key = CHANNEL_MAP[ch]
    pts = []
    if src == "tel":
        for t, d in tel:
            v = d.get(key)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
                pts.append((t, float(v)))
    elif src == "der":
        pts = [(t, float(v)) for t, v in der.get(key, []) if math.isfinite(v)]
    else:
        for t, obj in snd:
            if isinstance(key, tuple):
                arr = obj.get(key[0]) or []
                v = arr[key[1]] if len(arr) > key[1] else None
            else:
                v = obj.get(key)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                pts.append((t, float(v)))
    return pts


def apply_style(st: dict):
    plt.rcParams.update({
        "figure.figsize": st["figsize"], "figure.dpi": st["dpi"],
        "figure.facecolor": st["facecolor"], "axes.facecolor": st["facecolor"],
        "savefig.facecolor": st["facecolor"], "text.color": st["textcolor"],
        "axes.labelcolor": st["textcolor"], "xtick.color": st["textcolor"], "ytick.color": st["textcolor"],
        "axes.edgecolor": st["textcolor"], "grid.alpha": 0.3,
        "font.family": "serif" if st.get("font_family") == "serif" else "sans-serif",
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "font.serif": ["SimSun", "Times New Roman", "DejaVu Serif"],
        "axes.unicode_minus": False,
    })


def plot_panel(name: str, title: str, channels: list[str], data, st: dict, out: Path, run_id: str) -> Path | None:
    avail = {ch: series_for(ch, *data) for ch in channels}
    avail = {ch: pts for ch, pts in avail.items() if pts}
    if not avail:
        if name != "link":
            return None
        print(f"  [skip] 面板 link: 无遥测/发送数据（纯演练 run 属预期）")
        return None
    all_zero = all(all(abs(v) < 1e-12 for _, v in pts) for pts in avail.values()) if avail else True
    if all_zero and name not in ("link", "cmd", "custom", "probe", "polarity", "logs"):
        print(f"  [skip] 面板 {name}（{title}）: 通道全零/缺失——台架未激励属预期，不产出图")
        return None
    n = len(avail)
    fig, axes = plt.subplots(n, 1, figsize=(st["figsize"][0], min(st["figsize"][1], 1.6 * n + 1.2)),
                             sharex=True, squeeze=False)
    for ax, (ch, pts) in zip(axes[:, 0], avail.items()):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(xs, ys, linewidth=st["linewidth"], color=st["colors"][list(avail).index(ch) % len(st["colors"])])
        ax.set_ylabel(ch, fontsize=8)
        if len(ys) and max(ys) == min(ys):  # 常量序列给 y 边距,防刻度重叠
            ax.set_ylim(min(ys) - max(abs(min(ys)) * 0.1, 1.0), max(ys) + max(abs(max(ys)) * 0.1, 1.0))
        if st.get("grid"):
            ax.grid(True)
    axes[0, 0].set_title(f"{run_id}  {title}", fontsize=10)
    axes[-1, 0].set_xlabel("relative time (s) / log sample index")
    fig.tight_layout()
    p = out / f"panel_{name}.png"
    fig.savefig(p, dpi=st["dpi"])
    plt.close(fig)
    return p


def compute_metrics(tel, snd, bad, der, adapted=None) -> dict:
    m = {
        "telemetry_frames": len(tel), "send_frames": len(snd), "bad_frames": bad,
        "checksum_or_header_fail": bad,
    }
    if adapted is not None:
        m["evidence_source_kind"] = adapted.source_kind
        m["adapted_files"] = adapted.loaded_files
        m["adapted_bad_records"] = adapted.bad_records
        m.update(adapted.metrics)
    if len(tel) >= 2:
        span = tel[-1][0] - tel[0][0]
        m["telemetry_span_s"] = round(span, 3)
        m["telemetry_rate_hz_mean"] = round((len(tel) - 1) / span, 2) if span > 0 else None
        gaps = [v for _, v in der.get("frame_gap", [])]
        m["frame_gap_total"] = int(sum(gaps))
        rates = [v for _, v in der.get("rate_hz", []) if math.isfinite(v)]
        if rates:
            m["rate_hz_median"] = round(float(np.median(rates)), 2)
            m["rate_hz_p5_p95"] = [round(float(np.percentile(rates, 5)), 2), round(float(np.percentile(rates, 95)), 2)]
    nz = {"main_rpm": 0, "side_rpm": 0, "fins": 0, "depth_raw_cmd": 0}
    FIN_NEUTRAL = 180  # K36: $MCUFD/$AUV 舵字段 ±180 = 中立参考码（舵角 0），不算非零
    for _, d in tel:
        if abs(d.get("main_motor_rpm", 0)) > 1e-9:
            nz["main_rpm"] += 1
        if abs(d.get("side_motor_rpm", 0)) > 1e-9:
            nz["side_rpm"] += 1
        fin_vals = [d.get(k, 0) for k in ("left_fin_deg", "right_fin_deg", "top_fin_deg", "bottom_fin_deg")]
        if any(abs(v) > 1e-9 and abs(abs(v) - FIN_NEUTRAL) > 1e-9 for v in fin_vals):
            nz["fins"] += 1
    for _, o in snd:
        if o.get("depth_raw"):
            nz["depth_raw_cmd"] += 1
    m["nonzero_actuator_frames"] = nz
    m["nonzero_total"] = sum(nz.values())
    m["fin_neutral_code_180_present"] = any(
        any(abs(d.get(k, 0)) == FIN_NEUTRAL for k in ("left_fin_deg", "right_fin_deg", "top_fin_deg", "bottom_fin_deg"))
        for _, d in tel)
    m["clamped_send_frames"] = sum(1 for _, o in snd if o.get("clamped"))
    return m


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run")
    ap.add_argument("--style", default="screen", choices=["screen", "thesis"])
    ap.add_argument("--panels", default="", help="逗号分隔面板名（缺省=全部）")
    ap.add_argument("--channels", default="", help="逗号分隔通道名（指定后只画这些，每通道一格）")
    ap.add_argument("--repo", default="", help="权威 protocol.py 仓库根（缺省 AUV_REPO 环境变量）")
    ap.add_argument("--dpi", type=int, default=0)
    ap.add_argument("--out", default="", help="输出目录（缺省 run/derived）")
    a = ap.parse_args()
    run = find_run(a.run)
    if run is None:
        sys.exit(f"[plot] 找不到 run: {a.run}")
    style_path = HERE / "plot_style.yaml"
    if not style_path.is_file() and (HERE.parent / "tools" / "plot_style.yaml").is_file():
        style_path = HERE.parent / "tools" / "plot_style.yaml"
    st, panels, send_panels = load_style(style_path, a.style)
    if a.dpi:
        st = dict(st, dpi=a.dpi)
    apply_style(st)
    if not (run / "manifest.yaml").is_file():
        try:
            ensure_manifest(run)
        except UnsupportedRun as exc:
            sys.exit(f"[plot] UNSUPPORTED: {exc}")
    load_authority(a.repo or None)
    try:
        adapted = load_adapted_data(run)
    except UnsupportedRun as exc:
        sys.exit(f"[plot] UNSUPPORTED: {exc}")
    if adapted.source_kind in {"probe", "real_deployment"}:
        tel, snd, bad = [], [], 0
    else:
        tel, snd, bad = load_run_data(run, a.repo or None)
    der = derived_channels(tel)
    data = (tel, snd, der, adapted.channels)
    if not tel and not snd and not adapted.channels:
        sys.exit(f"[plot] NO_DATA/UNSUPPORTED: 未装载到可绘制数据（source={adapted.source_kind or 'legacy'}）")
    out = Path(a.out).resolve() if a.out else run / "derived"
    out.mkdir(parents=True, exist_ok=True)
    run_id = run.name
    print(f"[plot] run={run_id} style={a.style} source={adapted.source_kind or 'legacy'} "
          f"遥测帧={len(tel)} 发送帧={len(snd)} 适配通道={len(adapted.channels)} 坏帧={bad}")
    dynamic_specs = []
    if adapted.channels:
        if adapted.source_kind == "probe":
            order = ["probe_command", "probe_zero", "probe_sim_feedback", "probe_summary_frames", "probe_blocked"]
            chs = [c for c in order if c in adapted.channels]
            dynamic_specs.append(("probe", {"title": "Probe 命令/零位/反馈", "channels": chs}))
        elif adapted.source_kind == "real_deployment" and any(c.startswith("polarity_") for c in adapted.channels):
            chs = [c for c in adapted.channels if c.startswith("polarity_")]
            dynamic_specs.append(("polarity", {"title": "S2 极性采样", "channels": chs}))
        elif adapted.source_kind == "real_deployment":
            chs = [c for c in adapted.channels if c.startswith(("s0_", "s1_"))]
            dynamic_specs.append(("logs", {"title": "S0/S1 日志记录", "channels": chs}))
    made = []
    if a.channels:
        chs = [c.strip() for c in a.channels.split(",") if c.strip()]
        known = set(CHANNEL_MAP) | set(adapted.channels)
        unknown = [c for c in chs if c not in known]
        if unknown:
            sys.exit(f"[plot] 未知通道 {unknown}；可选: {sorted(known)}")
        p = plot_panel("custom", "自定义通道", chs, data, st, out, run_id)
        if p:
            made.append(p)
    else:
        sel = [s.strip() for s in a.panels.split(",")] if a.panels else None
        specs = (list(panels.items()) + [("send_" + k, v) for k, v in send_panels.items()]) if tel or snd else []
        for name, spec in specs + dynamic_specs:
            if sel and name not in sel and name.replace("send_", "") not in sel:
                continue
            p = plot_panel(name, spec["title"], spec["channels"], data, st, out, run_id)
            if p:
                made.append(p)
    if not made:
        sys.exit("[plot] NO_DATA/UNSUPPORTED: 所选面板没有可绘制数据；未生成空图或零帧 metrics")
    metrics = compute_metrics(tel, snd, bad, der, adapted)
    metrics["_tool"] = TOOL_VERSION
    metrics["_style"] = a.style
    metrics["_generated_utc"] = datetime.now().astimezone().isoformat(timespec="seconds")
    mp = out / "metrics.json"
    mp.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    append_derived(run, made + [mp], TOOL_VERSION)
    print(f"[plot] 产出 {len(made)} 张图 + metrics.json → {out}")
    for p in made:
        print("   ", p.name)
    print(f"[plot] 指标摘要: 非零执行器帧={metrics['nonzero_total']} 帧号缺口={metrics.get('frame_gap_total','?')} "
          f"速率中位={metrics.get('rate_hz_median','?')}Hz source={adapted.source_kind or 'legacy'}")


if __name__ == "__main__":
    main()
