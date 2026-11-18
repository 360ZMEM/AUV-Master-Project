"""Human-readable contracts and actual facts inserted into preserved cards."""
from __future__ import annotations

import re

from . import core, stages


FORMULAS = {
 "AE-S6-06": "Existing constant-factor and affine-width calibration APIs share frozen scan inputs, FWHM profile and native release gates. TRAIN fits parameters, HOLDOUT controls acceptance only, final TEST labels never enter either runtime estimator. M01=mean of three group (affine MAE minus constant MAE), each group using all three planned TEST scans; null unless all nine final TEST pairs are recorded, natively valid and independently annotated relative to estimates. No selective survivor aggregate. M02/M03=documented valid constant/affine outputs/ALL nine planned TEST scans, with observed rejection and unrecorded counts separate; this is coverage, not unknown reliability. M04=eligible final TEST pairs/9; M05=fully paired groups/3; M06=recorded acquisitions/33. M07=null independent physical benefit, physical trials=0; M08=null native kernel timing not recorded; M09=qualified final TEST generator annotations/9. T01 keeps all groups, signed effects/withholding, fit acceptance, one vs two parameters, unknown timing and synthetic evidence grade. Canonical/input-content aliases, final-label leakage, unmatched versions/inputs and mixed sessions are rejected. Generator parameters are not physical truth; no device profile is selected or execution permission changed.",
 "AE-S6-04": "Full original pure v2 step_with_guidance executes scripted navigation/magnetic inputs, never labels. M01=anomaly detections during independently labelled named-target absence (not an onboard identity-classifier false-positive claim); M02=geometric TRACK+lateral_valid while annotated untrackable/all fixed untrackable evaluation points; M03=geometric rejection/all fixed trackable evaluation points. Rates use predeclared baseline/degradation/post-recovery windows, withhold exact ratios on missing/unknown native output, retain full denominators and observed bounds. Unknown or algorithm-derived labels withhold rates. M04=first observed recovered geometry time minus planned restoration start, only after initial Track, observed withdrawal during degradation and complete labelled restoration scan; M05=recovered/one full planned recovery attempt, ineligible remains explicit null with denominator=1. M06=recorded/all382 planned samples; M07=null independent physical recovery; M08=qualified labels/all40 planned evaluation samples; M09=locked zero computed-guidance output/all predeclared invalid-input stimulus samples, not a safety-release rate. T01 retains all five planned windows, missing records, modes/reasons and negative results. Cached geometry is not named-target identity, command application or actual motion; thresholds field UNSET.",
 "AE-S6-03": "M01=sampled first associated CONFIRM minus planned start; M02=ordered TRACK minus CONFIRM; M03=first complete moving TRACK record minus TRACK (model tick onset only, not physical latency). M04=RMSE to declared independent synthetic target over ALL 96 fixed core samples, null if any motion/reference missing. M05=complete associated TRACK samples/ALL planned core samples; M06=sample-occupied within-corridor line cells/ALL declared cells (no continuous interpolation); M07=complete declared numeric trace/model outcome only, never causal or vehicle certification; M08=eligible layer records/ALL 8*planned samples; M09=recorded/ALL planned samples; M10=marked intervention samples, not independent events; M11=null physical inspection NOT_RUN. Same-session/source, unique parent IDs, exact native clocks/order and payload bindings required. Existing detector/state/correction executed, geometry and bridge/PC104/STM32/plant remain synthetic adapters; full perception, transport and independent real feedback NOT_RUN.",
 "AE-S0-01": "M01=confirmed count / registered information items; M02=unconfirmed count. No firmware inferred.",
 "AE-S0-02": "M01=valid packet count / all packets; M02=invalid count; M03=null without verified sender sequence/count. Delta arrival uses local fixture clock only.",
 "AE-S0-03": "M01=count of explicitly declared disallowed transitions. Codes are fixture labels, not new production modes.",
 "AE-S0-04": "M01=received scheduled samples / all scheduled samples; M02=maximum cumulative recorder drop count.",
 "AE-S1-01": "M01=matched observed/expected actuator count; M02=command and independent synthetic RPM sign agree count. Echo-only denominator is 0 and result null.",
 "AE-S1-02": "M01=finite recorded command samples/all recorded samples; M02=mean first observed 10% response time after declared step; M03=mean observed 10–90% rise; M04=mean first 2%-or-noise band entry remaining inside through full window with declared dwell. M05/M06=positive/negative sampled onset upper bracket with quiet lower bracket, not exact deadzone. M07=equal-weight signed asymmetry across fully eligible matched +/- amplitudes; M08=stable independent-feedback trials/ALL declared trials. Per-trial threshold brackets, clock bounds, missing/failed trials and baseline/plateau windows retained; current/echo/unknown clock cannot become motion, force or timings.",
 "AE-S1-03": "M01=first permission false minus stop request; M02=first zero command minus request; M03=first zero synthetic measured RPM minus request. No measured RPM yields null.",
 "AE-S1-04": "M01=per-sample mean V; M02=peak abs I with signed samples preserved; M03=signed same-rail trapezoid V*I Wh with explicit direction and maximum-gap exclusion; M04=max observed case temperature; M05=max temperature minus predeclared unloaded baseline mean; M06=valid integration seconds / entire declared window seconds; M07=null without reviewed field thresholds/independent acceptance. Native mV/mA/mC and conversion retained; no waveform ripple/force or winding-temperature inference.",
 "AE-S2-01": "M01=max absolute observed command minus clipped frozen matrix result; M02=saturated channel-samples / all channel-samples; M03=null without calibrated force.",
 "AE-S2-02": "M01=sum((Pi+Pi-1)*dt/2)/3600 Wh, only intervals <= maximum_gap_s; M02=sampled max(V)-min(V); M03=null without temperature sensor. Inclusive rails never summed.",
 "AE-S2-04": "M01=received scheduled samples / all; M02=max CPU utilization; M03=max cumulative restart count. Duration and load remain fixture-only.",
 "AE-S3-01": "M01=clock-valid unique associated requests / all planned inputs; M02=mean((accepted-offset)-start)/1e6 ms over valid requests. Negative results rejected; clock-map error retained.",
 "AE-S3-02": "M01/M02/M03=first detected / revoked / zero command event minus injected fault start (ms), window ends at fresh-data recovery. M04=null without independently measured feedback. M05=count(permission and synthetic sample age>=200ms)/all samples. M06=count(permission after recovery and before explicit fixture confirmation)/all samples in that window. Fixture thresholds, no field acceptance.",
 "AE-S3-03": "M01=late+timeout+empty+not-scheduled cycles / ALL planned cycles; M02=fallback count. Configured 50ms is a fixture deadline, not a hard-real-time certification.",
 "AE-S2-03": "M01/M02=sqrt(mean(B^2)) for off/on nT; M03/M04=sum(one-sided PSD)*df nT². Frozen boxcar window, 128 samples, fs=128Hz, no overlap, no detrend, observed bandwidth 0–64Hz. Reject gaps, saturation and changing sample rate. Target-band/SNR field analysis still pending.",
 "AE-S3-04": "M01=max available profile CPU-labelled chip temperature in degC, not cabin/full-native-window peak; M02=trapezoid integral of VDD_IN W to Wh only with valid source-time intervals, otherwise null; M03=max solver ms only with declared same-session timing. Existing default fixture unchanged. Process adapter retains raw stdout/stderr/read clocks and all bad-line counts; receipt times are not source sample times, M02/M03 remain null. Never sum inclusive rails or claim thermal causation; target live monitor NOT_RUN/HANDOFF.",
 "AE-S3-05": "M01/M02=median paired durable/preview minus minimal mean response ms (completion minus planned schedule); M03/M04=paired miss-or-unobserved fraction deltas over ALL declared cycles; M05/M06=paired process CPU ms deltas; M07/M08=paired sampled RSS growth MiB deltas (shared warmed process, not exclusive allocation); M09=lost optional-log records/all expected durable+preview records; M10=eligible paired comparisons/ALL planned comparisons. Startup separated, signed results retained, no target config selected or Jetson timing inference.",
 "AE-S4-01": "M01=count(confirmed and human signoff and evidence path); M02 always null: this code cannot issue field release.",
 "AE-S4-02": "M01=sqrt(mean(wrap(heading-target)^2)) rad; M02=null for absolute navigation without independent truth. Only explicitly verified ENU accepted.",
 "AE-S4-03": "M01=eligible independent reference points/ALL frozen planned points; M02=sum adjacent eligible interval seconds within max gap/full evaluation duration; no bridging dropout. M03=horizontal ENU body-origin RMSE; M04=wrapped yaw RMSE; M05=max horizontal error; M06/M07=max declared reference comparison position/yaw bounds including calibration, lever and mapped time under declared speed/yaw-rate bounds. Invalid/missing/algorithm-consumed references, unknown clocks/calibration and evaluated-track fitted alignment yield null error, never absolute field accuracy. Planar only, no interpolation or auto alignment; sensor covariance is distinct from comparison bounds.",
 "AE-S4-04": "M01=last east-first east after takeover; M02=last depth-first depth after takeover; M03=null for real stop without independent real motion feedback.",
 "AE-S5-01": "M01=sqrt(mean((north-target_north)^2)) on ALL declared fixture Track samples including correction, using preassigned route segment; M02=intervention count; M03=null without completion event. Per-sample weighting, not absolute navigation accuracy.",
 "AE-S5-02": "M01=matched safe autonomous pairs/ALL planned pairs; M02/M03=documented unassisted baseline/candidate successes/ALL matched planned attempts including failure/abort/invalid/missing; M04=candidate-baseline documented success fraction. M05/M06/M07=median signed paired candidate-baseline sampled-route RMSE m/heading-command rate RMS rad/s/declared host-kernel ms on each metric's complete unassisted windows; full-window failures included. M08=complete error+control+timing pairs/all matched pairs; M09=observed attempts/all planned attempts. Duplicate canonical copies retained but not independent repeats; mismatched/manual/unsafe comparisons excluded with reasons. T01 is frozen repository source capability/responsibility evidence, not firmware/device verification, algorithm innovation or field mission success.",
 "AE-S6-01": "M01=recorded/full declared sample coverage, not unknown hardware loss probability; M02=rail-code fraction among native-count observations or null if counts unavailable; M03=sample-weighted TRAIN norm RMS to independently declared scalar target. M04/M05=equal-session median norm/vector RMSE over complete independent-reference HOLDOUT sessions; M06=eligible holdout reference points/ALL planned holdout points; M07=complete holdout sessions meeting predeclared numeric vector gate/complete holdout sessions, not physical acceptance; M08=null total calibration/model uncertainty NOT_ESTIMATED; M09=complete eligible holdout sessions/ALL planned holdout sessions. Train-only sphere fit uses existing vendor code, rejects canonical/file aliases and point-random split. Unknown scale/version, saturation and reference validity are explicit gates. Norm fit cannot certify sign/orientation/AC response; ADC rounding is only one uncertainty component; profile NOT_SELECTED and field release false.",
 "AE-S5-03": "M01=count task-state transitions; M02=count(permission and no explicit confirmation). Fixture policy only.",
 "AE-S5-04": "M01=success / all unique attempt IDs including failure, abort and invalid; duplicate imports retained but not independent repeats; M02=distinct configuration count.",
 "AE-S6-02": "M01=background-corrected FWHM centre; M02=right crossing-left crossing in spatial m; M03=existing model-qualified shape_factor*W; M04=null without co-located seabed reference. Reject disjoint legs, spatial gaps, stale positions, wrong calibration/model and one-sided profiles.",
 "AE-S6-05": "M01=valid same-origin fresh-reference axis-depth rows / all rows; axis=z_rel-height. M02=valid cover rows / all, cover=axis-radius; absent radius withdraws cover only. M03=null without independent burial truth.",
}


def block(text, tag, body):
    start, end = f"<!-- {tag}:BEGIN -->", f"<!-- {tag}:END -->"
    result = f"{start}\n{body}\n{end}"
    if start in text:
        return re.sub(re.escape(start)+".*?"+re.escape(end),lambda _:result,text,flags=re.S)
    return text.rstrip()+"\n\n"+result+"\n"


def pending_asset_status(asset, run, implemented):
    """Unrendered is distinct from missing data; physical media still needs evidence."""
    if asset['kind'] in 'PV':
        return 'BLOCKED_DATA'
    if not implemented:
        return 'BLOCKED_CODE'
    if run is None:
        return 'BLOCKED_DATA'
    if not (run/'manifest.final.yaml').is_file():
        return 'BLOCKED_DATA'
    eid=core.read_json(run/'manifest.initial.yaml')['experiment_id']
    adapter=core.read_json(run/'config_snapshot/config.json').get('adapter')
    bag=adapter=='rosbag_observation'
    if adapter=='pcap_frozen_capture' and asset['kind']=='F':
        if asset['id']=='AE-S3-02-F02':return 'BLOCKED_DATA'
        if asset['id']=='AE-S3-02-F01':
            from .pcap_container import timestamp
            rows=[r for r in core.read_records(run/'raw/packets.jsonl') if r['selected'] is True]
            if not rows or len({r['interface_key'] for r in rows})!=1 or any(timestamp(r) is None for r in rows):return 'BLOCKED_DATA'
        if not core.read_records(run/'raw/packets.jsonl'):return 'BLOCKED_DATA'
    if asset['kind']=='F':
        known=(asset['id'] in {'AE-S3-02-F01','AE-S3-02-F02'} or asset.get('recipe')=='safety_age') if eid=='AE-S3-02' else asset['id'] in stages.RECIPES
        if bag:
            known=asset['id'] in {'AE-S0-02-F01','AE-S3-02-F01','AE-S3-02-F02'}
        if not known:
            return 'BLOCKED_CODE'
    try:
        if core.read_json(run/'manifest.final.yaml')['status']!='COMPLETE':
            return 'BLOCKED_DATA'
        analysis=core.latest(run,'derived','analysis_manifest.json')
        if core.read_json(analysis/'analysis_manifest.json')['analysis_status'] in {'FAIL','BLOCKED'}:
            return 'BLOCKED_DATA'
    except ValueError:
        pass  # Not analyzed yet: reuse the registered raw before asking for capture.
    return 'PLANNED'


def update_cards(all_runs, supported):
    for name in ("PLAN","OUTPUT"):
        path = core.ROOT / f"AUV-EVID-S0S6_{name}.md"
        text = path.read_text()
        for e in core.registry()["experiments"]:
            eid = e["id"]
            matching = [r for r in all_runs if r.name.startswith(eid+"__") and (r/"manifest.final.yaml").is_file()
                        and core.read_json(r/"manifest.final.yaml")["status"]=="COMPLETE"]
            run = matching[-1] if matching else None
            kinds={core.read_json(r/'manifest.initial.yaml')['source_kind'] for r in matching}
            data_state='NO_DATA' if not kinds else 'MIXED' if len(kinds)>1 else 'SYNTHETIC_ONLY' if kinds=={'SYNTHETIC'} else 'REAL_AVAILABLE' if kinds=={'REAL'} else 'HISTORICAL_ONLY'
            adapter=core.read_json(run/'config_snapshot/config.json').get('adapter') if run else None
            is_bag=adapter=='rosbag_observation'
            is_csv=adapter=='csv_mapped'
            is_npz=adapter=='instrument_npz'
            is_pcap=adapter=='pcap_frozen_capture'
            is_host=adapter=='host_overhead'
            is_model=adapter=='bounded_existing_guidance_comparison' and core.read_json(run/'manifest.initial.yaml')['source_kind']=='SIMULATION'
            analysis_scope='既有制导/模型离线执行；本机kernel计时分列，非实艇' if is_model else '本地主机实测计时/合成输入分列；非艇载实测' if is_host else '历史文件离线观察' if is_bag else '显式NPZ采集绑定/存储数组坐标，原生计数与时钟缺项保留' if is_npz else '显式CSV映射/原生文件坐标' if is_csv else '仅软件夹具'
            if is_pcap:analysis_scope='原生捕获文件/已识别所选UDP的严格帧解析；捕获坐标不替代采样/接收时钟或动作反馈'
            if adapter=='directed_polyline_observation_v1':analysis_scope='既有纯折线投影/进度窗口对日志导航的离线观察；不执行制导或证明真实自主任务'
            if adapter=='spatial_independent_reference_v1':analysis_scope='独立参考姿态修正原三维杆臂；位置/姿态/航向分量分别保留全部计划分母，非实物导航验收'
            if name=="PLAN":
                fields = stages.CONTRACTS.get(eid, {"sample_age_ms":"ms","receive_age_ms":"ms","command_percent":"percent","feedback_value":"nullable; unit requires sensor provenance"} if eid=="AE-S3-02" else {})
                formula=FORMULAS.get(eid,'BLOCKED_CODE')
                if adapter=='directed_polyline_observation_v1':
                    from .route_following import FIELDS,FORMULA
                    fields=FIELDS;formula=FORMULA
                if adapter=='spatial_independent_reference_v1':
                    from .spatial_reference import FIELDS,FORMULA
                    fields=FIELDS;formula=FORMULA
                lines = ["**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**", "",
                         f"- 软件：{'IMPLEMENTED' if eid in supported else 'BLOCKED_CODE / NOT_STARTED'}；目标端：NOT_RUN；现场阈值：UNSET。",
                         "- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。",
                         "- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。",
                         "- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。", "",
                         "| 实际字段 | 单位/语义 |", "|---|---|", *[f"| `{k}` | {v} |" for k,v in fields.items()], "",
                         "**指标定义：** "+formula, "",
                         "**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。", ""]
                if eid in supported:
                    example_scenario='spatial_default' if adapter=='spatial_independent_reference_v1' else 'polyline_turns' if adapter=='directed_polyline_observation_v1' else 'default'
                    lines += ["**已实现命令：**", "", "```bash", f"python tools/auv_evidence/ae.py prepare --id {eid} --mode offline",
                              f"python tools/auv_evidence/ae.py fixture --id {eid} --scenario {example_scenario} --seed 42", "# 用 fixture 返回的 run_id 替换 RUN_ID",
                              "python tools/auv_evidence/ae.py run --run RUN_ID", "```", ""]
                    for asset in e["assets"]:
                        if asset["kind"]=="F":
                            lines += [f"- `{asset['id']}`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure {asset['id']}`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。"]
                else:
                    lines += ["软件前置已登记；fixture/analyze/plot 专用实现尚缺，相关命令应明确拒绝，不能写作已验证。"]
                lines += ["", "**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。"]
            else:
                lines = ["**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**", "",
                         f"implementation_status={'IMPLEMENTED' if eid in supported else 'NOT_STARTED'}；data_status={data_state}；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。", "",
                         "实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。"]
                if run:
                    manifest = core.read_json(run/"manifest.initial.yaml")
                    relative = run.relative_to(core.ROOT) if run.is_relative_to(core.ROOT) else run
                    lines += ["",f"Run：`{run.name}`；session：`{manifest['session_id']}`；来源：{manifest['source_kind']} / {manifest['processing_mode']} / offline_host。",
                              f"文件入口：[{run.name}]({relative})；raw SHA-256 完整清单：`{relative}/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。"]
                    try:
                        analysis = core.latest(run,"derived","analysis_manifest.json")
                        metrics = core.read_json(analysis/"metrics.json")
                        status = core.read_json(analysis/"analysis_manifest.json")["analysis_status"]
                        lines += ["", f"analysis_status={status}（{analysis_scope}）；指标文件：`{analysis.relative_to(core.ROOT) if analysis.is_relative_to(core.ROOT) else analysis}/metrics.json`。", "",
                                  "| 指标 | 实际值 | 单位 | 分母 | 缺项 |", "|---|---|---|---|---|",
                                  *[f"| {key} | {value['value']} | {value['unit']} | {value['denominator']} | {value['missing_reason'] or '现场阈值UNSET'} |" for key,value in metrics.items()]]
                    except ValueError:
                        lines += ["analysis_status=NOT_RUN。"]
                    lines += ["", "| 资产 | 当前实际状态 | 入口 |", "|---|---|---|"]
                    for asset in e["assets"]:
                        files = sorted((run/"figures").glob(f"r*/{asset['id']}.json")) if asset["kind"]=="F" else sorted((run/"derived").glob(f"r*/{asset['id']}.csv")) if asset["kind"]=="T" else []
                        status = "NEEDS_REVIEW" if files and asset["kind"]=="F" else "GENERATED" if files else pending_asset_status(asset,run,eid in supported)
                        note='本变种尚未生成；先复用已有run分析/出图，不因此补采' if status=='PLANNED' else '缺脚本，保留原图号' if status=='BLOCKED_CODE' else '缺真实媒体/有效数据；按quality与原始合同核实，不合成替代'
                        lines.append(f"| {asset['id']} | {status} | {files[-1].relative_to(run) if files else note} |")
                    lines += ["", "论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。",
                              f"下一操作：`python tools/auv_evidence/ae.py resume --id {eid} --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。"]
                else:
                    lines += ["", "analysis_status=NOT_RUN；本轮没有该实验完整 run/图/报告。缺专用代码标 BLOCKED_CODE，缺真实输入标 BLOCKED_DATA，既有历史成果仍未自动导入。"]
            if is_bag:
                origin=core.read_json(run/'manifest.initial.yaml')['external_source']
                lines += ['', '**当前历史bag输入变种：** `bags.py` 直接只读MCAP/SQLite；schema、QoS、源文件/原始payload哈希、解码失败与缺topic均保留。log_time/publish_time/header stamp分开；未记录的receive_monotonic/UTC为null。S3故障触发、跨时钟与独立反馈不足，响应指标不计算。S0解析覆盖率仅指所选bag消息，不冒充PC104线协议或网络丢包率。',
                          '', '```bash', f"python tools/auv_evidence/ae.py import --id {eid} --format rosbag --source '{origin.get('source',origin['files'][0]['path'])}' --provenance '{run}/config_snapshot/provenance.json' --mode offline", '```']
            if is_csv:
                origin=core.read_json(run/'manifest.initial.yaml')['external_source']
                lines += ['', '**当前CSV输入变种：** `csv_input.py`按冻结profile显式映射；完整原件在raw/source.original.csv，源行字节范围、原始单元格、原生单位和ns字符串均保留。analysis_time_ns只代表文件内坐标；未记录的源/接收/UTC时钟为null。不增加独立试次或升级原始来源。',
                          f"原始run：`{origin['source_recording_run_id']}`；原CSV SHA-256：`{origin['sha256']}`；profile/provenance和来源见证在config_snapshot/；具体命令和边界见tools/auv_evidence/CSV.md。"]
            if is_npz:
                origin=core.read_json(run/'manifest.initial.yaml')['external_source']
                lines += ['', '**原生NPZ回放：** 原件/数组dtype与shape/头部IEEE字节/采集身份和参考绑定在raw/instrument_inventory.json；存储坐标不冒充源时钟或网络接收时间。',
                          f"原始run：`{origin['source_recording_run_id']}`；bundle SHA：`{origin['bundle_sha256']}`。原始来源与实物真实性不由文件哈希认证，计数/采样时钟/参考缺项不重造。"]
            if is_pcap:
                origin=core.read_json(run/'manifest.initial.yaml')['external_source']
                lines += ['', '**原生PCAP回放变种（本段指标语义优先于上方通用fixture公式）：** 严格解析冻结文件和显式selector所选UDP；原字节、偏移、坏帧、未知流量、profile/来源见证/协议源码均保留。S0 M01仅已识别所选UDP中的原生帧解析比例，M02仅该子集的拒绝数，M03网络丢包率不可评价。S3 M01–M06全部null；F01仅单捕获接口的观察坐标，F02因缺故障/时钟映射BLOCKED_DATA。',
                          f"原始run：`{origin['source_recording_run_id']}`；捕获SHA：`{origin['sha256']}`；原件raw/original.capture。源采样/接收monotonic/UTC均null；设备uptime/DVL/echo不充当同步或独立动作反馈。来源声明不等于物理认证；完整合同与命令见tools/auv_evidence/PCAP.md。"]
            from . import media
            media_runs = [(r, media.inventory(r)) for r in matching]
            media_runs = [(r, inv) for r, inv in media_runs if inv]
            if media_runs:
                lines += ['', '**媒体索引（不增加独立试次；P/V实物验收仍未完成）：**']
                for media_run, inv in media_runs:
                    directory = core.latest(media_run, 'media', 'media_manifest.json')
                    relative = directory.relative_to(core.ROOT) if directory.is_relative_to(core.ROOT) else directory
                    lines.append(f"- `{relative}/media_index.csv`；{len(inv['entries'])}项；{inv['source_kind']}；INDEXED_NEEDS_REVIEW。同步映射和区间/误差见同目录sync_marks.json；未知拍摄时刻不推断。")
            pattern = r"(^#### "+re.escape(eid)+r"｜[^\n]+\n)(.*?)(?=^#### |^### |^## |\Z)"
            def replace(match):
                card=match.group(2)
                if run and eid in supported:
                    if name=='PLAN':
                        card=card.replace('当前：PLANNED；','当前：IMPLEMENTED（最小离线链）；')
                    else:
                        card=card.replace('| implementation_status | NOT_STARTED（本轮未审计真实仓库） |','| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |')
                        card=re.sub(r'^\| data_status \|.*$',f'| data_status | {data_state}（具体来源逐run区分） |',card,flags=re.M)
                        card=card.replace('| 实际代码与函数 | 未核实；不得只填建议路径当已有代码 |','| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |')
                        card=card.replace('| 测试命令/日志/退出码 | 未执行 |','| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |')
                        card=card.replace('| 论文可写结论 | 暂无本轮实验结论；仅可说明计划 |','| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |')
                        card=re.sub(r'^\| 实际run/session/来源 \|.*$',f"| 实际run/session/来源 | {run.name} / {core.read_json(run/'manifest.initial.yaml')['source_kind']}；session见本轮事实 |",card,flags=re.M)
                        card=card.replace('| raw路径/哈希/实际字段 | 待导入或采集；不可虚构 |','| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |')
                        card=re.sub(r'^\| 指标值、单位、分母和参考 \|.*$','| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |',card,flags=re.M)
                        try:
                            latest=core.latest(run,'derived','analysis_manifest.json')
                            state=core.read_json(latest/'analysis_manifest.json')['analysis_status']
                            card=re.sub(r'^\| analysis_status \|.*$',f"| analysis_status | {state}（{analysis_scope}） |",card,flags=re.M)
                        except ValueError:
                            pass
                return match.group(1)+block(card,f"AE:CARD:{eid}","\n".join(lines)).rstrip()+"\n\n"
            text = re.sub(pattern,replace,text,flags=re.M|re.S)
        # Uses the same safe replacement primitive as the run index updater.
        from .pipeline import replace_ledger
        replace_ledger(path,text)
