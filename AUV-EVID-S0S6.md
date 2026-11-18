# AUV-EVID-S0S6｜永久入口

本目录/仓库中的固定项目入口为 **AUV-EVID-S0S6**。版本更新不改变这个ID。

2026-11-12 阅读快照：[精简计划](docs/auv-evidence-review/PLAN_BRIEF.md)、[精简结果](docs/auv-evidence-review/OUTPUT_BRIEF.md)、[功能实施说明](docs/auv-evidence-review/IMPLEMENTATION.md)、[资产 Markdown / PDF](docs/auv-evidence-review/README.md)、[实物交接](docs/auv-evidence-review/HARDWARE_HANDOFF.md)。原始 PLAN/OUTPUT 原样保留，摘要不替代原始验收记录。

## 1. 第一次交给Codex

将本包四份Markdown放在目标仓库根目录；若已有同名文件，先比对和合并，禁止直接覆盖旧记录。

读取顺序：仓库AGENTS → 本入口 → [完整执行书](AUV-EVID-S0S6_CODEX_PROMPT.md) → [计划侧详细内容](AUV-EVID-S0S6_PLAN.md) → [产出侧详细内容](AUV-EVID-S0S6_OUTPUT.md)。

```text
请完整读取 AUV-EVID-S0S6_CODEX_PROMPT.md、AUV-EVID-S0S6_PLAN.md 和 AUV-EVID-S0S6_OUTPUT.md，并遵守当前仓库AGENTS。
本轮实际实现软件先行的采集、离线测试、分析、出图和证据审计，不要只回复计划。
先审计并复用现有代码，再以 AE-S3-02 跑通最小纵向链，随后覆盖 S0–S6 的P0与可完成的P1。
默认离线和只读：不得控制推进器、烧固件、重启PC104、改BMS或改变Jetson电源/风扇设置。
实际执行可运行的离线测试；synthetic、回放、真实台架和实艇结果分开。
每个ID补全计划卡和实际产出卡，真实记录缺项和下一操作；维护两份永久Markdown及本入口，方便以后仅凭编号续接。
```

## 2. 固定语义

S0原艇基线；S1单执行器；S2多执行器与整机；S3 Jetson–PC104联调；S4受控水域基础运动；S5自主导航；S6磁感知与巡检。

`AE-S3-02`＝失鲜、断链与安全撤权；`AE-S3-02-F01`＝分层同步时序图。`AE-S3-04`＝Jetson温度—功耗—计算时序关联。

## 3. 后续说法

“继续 AE-S1-01”“补 AE-S3-02-F01”“AE-S3-04 加一个实际舱温测点”“审计 AUV-EVID-S0S6 所有缺图”。

收到后先恢复PLAN与OUTPUT，再定位registry和原始run；新增aspect追加编号。缺数据不造图，旧数据足够则直接重绘。编号不等于实物动作授权。

## 4. 本包状态

2026-10-24 已开始软件实施，实际入口为 `python tools/auv_evidence/ae.py`；固定 registry 在 `configs/auv_evidence/registry.yaml`，运行产物与验收日志在 `artifacts/auv-evidence/`。PLAN/OUTPUT 各实验卡的新增块及运行索引记录当前状态；种子内容保留用于范围审计。

可先执行 `python tools/auv_evidence/ae.py resume --id AE-S3-02 --dry-run` 或 `python tools/auv_evidence/ae.py audit --id AUV-EVID-S0S6`。夹具验收入口：`python tools/auv_evidence/run_acceptance.py --all-stages --reuse`；本地历史MCAP/SQLite验收：`python tools/auv_evidence/run_bag_acceptance.py`。夹具图标明 SYNTHETIC，历史仿真导入图标明 SIMULATION/REPLAY，实物/目标端仍 NOT_RUN；Jetson 交接见 [HANDOFF](tools/auv_evidence/HANDOFF.md)。

媒体索引与同步合同见 [MEDIA.md](tools/auv_evidence/MEDIA.md)，入口 `index-media --run RUN_ID --manifest MEDIA.json`；离线回归 `run_media_acceptance.py`。媒体索引不增加实物覆盖或独立试次；原件/标记不足保留缺口。

本地视频PTS入口为 `probe-video --source VIDEO`，可将返回probe_manifest.json引用加入媒体条目；验证 `run_video_acceptance.py`。P1健康AE-S1-04六场景离线验收为 `run_health_acceptance.py`，其M07仍不可评价，不构成真实设备安全验收。

P1受控磁采集/标定与按会话留出见 [MAGNETIC_CALIBRATION.md](tools/auv_evidence/MAGNETIC_CALIBRATION.md)，验收 `run_magnetic_acceptance.py`。保留反号的低模长残差/高矢量误差反例、完整计划分母和未知总不确定度；不激活设备标定，实物验证仍单列缺口。原生ADC NPZ严格只读检查/来源绑定回放已实现，见 [INSTRUMENT_NPZ.md](tools/auv_evidence/INSTRUMENT_NPZ.md)，验收 `run_npz_acceptance.py`；缺原计数/源时钟不逆造，真实标定/跨时钟/大文件分片仍缺。

同次有限路线八层记录合同见 [INSPECTION_ROUTE.md](tools/auv_evidence/INSPECTION_ROUTE.md)，验收 `run_inspection_acceptance.py`。AE-S6-03-F01/F02/M01–M11仅为SYNTHETIC记录关联/分析/反例；完整感知、真实PC104/STM32、独立运动与同次水域巡检NOT_RUN。

退化与重捕完整纯v2 API回放见 [DEGRADATION.md](tools/auv_evidence/DEGRADATION.md)，入口run_degradation_acceptance.py。AE-S6-04-F01/T01/M01–M09仅支持已声明synthetic脚本/独立标签合同；缓存接受与假峰负结果保留，真实恢复NOT_RUN。

已有宽度方法的配对、三段拆分和完整失败分母见 [ATTRIBUTION.md](tools/auv_evidence/ATTRIBUTION.md)。入口run_attribution_acceptance.py；C01/F01/T01/M01–M09仅支持声明的synthetic API对照，原生范围拒绝和未知时序/物理收益保留。

原生PCAP/PCAPNG文件观察与显式来源绑定见[PCAP.md](tools/auv_evidence/PCAP.md)，验收run_pcap_acceptance.py。未知抓包只做UNVERIFIED检查；S0严格解析子集不充当网络送达率，S3响应全null、F02缺故障/clock证据BLOCKED_DATA。PNG/SVG仅诊断证据，论文正式图另按写作与图像规则审核；后台测试固定UTF-8，失败/中断与原raw均保留。

G003源时间补充审计见[FRESHNESS_CHAIN.md](tools/auv_evidence/FRESHNESS_CHAIN.md)，入口`audit_freshness_chain.py --scenario all`，`--reuse SCOPE`只追加图/报告。选定原方法体与纯仲裁/guard、15条件、显式替身和原生消息对象纯方法测试分别留证；旧消息头可拒绝不等于真实采样新鲜。G003保持OPEN，不增加31卡/66资产覆盖或实物结论。

AE-S5-01有向折线日志评估见[ROUTE_FOLLOWING.md](tools/auv_evidence/ROUTE_FOLLOWING.md)。`polyline_*`保留完整计划分母与源钟/锚、缺测/歧义/人工/中止，旧default/M01不改义；新版M04–M13与PDF/600dpi PNG另列。run_route_acceptance.py分workflows与regression --reuse，须按实际终态核验；不执行控制器或证明真实自主任务。
