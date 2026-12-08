# -*- coding: utf-8 -*-
"""runs_report: 第3层呈现器——把 manifest+metrics+图汇编为自包含 HTML/PDF。

原则：本层不重新解析 raw——只引用第1层 manifest 与第2层 derived 产物；图缺失时提示先跑 runs_plot。
用法:
  python runs_report.py <runID|目录> [--format html|pdf|both] [--title 附加标题]
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from runs_common import append_derived, read_manifest, sha256_file  # noqa: E402
from runs_review import find_run  # noqa: E402

TOOL_VERSION = "runs_report/0.1.0 (U4-W1)"


def img_b64(p: Path) -> str:
    return base64.b64encode(p.read_bytes()).decode("ascii")


def build_html(run: Path, m: dict, extra_title: str) -> str:
    metrics = {}
    mp = run / "derived" / "metrics.json"
    if mp.is_file():
        metrics = json.loads(mp.read_text(encoding="utf-8"))
    pngs = sorted((run / "derived").rglob("panel_*.png")) if (run / "derived").is_dir() else []
    esc = html.escape
    rows_raw = ""
    for r in m.get("raw") or []:
        if not isinstance(r, dict):
            continue
        p = run / r["file"]
        sha_now = sha256_file(p) if p.is_file() else "(缺失)"
        ok = "PASS" if p.is_file() and sha_now == r.get("sha256") else "FAIL"
        rows_raw += (f"<tr><td>{esc(str(r.get('file')))}</td><td>{r.get('bytes','?')}</td>"
                     f"<td>{r.get('frames','?')}</td><td><code>{esc(str(r.get('sha256','')[:16]))}…</code></td>"
                     f"<td class='{ 'ok' if ok=='PASS' else 'bad' }'>{ok}</td></tr>")
    gates = m.get("gates") or {}
    if not isinstance(gates, dict):
        gates = {}
    rows_gates = "".join(f"<tr><td>{esc(str(k))}</td><td>{esc(str(v))}</td></tr>" for k, v in gates.items())
    rows_metrics = "".join(f"<tr><td>{esc(str(k))}</td><td>{esc(json.dumps(v, ensure_ascii=False))}</td></tr>"
                           for k, v in metrics.items() if not k.startswith("_"))
    figs = "".join(
        f"<figure><img src='data:image/png;base64,{img_b64(p)}'/><figcaption>{esc(p.name)}</figcaption></figure>"
        for p in pngs)
    if not pngs:
        figs = "<p class='bad'>derived/ 无图——先运行第2层: <code>python runs_plot.py " + esc(run.name) + "</code></p>"
    thesis = ", ".join(str(x) for x in (m.get("thesis_experiment_links") or [])) or "(未登记)"
    return f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>Run 报告 {esc(run.name)}</title><style>
body{{font-family:"Microsoft YaHei",sans-serif;margin:24px;color:#1a1a1a;background:#fafafa}}
h1{{font-size:20px}} h2{{font-size:15px;border-left:4px solid #1f77b4;padding-left:8px;margin-top:26px}}
table{{border-collapse:collapse;width:100%;font-size:12px;background:#fff}}
td,th{{border:1px solid #ddd;padding:4px 8px;text-align:left}} th{{background:#f0f4f8}}
code{{font-family:Consolas,monospace;font-size:11px}}
.ok{{color:#0a7a0a;font-weight:bold}} .bad{{color:#b00020;font-weight:bold}}
figure{{margin:14px 0;background:#fff;border:1px solid #eee;padding:8px}} img{{max-width:100%}}
figcaption{{font-size:11px;color:#666}} .meta{{font-size:12px;color:#444}}
footer{{margin-top:30px;font-size:11px;color:#888;border-top:1px solid #ddd;padding-top:8px}}
</style></head><body>
<h1>AUV 实验 Run 报告：{esc(run.name)} {esc(extra_title)}</h1>
<p class="meta">阶段 <b>{esc(str(m.get('stage','?')))}</b> ｜ 创建 {esc(str(m.get('created_utc','?')))} ｜ 操作员 {esc(str(m.get('operator','?')))} ｜ 采集工具 {esc(str(m.get('tool','?')))}</p>
<p class="meta"><b>用途：</b>{esc(str(m.get('purpose','')))}</p>
<p class="meta"><b>证据来源：</b>{esc(str(m.get('source_kind','canonical')))} / {esc(str(m.get('record_status','CURRENT_RUN')))} ｜ <b>备注：</b>{esc(str(m.get('notes','')))}</p>
<p class="meta"><b>论文实验链接（S0–S6）：</b>{esc(thesis)}</p>
<h2>门状态快照（采集当时）</h2><table><tr><th>门</th><th>状态</th></tr>{rows_gates or '<tr><td colspan=2>(未登记)</td></tr>'}</table>
<h2>raw 清单与 SHA256 复核（第1层，不可变）</h2><table><tr><th>文件</th><th>字节</th><th>帧数</th><th>SHA256(manifest)</th><th>复核</th></tr>{rows_raw}</table>
<h2>指标（第2层 metrics.json）</h2><table><tr><th>指标</th><th>值</th></tr>{rows_metrics or '<tr><td colspan=2>(未生成——先跑 runs_plot)</td></tr>'}</table>
<h2>图（第2层产物，可重算）</h2>{figs}
<footer>报告生成 {datetime.now().astimezone().isoformat(timespec='seconds')} ｜ {TOOL_VERSION} ｜
raw SHA 以 manifest 为准；本报告为派生物，删除可随时重生成，不构成证据本体。
三层管线：raw(不可变) → runs_plot(独立出图/样式可调) → runs_report(HTML/PDF 呈现)。</footer>
</body></html>"""


def generate_pdf(source: Path, target: Path) -> None:
    exe = shutil.which("wkhtmltopdf")
    if not exe:
        sys.exit("[report] wkhtmltopdf not found; install wkhtmltopdf or use --format html")
    cmd = [exe, "--quiet", "--enable-local-file-access", str(source), str(target)]
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0 or not target.is_file() or target.stat().st_size == 0:
        sys.exit(f"[report] PDF conversion failed: exit={result.returncode}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run")
    ap.add_argument("--format", default="html", choices=["html", "pdf", "both"])
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    run = find_run(a.run)
    if run is None:
        sys.exit(f"[report] 找不到 run: {a.run}")
    if not (run / "manifest.yaml").is_file():
        sys.exit(f"[report] 拒绝无 manifest 的 run: {run}（先用 runs_review show 或 runs_import 生成兼容 manifest）")
    m = read_manifest(run)
    if not m:
        sys.exit(f"[report] 拒绝无 manifest 的 run: {run}")
    html_path = run / "derived" / "report.html"
    html_path.parent.mkdir(parents=True, exist_ok=True)
    derived = []
    if a.format in {"html", "both"}:
        html_path.write_text(build_html(run, m, a.title), encoding="utf-8")
        derived.append("derived/report.html")
        print(f"[report] HTML 已生成: {html_path}")
    if a.format in {"pdf", "both"}:
        if not html_path.is_file():
            html_path.write_text(build_html(run, m, a.title), encoding="utf-8")
        pdf_path = run / "derived" / "report.pdf"
        generate_pdf(html_path, pdf_path)
        derived.append("derived/report.pdf")
        print(f"[report] PDF 已生成: {pdf_path}")
    append_derived(run, derived, TOOL_VERSION)


if __name__ == "__main__":
    main()
