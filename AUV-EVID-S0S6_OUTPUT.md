# AUV-EVID-S0S6｜产出侧详细内容

> 固定ID：`AUV-EVID-S0S6` · 初始版本：1.0.0 · 日期：2026-10-23  
> **2026-10-24 已实际开始仓库实施、离线测试和 synthetic 全链运行。** 每张卡的“本轮最新事实”、末尾运行索引和本轮验收记录是当前事实；原种子表保留为初始历史，不能再当作当前状态。目标端/实物仍 NOT_RUN。  
> 本账“NO_DATA”表示本体系尚未登记本次数据，不否认项目已有历史仿真/子链实验。后续必须先核实再导入。

## 1. 当前总状态

当前已建立 31 个实验的固定 registry，以及离线登记、不可覆盖 run、JSONL/CSV、封口校验、纯指标、PNG/SVG 与 sidecar、双用途报告、双台账增量块和缺口审计。先跑AE-S3-02故障场景，现已扩展全部18个P0、12个P1及1个P2的最小离线链，共31/31，逻辑F43/43、T16/16。各卡更完整的科研合同/原生适配/目标数据缺项继续保留，目标未宣告完成。

2026-10-24首轮收尾 HEAD 为 `5c08821`，当时本地 origin/main 同指该提交；reflog 显示会话期间远端跟踪引用被 push 更新。本任务未执行 commit/fetch/push，源码与配置仍按执行书保留未提交。后续以末尾检查点的实际 Git 快照为准，当前HEAD为cf00684，具体快照见末尾。

首轮验收：`artifacts/auv-evidence/acceptance/offline__20261024T072257844816Z__49817713579f/acceptance.json` 为 PASS，45 项 pytest 通过。第二轮：`artifacts/auv-evidence/acceptance/offline__20261024T073220344941Z__386a31fa6faf/` 的 pytest 为 **77 passed**；整体验收为 FAIL，因为 AE-S2-02 报告后的 OUTPUT 原子替换出现一次 Errno 26（文件忙）。raw、指标、图和报告没有删除；已实施唯一临时文件与有限重试，后续恢复验证须另存日志，不能覆盖该失败记录。

重要负结果：`AE-S3-02` 的 `frozen_source_live_packets` 场景，接收年龄恒为 0，现有纯 guard 没有观测到撤权/零命令；旧源采样达到 200ms 以上时仍有 151/321 个样本处于许可，恢复后显式夹具确认前仍有 20/20 个样本处于许可。这是源时间传播/保护范围的离线缺口，不能称真实 bridge 保护失效或实艇验收通过。未修改生产策略。物理停止 M04 始终 null。

初始一次夹具实现因缺少必需舵面键失败，ABORTED run 与原因保留；已补齐生产 core 的输入合同。一次扩展测试的能量手算期望写成 292/3600 Wh，实际梯形积分为 (99+97+98)/3600=0.0816667 Wh；已按独立手算纠正测试，失败不被抹除。初期探索图、代码只有哈希的早期 run 作为原型记录；后续 run 保存完整源码副本。

| 项目 | 当前事实 |
|---|---|
| 执行规范 | 本包包含 `AUV-EVID-S0S6_CODEX_PROMPT.md` |
| 计划侧详细内容 | 本包包含 `AUV-EVID-S0S6_PLAN.md` |
| 当前产出侧详细内容 | 本文件，后续由Codex按实际运行持续更新 |
| 原仓库访问/审计 | 已执行；当前HEAD cf00684，对缓存origin/main ahead7/behind0，未fetch；具体快照见最新检查点 |
| 采集/分析/绘图代码 | 31/31实验最小离线链已运行；外部格式、科研合同与其余专用链仍有缺口 |
| 离线测试 | 历史全量与后续分组回归分开保留；本轮方法配对完整证据包556项通过；定向25项/布局2项、出画布FAIL与旧529/环境失败恢复按范围保留，重复项不叠加；完整范围/日志/XML见检查点 |
| 目标端测试/真实采集 | 目标载荷/实物NOT_RUN；本地主机计时/资源的REAL来源另记，不当艇载数据 |
| 真实安全准入 | NOT_REQUESTED；只能记录现场人工批准 |
| 已有历史结果 | 已做部分SIMULATION历史bag只读导入；其他原件继续待核，不自动承接为本轮实测 |

## 2. 更新规程

每次动作都写清实际路径、命令、时间、退出码、run、数据来源和限制。结果数字必须带单位/分母/前提。没有文件或日志就不能填已完成。文档生成、软件测试、真实台架、真实运动、完整任务分别表述。

工作状态、数据状态、分析状态、资产状态和结论状态独立维护。更改PLAN的同时，OUTPUT记录实际变化及仍未完成的部分。旧运行不覆盖，新图加revision；废弃图标SUPERSEDED并保留来源。

## 3. 共用模块实际产出

| 模块 | 实现 | 实际代码路径 | 测试/日志 | 未完成/下一步 |
|---|---|---|---|---|
| AE-C01 登记与来源 | IMPLEMENTED | core.py、extensions.py、registry.yaml | 本轮全量回归中的 OT01/19 | 目标版本和固件仍 UNVERIFIED |
| AE-C02 适配采集 | IN_PROGRESS | adapters.py、pipeline.import_file、bags.py、csv_input.py、instrument_npz.py、pcap.py/pcap_container.py | MCAP/SQLite/CSV/ADC NPZ及12种原生PCAP回放通过，未知抓包仅inventory | 真实原件来源/固件/标定/跨时钟及live-passive仍缺 |
| AE-C03 数据合同 | IMPLEMENTED | metrics.py、clocks.py、units.py | 时间精度、漂移/重启/跳变、单位/坐标测试通过 | 目标实测映射未验证 |
| AE-C04 读取/转换 | IN_PROGRESS | common/protocol.py、pipeline.py、recorder.py、instrument_npz.py、pcap_container.py | golden/坏包、分片、低磁盘、SIGINT/TERM及有界NPZ/PCAP通过 | 未实现所有外部格式/大文件流式回放 |
| AE-C05 指标 | IN_PROGRESS | metrics.py、stages.py与各专用模块 | 31实验最小离线链与数值反例；实际主机/模型来源另分 | 各卡部分科研合同及原生适配仍缺 |
| AE-C06 出图 | IN_PROGRESS | pipeline.plot/stage_plot | 43逻辑F图、PNG/SVG、sidecar已运行 | 预登记F均有最小派生图；现有图仍NEEDS_REVIEW，不是现场验证 |
| AE-C07 双台账审计 | IMPLEMENTED | pipeline.audit/sync_ledgers、ledger.py | 全仓审计零完整性错误 | 不把完整性PASS等同科研/现场PASS |
| AE-C08 离线测试 | IN_PROGRESS | tools/auv_evidence/tests/ | 历史全量与后续分组回归分别保留；当前完整证据包617项通过；旧556/529、失败恢复与本轮中断/编码失败各自保留，不叠加重复项 | OT15部分语种/字体与外部适配仍缺 |
| AE-C09 媒体/真值 | IN_PROGRESS | media.py、video.py、external_reference.py；MEDIA.md、EXTERNAL_REFERENCE.md | 本地CFR/VFR+B帧解码、索引及水平ENU/航向外部参考离线链通过 | 缺真实原件、独立来源、现场同步/审核及3D评估 |
| AE-C10 双用途报告 | IN_PROGRESS | pipeline.report、claim_links.json | 31实验有最小paper/defense报告 | 不自动编辑论文/PPT，未升格实物结论 |

## 4. 逐实验实际产出与资产缺项

以下是预登记清单。Codex实施后应保留卡片、填写事实；不应删掉尚未完成的行来提升覆盖率。

### S0｜原艇基线与记录基础

#### AE-S0-01｜原系统/新增系统与版本快照

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S0-01__20261024T073304175868Z__246c92e45214 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 凭拓扑图宣称原 PC104 已有全部实时控制/安全功能。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S0-01-T01` | 原有/新增/待核实功能与责任矩阵 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |
| `AE-S0-01-P01` | 原艇与新增设备原始照片索引 | PLANNED | 尚未生成 | 后续导入真实拍摄及同步索引 |

**当前gap：** `AE-S0-01-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：设备铭牌、舱内布局、实际接线与人员确认。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：混入互相矛盾的旧说明、缺失固件版本和未提交代码，检查不能自动选最新文案作为事实。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S0-01:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S0-01__20261024T073304175868Z__246c92e45214`；session：`AES__20261024T073304175918Z__f4dc70b15d44`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S0-01__20261024T073304175868Z__246c92e45214](artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/derived/r005/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S0-01-M01 | 1 | count | 3 | 现场阈值UNSET |
| AE-S0-01-M02 | 2 | count | 3 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S0-01-T01 | GENERATED | derived/r005/AE-S0-01-T01.csv |
| AE-S0-01-P01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S0-01 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。

**媒体索引（不增加独立试次；P/V实物验收仍未完成）：**
- `artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/media/r002/media_index.csv`；1项；SYNTHETIC；INDEXED_NEEDS_REVIEW。同步映射和区间/误差见同目录sync_marks.json；未知拍摄时刻不推断。
<!-- AE:CARD:AE-S0-01:END -->

#### AE-S0-02｜协议、时间基与数据质量基线

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | MIXED（具体来源逐run区分） |
| analysis_status | PARTIAL（原生捕获文件/已识别所选UDP的严格帧解析；捕获坐标不替代采样/接收时钟或动作反馈） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S0-02__20261105T110319955421Z__b3d6100e10dc / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 没序号仍声称精确丢包率；接收时间冒充采样时间。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S0-02-F01` | 包到达间隔与异常事件 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S0-02-T01` | 协议字段与时钟能力映射 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S0-02-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：已有协议/源码；只读分流或抓包权限。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：截断包、错误长度、校验错、序号回绕/重启、时钟跳变、未知字段；已知原始包 golden fixtures。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S0-02:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=MIXED；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S0-02__20261105T110319955421Z__b3d6100e10dc`；session：`AES__20261105T110319200224Z__5682163a79db`；来源：SYNTHETIC / REPLAY / offline_host。
文件入口：[AE-S0-02__20261105T110319955421Z__b3d6100e10dc](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110319955421Z__b3d6100e10dc)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110319955421Z__b3d6100e10dc/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PARTIAL（原生捕获文件/已识别所选UDP的严格帧解析；捕获坐标不替代采样/接收时钟或动作反馈）；指标文件：`artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110319955421Z__b3d6100e10dc/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S0-02-M01 | 1.0 | fraction | 2 | 现场阈值UNSET |
| AE-S0-02-M02 | 0 | count | 2 | 现场阈值UNSET |
| AE-S0-02-M03 | None | fraction | 2 | NO_VERIFIED_SENDER_COUNT_BOOT_OR_CAPTURE_DROPS; native 8-bit sequence is not a loss-rate witness |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S0-02-F01 | NEEDS_REVIEW | figures/r002/AE-S0-02-F01.json |
| AE-S0-02-T01 | GENERATED | derived/r003/AE-S0-02-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S0-02 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。

**原生PCAP回放变种（本段指标语义优先于上方通用fixture公式）：** 严格解析冻结文件和显式selector所选UDP；原字节、偏移、坏帧、未知流量、profile/来源见证/协议源码均保留。S0 M01仅已识别所选UDP中的原生帧解析比例，M02仅该子集的拒绝数，M03网络丢包率不可评价。S3 M01–M06全部null；F01仅单捕获接口的观察坐标，F02因缺故障/时钟映射BLOCKED_DATA。
原始run：`SYNTHETIC_WIRE_CAPTURE_backward_time`；捕获SHA：`cdf1179c6f2405b3ffb221d083753b14d95c971925978bb6489ea9daa50c0710`；原件raw/original.capture。源采样/接收monotonic/UTC均null；设备uptime/DVL/echo不充当同步或独立动作反馈。来源声明不等于物理认证；完整合同与命令见tools/auv_evidence/PCAP.md。
<!-- AE:CARD:AE-S0-02:END -->

#### AE-S0-03｜原艇模式、人工操作与权限基线

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S0-03__20261024T073313484528Z__20d51e44926f / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 把人工遥控路线等同于自主算法性能对照。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S0-03-F01` | 原艇模式与指令来源时间线 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S0-03-T01` | 原有权限及需补充的能力清单 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S0-03-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：原上位机操作说明和现场确认。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：合成正常/非法模式切换、状态缺失、人工接管事件；不能自动添加生产模式。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S0-03:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S0-03__20261024T073313484528Z__20d51e44926f`；session：`AES__20261024T073313484587Z__7de2aefd0683`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S0-03__20261024T073313484528Z__20d51e44926f](artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/derived/r005/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S0-03-M01 | 1 | count | 4 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S0-03-F01 | NEEDS_REVIEW | figures/r006/AE-S0-03-F01.json |
| AE-S0-03-T01 | GENERATED | derived/r005/AE-S0-03-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S0-03 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S0-03:END -->

#### AE-S0-04｜记录器完整性与归档恢复

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S0-04__20261024T073320524245Z__7c783a3b1089 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 文件生成等于采集完整；元数据存在等于实验通过。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S0-04-F01` | 数据流覆盖与缺失时间窗 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S0-04-T01` | 归档完整性及恢复检查表 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S0-04-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：本地存储可先完成；不依赖艇体。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：空数据、低磁盘模拟、SIGINT/TERM、部分文件、进程崩溃模拟、同名输出；严禁填满真实磁盘。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S0-04:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S0-04__20261024T073320524245Z__7c783a3b1089`；session：`AES__20261024T073320524317Z__7484a0afd920`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S0-04__20261024T073320524245Z__7c783a3b1089](artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/derived/r005/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S0-04-M01 | 0.75 | fraction | 8 | 现场阈值UNSET |
| AE-S0-04-M02 | 1 | count | 8 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S0-04-F01 | NEEDS_REVIEW | figures/r006/AE-S0-04-F01.json |
| AE-S0-04-T01 | GENERATED | derived/r005/AE-S0-04-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S0-04 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S0-04:END -->

### S1｜单执行器调试

#### AE-S1-01｜单执行器映射与方向

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S1-01__20261024T073326180529Z__c25a980809c1 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 回显值等于实际转速或推力。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S1-01-T01` | 执行器编号与正反方向核对表 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |
| `AE-S1-01-F01` | 指令与可用反馈时序 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S1-01-V01` | 通道标识与同步动作视频 | PLANNED | 尚未生成 | 后续导入真实拍摄及同步索引 |

**当前gap：** `AE-S1-01-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：安全介质、物理隔离、现场急停和批准的动作方案。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：交换两个通道、反号、只有命令回显无反馈；应识别证据限制。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S1-01:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S1-01__20261024T073326180529Z__c25a980809c1`；session：`AES__20261024T073326180591Z__010dc644c994`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S1-01__20261024T073326180529Z__c25a980809c1](artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/derived/r004/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S1-01-M01 | 0 | count | 2 | 现场阈值UNSET |
| AE-S1-01-M02 | 1 | count | 2 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S1-01-T01 | GENERATED | derived/r004/AE-S1-01-T01.csv |
| AE-S1-01-F01 | NEEDS_REVIEW | figures/r004/AE-S1-01-F01.json |
| AE-S1-01-V01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S1-01 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。

**媒体索引（不增加独立试次；P/V实物验收仍未完成）：**
- `artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/media/r001/media_index.csv`；2项；SYNTHETIC；INDEXED_NEEDS_REVIEW。同步映射和区间/误差见同目录sync_marks.json；未知拍摄时刻不推断。
<!-- AE:CARD:AE-S1-01:END -->

#### AE-S1-02｜阶跃、死区与幅值响应

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S1-02__20261024T145446166151Z__5246580c02c5 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | PWM—电流曲线冒充推力标定；干转结果外推水中负载。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S1-02-F01` | 单通道阶跃输入与响应 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S1-02-F02` | 幅值—独立反馈特性及重复性 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S1-02-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：安全阶跃幅值由现场/厂家确定；测力装置为条件项。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：已知一阶响应、带死区/饱和、无稳定平台、只有电流无推力；验证指标前提。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S1-02:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S1-02__20261024T145446166151Z__5246580c02c5`；session：`AES__20261024T145446166230Z__c26b9a13347f`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S1-02__20261024T145446166151Z__5246580c02c5](artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/derived/r005/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S1-02-M01 | 1.0 | fraction | 3146 | 现场阈值UNSET |
| AE-S1-02-M02 | 0.3000000000000045 | s | 16 | 现场阈值UNSET |
| AE-S1-02-M03 | 1.0999999999999994 | s | 16 | 现场阈值UNSET |
| AE-S1-02-M04 | 2.1124999999999976 | s | 16 | 现场阈值UNSET |
| AE-S1-02-M05 | 6 | percent | 6 | 现场阈值UNSET |
| AE-S1-02-M06 | 6 | percent | 6 | 现场阈值UNSET |
| AE-S1-02-M07 | 0.18390804597701144 | fraction | 4 | 现场阈值UNSET |
| AE-S1-02-M08 | 1.0 | fraction | 26 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S1-02-F01 | NEEDS_REVIEW | figures/r009/AE-S1-02-F01.json |
| AE-S1-02-F02 | NEEDS_REVIEW | figures/r010/AE-S1-02-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S1-02 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S1-02:END -->

#### AE-S1-03｜单执行器停止与撤权响应

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S1-03__20261024T073331880617Z__6c9ecee85dc1 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 零命令等于立即停转；单机停转等于整艇停稳。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S1-03-F01` | 停止请求—输出—实测动作时间线 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S1-03-T01` | 停止证据与缺失环节 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S1-03-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：低风险工况，现场操作，不自动发停止/急停指令。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：命令立即归零但转动延迟停止、无动作反馈、不同时间域；禁止输出虚假的物理停机时间。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S1-03:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S1-03__20261024T073331880617Z__6c9ecee85dc1`；session：`AES__20261024T073331880671Z__53447a385885`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S1-03__20261024T073331880617Z__6c9ecee85dc1](artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S1-03-M01 | 0.0 | ms | 1 | 现场阈值UNSET |
| AE-S1-03-M02 | 0.0 | ms | 1 | 现场阈值UNSET |
| AE-S1-03-M03 | 4000.0 | ms | 1 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S1-03-F01 | NEEDS_REVIEW | figures/r004/AE-S1-03-F01.json |
| AE-S1-03-T01 | GENERATED | derived/r003/AE-S1-03-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S1-03 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S1-03:END -->

#### AE-S1-04｜单执行器供电与热健康

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（显式CSV映射/原生文件坐标） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 低速BMS遥测证明高频纹波合格；没测温仍生成温升曲线。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S1-04-F01` | 单执行器电压、电流与负载事件 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S1-04-F02` | 实际温度测点与运行时序 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S1-04-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：现有传感器；不默认购买/改装或拆高功率电路。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：mV/V 与 mA/A 换算、缺温度、反向电流、采样稀疏和阈值未设置。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S1-04:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3`；session：`AES__20261024T122738156318Z__e90e824f6956`；来源：SYNTHETIC / REPLAY / offline_host。
文件入口：[AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（显式CSV映射/原生文件坐标）；指标文件：`artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3/derived/r001/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S1-04-M01 | 49.25 | V | 4 | 现场阈值UNSET |
| AE-S1-04-M02 | 2.0 | A | 4 | 现场阈值UNSET |
| AE-S1-04-M03 | 0.08166666666666667 | Wh | 4 | 现场阈值UNSET |
| AE-S1-04-M04 | 23.0 | degC | 4 | 现场阈值UNSET |
| AE-S1-04-M05 | 3.0 | degC | 4 | 现场阈值UNSET |
| AE-S1-04-M06 | 1.0 | fraction | 3.0 | 现场阈值UNSET |
| AE-S1-04-M07 | None | assessment | 4 | NO_REVIEWED_FIELD_THRESHOLDS_OR_INDEPENDENT_ACCEPTANCE |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S1-04-F01 | NEEDS_REVIEW | figures/r003/AE-S1-04-F01.json |
| AE-S1-04-F02 | NEEDS_REVIEW | figures/r004/AE-S1-04-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S1-04 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。

**当前CSV输入变种：** `csv_input.py`按冻结profile显式映射；完整原件在raw/source.original.csv，源行字节范围、原始单元格、原生单位和ns字符串均保留。analysis_time_ns只代表文件内坐标；未记录的源/接收/UTC时钟为null。不增加独立试次或升级原始来源。
原始run：`AE-S1-04__20261024T122738156256Z__0f06a90c5c33`；原CSV SHA-256：`1243138cd7073a72ae68fe0ce66a706b6d6dd8534051738dea7ef57210d12e04`；profile/provenance和来源见证在config_snapshot/；具体命令和边界见tools/auv_evidence/CSV.md。
<!-- AE:CARD:AE-S1-04:END -->

### S2｜多执行器与整机集成

#### AE-S2-01｜推力分配与多通道约束

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S2-01__20261024T073337892442Z__95edcd0c4fbd / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 无推力传感器仍声称分配后的实际合力精度。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S2-01-F01` | 自由度请求与各执行通道输出 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S2-01-F02` | 指令限幅与饱和时间分布 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S2-01-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：原 STM32 配置/协议与低风险多通道试验。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：已知分配矩阵的可手算样例、秩不足、通道故障、饱和；不改写生产分配算法。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S2-01:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S2-01__20261024T073337892442Z__95edcd0c4fbd`；session：`AES__20261024T073337892502Z__f864bc48c0f3`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S2-01__20261024T073337892442Z__95edcd0c4fbd](artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/derived/r002/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S2-01-M01 | 0 | normalized | 6 | 现场阈值UNSET |
| AE-S2-01-M02 | 0.3333333333333333 | fraction | 6 | 现场阈值UNSET |
| AE-S2-01-M03 | None | N | 6 | NO_CALIBRATED_FORCE_MEASUREMENT |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S2-01-F01 | NEEDS_REVIEW | figures/r005/AE-S2-01-F01.json |
| AE-S2-01-F02 | NEEDS_REVIEW | figures/r006/AE-S2-01-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S2-01 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S2-01:END -->

#### AE-S2-02｜并发负载与电源裕量观测

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 证明未测线路/瞬态都安全；绕过BMS或自动设电流阈值。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S2-02-F01` | 并发负载事件与电压电流 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S2-02-T01` | 供电测量范围和阈值检查 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S2-02-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：现场批准负载顺序与供电保护；仪器读数只读。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：重复电源轨、单位错、时基不同、稀疏采样漏瞬态示例。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S2-02:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56`；session：`AES__20261024T073345388932Z__755b80313eec`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56](artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S2-02-M01 | 0.08166666666666667 | Wh | 4 | 现场阈值UNSET |
| AE-S2-02-M02 | 2 | V | 4 | 现场阈值UNSET |
| AE-S2-02-M03 | None | degC | 4 | TEMPERATURE_SENSOR_ABSENT |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S2-02-F01 | NEEDS_REVIEW | figures/r004/AE-S2-02-F01.json |
| AE-S2-02-T01 | GENERATED | derived/r003/AE-S2-02-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S2-02 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S2-02:END -->

#### AE-S2-03｜艇载磁卫生与设备干扰

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S2-03__20261024T074313827489Z__1741032dcfcb / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 单次频谱证明整艇绝对定位精度；ADC等效噪声当传感器实际精度。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S2-03-F01` | 设备工况配对磁场时间序列 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S2-03-F02` | 同处理参数下的噪声频谱/目标频带对照 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S2-03-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：TMR/ADC可用、状态可同步；真实电机动作必须人工授权。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：含已知正弦及宽带噪声的样例、不同采样率、饱和、掉样；结果检查单位和频带。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S2-03:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S2-03__20261024T074313827489Z__1741032dcfcb`；session：`AES__20261024T074313827551Z__2c34c6e057cf`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S2-03__20261024T074313827489Z__1741032dcfcb](artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/derived/r001/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S2-03-M01 | 1.4142135623730951 | nT | 128 | 现场阈值UNSET |
| AE-S2-03-M03 | 2.0 | nT^2 | 128 | 现场阈值UNSET |
| AE-S2-03-M02 | 1.5811388300841898 | nT | 128 | 现场阈值UNSET |
| AE-S2-03-M04 | 2.5 | nT^2 | 128 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S2-03-F01 | NEEDS_REVIEW | figures/r003/AE-S2-03-F01.json |
| AE-S2-03-F02 | NEEDS_REVIEW | figures/r004/AE-S2-03-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S2-03 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S2-03:END -->

#### AE-S2-04｜整机持续运行与资源健康

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S2-04__20261024T073350671112Z__edcae1db746c / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 30分钟零故障证明长期可靠或水下可用。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S2-04-F01` | 整机健康与断流时间线 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S2-04-T01` | 设备稳定运行和数据完整性汇总 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S2-04-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：台架联合运行；温度阈值有来源，禁止自动压力升档。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：持续合成流、间歇断流、重启、计数器回绕和队列溢出。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S2-04:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S2-04__20261024T073350671112Z__edcae1db746c`；session：`AES__20261024T073350671178Z__12d21d76df4c`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S2-04__20261024T073350671112Z__edcae1db746c](artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S2-04-M01 | 0.75 | fraction | 8 | 现场阈值UNSET |
| AE-S2-04-M02 | 27 | percent | 8 | 现场阈值UNSET |
| AE-S2-04-M03 | 1 | count | 8 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S2-04-F01 | NEEDS_REVIEW | figures/r004/AE-S2-04-F01.json |
| AE-S2-04-T01 | GENERATED | derived/r003/AE-S2-04-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S2-04 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S2-04:END -->

### S3｜Jetson–PC104 跨层联调

#### AE-S3-01｜同会话输入—接纳—反馈链路

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S3-01__20261024T073357474853Z__0fc59b1fa354 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 把独立磁测/求解/PC104测试拼成同次整艇闭环。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S3-01-F01` | 同次跨层瀑布/事件时序 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S3-01-F02` | 各可测链路延迟分布与不确定度 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S3-01-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：同次记录、原协议可读分流、有效关联及同步条件。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：已知时延流水线、多时钟偏移/漂移、缺接纳事件、重复请求；不改旧UDP格式。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S3-01:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S3-01__20261024T073357474853Z__0fc59b1fa354`；session：`AES__20261024T073357474927Z__3462e4b6cdf3`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S3-01__20261024T073357474853Z__0fc59b1fa354](artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/derived/r002/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S3-01-M01 | 0.75 | fraction | 4 | 现场阈值UNSET |
| AE-S3-01-M02 | 2.0 | ms | 3 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S3-01-F01 | NEEDS_REVIEW | figures/r005/AE-S3-01-F01.json |
| AE-S3-01-F02 | NEEDS_REVIEW | figures/r006/AE-S3-01-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S3-01 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S3-01:END -->

#### AE-S3-02｜失鲜、断链与安全撤权

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | MIXED（具体来源逐run区分） |
| analysis_status | PARTIAL（原生捕获文件/已识别所选UDP的严格帧解析；捕获坐标不替代采样/接收时钟或动作反馈） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S3-02__20261108T112829968516Z__462c40f0c7cf / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 零输出冒充艇体停稳；模型故障注入冒充真实断链；恢复后默认自动重授权。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S3-02-F01` | 失鲜/断链—撤权—命令—实际反馈同步时间线 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S3-02-F02` | 各故障条件的分层响应延迟统计 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S3-02-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：现场批准的故障场景和独立保护；先在无执行器/仿真验证。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：冻结旧值但持续发包、断链、乱序、恢复、求解超时、只有软件状态无物理反馈；实物故障注入禁自动执行。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S3-02:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=MIXED；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S3-02__20261108T112829968516Z__462c40f0c7cf`；session：`AES__20261108T112829320289Z__cc63784788f9`；来源：SYNTHETIC / REPLAY / offline_host。
文件入口：[AE-S3-02__20261108T112829968516Z__462c40f0c7cf](artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112829968516Z__462c40f0c7cf)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112829968516Z__462c40f0c7cf/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PARTIAL（原生捕获文件/已识别所选UDP的严格帧解析；捕获坐标不替代采样/接收时钟或动作反馈）；指标文件：`artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112829968516Z__462c40f0c7cf/derived/r001/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S3-02-M01 | None | ms | 0 | NO_ANNOTATED_FAULT_OR_VERIFIED_SOURCE_RECEIVE_CLOCK |
| AE-S3-02-M02 | None | ms | 0 | NO_ANNOTATED_FAULT_OR_VERIFIED_SOURCE_RECEIVE_CLOCK |
| AE-S3-02-M03 | None | ms | 0 | NO_ANNOTATED_FAULT_OR_VERIFIED_SOURCE_RECEIVE_CLOCK |
| AE-S3-02-M04 | None | ms | 0 | NO_INDEPENDENT_EXECUTION_FEEDBACK |
| AE-S3-02-M05 | None | samples | 0 | NO_ANNOTATED_FAULT_OR_VERIFIED_SOURCE_RECEIVE_CLOCK |
| AE-S3-02-M06 | None | samples | 0 | NO_ANNOTATED_FAULT_OR_VERIFIED_SOURCE_RECEIVE_CLOCK |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S3-02-F01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |
| AE-S3-02-F02 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S3-02 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。

**原生PCAP回放变种（本段指标语义优先于上方通用fixture公式）：** 严格解析冻结文件和显式selector所选UDP；原字节、偏移、坏帧、未知流量、profile/来源见证/协议源码均保留。S0 M01仅已识别所选UDP中的原生帧解析比例，M02仅该子集的拒绝数，M03网络丢包率不可评价。S3 M01–M06全部null；F01仅单捕获接口的观察坐标，F02因缺故障/时钟映射BLOCKED_DATA。
原始run：`SYNTHETIC_WIRE_CAPTURE_no_timestamps`；捕获SHA：`aa4c5d93c4da39472b8669a7144f9d309576b7356d08056e3dff99d8fad04a81`；原件raw/original.capture。源采样/接收monotonic/UTC均null；设备uptime/DVL/echo不充当同步或独立动作反馈。来源声明不等于物理认证；完整合同与命令见tools/auv_evidence/PCAP.md。
<!-- AE:CARD:AE-S3-02:END -->

#### AE-S3-03｜控制期限与回退有效性

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S3-03__20261024T073405018023Z__2daea07dab87 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 一次p95小于50ms等于全栈硬实时保证。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S3-03-F01` | 每周期计算耗时、期限与回退标志 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S3-03-F02` | 正常/压力条件延迟分布和失败分母 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S3-03-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：目标端同会话计时；控制频率和安全期限须从配置核实。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：超时、异常退出、空解、迟到解、周期漏执行；分母不能只算成功解。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S3-03:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S3-03__20261024T073405018023Z__2daea07dab87`；session：`AES__20261024T073405018091Z__b4f5fed25bb3`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S3-03__20261024T073405018023Z__2daea07dab87](artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/derived/r002/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S3-03-M01 | 0.8 | fraction | 5 | 现场阈值UNSET |
| AE-S3-03-M02 | 4 | count | 5 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S3-03-F01 | NEEDS_REVIEW | figures/r005/AE-S3-03-F01.json |
| AE-S3-03-F02 | NEEDS_REVIEW | figures/r006/AE-S3-03-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S3-03 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S3-03:END -->

#### AE-S3-04｜Jetson温度—功耗—计算时序关联

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PARTIAL（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S3-04__20261110T141826272938Z__e8e5fd571068 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 芯片温度当舱温；VDD_IN当整艇电池功耗；频率降低必然热降频。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S3-04-F01` | 实际温度测点、频率与运行事件 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S3-04-F02` | 功耗/温度区间与求解延迟关联 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S3-04-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：Jetson实测与载板/BSP识别；只读，不锁频、不改风扇/电源模式。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：多版本tegrastats文本、离线CPU、缺GPU温度、字段重排、mW/W与mC/C、x86无Jetson接口。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S3-04:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S3-04__20261110T141826272938Z__e8e5fd571068`；session：`AES__20261110T141826273027Z__7153aa704521`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S3-04__20261110T141826272938Z__e8e5fd571068](artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141826272938Z__e8e5fd571068)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141826272938Z__e8e5fd571068/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PARTIAL（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141826272938Z__e8e5fd571068/derived/r005/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S3-04-M01 | 42.0 | degC | 2 | 现场阈值UNSET |
| AE-S3-04-M02 | None | Wh | 6 | NATIVE_SAMPLE_TIME_UNKNOWN_RECEIPT_NOT_INTEGRATION_CLOCK |
| AE-S3-04-M03 | None | ms | 6 | NO_SAME_SESSION_COMPUTE_CLOCK_ASSOCIATION |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S3-04-F01 | NEEDS_REVIEW | figures/r001/AE-S3-04-F01.json |
| AE-S3-04-F02 | NEEDS_REVIEW | figures/r002/AE-S3-04-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S3-04 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S3-04:END -->

#### AE-S3-05｜记录与可视化的扰动评估

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | MIXED（具体来源逐run区分） |
| analysis_status | PASS（本地主机实测计时/合成输入分列；非艇载实测） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S3-05__20261024T162446688467Z__8f3d64e88fc0 / REAL；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 在PC上的开销结论直接外推Jetson。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S3-05-F01` | 记录配置之间的时延与资源对照 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S3-05-T01` | 记录器影响与所采用配置 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S3-05-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：目标机负载与最低独立计时；非侵入式被动采集。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：可控文件流和人工开销夹具；生产端不开压力测试；无目标设备只记主机离线性能。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S3-05:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=MIXED；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S3-05__20261024T162446688467Z__8f3d64e88fc0`；session：`AES__20261024T162446688530Z__72d428c0807f`；来源：REAL / DIRECT / offline_host。
文件入口：[AE-S3-05__20261024T162446688467Z__8f3d64e88fc0](artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0)；raw SHA-256 完整清单：`artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（本地主机实测计时/合成输入分列；非艇载实测）；指标文件：`artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/derived/r002/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S3-05-M01 | 1.7316454000000001 | ms | 6 | 现场阈值UNSET |
| AE-S3-05-M02 | 8.718058450000001 | ms | 6 | 现场阈值UNSET |
| AE-S3-05-M03 | 0.07500000000000001 | fraction | 6 | 现场阈值UNSET |
| AE-S3-05-M04 | 0.475 | fraction | 6 | 现场阈值UNSET |
| AE-S3-05-M05 | 3.8997005000000002 | ms | 6 | 现场阈值UNSET |
| AE-S3-05-M06 | 82.1024895 | ms | 6 | 现场阈值UNSET |
| AE-S3-05-M07 | 0.0 | MiB | 6 | 现场阈值UNSET |
| AE-S3-05-M08 | 0.0 | MiB | 6 | 现场阈值UNSET |
| AE-S3-05-M09 | 0.0 | fraction | 240 | 现场阈值UNSET |
| AE-S3-05-M10 | 1.0 | fraction | 12 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S3-05-F01 | NEEDS_REVIEW | figures/r003/AE-S3-05-F01.json |
| AE-S3-05-T01 | GENERATED | derived/r002/AE-S3-05-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S3-05 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S3-05:END -->

### S4｜受控水域基础运动

#### AE-S4-01｜下水条件与静水状态证据

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 检查表全绿等于设备安全认证或防水等级证明。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S4-01-T01` | 下水前现场条件及未关闭项 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |
| `AE-S4-01-P01` | 场地、测量装置与艇体安装照片 | PLANNED | 尚未生成 | 后续导入真实拍摄及同步索引 |

**当前gap：** `AE-S4-01-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：现场负责人确认；回收、隔离、通信和应急方案。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：缺签认、缺照片、未测量密封、范围外场地；软件不得自动签发安全许可。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S4-01:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7`；session：`AES__20261024T073411706366Z__b7964091e3f3`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7](artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S4-01-M01 | 0 | count | 5 | 现场阈值UNSET |
| AE-S4-01-M02 | None | bool | 5 | SOFTWARE_CANNOT_ISSUE_FIELD_RELEASE |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S4-01-T01 | GENERATED | derived/r003/AE-S4-01-T01.csv |
| AE-S4-01-P01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S4-01 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S4-01:END -->

#### AE-S4-02｜基础运动响应

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S4-02__20261024T073415335711Z__a8b3406b387a / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 自身估计作独立真值；一次水试证明复杂海况性能。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S4-02-F01` | 目标与实测/估计航向速度深度响应 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S4-02-F02` | 对应航迹与输入事件 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S4-02-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：安全限幅、现场接管；反馈传感器与坐标系已核对。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：跨±pi航向、不同ENU/NED/FLU/FRD、偏置、无稳态、传感器失效。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S4-02:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S4-02__20261024T073415335711Z__a8b3406b387a`；session：`AES__20261024T073415335875Z__a608937b81bb`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S4-02__20261024T073415335711Z__a8b3406b387a](artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/derived/r002/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S4-02-M01 | 0.20000000000000043 | rad | 8 | 现场阈值UNSET |
| AE-S4-02-M02 | None | m | 8 | INTERNAL_ESTIMATE_IS_NOT_INDEPENDENT_TRUTH |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S4-02-F01 | NEEDS_REVIEW | figures/r005/AE-S4-02-F01.json |
| AE-S4-02-F02 | NEEDS_REVIEW | figures/r006/AE-S4-02-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S4-02 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S4-02:END -->

#### AE-S4-03｜外部真值与导航评估

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（独立参考姿态修正原三维杆臂；位置/姿态/航向分量分别保留全部计划分母，非实物导航验收） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S4-03__20261111T071336937013Z__957409000ecf / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 水下默认有GNSS；没有独立参考仍报告绝对定位精度。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S4-03-F01` | 外部参考与内部航迹叠加 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S4-03-F02` | 误差、参考不确定度与有效时间窗 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S4-03-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：根据场地现有设施确定参考；不强制新增昂贵设备。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：无真值、真值掉线、杆臂错、估计轨迹冒充参考、先对齐整条结果导致泄漏。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S4-03:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S4-03__20261111T071336937013Z__957409000ecf`；session：`AES__20261111T071336937075Z__703b67bd04f4`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S4-03__20261111T071336937013Z__957409000ecf](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（独立参考姿态修正原三维杆臂；位置/姿态/航向分量分别保留全部计划分母，非实物导航验收）；指标文件：`artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S4-03-M01 | 1.0 | fraction | 7 | 现场阈值UNSET |
| AE-S4-03-M02 | 1.0 | fraction | 6.0 | 现场阈值UNSET |
| AE-S4-03-M13 | 1.0 | fraction | 7 | 现场阈值UNSET |
| AE-S4-03-M14 | 1.0 | fraction | 7 | 现场阈值UNSET |
| AE-S4-03-M15 | 1.0 | fraction | 6.0 | 现场阈值UNSET |
| AE-S4-03-M16 | 1.0 | fraction | 6.0 | 现场阈值UNSET |
| AE-S4-03-M03 | 0.49999999999999983 | m | 7 | 现场阈值UNSET |
| AE-S4-03-M04 | 0.0199999999999999 | rad | 7 | 现场阈值UNSET |
| AE-S4-03-M05 | 0.5000000000000002 | m | 7 | 现场阈值UNSET |
| AE-S4-03-M06 | 0.13894507176458926 | m | 7 | 现场阈值UNSET |
| AE-S4-03-M07 | 0.015963195427505884 | rad | 7 | 现场阈值UNSET |
| AE-S4-03-M08 | 0.5385164807134503 | m | 7 | 现场阈值UNSET |
| AE-S4-03-M09 | 0.19999999999999996 | m | 7 | 现场阈值UNSET |
| AE-S4-03-M10 | 0.5385164807134505 | m | 7 | 现场阈值UNSET |
| AE-S4-03-M11 | 0.019999999999999993 | rad | 7 | 现场阈值UNSET |
| AE-S4-03-M12 | 0.0150000005 | rad | 7 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S4-03-F01 | NEEDS_REVIEW | figures/r003/AE-S4-03-F01.json |
| AE-S4-03-F02 | NEEDS_REVIEW | figures/r004/AE-S4-03-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S4-03 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S4-03:END -->

#### AE-S4-04｜真实接管、减速与回收过程

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S4-04__20261024T073421963827Z__4e0c5b016ff0 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 撤权必定停稳、上浮在任何场景都安全。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S4-04-F01` | 接管事件—指令—真实运动响应 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S4-04-V01` | 接管及回收连续视频 | PLANNED | 尚未生成 | 后续导入真实拍摄及同步索引 |

**当前gap：** `AE-S4-04-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：现场核准动作与回收；不在水域自动制造危险失效。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：撤权后继续惯性漂移/下沉、无运动反馈、失败退出。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S4-04:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S4-04__20261024T073421963827Z__4e0c5b016ff0`；session：`AES__20261024T073421963929Z__ef6c7ef4081a`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S4-04__20261024T073421963827Z__4e0c5b016ff0](artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0/derived/r002/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S4-04-M01 | 3.0 | m | 7 | 现场阈值UNSET |
| AE-S4-04-M02 | 0.6000000000000001 | m | 7 | 现场阈值UNSET |
| AE-S4-04-M03 | None | ms | 9 | NO_REAL_INDEPENDENT_MOTION_FEEDBACK |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S4-04-F01 | NEEDS_REVIEW | figures/r003/AE-S4-04-F01.json |
| AE-S4-04-V01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S4-04 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S4-04:END -->

### S5｜自主导航与任务运行

#### AE-S5-01｜自主航点、直线与Zig-zag

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | FAIL（既有纯折线投影/进度窗口对日志导航的离线观察；不执行制导或证明真实自主任务） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S5-01__20261108T145152248668Z__f387651e4c45 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 沿预设线航行等于基于海缆观测自主巡检。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S5-01-F01` | 计划路线、执行航迹和阶段切换 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S5-01-F02` | 误差、控制与自主状态时间线 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S5-01-V01` | 自主任务连续实拍 | PLANNED | 尚未生成 | 后续导入真实拍摄及同步索引 |

**当前gap：** `AE-S5-01-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：S4基础能力、原控制链和人工接管已核验。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：含转弯/横切、多次进入同一路段、最近点误匹配、人工干预/提前终止。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S5-01:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S5-01__20261108T145152248668Z__f387651e4c45`；session：`AES__20261108T145152248768Z__18d39439a62f`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S5-01__20261108T145152248668Z__f387651e4c45](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145152248668Z__f387651e4c45)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145152248668Z__f387651e4c45/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=FAIL（既有纯折线投影/进度窗口对日志导航的离线观察；不执行制导或证明真实自主任务）；指标文件：`artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145152248668Z__f387651e4c45/derived/r001/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S5-01-F01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |
| AE-S5-01-F02 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |
| AE-S5-01-V01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S5-01 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S5-01:END -->

#### AE-S5-02｜系统能力与安全基线对照

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | MIXED（具体来源逐run区分） |
| analysis_status | PASS（既有制导/模型离线执行；本机kernel计时分列，非实艇） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S5-02__20261030T045509994861Z__b557911af30f / SIMULATION；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 把自动化能力提升直接写成控制算法创新；实艇关闭安全保护做消融。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S5-02-T01` | 原系统—新增系统能力与责任对照 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |
| `AE-S5-02-F01` | 匹配且安全基线的控制/跟踪结果 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S5-02-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：基线均安全；高风险消融仅仿真或隔离回放。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：参数/场地不匹配、人工与自主混作性能基线、失败运行被删除。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S5-02:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=MIXED；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S5-02__20261030T045509994861Z__b557911af30f`；session：`AES__20261030T045509994921Z__dd43f731238e`；来源：SIMULATION / DIRECT / offline_host。
文件入口：[AE-S5-02__20261030T045509994861Z__b557911af30f](artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f)；raw SHA-256 完整清单：`artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（既有制导/模型离线执行；本机kernel计时分列，非实艇）；指标文件：`artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/derived/r002/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S5-02-M01 | 1.0 | fraction | 4 | 现场阈值UNSET |
| AE-S5-02-M02 | 1.0 | fraction | 4 | 现场阈值UNSET |
| AE-S5-02-M03 | 1.0 | fraction | 4 | 现场阈值UNSET |
| AE-S5-02-M04 | 0.0 | fraction | 4 | 现场阈值UNSET |
| AE-S5-02-M05 | 0.5094762589164243 | m | 4 | 现场阈值UNSET |
| AE-S5-02-M06 | 0.001019715817479186 | rad/s | 4 | 现场阈值UNSET |
| AE-S5-02-M07 | 0.09285257083333334 | ms | 4 | 现场阈值UNSET |
| AE-S5-02-M08 | 1.0 | fraction | 4 | 现场阈值UNSET |
| AE-S5-02-M09 | 1.0 | fraction | 8 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S5-02-T01 | GENERATED | derived/r002/AE-S5-02-T01.csv |
| AE-S5-02-F01 | NEEDS_REVIEW | figures/r002/AE-S5-02-F01.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S5-02 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S5-02:END -->

#### AE-S5-03｜任务暂停、恢复与状态切换

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S5-03__20261024T073436729441Z__560cf42c1504 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 界面状态变化即实际安全恢复。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S5-03-F01` | 质量—任务—授权—运动时间线 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S5-03-T01` | 恢复前提与实际处置结果 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S5-03-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：经批准的低风险场景；硬件保护独立保留。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：阈值边缘抖动、长期失鲜、恢复缺确认、目标身份变化；不凭简单confidence自动全授权。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S5-03:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S5-03__20261024T073436729441Z__560cf42c1504`；session：`AES__20261024T073436729513Z__a66a39104554`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S5-03__20261024T073436729441Z__560cf42c1504](artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S5-03-M01 | 2 | count | 4 | 现场阈值UNSET |
| AE-S5-03-M02 | 0 | count | 4 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S5-03-F01 | NEEDS_REVIEW | figures/r004/AE-S5-03-F01.json |
| AE-S5-03-T01 | GENERATED | derived/r003/AE-S5-03-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S5-03 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S5-03:END -->

#### AE-S5-04｜独立重复与失败运行汇总

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S5-04__20261024T073443972355Z__37369a850e3b / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 3/3通过等于普遍可靠；隐藏失败运行。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S5-04-F01` | 各次运行结果与离散性 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S5-04-T01` | 全部尝试及排除原因 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S5-04-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：预先确定安全的重复方案；3次/5次仅规划建议非认证门槛。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：故意混入失败和无效run、相同run重复导入、参数变更；禁止按大量时间样本冒充独立重复。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S5-04:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S5-04__20261024T073443972355Z__37369a850e3b`；session：`AES__20261024T073443972420Z__b31cca394850`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S5-04__20261024T073443972355Z__37369a850e3b](artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S5-04-M01 | 0.4 | fraction | 5 | 现场阈值UNSET |
| AE-S5-04-M02 | 1 | configuration_count | 6 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S5-04-F01 | NEEDS_REVIEW | figures/r004/AE-S5-04-F01.json |
| AE-S5-04-T01 | GENERATED | derived/r003/AE-S5-04-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S5-04 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S5-04:END -->

### S6｜受控海缆感知与自主巡检

#### AE-S6-01｜受控磁采集、标定与留出数据

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（显式NPZ采集绑定/存储数组坐标，原生计数与时钟缺项保留） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S6-01__20261030T075304133501Z__9c81aa24d25e / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 标定拟合好就证明真实三相海缆埋深准确。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S6-01-F01` | 原始磁信号与受控几何记录 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S6-01-F02` | 标定/留出残差与不确定度 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S6-01-P01` | 受控目标、传感器及参考装置 | PLANNED | 尚未生成 | 后续导入真实拍摄及同步索引 |

**当前gap：** `AE-S6-01-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：安全隔离模拟源；不得接触运行高压海缆；几何参考明确。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：已知解析磁信号、未知比例、反号、标定版本错、按逐点随机切分造成泄漏。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S6-01:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S6-01__20261030T075304133501Z__9c81aa24d25e`；session：`AES__SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42`；来源：SYNTHETIC / REPLAY / offline_host。
文件入口：[AE-S6-01__20261030T075304133501Z__9c81aa24d25e](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T075304133501Z__9c81aa24d25e)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S6-01__20261030T075304133501Z__9c81aa24d25e/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（显式NPZ采集绑定/存储数组坐标，原生计数与时钟缺项保留）；指标文件：`artifacts/auv-evidence/synthetic/AE-S6-01__20261030T075304133501Z__9c81aa24d25e/derived/r001/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S6-01-M01 | 1.0 | fraction | 912 | 现场阈值UNSET |
| AE-S6-01-M02 | 0.0 | fraction | 912 | 现场阈值UNSET |
| AE-S6-01-M03 | 1.744281101647712e-05 | uT | 256 | 现场阈值UNSET |
| AE-S6-01-M04 | 1.826573407033043e-05 | uT | 3 | 现场阈值UNSET |
| AE-S6-01-M05 | 3.128752745997957e-05 | uT | 3 | 现场阈值UNSET |
| AE-S6-01-M06 | 1.0 | fraction | 656 | 现场阈值UNSET |
| AE-S6-01-M07 | 1.0 | fraction | 3 | 现场阈值UNSET |
| AE-S6-01-M08 | None | uT | 0 | CALIBRATION_PARAMETER_AND_MODEL_UNCERTAINTY_NOT_ESTIMATED |
| AE-S6-01-M09 | 1.0 | fraction | 3 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S6-01-F01 | NEEDS_REVIEW | figures/r003/AE-S6-01-F01.json |
| AE-S6-01-F02 | NEEDS_REVIEW | figures/r002/AE-S6-01-F02.json |
| AE-S6-01-P01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S6-01 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。

**原生NPZ回放：** 原件/数组dtype与shape/头部IEEE字节/采集身份和参考绑定在raw/instrument_inventory.json；存储坐标不冒充源时钟或网络接收时间。
原始run：`SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42`；bundle SHA：`f708a80e8f52e9b3ef9f38ad6e5fad32743b9bf80627653ee21c88fdeb973e1d`。原始来源与实物真实性不由文件哈希认证，计数/采样时钟/参考缺项不重造。
<!-- AE:CARD:AE-S6-01:END -->

#### AE-S6-02｜主动横切与几何分项输出

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 一个置信度同时证明定位、绝对埋深和执行许可。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S6-02-F01` | 空间剖面、背景、半高交点/模型拟合 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S6-02-F02` | 几何分项输出、许可及参考误差 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |

**当前gap：** `AE-S6-02-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：可以先台架受控扫描；进入水域需已批准自主运动。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：变速、单侧覆盖、断段、错模型、同形异宽、位置失鲜；复用现有算法不另造新方法。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S6-02:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6`；session：`AES__20261024T073449916597Z__e7a38f4212d3`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6](artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/derived/r002/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S6-02-M01 | 0.0 | m | 201 | 现场阈值UNSET |
| AE-S6-02-M02 | 2.0 | m | 201 | 现场阈值UNSET |
| AE-S6-02-M03 | 1.0 | m | 201 | 现场阈值UNSET |
| AE-S6-02-M04 | None | m | 201 | NO_SAME_LOCATION_SEABED_REFERENCE |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S6-02-F01 | NEEDS_REVIEW | figures/r005/AE-S6-02-F01.json |
| AE-S6-02-F02 | NEEDS_REVIEW | figures/r006/AE-S6-02-F02.json |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S6-02 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S6-02:END -->

#### AE-S6-03｜同次有限路线自主巡检

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S6-03__20261103T143455897650Z__7299da37f2b6 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 把历史70m仿真指标写成本次实测；独立子链相加等于整艇验收。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S6-03-F01` | 真实/估计目标、实际航迹与任务阶段 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S6-03-F02` | 观测—授权—执行—横偏同时间轴 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S6-03-V01` | 同次巡检原始视频 | PLANNED | 尚未生成 | 后续导入真实拍摄及同步索引 |

**当前gap：** `AE-S6-03-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：S5能力与目标条件；全部核心流同次采集。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：仿真全链夹具、混入不同session、缺一个执行环节、仅预设路线；拒绝错误完整闭环声明。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S6-03:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S6-03__20261103T143455897650Z__7299da37f2b6`；session：`AES__20261103T143455897737Z__15ba740865b9`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S6-03__20261103T143455897650Z__7299da37f2b6](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/derived/r001/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S6-03-M01 | 1.8 | s | 1 | 现场阈值UNSET |
| AE-S6-03-M02 | 0.20000000000000018 | s | 1 | 现场阈值UNSET |
| AE-S6-03-M03 | 0.0 | s | 1 | 现场阈值UNSET |
| AE-S6-03-M04 | 0.07739269502516286 | m | 96 | 现场阈值UNSET |
| AE-S6-03-M05 | 1.0 | fraction | 96 | 现场阈值UNSET |
| AE-S6-03-M06 | 1.0 | fraction | 20 | 现场阈值UNSET |
| AE-S6-03-M07 | 1 | bool | 1 | 现场阈值UNSET |
| AE-S6-03-M08 | 1.0 | fraction | 960 | 现场阈值UNSET |
| AE-S6-03-M09 | 1.0 | fraction | 120 | 现场阈值UNSET |
| AE-S6-03-M10 | 0 | count | 120 | 现场阈值UNSET |
| AE-S6-03-M11 | None | bool | 1 | PHYSICAL_INSPECTION_AND_INDEPENDENT_ACTION_FEEDBACK_NOT_RUN |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S6-03-F01 | NEEDS_REVIEW | figures/r003/AE-S6-03-F01.json |
| AE-S6-03-F02 | NEEDS_REVIEW | figures/r002/AE-S6-03-F02.json |
| AE-S6-03-V01 | BLOCKED_DATA | 缺真实媒体/有效数据；按quality与原始合同核实，不合成替代 |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S6-03 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S6-03:END -->

#### AE-S6-04｜无源、低质量、丢失与重捕

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S6-04__20261103T155304267444Z__56d3aed14bc9 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 未标注数据算漏检率；实艇关闭保护追求对照。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S6-04-F01` | 源/质量变化与任务、动作时间线 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S6-04-T01` | 无源及退化条件的任务结果 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S6-04-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：源变化或退化由人工安全方案控制。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：无源、假峰、多源、短暂丢失、背景变化；标签未知时不算检测率。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S6-04:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S6-04__20261103T155304267444Z__56d3aed14bc9`；session：`AES__20261103T155304267512Z__bd9e44c5b283`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S6-04__20261103T155304267444Z__56d3aed14bc9](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/derived/r001/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S6-04-M01 | None | fraction | 0 | NO_PLANNED_LABELLED_POINTS |
| AE-S6-04-M02 | 0.35 | fraction | 20 | 现场阈值UNSET |
| AE-S6-04-M03 | 0.0 | fraction | 20 | 现场阈值UNSET |
| AE-S6-04-M04 | 32.800000000000004 | s | 1 | 现场阈值UNSET |
| AE-S6-04-M05 | 1 | fraction | 1 | 现场阈值UNSET |
| AE-S6-04-M06 | 1.0 | fraction | 382 | 现场阈值UNSET |
| AE-S6-04-M07 | None | s | 0 | INDEPENDENT_PHYSICAL_RECOVERY_NOT_RUN |
| AE-S6-04-M08 | 1.0 | fraction | 40 | 现场阈值UNSET |
| AE-S6-04-M09 | 0.65 | fraction | 20 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S6-04-F01 | NEEDS_REVIEW | figures/r002/AE-S6-04-F01.json |
| AE-S6-04-T01 | GENERATED | derived/r001/AE-S6-04-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S6-04 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S6-04:END -->

#### AE-S6-05｜声学/海床参考与绝对量许可

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S6-05__20261024T073459732670Z__ac11597c903b / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 没有声学输入却写真实声磁融合；把相对距离叫绝对埋深。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S6-05-F01` | 相对垂距—海床参考—轴深/覆盖厚度分项时间线 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S6-05-T01` | 每个几何量的成立条件和缺项 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S6-05-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：实际声学/高度参考按设备核实；未接入时软件准备不受阻。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：无声呐、参考失鲜、不同坐标原点、共同测高偏差、未知外半径；缺项时输出null/原因。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S6-05:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S6-05__20261024T073459732670Z__ac11597c903b`；session：`AES__20261024T073459732744Z__daa1d868add0`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S6-05__20261024T073459732670Z__ac11597c903b](artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/derived/r003/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S6-05-M01 | 0.25 | fraction | 4 | 现场阈值UNSET |
| AE-S6-05-M02 | 0.0 | fraction | 4 | 现场阈值UNSET |
| AE-S6-05-M03 | None | m | 4 | NO_INDEPENDENT_BURIAL_REFERENCE |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S6-05-F01 | NEEDS_REVIEW | figures/r004/AE-S6-05-F01.json |
| AE-S6-05-T01 | GENERATED | derived/r003/AE-S6-05-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S6-05 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S6-05:END -->

#### AE-S6-06｜关键方法对照与重复性归因

| 维度 | 初始事实/待填内容 |
|---|---|
| implementation_status | IMPLEMENTED（最小离线链，详见本轮事实） |
| data_status | SYNTHETIC_ONLY（具体来源逐run区分） |
| analysis_status | PASS（仅软件夹具） |
| claim_status | NOT_EVALUABLE |
| 实际代码与函数 | tools/auv_evidence/；具体符号和文件见本轮事实 |
| 测试命令/日志/退出码 | 已执行；具体范围、命令、XML、退出码见当前事实及末尾验收/检查点，不能将旧种子当现状 |
| 实际run/session/来源 | AE-S6-06__20261105T093308258852Z__49c2b6a437d9 / SYNTHETIC；session见本轮事实 |
| raw路径/哈希/实际字段 | 已有raw JSONL与封口SHA-256，见本轮事实及manifest.final.yaml |
| 指标值、单位、分母和参考 | 离线夹具/历史文件按来源分别评价；无反馈/真值则null，详见本轮事实 |
| 论文可写结论 | 离线接口/流程及数据来源见当前事实；实物结论仍未验收 |
| 答辩可用结果 | 无本轮实测素材；历史素材须单独核实 |
| 本模块禁止的越界 | 真实回放当真实闭环；无控制配对仍宣称因果改善。 |

**计划资产的实际状态：**

| 资产ID | 内容 | 状态 | 实际文件/revision | 缺项或下一步 |
|---|---|---|---|---|
| `AE-S6-06-F01` | 已有方法与安全基线的配对结果 | PLANNED | 尚未生成 | 实现recipe；用有来源的数据生成并审核 |
| `AE-S6-06-T01` | 收益、代价、失效边界与证据等级 | PLANNED | 尚未生成 | 根据实际登记生成，不猜内容 |

**当前gap：** `AE-S6-06-G001`，实际接口/现有资产尚未审计。先核实PLAN要求的字段与原始文件；本模块真实前提：危险消融只离线；当前仅预建对照入口，不扩研究问题。

**离线接手动作：** 核实代码后执行prepare/fixture/analyze/plot/report/audit；必须保存真正执行的命令和结果。重点反例：已有方法回放夹具、样本泄漏、选择性过滤、不同版本混入；保留负结果。

**后续运行追加区：** 当前无记录。每次按`实际日期 / run / 来源与环境 / 代码参数 / 有效范围 / 成功或失败 / 文件 / 结论边界 / 未关闭gap`追加，不把本计划文本当运行结果。

<!-- AE:CARD:AE-S6-06:BEGIN -->
**本轮最新事实（下方种子表为初始历史，当前以本块为准）：**

implementation_status=IMPLEMENTED；data_status=SYNTHETIC_ONLY；claim_status=NOT_EVALUABLE（实物）；safety_review=NOT_REQUESTED；field_release_authorized=false。

实际代码：`tools/auv_evidence/core.py`、`pipeline.py`、`metrics.py`、`safety.py`（AE-S3-02）或 `stages.py`。专用测试：`tools/auv_evidence/tests/`；实际命令日志见本账会话验收目录。

Run：`AE-S6-06__20261105T093308258852Z__49c2b6a437d9`；session：`AES__20261105T093308258971Z__4a0d3fd5135f`；来源：SYNTHETIC / DIRECT / offline_host。
文件入口：[AE-S6-06__20261105T093308258852Z__49c2b6a437d9](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9)；raw SHA-256 完整清单：`artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/manifest.final.yaml`；字段：raw JSONL；封口：checksums.sha256。

analysis_status=PASS（仅软件夹具）；指标文件：`artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/derived/r001/metrics.json`。

| 指标 | 实际值 | 单位 | 分母 | 缺项 |
|---|---|---|---|---|
| AE-S6-06-M01 | -0.06155190878205804 | m | 3 | 现场阈值UNSET |
| AE-S6-06-M02 | 1.0 | fraction | 9 | 现场阈值UNSET |
| AE-S6-06-M03 | 1.0 | fraction | 9 | 现场阈值UNSET |
| AE-S6-06-M04 | 1.0 | fraction | 9 | 现场阈值UNSET |
| AE-S6-06-M05 | 1.0 | fraction | 3 | 现场阈值UNSET |
| AE-S6-06-M06 | 1.0 | fraction | 33 | 现场阈值UNSET |
| AE-S6-06-M07 | None | m | 0 | PHYSICAL_METHOD_BENEFIT_NOT_RUN |
| AE-S6-06-M08 | None | ms | 0 | NATIVE_KERNEL_COUNTERS_NOT_RECORDED |
| AE-S6-06-M09 | 1.0 | fraction | 9 | 现场阈值UNSET |

| 资产 | 当前实际状态 | 入口 |
|---|---|---|
| AE-S6-06-F01 | NEEDS_REVIEW | figures/r001/AE-S6-06-F01.json |
| AE-S6-06-T01 | GENERATED | derived/r001/AE-S6-06-T01.csv |

论文可写：已实施离线记录与分析接口；每个run按原始SYNTHETIC/SIMULATION/REAL来源及DIRECT/REPLAY分别陈述。历史导入不升级为本次在线试验。答辩图保留具体来源。不能称为目标端、水域、真实控制或完整自主巡检验收。
下一操作：`python tools/auv_evidence/ae.py resume --id AE-S6-06 --dry-run`，按本卡原有真实前提核实最小字段与参考；缺数据继续登记 G001，不重造实测。
<!-- AE:CARD:AE-S6-06:END -->

## 5. 测试与覆盖统计

| 测试范围 | 本次实际执行情况 | 通过/失败/跳过 | 证据 |
|---|---|---|---|
| OT01–OT20，真实仓库实现测试 | NOT_RUN | 不适用；不能计0失败为通过 | 无 |
| ROS集成回放 | NOT_RUN | 待隔离环境与消息定义 | 无 |
| Jetson目标端适配 | NOT_RUN | 待设备与被动采集授权 | 无 |
| PC104/STM32真实采集 | NOT_RUN | 待核实只读数据路径 | 无 |
| 真实执行器/水域试验 | NOT_RUN | 本任务不自动操作实物 | 无 |

后续软件覆盖率与实物覆盖率分别列分子/分母。所有未测、阻塞、不可适用都应注明；不能用synthetic图填满实物覆盖率。

## 6. 接口核实与历史数据导入

| 项目 | 状态 | 需要证据 |
|---|---|---|
| 实际仓库根路径与AGENTS | UNVERIFIED | 本地读取和Git状态 |
| ROS/BSP/工具版本 | UNVERIFIED | 实际环境快照 |
| PC104报文/故障字/端口 | UNVERIFIED | 原协议、代码或已知原始包 |
| STM32可用反馈 | UNVERIFIED | 实际遥测字段；不能假定rpm/推力 |
| Jetsonthermal/hwmon映射 | UNVERIFIED | 型号、真实路径、标签、单位、权限 |
| 历史图与对应raw | UNVERIFIED | 文件/版本/哈希；不同实验分开 |
| 外部真值与海床参考 | UNVERIFIED | 参考装置、标定、时空有效性 |

## 7. 交接与后续新增内容

下次提`AUV-EVID-S0S6`先读本账与PLAN；提`AE-S3-02-F01`直接查对应数据/recipe，不重启全部研究。缺数据给G编号和最小补采条件；有数据则重绘新revision并回填。本轮不要求用户重复解释整个毕设。

## 8. 实际变更历史

| 日期/版本 | 实际动作 | 证据边界 |
|---|---|---|
| 2026-10-23 / 1.0.0 | 创建执行书、详细PLAN、OUTPUT种子和入口索引 | 文档交付，不代表代码/离线/实物测试已执行 |


## 本轮运行索引（工具维护）

<!-- AE:RUNS:BEGIN -->
| Experiment | Run | Source | Analysis | Files |
|---|---|---|---|---|
| AE-S0-01 | AE-S0-01__20261024T073304175868Z__246c92e45214 | SYNTHETIC | PASS | [AE-S0-01__20261024T073304175868Z__246c92e45214](artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214) |
| AE-S0-02 | AE-S0-02__20261024T073307494804Z__8c74a03f3d02 | SYNTHETIC | PASS | [AE-S0-02__20261024T073307494804Z__8c74a03f3d02](artifacts/auv-evidence/synthetic/AE-S0-02__20261024T073307494804Z__8c74a03f3d02) |
| AE-S0-02 | AE-S0-02__20261024T082053786820Z__6cb6fdee1905 | SIMULATION | PARTIAL | [AE-S0-02__20261024T082053786820Z__6cb6fdee1905](artifacts/auv-evidence/simulation/AE-S0-02__20261024T082053786820Z__6cb6fdee1905) |
| AE-S0-02 | AE-S0-02__20261024T082117280472Z__ad5a074084e6 | SIMULATION | PARTIAL | [AE-S0-02__20261024T082117280472Z__ad5a074084e6](artifacts/auv-evidence/simulation/AE-S0-02__20261024T082117280472Z__ad5a074084e6) |
| AE-S0-02 | AE-S0-02__20261024T082142534593Z__3ad6cb4347ef | SIMULATION | PARTIAL | [AE-S0-02__20261024T082142534593Z__3ad6cb4347ef](artifacts/auv-evidence/simulation/AE-S0-02__20261024T082142534593Z__3ad6cb4347ef) |
| AE-S0-02 | AE-S0-02__20261105T105551546566Z__ecc007bf1673 | SYNTHETIC | PARTIAL | [AE-S0-02__20261105T105551546566Z__ecc007bf1673](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105551546566Z__ecc007bf1673) |
| AE-S0-02 | AE-S0-02__20261105T105649034925Z__d09a43fff768 | SYNTHETIC | PARTIAL | [AE-S0-02__20261105T105649034925Z__d09a43fff768](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105649034925Z__d09a43fff768) |
| AE-S0-02 | AE-S0-02__20261105T105745622721Z__c4c0178de0d9 | SYNTHETIC | PARTIAL | [AE-S0-02__20261105T105745622721Z__c4c0178de0d9](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105745622721Z__c4c0178de0d9) |
| AE-S0-02 | AE-S0-02__20261105T105843327016Z__09db18f2d69f | SYNTHETIC | PASS | [AE-S0-02__20261105T105843327016Z__09db18f2d69f](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105843327016Z__09db18f2d69f) |
| AE-S0-02 | AE-S0-02__20261105T105940707302Z__d4e7973dfcd7 | SYNTHETIC | PARTIAL | [AE-S0-02__20261105T105940707302Z__d4e7973dfcd7](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105940707302Z__d4e7973dfcd7) |
| AE-S0-02 | AE-S0-02__20261105T110037565932Z__00c8b9639ddf | SYNTHETIC | PARTIAL | [AE-S0-02__20261105T110037565932Z__00c8b9639ddf](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110037565932Z__00c8b9639ddf) |
| AE-S0-02 | AE-S0-02__20261105T110135710358Z__68816ecb159e | SYNTHETIC | PARTIAL | [AE-S0-02__20261105T110135710358Z__68816ecb159e](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110135710358Z__68816ecb159e) |
| AE-S0-02 | AE-S0-02__20261105T110234070025Z__9cf1546e5105 | SYNTHETIC | PARTIAL | [AE-S0-02__20261105T110234070025Z__9cf1546e5105](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110234070025Z__9cf1546e5105) |
| AE-S0-02 | AE-S0-02__20261105T110319955421Z__b3d6100e10dc | SYNTHETIC | PARTIAL | [AE-S0-02__20261105T110319955421Z__b3d6100e10dc](artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110319955421Z__b3d6100e10dc) |
| AE-S0-03 | AE-S0-03__20261024T073313484528Z__20d51e44926f | SYNTHETIC | PASS | [AE-S0-03__20261024T073313484528Z__20d51e44926f](artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f) |
| AE-S0-04 | AE-S0-04__20261024T073320524245Z__7c783a3b1089 | SYNTHETIC | PASS | [AE-S0-04__20261024T073320524245Z__7c783a3b1089](artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089) |
| AE-S1-01 | AE-S1-01__20261024T073326180529Z__c25a980809c1 | SYNTHETIC | PASS | [AE-S1-01__20261024T073326180529Z__c25a980809c1](artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1) |
| AE-S1-02 | AE-S1-02__20261024T145253123378Z__f98fe5334e4f | SYNTHETIC | PASS | [AE-S1-02__20261024T145253123378Z__f98fe5334e4f](artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145253123378Z__f98fe5334e4f) |
| AE-S1-02 | AE-S1-02__20261024T145315668469Z__b67589b343a0 | SYNTHETIC | PASS | [AE-S1-02__20261024T145315668469Z__b67589b343a0](artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145315668469Z__b67589b343a0) |
| AE-S1-02 | AE-S1-02__20261024T145338690125Z__32b7665f69bf | SYNTHETIC | PASS | [AE-S1-02__20261024T145338690125Z__32b7665f69bf](artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145338690125Z__32b7665f69bf) |
| AE-S1-02 | AE-S1-02__20261024T145401904038Z__7edfed928100 | SYNTHETIC | PASS | [AE-S1-02__20261024T145401904038Z__7edfed928100](artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145401904038Z__7edfed928100) |
| AE-S1-02 | AE-S1-02__20261024T145423814917Z__2a949bb9a7d9 | SYNTHETIC | PASS | [AE-S1-02__20261024T145423814917Z__2a949bb9a7d9](artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145423814917Z__2a949bb9a7d9) |
| AE-S1-02 | AE-S1-02__20261024T145446166151Z__5246580c02c5 | SYNTHETIC | PASS | [AE-S1-02__20261024T145446166151Z__5246580c02c5](artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5) |
| AE-S1-03 | AE-S1-03__20261024T073331880617Z__6c9ecee85dc1 | SYNTHETIC | PASS | [AE-S1-03__20261024T073331880617Z__6c9ecee85dc1](artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1) |
| AE-S1-04 | AE-S1-04__20261024T122738156256Z__0f06a90c5c33 | SYNTHETIC | PASS | [AE-S1-04__20261024T122738156256Z__0f06a90c5c33](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122738156256Z__0f06a90c5c33) |
| AE-S1-04 | AE-S1-04__20261024T122854009140Z__738355bb0990 | SYNTHETIC | PASS | [AE-S1-04__20261024T122854009140Z__738355bb0990](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122854009140Z__738355bb0990) |
| AE-S1-04 | AE-S1-04__20261024T122950493840Z__5f794b256d4d | SYNTHETIC | PASS | [AE-S1-04__20261024T122950493840Z__5f794b256d4d](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122950493840Z__5f794b256d4d) |
| AE-S1-04 | AE-S1-04__20261024T123046127618Z__7dbb4ff8783c | SYNTHETIC | PASS | [AE-S1-04__20261024T123046127618Z__7dbb4ff8783c](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123046127618Z__7dbb4ff8783c) |
| AE-S1-04 | AE-S1-04__20261024T123141995325Z__906bc38d74b2 | SYNTHETIC | PASS | [AE-S1-04__20261024T123141995325Z__906bc38d74b2](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123141995325Z__906bc38d74b2) |
| AE-S1-04 | AE-S1-04__20261024T123238636109Z__c9ef5ad5924e | SYNTHETIC | PASS | [AE-S1-04__20261024T123238636109Z__c9ef5ad5924e](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123238636109Z__c9ef5ad5924e) |
| AE-S1-04 | AE-S1-04__20261024T142425432800Z__bff6910ebec2 | SYNTHETIC | FAIL | [AE-S1-04__20261024T142425432800Z__bff6910ebec2](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142425432800Z__bff6910ebec2) |
| AE-S1-04 | AE-S1-04__20261024T142432867772Z__94fc38b5a75c | SYNTHETIC | FAIL | [AE-S1-04__20261024T142432867772Z__94fc38b5a75c](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142432867772Z__94fc38b5a75c) |
| AE-S1-04 | AE-S1-04__20261024T142440390771Z__bfb840b86873 | SYNTHETIC | NOT_RUN | [AE-S1-04__20261024T142440390771Z__bfb840b86873](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142440390771Z__bfb840b86873) |
| AE-S1-04 | AE-S1-04__20261024T142442643523Z__5af47aa80fcd | SYNTHETIC | PASS | [AE-S1-04__20261024T142442643523Z__5af47aa80fcd](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142442643523Z__5af47aa80fcd) |
| AE-S1-04 | AE-S1-04__20261024T142454705148Z__952c04b66a16 | SYNTHETIC | PASS | [AE-S1-04__20261024T142454705148Z__952c04b66a16](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142454705148Z__952c04b66a16) |
| AE-S1-04 | AE-S1-04__20261024T142627631613Z__f31454581255 | SYNTHETIC | FAIL | [AE-S1-04__20261024T142627631613Z__f31454581255](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142627631613Z__f31454581255) |
| AE-S1-04 | AE-S1-04__20261024T142634845574Z__c80738d6c397 | SYNTHETIC | FAIL | [AE-S1-04__20261024T142634845574Z__c80738d6c397](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142634845574Z__c80738d6c397) |
| AE-S1-04 | AE-S1-04__20261024T142642136636Z__b485580149b6 | SYNTHETIC | NOT_RUN | [AE-S1-04__20261024T142642136636Z__b485580149b6](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142642136636Z__b485580149b6) |
| AE-S1-04 | AE-S1-04__20261024T142644211902Z__7b56eddc4e60 | SYNTHETIC | PASS | [AE-S1-04__20261024T142644211902Z__7b56eddc4e60](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142644211902Z__7b56eddc4e60) |
| AE-S1-04 | AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3 | SYNTHETIC | PASS | [AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3](artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3) |
| AE-S2-01 | AE-S2-01__20261024T073337892442Z__95edcd0c4fbd | SYNTHETIC | PASS | [AE-S2-01__20261024T073337892442Z__95edcd0c4fbd](artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd) |
| AE-S2-02 | AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56 | SYNTHETIC | PASS | [AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56](artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56) |
| AE-S2-03 | AE-S2-03__20261024T074313827489Z__1741032dcfcb | SYNTHETIC | PASS | [AE-S2-03__20261024T074313827489Z__1741032dcfcb](artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb) |
| AE-S2-04 | AE-S2-04__20261024T073350671112Z__edcae1db746c | SYNTHETIC | PASS | [AE-S2-04__20261024T073350671112Z__edcae1db746c](artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c) |
| AE-S3-01 | AE-S3-01__20261024T073357474853Z__0fc59b1fa354 | SYNTHETIC | PASS | [AE-S3-01__20261024T073357474853Z__0fc59b1fa354](artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354) |
| AE-S3-02 | AE-S3-02__20261024T072132710275Z__4484b594fa17 | SYNTHETIC | NOT_RUN | [AE-S3-02__20261024T072132710275Z__4484b594fa17](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072132710275Z__4484b594fa17) |
| AE-S3-02 | AE-S3-02__20261024T072300334030Z__72d9e7bceb91 | SYNTHETIC | PASS | [AE-S3-02__20261024T072300334030Z__72d9e7bceb91](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072300334030Z__72d9e7bceb91) |
| AE-S3-02 | AE-S3-02__20261024T072306548967Z__98c051b78f11 | SYNTHETIC | PARTIAL | [AE-S3-02__20261024T072306548967Z__98c051b78f11](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072306548967Z__98c051b78f11) |
| AE-S3-02 | AE-S3-02__20261024T072312295322Z__1d48765866b9 | SYNTHETIC | PASS | [AE-S3-02__20261024T072312295322Z__1d48765866b9](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072312295322Z__1d48765866b9) |
| AE-S3-02 | AE-S3-02__20261024T072318026187Z__608701a61554 | SYNTHETIC | PARTIAL | [AE-S3-02__20261024T072318026187Z__608701a61554](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072318026187Z__608701a61554) |
| AE-S3-02 | AE-S3-02__20261024T072324146024Z__a6d06d9c5c58 | SYNTHETIC | PARTIAL | [AE-S3-02__20261024T072324146024Z__a6d06d9c5c58](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072324146024Z__a6d06d9c5c58) |
| AE-S3-02 | AE-S3-02__20261024T072330098616Z__e6be161c3c96 | SYNTHETIC | PASS | [AE-S3-02__20261024T072330098616Z__e6be161c3c96](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072330098616Z__e6be161c3c96) |
| AE-S3-02 | AE-S3-02__20261024T073222325197Z__c36e5e85b3ae | SYNTHETIC | PASS | [AE-S3-02__20261024T073222325197Z__c36e5e85b3ae](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae) |
| AE-S3-02 | AE-S3-02__20261024T073229639321Z__e8ac60d7b39a | SYNTHETIC | PARTIAL | [AE-S3-02__20261024T073229639321Z__e8ac60d7b39a](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073229639321Z__e8ac60d7b39a) |
| AE-S3-02 | AE-S3-02__20261024T073235703425Z__06392ab576c0 | SYNTHETIC | PASS | [AE-S3-02__20261024T073235703425Z__06392ab576c0](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073235703425Z__06392ab576c0) |
| AE-S3-02 | AE-S3-02__20261024T073242199328Z__0234c5a0d134 | SYNTHETIC | PARTIAL | [AE-S3-02__20261024T073242199328Z__0234c5a0d134](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073242199328Z__0234c5a0d134) |
| AE-S3-02 | AE-S3-02__20261024T073248991831Z__d21242d1a8ed | SYNTHETIC | PARTIAL | [AE-S3-02__20261024T073248991831Z__d21242d1a8ed](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073248991831Z__d21242d1a8ed) |
| AE-S3-02 | AE-S3-02__20261024T073257316855Z__bbafc4b8bf68 | SYNTHETIC | PASS | [AE-S3-02__20261024T073257316855Z__bbafc4b8bf68](artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073257316855Z__bbafc4b8bf68) |
| AE-S3-02 | AE-S3-02__20261024T082157502622Z__40cf423480ee | SIMULATION | PARTIAL | [AE-S3-02__20261024T082157502622Z__40cf423480ee](artifacts/auv-evidence/simulation/AE-S3-02__20261024T082157502622Z__40cf423480ee) |
| AE-S3-02 | AE-S3-02__20261105T110417633188Z__9aaa378405c0 | SYNTHETIC | PARTIAL | [AE-S3-02__20261105T110417633188Z__9aaa378405c0](artifacts/auv-evidence/synthetic/AE-S3-02__20261105T110417633188Z__9aaa378405c0) |
| AE-S3-02 | AE-S3-02__20261108T112714538358Z__38e4277a57da | SYNTHETIC | PASS | [AE-S3-02__20261108T112714538358Z__38e4277a57da](artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112714538358Z__38e4277a57da) |
| AE-S3-02 | AE-S3-02__20261108T112829968516Z__462c40f0c7cf | SYNTHETIC | PARTIAL | [AE-S3-02__20261108T112829968516Z__462c40f0c7cf](artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112829968516Z__462c40f0c7cf) |
| AE-S3-03 | AE-S3-03__20261024T073405018023Z__2daea07dab87 | SYNTHETIC | PASS | [AE-S3-03__20261024T073405018023Z__2daea07dab87](artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87) |
| AE-S3-04 | AE-S3-04__20261024T074306289032Z__00f77c79e2b9 | SYNTHETIC | PASS | [AE-S3-04__20261024T074306289032Z__00f77c79e2b9](artifacts/auv-evidence/synthetic/AE-S3-04__20261024T074306289032Z__00f77c79e2b9) |
| AE-S3-04 | AE-S3-04__20261110T141559279849Z__4a76c6411426 | SYNTHETIC | PARTIAL | [AE-S3-04__20261110T141559279849Z__4a76c6411426](artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141559279849Z__4a76c6411426) |
| AE-S3-04 | AE-S3-04__20261110T141826272938Z__e8e5fd571068 | SYNTHETIC | PARTIAL | [AE-S3-04__20261110T141826272938Z__e8e5fd571068](artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141826272938Z__e8e5fd571068) |
| AE-S3-04 | AE-S3-04__20261110T142054572921Z__8e4657ad358d | SYNTHETIC | PARTIAL | [AE-S3-04__20261110T142054572921Z__8e4657ad358d](artifacts/auv-evidence/synthetic/AE-S3-04__20261110T142054572921Z__8e4657ad358d) |
| AE-S3-04 | AE-S3-04__20261110T142322067418Z__62013f65833f | SYNTHETIC | PARTIAL | [AE-S3-04__20261110T142322067418Z__62013f65833f](artifacts/auv-evidence/synthetic/AE-S3-04__20261110T142322067418Z__62013f65833f) |
| AE-S3-05 | AE-S3-05__20261024T162357082793Z__bd66d51a7dee | SYNTHETIC | PASS | [AE-S3-05__20261024T162357082793Z__bd66d51a7dee](artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162357082793Z__bd66d51a7dee) |
| AE-S3-05 | AE-S3-05__20261024T162409799191Z__7d5688fe479e | SYNTHETIC | PASS | [AE-S3-05__20261024T162409799191Z__7d5688fe479e](artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162409799191Z__7d5688fe479e) |
| AE-S3-05 | AE-S3-05__20261024T162422305593Z__5fa697a7beef | SYNTHETIC | PASS | [AE-S3-05__20261024T162422305593Z__5fa697a7beef](artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162422305593Z__5fa697a7beef) |
| AE-S3-05 | AE-S3-05__20261024T162434868284Z__83c1fe102d06 | SYNTHETIC | PASS | [AE-S3-05__20261024T162434868284Z__83c1fe102d06](artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162434868284Z__83c1fe102d06) |
| AE-S3-05 | AE-S3-05__20261024T162446688467Z__8f3d64e88fc0 | REAL | PASS | [AE-S3-05__20261024T162446688467Z__8f3d64e88fc0](artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0) |
| AE-S4-01 | AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7 | SYNTHETIC | PASS | [AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7](artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7) |
| AE-S4-02 | AE-S4-02__20261024T073415335711Z__a8b3406b387a | SYNTHETIC | PASS | [AE-S4-02__20261024T073415335711Z__a8b3406b387a](artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a) |
| AE-S4-03 | AE-S4-03__20261030T033910825621Z__a5278eeee378 | SYNTHETIC | PASS | [AE-S4-03__20261030T033910825621Z__a5278eeee378](artifacts/auv-evidence/synthetic/AE-S4-03__20261030T033910825621Z__a5278eeee378) |
| AE-S4-03 | AE-S4-03__20261030T034000945743Z__be0ff05c9b89 | SYNTHETIC | PASS | [AE-S4-03__20261030T034000945743Z__be0ff05c9b89](artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034000945743Z__be0ff05c9b89) |
| AE-S4-03 | AE-S4-03__20261030T034051278581Z__f85c363cf0f4 | SYNTHETIC | PASS | [AE-S4-03__20261030T034051278581Z__f85c363cf0f4](artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034051278581Z__f85c363cf0f4) |
| AE-S4-03 | AE-S4-03__20261030T034141810163Z__c6ac24e0ba63 | SYNTHETIC | PASS | [AE-S4-03__20261030T034141810163Z__c6ac24e0ba63](artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034141810163Z__c6ac24e0ba63) |
| AE-S4-03 | AE-S4-03__20261030T034234383936Z__bdd578973ec1 | SYNTHETIC | PASS | [AE-S4-03__20261030T034234383936Z__bdd578973ec1](artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034234383936Z__bdd578973ec1) |
| AE-S4-03 | AE-S4-03__20261030T034327052232Z__1bc889131cbe | SYNTHETIC | PASS | [AE-S4-03__20261030T034327052232Z__1bc889131cbe](artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034327052232Z__1bc889131cbe) |
| AE-S4-03 | AE-S4-03__20261030T034421242043Z__5efb9bf0e75a | SYNTHETIC | PASS | [AE-S4-03__20261030T034421242043Z__5efb9bf0e75a](artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034421242043Z__5efb9bf0e75a) |
| AE-S4-03 | AE-S4-03__20261030T034515210325Z__21fff146925b | SYNTHETIC | PASS | [AE-S4-03__20261030T034515210325Z__21fff146925b](artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034515210325Z__21fff146925b) |
| AE-S4-03 | AE-S4-03__20261111T061555981723Z__67a5302be84e | SYNTHETIC | PASS | [AE-S4-03__20261111T061555981723Z__67a5302be84e](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T061555981723Z__67a5302be84e) |
| AE-S4-03 | AE-S4-03__20261111T061803907411Z__c15c723adb14 | SYNTHETIC | PASS | [AE-S4-03__20261111T061803907411Z__c15c723adb14](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T061803907411Z__c15c723adb14) |
| AE-S4-03 | AE-S4-03__20261111T064425221547Z__fe5fc27e1c9e | SYNTHETIC | PASS | [AE-S4-03__20261111T064425221547Z__fe5fc27e1c9e](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064425221547Z__fe5fc27e1c9e) |
| AE-S4-03 | AE-S4-03__20261111T064628198811Z__5e5ff5f88402 | SYNTHETIC | PASS | [AE-S4-03__20261111T064628198811Z__5e5ff5f88402](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064628198811Z__5e5ff5f88402) |
| AE-S4-03 | AE-S4-03__20261111T064831319737Z__a1f6b07d5ea2 | SYNTHETIC | PASS | [AE-S4-03__20261111T064831319737Z__a1f6b07d5ea2](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064831319737Z__a1f6b07d5ea2) |
| AE-S4-03 | AE-S4-03__20261111T065037677392Z__c5599896a431 | SYNTHETIC | PASS | [AE-S4-03__20261111T065037677392Z__c5599896a431](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065037677392Z__c5599896a431) |
| AE-S4-03 | AE-S4-03__20261111T065245175451Z__9965d5e7544e | SYNTHETIC | PASS | [AE-S4-03__20261111T065245175451Z__9965d5e7544e](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065245175451Z__9965d5e7544e) |
| AE-S4-03 | AE-S4-03__20261111T065453453078Z__21cfee4cda24 | SYNTHETIC | PASS | [AE-S4-03__20261111T065453453078Z__21cfee4cda24](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065453453078Z__21cfee4cda24) |
| AE-S4-03 | AE-S4-03__20261111T065709356162Z__3a82ff4041a3 | SYNTHETIC | PASS | [AE-S4-03__20261111T065709356162Z__3a82ff4041a3](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065709356162Z__3a82ff4041a3) |
| AE-S4-03 | AE-S4-03__20261111T065921607842Z__220d9ea5eedb | SYNTHETIC | PASS | [AE-S4-03__20261111T065921607842Z__220d9ea5eedb](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065921607842Z__220d9ea5eedb) |
| AE-S4-03 | AE-S4-03__20261111T070135415700Z__bca9938097fe | SYNTHETIC | PASS | [AE-S4-03__20261111T070135415700Z__bca9938097fe](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070135415700Z__bca9938097fe) |
| AE-S4-03 | AE-S4-03__20261111T070358475354Z__74978acfba2c | SYNTHETIC | PASS | [AE-S4-03__20261111T070358475354Z__74978acfba2c](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070358475354Z__74978acfba2c) |
| AE-S4-03 | AE-S4-03__20261111T070626191215Z__e23f2cf7ba3b | SYNTHETIC | PASS | [AE-S4-03__20261111T070626191215Z__e23f2cf7ba3b](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070626191215Z__e23f2cf7ba3b) |
| AE-S4-03 | AE-S4-03__20261111T070840912532Z__9da3cb452aef | SYNTHETIC | PASS | [AE-S4-03__20261111T070840912532Z__9da3cb452aef](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070840912532Z__9da3cb452aef) |
| AE-S4-03 | AE-S4-03__20261111T071110087301Z__c6c8e82024cc | SYNTHETIC | PASS | [AE-S4-03__20261111T071110087301Z__c6c8e82024cc](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071110087301Z__c6c8e82024cc) |
| AE-S4-03 | AE-S4-03__20261111T071336937013Z__957409000ecf | SYNTHETIC | PASS | [AE-S4-03__20261111T071336937013Z__957409000ecf](artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf) |
| AE-S4-04 | AE-S4-04__20261024T073421963827Z__4e0c5b016ff0 | SYNTHETIC | PASS | [AE-S4-04__20261024T073421963827Z__4e0c5b016ff0](artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0) |
| AE-S5-01 | AE-S5-01__20261024T073429893883Z__7a3fafa44820 | SYNTHETIC | PASS | [AE-S5-01__20261024T073429893883Z__7a3fafa44820](artifacts/auv-evidence/synthetic/AE-S5-01__20261024T073429893883Z__7a3fafa44820) |
| AE-S5-01 | AE-S5-01__20261108T140136667016Z__35ff5c1088de | SYNTHETIC | PASS | [AE-S5-01__20261108T140136667016Z__35ff5c1088de](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T140136667016Z__35ff5c1088de) |
| AE-S5-01 | AE-S5-01__20261108T141356674832Z__b320d940c8a4 | SYNTHETIC | PASS | [AE-S5-01__20261108T141356674832Z__b320d940c8a4](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141356674832Z__b320d940c8a4) |
| AE-S5-01 | AE-S5-01__20261108T141613387011Z__bc142b9a92eb | SYNTHETIC | PASS | [AE-S5-01__20261108T141613387011Z__bc142b9a92eb](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141613387011Z__bc142b9a92eb) |
| AE-S5-01 | AE-S5-01__20261108T141827816185Z__4c093bfcc6b8 | SYNTHETIC | PASS | [AE-S5-01__20261108T141827816185Z__4c093bfcc6b8](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141827816185Z__4c093bfcc6b8) |
| AE-S5-01 | AE-S5-01__20261108T142240066063Z__5f8bc09f2e6c | SYNTHETIC | PASS | [AE-S5-01__20261108T142240066063Z__5f8bc09f2e6c](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142240066063Z__5f8bc09f2e6c) |
| AE-S5-01 | AE-S5-01__20261108T142456089142Z__3cd711f69e9e | SYNTHETIC | PASS | [AE-S5-01__20261108T142456089142Z__3cd711f69e9e](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142456089142Z__3cd711f69e9e) |
| AE-S5-01 | AE-S5-01__20261108T142716371157Z__c9c02c1c05cd | SYNTHETIC | PASS | [AE-S5-01__20261108T142716371157Z__c9c02c1c05cd](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142716371157Z__c9c02c1c05cd) |
| AE-S5-01 | AE-S5-01__20261108T142934255205Z__a7ac7fd95f02 | SYNTHETIC | PASS | [AE-S5-01__20261108T142934255205Z__a7ac7fd95f02](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142934255205Z__a7ac7fd95f02) |
| AE-S5-01 | AE-S5-01__20261108T143147776288Z__7ec1805d1353 | SYNTHETIC | PASS | [AE-S5-01__20261108T143147776288Z__7ec1805d1353](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143147776288Z__7ec1805d1353) |
| AE-S5-01 | AE-S5-01__20261108T143356846983Z__9e1706908a5d | SYNTHETIC | PASS | [AE-S5-01__20261108T143356846983Z__9e1706908a5d](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143356846983Z__9e1706908a5d) |
| AE-S5-01 | AE-S5-01__20261108T143609683735Z__d37f8ef19cd3 | SYNTHETIC | PASS | [AE-S5-01__20261108T143609683735Z__d37f8ef19cd3](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143609683735Z__d37f8ef19cd3) |
| AE-S5-01 | AE-S5-01__20261108T143832908877Z__515754bbe763 | SYNTHETIC | PASS | [AE-S5-01__20261108T143832908877Z__515754bbe763](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143832908877Z__515754bbe763) |
| AE-S5-01 | AE-S5-01__20261108T144053193333Z__a9a2ebd83649 | SYNTHETIC | PASS | [AE-S5-01__20261108T144053193333Z__a9a2ebd83649](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144053193333Z__a9a2ebd83649) |
| AE-S5-01 | AE-S5-01__20261108T144334406512Z__305a5ebdedea | SYNTHETIC | PASS | [AE-S5-01__20261108T144334406512Z__305a5ebdedea](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144334406512Z__305a5ebdedea) |
| AE-S5-01 | AE-S5-01__20261108T144615643251Z__02fdf38a755f | SYNTHETIC | PASS | [AE-S5-01__20261108T144615643251Z__02fdf38a755f](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144615643251Z__02fdf38a755f) |
| AE-S5-01 | AE-S5-01__20261108T144848524221Z__57e25b064be0 | SYNTHETIC | FAIL | [AE-S5-01__20261108T144848524221Z__57e25b064be0](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144848524221Z__57e25b064be0) |
| AE-S5-01 | AE-S5-01__20261108T145018719139Z__2d5bf419e0fa | SYNTHETIC | FAIL | [AE-S5-01__20261108T145018719139Z__2d5bf419e0fa](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145018719139Z__2d5bf419e0fa) |
| AE-S5-01 | AE-S5-01__20261108T145152248668Z__f387651e4c45 | SYNTHETIC | FAIL | [AE-S5-01__20261108T145152248668Z__f387651e4c45](artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145152248668Z__f387651e4c45) |
| AE-S5-02 | AE-S5-02__20261030T044547024429Z__dc3b29527ada | SYNTHETIC | PASS | [AE-S5-02__20261030T044547024429Z__dc3b29527ada](artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044547024429Z__dc3b29527ada) |
| AE-S5-02 | AE-S5-02__20261030T044701358210Z__31911ded1be7 | SYNTHETIC | PASS | [AE-S5-02__20261030T044701358210Z__31911ded1be7](artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044701358210Z__31911ded1be7) |
| AE-S5-02 | AE-S5-02__20261030T044817550020Z__40ebbfa8ae1c | SYNTHETIC | PASS | [AE-S5-02__20261030T044817550020Z__40ebbfa8ae1c](artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044817550020Z__40ebbfa8ae1c) |
| AE-S5-02 | AE-S5-02__20261030T044929387158Z__4db74f63dafa | SYNTHETIC | PASS | [AE-S5-02__20261030T044929387158Z__4db74f63dafa](artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044929387158Z__4db74f63dafa) |
| AE-S5-02 | AE-S5-02__20261030T045042320053Z__236a9b55476d | SYNTHETIC | PASS | [AE-S5-02__20261030T045042320053Z__236a9b55476d](artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045042320053Z__236a9b55476d) |
| AE-S5-02 | AE-S5-02__20261030T045152440388Z__cff52f5b3bc3 | SYNTHETIC | PASS | [AE-S5-02__20261030T045152440388Z__cff52f5b3bc3](artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045152440388Z__cff52f5b3bc3) |
| AE-S5-02 | AE-S5-02__20261030T045258412353Z__1b5667f451e4 | SYNTHETIC | FAIL | [AE-S5-02__20261030T045258412353Z__1b5667f451e4](artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045258412353Z__1b5667f451e4) |
| AE-S5-02 | AE-S5-02__20261030T045355434163Z__14e8a8e59c19 | SYNTHETIC | PASS | [AE-S5-02__20261030T045355434163Z__14e8a8e59c19](artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045355434163Z__14e8a8e59c19) |
| AE-S5-02 | AE-S5-02__20261030T045509994861Z__b557911af30f | SIMULATION | PASS | [AE-S5-02__20261030T045509994861Z__b557911af30f](artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f) |
| AE-S5-03 | AE-S5-03__20261024T073436729441Z__560cf42c1504 | SYNTHETIC | PASS | [AE-S5-03__20261024T073436729441Z__560cf42c1504](artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504) |
| AE-S5-04 | AE-S5-04__20261024T073443972355Z__37369a850e3b | SYNTHETIC | PASS | [AE-S5-04__20261024T073443972355Z__37369a850e3b](artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b) |
| AE-S6-01 | AE-S6-01__20261030T061340919389Z__d6b5a747e6e0 | SYNTHETIC | PASS | [AE-S6-01__20261030T061340919389Z__d6b5a747e6e0](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061340919389Z__d6b5a747e6e0) |
| AE-S6-01 | AE-S6-01__20261030T061451251514Z__9ac1639f5030 | SYNTHETIC | PASS | [AE-S6-01__20261030T061451251514Z__9ac1639f5030](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061451251514Z__9ac1639f5030) |
| AE-S6-01 | AE-S6-01__20261030T061557767957Z__0c33f663a960 | SYNTHETIC | PASS | [AE-S6-01__20261030T061557767957Z__0c33f663a960](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061557767957Z__0c33f663a960) |
| AE-S6-01 | AE-S6-01__20261030T061705553847Z__5a6db973a638 | SYNTHETIC | FAIL | [AE-S6-01__20261030T061705553847Z__5a6db973a638](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061705553847Z__5a6db973a638) |
| AE-S6-01 | AE-S6-01__20261030T061749828374Z__c2ad055071cf | SYNTHETIC | FAIL | [AE-S6-01__20261030T061749828374Z__c2ad055071cf](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061749828374Z__c2ad055071cf) |
| AE-S6-01 | AE-S6-01__20261030T061832457916Z__0c093b36a371 | SYNTHETIC | PASS | [AE-S6-01__20261030T061832457916Z__0c093b36a371](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061832457916Z__0c093b36a371) |
| AE-S6-01 | AE-S6-01__20261030T061940361448Z__e99424b8b3c5 | SYNTHETIC | PASS | [AE-S6-01__20261030T061940361448Z__e99424b8b3c5](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061940361448Z__e99424b8b3c5) |
| AE-S6-01 | AE-S6-01__20261030T062051226100Z__7bf07b384fff | SYNTHETIC | PASS | [AE-S6-01__20261030T062051226100Z__7bf07b384fff](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062051226100Z__7bf07b384fff) |
| AE-S6-01 | AE-S6-01__20261030T062205206807Z__98febabf1309 | SYNTHETIC | PASS | [AE-S6-01__20261030T062205206807Z__98febabf1309](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309) |
| AE-S6-01 | AE-S6-01__20261030T071538506970Z__9efe1c17b0af | SYNTHETIC | PASS | [AE-S6-01__20261030T071538506970Z__9efe1c17b0af](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T071538506970Z__9efe1c17b0af) |
| AE-S6-01 | AE-S6-01__20261030T073027463250Z__f7409fd0813a | SYNTHETIC | PASS | [AE-S6-01__20261030T073027463250Z__f7409fd0813a](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073027463250Z__f7409fd0813a) |
| AE-S6-01 | AE-S6-01__20261030T073136571843Z__aeafd8e6f81b | SYNTHETIC | PASS | [AE-S6-01__20261030T073136571843Z__aeafd8e6f81b](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073136571843Z__aeafd8e6f81b) |
| AE-S6-01 | AE-S6-01__20261030T073243952121Z__30206b2cd6b3 | SYNTHETIC | PASS | [AE-S6-01__20261030T073243952121Z__30206b2cd6b3](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073243952121Z__30206b2cd6b3) |
| AE-S6-01 | AE-S6-01__20261030T073352502720Z__feb788dc90bf | SYNTHETIC | PASS | [AE-S6-01__20261030T073352502720Z__feb788dc90bf](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073352502720Z__feb788dc90bf) |
| AE-S6-01 | AE-S6-01__20261030T073501495670Z__cbb6a6eaf3b5 | SYNTHETIC | PASS | [AE-S6-01__20261030T073501495670Z__cbb6a6eaf3b5](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073501495670Z__cbb6a6eaf3b5) |
| AE-S6-01 | AE-S6-01__20261030T073612489176Z__1acdc291055b | SYNTHETIC | PASS | [AE-S6-01__20261030T073612489176Z__1acdc291055b](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073612489176Z__1acdc291055b) |
| AE-S6-01 | AE-S6-01__20261030T073724795972Z__cfad17146d54 | SYNTHETIC | FAIL | [AE-S6-01__20261030T073724795972Z__cfad17146d54](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073724795972Z__cfad17146d54) |
| AE-S6-01 | AE-S6-01__20261030T075304133501Z__9c81aa24d25e | SYNTHETIC | PASS | [AE-S6-01__20261030T075304133501Z__9c81aa24d25e](artifacts/auv-evidence/synthetic/AE-S6-01__20261030T075304133501Z__9c81aa24d25e) |
| AE-S6-02 | AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6 | SYNTHETIC | PASS | [AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6](artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6) |
| AE-S6-03 | AE-S6-03__20261103T142924545618Z__beb8e60bfb1d | SYNTHETIC | FAIL | [AE-S6-03__20261103T142924545618Z__beb8e60bfb1d](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T142924545618Z__beb8e60bfb1d) |
| AE-S6-03 | AE-S6-03__20261103T142947541019Z__9db95310e40a | SYNTHETIC | PASS | [AE-S6-03__20261103T142947541019Z__9db95310e40a](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T142947541019Z__9db95310e40a) |
| AE-S6-03 | AE-S6-03__20261103T143024588781Z__8655984d3e28 | SYNTHETIC | PASS | [AE-S6-03__20261103T143024588781Z__8655984d3e28](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143024588781Z__8655984d3e28) |
| AE-S6-03 | AE-S6-03__20261103T143101114267Z__e44a6ef74bb6 | SYNTHETIC | PASS | [AE-S6-03__20261103T143101114267Z__e44a6ef74bb6](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143101114267Z__e44a6ef74bb6) |
| AE-S6-03 | AE-S6-03__20261103T143139311221Z__a2e2dd4ac81c | SYNTHETIC | PASS | [AE-S6-03__20261103T143139311221Z__a2e2dd4ac81c](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143139311221Z__a2e2dd4ac81c) |
| AE-S6-03 | AE-S6-03__20261103T143217283017Z__00efd3e53dae | SYNTHETIC | PASS | [AE-S6-03__20261103T143217283017Z__00efd3e53dae](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143217283017Z__00efd3e53dae) |
| AE-S6-03 | AE-S6-03__20261103T143256917239Z__08e0c58e1b11 | SYNTHETIC | PASS | [AE-S6-03__20261103T143256917239Z__08e0c58e1b11](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143256917239Z__08e0c58e1b11) |
| AE-S6-03 | AE-S6-03__20261103T143335985715Z__d9025290d2fe | SYNTHETIC | PASS | [AE-S6-03__20261103T143335985715Z__d9025290d2fe](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143335985715Z__d9025290d2fe) |
| AE-S6-03 | AE-S6-03__20261103T143415471461Z__1f2c752bbed2 | SYNTHETIC | PASS | [AE-S6-03__20261103T143415471461Z__1f2c752bbed2](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143415471461Z__1f2c752bbed2) |
| AE-S6-03 | AE-S6-03__20261103T143455897650Z__7299da37f2b6 | SYNTHETIC | PASS | [AE-S6-03__20261103T143455897650Z__7299da37f2b6](artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6) |
| AE-S6-04 | AE-S6-04__20261103T154454260459Z__c266f0650546 | SYNTHETIC | PASS | [AE-S6-04__20261103T154454260459Z__c266f0650546](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154454260459Z__c266f0650546) |
| AE-S6-04 | AE-S6-04__20261103T154539774501Z__90bc2651523e | SYNTHETIC | PASS | [AE-S6-04__20261103T154539774501Z__90bc2651523e](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154539774501Z__90bc2651523e) |
| AE-S6-04 | AE-S6-04__20261103T154624238106Z__62a35841dfa9 | SYNTHETIC | PASS | [AE-S6-04__20261103T154624238106Z__62a35841dfa9](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154624238106Z__62a35841dfa9) |
| AE-S6-04 | AE-S6-04__20261103T154709260474Z__f6ddd9f01ec4 | SYNTHETIC | PASS | [AE-S6-04__20261103T154709260474Z__f6ddd9f01ec4](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154709260474Z__f6ddd9f01ec4) |
| AE-S6-04 | AE-S6-04__20261103T154753904793Z__96904c13196a | SYNTHETIC | PASS | [AE-S6-04__20261103T154753904793Z__96904c13196a](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154753904793Z__96904c13196a) |
| AE-S6-04 | AE-S6-04__20261103T154840716509Z__640dab223dd8 | SYNTHETIC | PASS | [AE-S6-04__20261103T154840716509Z__640dab223dd8](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154840716509Z__640dab223dd8) |
| AE-S6-04 | AE-S6-04__20261103T154926873691Z__f65eb5383129 | SYNTHETIC | PASS | [AE-S6-04__20261103T154926873691Z__f65eb5383129](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154926873691Z__f65eb5383129) |
| AE-S6-04 | AE-S6-04__20261103T155012907100Z__e7c6200deb3b | SYNTHETIC | PASS | [AE-S6-04__20261103T155012907100Z__e7c6200deb3b](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155012907100Z__e7c6200deb3b) |
| AE-S6-04 | AE-S6-04__20261103T155059065802Z__b3ab1e420da1 | SYNTHETIC | PASS | [AE-S6-04__20261103T155059065802Z__b3ab1e420da1](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155059065802Z__b3ab1e420da1) |
| AE-S6-04 | AE-S6-04__20261103T155144792539Z__0043c08bdcef | SYNTHETIC | FAIL | [AE-S6-04__20261103T155144792539Z__0043c08bdcef](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155144792539Z__0043c08bdcef) |
| AE-S6-04 | AE-S6-04__20261103T155219324189Z__739de4917a65 | SYNTHETIC | PASS | [AE-S6-04__20261103T155219324189Z__739de4917a65](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155219324189Z__739de4917a65) |
| AE-S6-04 | AE-S6-04__20261103T155304267444Z__56d3aed14bc9 | SYNTHETIC | PASS | [AE-S6-04__20261103T155304267444Z__56d3aed14bc9](artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9) |
| AE-S6-05 | AE-S6-05__20261024T073459732670Z__ac11597c903b | SYNTHETIC | PASS | [AE-S6-05__20261024T073459732670Z__ac11597c903b](artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b) |
| AE-S6-06 | AE-S6-06__20261105T091714116631Z__f45918acf7a6 | SYNTHETIC | PASS | [AE-S6-06__20261105T091714116631Z__f45918acf7a6](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T091714116631Z__f45918acf7a6) |
| AE-S6-06 | AE-S6-06__20261105T092216543229Z__6011705d48bc | SYNTHETIC | PASS | [AE-S6-06__20261105T092216543229Z__6011705d48bc](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092216543229Z__6011705d48bc) |
| AE-S6-06 | AE-S6-06__20261105T092326364813Z__2200978348c7 | SYNTHETIC | PASS | [AE-S6-06__20261105T092326364813Z__2200978348c7](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092326364813Z__2200978348c7) |
| AE-S6-06 | AE-S6-06__20261105T092437108554Z__4a60c2b36d50 | SYNTHETIC | PASS | [AE-S6-06__20261105T092437108554Z__4a60c2b36d50](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092437108554Z__4a60c2b36d50) |
| AE-S6-06 | AE-S6-06__20261105T092550954419Z__6723e9a3119d | SYNTHETIC | PASS | [AE-S6-06__20261105T092550954419Z__6723e9a3119d](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092550954419Z__6723e9a3119d) |
| AE-S6-06 | AE-S6-06__20261105T092657870145Z__36529ff9ef69 | SYNTHETIC | FAIL | [AE-S6-06__20261105T092657870145Z__36529ff9ef69](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092657870145Z__36529ff9ef69) |
| AE-S6-06 | AE-S6-06__20261105T092749224454Z__c133f401b53e | SYNTHETIC | FAIL | [AE-S6-06__20261105T092749224454Z__c133f401b53e](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092749224454Z__c133f401b53e) |
| AE-S6-06 | AE-S6-06__20261105T092841196746Z__d672fd9b7eba | SYNTHETIC | FAIL | [AE-S6-06__20261105T092841196746Z__d672fd9b7eba](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092841196746Z__d672fd9b7eba) |
| AE-S6-06 | AE-S6-06__20261105T092933304029Z__151138afdbbd | SYNTHETIC | FAIL | [AE-S6-06__20261105T092933304029Z__151138afdbbd](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092933304029Z__151138afdbbd) |
| AE-S6-06 | AE-S6-06__20261105T093024105893Z__f663bfde5da5 | SYNTHETIC | FAIL | [AE-S6-06__20261105T093024105893Z__f663bfde5da5](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093024105893Z__f663bfde5da5) |
| AE-S6-06 | AE-S6-06__20261105T093113774777Z__276ce6a89c5f | SYNTHETIC | FAIL | [AE-S6-06__20261105T093113774777Z__276ce6a89c5f](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093113774777Z__276ce6a89c5f) |
| AE-S6-06 | AE-S6-06__20261105T093203311123Z__92bc0ec51a29 | SYNTHETIC | PASS | [AE-S6-06__20261105T093203311123Z__92bc0ec51a29](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093203311123Z__92bc0ec51a29) |
| AE-S6-06 | AE-S6-06__20261105T093308258852Z__49c2b6a437d9 | SYNTHETIC | PASS | [AE-S6-06__20261105T093308258852Z__49c2b6a437d9](artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9) |
<!-- AE:RUNS:END -->

<!-- AE:CHECKPOINT:BEGIN -->
本轮检查时间 UTC：2026-11-11T15:06:53.884616+00:00。离线软件交付已完成；目标端、真实数据与生产策略缺项继续OPEN/HANDOFF，详见文末最终范围核对。

- 最近全量基线验收：`artifacts/auv-evidence/semantic_table_acceptance/semantic-table-regression__20261111T142126464507Z__e791ba72a3f0/acceptance.json`，status=PASS；3 条命令，其中0条预期非零退出；11 个复用/新增 run。
- 该基线实际 pytest：932 passed / 0 failed / 0 skipped；XML：`artifacts/auv-evidence/semantic_table_acceptance/semantic-table-regression__20261111T142126464507Z__e791ba72a3f0/pytest.xml`，stdout/stderr 与 argv/退出码同目录保存。新增实现另见以下补充检查，不把旧基线当作新增代码的全量重跑。
- 补充验收：`artifacts/auv-evidence/video_acceptance/video-offline__20261024T121730757765Z__41ad7a5238d1/acceptance.json`，PASS；74 passed / 0 failed / 0 skipped；范围：actual ffprobe CFR/VFR B-frame decode, native PTS, synthetic media attachment and targeted offline regression。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/health_acceptance/health-offline__20261024T122721796164Z__4aa3fe96b307/acceptance.json`，PASS；32 passed / 0 failed / 0 skipped；范围：six AE-S1-04 synthetic evidence variants plus targeted health and existing pure-stage regression。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/csv_acceptance/csv-offline__20261024T142624456860Z__7937e19ab9f5/acceptance.json`，PASS；99 passed / 0 failed / 0 skipped；范围：explicit CSV mapping of an existing synthetic health fixture; five variants, historical structure-only inspection, targeted regressions。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/step_acceptance/step-offline__20261024T150231422200Z__1693b6b06eb0/acceptance.json`，PASS；119 passed / 0 failed / 0 skipped；范围：six synthetic AE-S1-02 step/deadzone/saturation/missing-clock/feedback/plateau/attempt workflows, targeted existing stage and CSV/health/ledger/render regression。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/overhead_acceptance/overhead-offline__20261024T162355234653Z__81a53a0e1829/acceptance.json`，PASS；284 passed / 0 failed / 0 skipped；范围：four synthetic timing cases; one REAL local-host recorder/Agg benchmark on separate SYNTHETIC input; full current evidence package tests。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/reference_acceptance/reference-offline__20261030T033901986405Z__4db9b36a11e2/acceptance.json`，PASS；331 passed / 0 failed / 0 skipped；范围：eight synthetic planar independent-reference workflows and full current tools/auv_evidence/tests package; not physical/ROS/root-repository validation。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/spatial_reference_acceptance/spatial-reference-regression__20261111T073133384440Z__9cd29dbcc884/acceptance.json`，PASS；858 passed / 0 failed / 0 skipped；范围：Full tools/auv_evidence/tests regression with genuine reuse; eight existing planar runs reused when present; file-only SYNTHETIC, no hardware/native other-platform acceptance。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/spatial-clock-interruption__20261111T062449552818Z__33090e815f28/observation.json`，INTERRUPTED；pytest最终结果/计数不可用；范围：Original spatial prototype workflow stopped for a verified native clock identity bug; 14 completed commands; final started child exit unknown; no full pytest result inferred。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/spatial_reference_acceptance/spatial-reference-workflows__20261111T064019015834Z__451b8d728e60/acceptance.json`，PASS；197 passed / 0 failed / 0 skipped；范围：All fourteen spatial fixture CLI workflows and related regression; eight existing planar runs reused when present; file-only SYNTHETIC, no hardware/native other-platform acceptance。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/baseline_acceptance/baseline-offline__20261030T044530853609Z__9c2ac3e31175/acceptance.json`，PASS；169 passed / 0 failed / 0 skipped；范围：eight synthetic baseline validity/failure/copy fixtures plus existing tangent/LOS bounded model, capability source audit, targeted baseline/stage-unit/ledger/render/overhead/reference/offline and actual arbiter regression; old stage integration selector excluded, not full package/ROS/vehicle validation。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/magnetic_acceptance/magnetic-offline__20261030T061329022402Z__d7eb26508957/acceptance.json`，PASS；167 passed / 0 failed / 0 skipped；范围：nine SYNTHETIC magnetic acquisition/calibration/holdout fixtures, frozen five vendor sources, train-only inverse and explicit reference/uncertainty gates; targeted magnetic/stage-unit/ledger/render/offline/baseline/reference regression, not full package。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/npz_acceptance/npz-offline__20261030T073014602258Z__9e87b9effd9f/acceptance.json`，PASS；155 passed / 0 failed / 0 skipped；范围：12 SYNTHETIC native NPZ cases: actual pure Recorder/Storage writer originals, extended native count/clock plus separately hashed reference, scale/clock/coverage negatives, malformed source/layout/provenance rejection; targeted NPZ/magnetic/CSV/offline/ledger/render/contracts regression, not full package。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/inspection_acceptance/inspection-recovery__20261103T151246392347Z__2f8760e6b376/acceptance.json`，PASS；48 passed / 0 failed / 0 skipped；范围：Missing-CasADi environment recovery: entire test_baseline.py module plus re-verification of the original ten S603 run seals/assertions and project audit; not a successful full-suite rerun。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/inspection_acceptance/inspection-offline__20261103T142917650398Z__0b1d66d001e6/acceptance.json`，FAIL；493 passed / 3 failed / 0 skipped；范围：Original full suite retained after dependency recovery; recovery module and final targeted tests are separate scopes。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/degradation_acceptance/degradation-metadata-recovery__20261105T081549770543Z__997f57d009b0/acceptance.json`，PASS；529 passed / 0 failed / 0 skipped；范围：Reuses twelve original SYNTHETIC full-v2 CLI workflows; both interrupted attempts sealed and retained; fixture common session/source metadata repair; full current tools/auv_evidence/tests includes final display tests. No root/ROS/device/physical acceptance.。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/degradation_acceptance/degradation-offline__20261103T154440780305Z__a87d7a7a35e7/acceptance.json`，INTERRUPTED；pytest最终结果/计数不可用；范围：Original twelve workflows retained; full pytest terminated without XML/result, no inferred test count。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/degradation_acceptance/degradation-recovery__20261103T160353661954Z__15266bfcec24/acceptance.json`，INTERRUPTED；pytest最终结果/计数不可用；范围：Additional original full-suite attempt interrupted; partial streamed logs retained, final pytest result/count unavailable。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/attribution_acceptance/attribution-regression__20261105T093824767629Z__65257baa4935/acceptance.json`，PASS；556 passed / 0 failed / 0 skipped；范围：Thirteen existing-method SYNTHETIC paired API workflows, strict source/split/denominator assertions; full current tools/auv_evidence/tests and project audit; not root/ROS/controller/device/field acceptance.。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/attribution_acceptance/attribution-workflows__20261105T092120568444Z__31d482f61c07/acceptance.json`，PASS；pytest NOT_RUN（独立workflow阶段）；范围：Thirteen existing-method SYNTHETIC paired API workflows, strict source/split/denominator assertions; project audit, full pytest NOT_RUN in this workflow-only phase; not root/ROS/controller/device/field acceptance.。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/attribution_acceptance/attribution-workflows__20261105T091655973010Z__61eb38149e69/acceptance.json`，FAIL；pytest NOT_RUN（独立workflow阶段）；范围：Stopped acceptance; original runs and partial durable command logs retained。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/pcap_acceptance/pcap-regression__20261108T115023450053Z__cc1382bfa7b4/acceptance.json`，PASS；617 passed / 0 failed / 0 skipped；范围：Twelve SYNTHETIC native capture run variants, five rejected contract/container inputs, two actual file aliases inspected as one UNVERIFIED content; full current tools/auv_evidence/tests; no native macOS/Windows, target devices or physical validation。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/development/pcap/interruption-observation__20261108T112227052229Z__d24901386fb2/observation.json`，INTERRUPTED；pytest最终结果/计数不可用；范围：Observed stopped partial PCAP workflow; 48 recorded child exits, last started command has no terminal exit; no inferred pytest count。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/pcap_acceptance/pcap-workflows__20261108T113605403241Z__99c38a5c3e56/acceptance.json`，PASS；pytest NOT_RUN（独立workflow阶段）；范围：Twelve SYNTHETIC native capture run variants, five rejected contract/container inputs, two actual file aliases inspected as one UNVERIFIED content; workflow-only; pytest NOT_RUN in this phase; no native macOS/Windows, target devices or physical validation。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/pcap_acceptance/pcap-workflows__20261108T112539310732Z__3106204e011b/acceptance.json`，INTERRUPTED；pytest NOT_RUN（独立workflow阶段）；范围：Stopped acceptance; original captures/runs and durable partial command records retained。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/route_acceptance/route-regression__20261110T131611226114Z__12d0b9eb20c9/acceptance.json`，PASS；715 passed / 0 failed / 0 skipped；范围：Directed-polyline file observation and full tools/auv_evidence/tests regression only; no guidance/controller/ROS/target/physical task validation。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/route_acceptance/route-workflows__20261108T141332817859Z__fe906cfc9187/acceptance.json`，PASS；129 passed / 0 failed / 0 skipped；范围：Directed-polyline file observation and related regression only; no guidance/controller/ROS/target/physical task validation。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/tegrastats_acceptance/tegrastats-regression__20261111T050055475355Z__3e48320bbe40/acceptance.json`，PASS；761 passed / 0 failed / 0 skipped；范围：fixed local process lifecycle and immutable receipt analysis; full tools/auv_evidence/tests regression; Linux only, target/native other platforms NOT_RUN。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/tegrastats_acceptance/tegrastats-workflows__20261110T141534323346Z__435c44489a74/acceptance.json`，PASS；116 passed / 0 failed / 0 skipped；范围：fixed local process lifecycle and immutable receipt analysis; Linux only, target/native other platforms NOT_RUN。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/protocol_table_acceptance/protocol-table-regression__20261111T120842431147Z__7bf37f6c14cc/acceptance.json`，PASS；887 passed / 0 failed / 0 skipped；范围：Full tools/auv_evidence/tests regression after observed SIGTERM; 11 completed runs and 23 command receipts reused, two unfinished runs appended; original files and metrics preserved; no hardware or native other-platform acceptance。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/protocol_table_acceptance/protocol-table-workflows__20261111T091858354846Z__a5e16880d392/acceptance.json`，PASS；108 passed / 0 failed / 0 skipped；范围：Existing generic/PCAP/bag CLI workflows and related tests; original files and metrics preserved; no hardware or native other-platform acceptance。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/semantic_table_acceptance/semantic-table-workflows__20261111T135943899685Z__6ccc38600998/acceptance.json`，PASS；81 passed / 0 failed / 0 skipped；范围：Six semantic/metadata CLI workflows and five unchanged existing fixture tables; file-only source/host checks and SYNTHETIC declarations, no physical/native-platform acceptance。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/video-rounding-final__20261024T124834642562Z__3b7b5c297e3b/result.json`，PASS；51 passed / 0 failed / 0 skipped；范围：final video/media PTS rounding and decoder evidence, targeted only。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/health-missing-final__20261024T131220130566Z__447c7012befa/result.json`，PASS；18 passed / 0 failed / 0 skipped；范围：final health missing-data reasons and report source capsule, targeted only。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/ledger-reuse-final__20261024T133400569445Z__57558897dbee/result.json`，PASS；5 passed / 0 failed / 0 skipped；范围：ledger/report unrendered vs missing-data/code classification, targeted only。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/csv-contract-final__20261024T141928004472Z__7d9cd3ef3cd0/result.json`，PASS；41 passed / 0 failed / 0 skipped；范围：explicit CSV origin/clock/unit/missing-data contract and health regression, targeted only。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/csv-render-final__20261024T143238696095Z__dd701c468f04/result.json`，PASS；48 passed / 0 failed / 0 skipped；范围：final off-axis tick filtering, true canvas overflow and CSV/health/ledger regression, targeted only。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/step-full-regression__20261024T150907938669Z__6193b2c9d337/result.json`，PASS；255 passed / 0 failed / 0 skipped；范围：full current tools/auv_evidence/tests package after step, dynamic units and analysis-coordinate validation; no physical validation。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/step-timewindow-final__20261024T153332884235Z__73669fbbeeb9/result.json`，PASS；42 passed / 0 failed / 0 skipped；范围：final normalized t_ns window metadata, step/render targeted regression and actual step/safety CLI; no numeric model change。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/overhead-final__20261030T031733780584Z__359539802882/result.json`，PASS；36 passed / 0 failed / 0 skipped；范围：final overhead title at export DPI and frozen log file-byte inventory, targeted regression; host timing not recaptured。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/reference-final__20261030T040610918775Z__dda1a9d49c94/result.json`，PASS；80 passed / 0 failed / 0 skipped；范围：final reference shared time window, outside-data missing annotation, exact plot fields/units and shared renderer/overhead/ledger targeted regression; raw and metrics unchanged。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/baseline-final__20261030T050557060771Z__601f91079406/result.json`，PASS；128 passed / 0 failed / 0 skipped；范围：final baseline outcome/unknown denominator caption, actual model-vs-fixture scope, nonnegative native timing guard and shared writer/ledger/render/overhead/reference regression; raw and metric bytes unchanged。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/magnetic-final__20261030T063206062033Z__ec6448d4845c/result.json`，PASS；39 passed / 0 failed / 0 skipped；范围：final magnetic empty panels use frozen acquisition windows, hide fictitious value ticks, retain nonnegative vector-error scale; magnetic/render/ledger regression, original raw/metrics unchanged。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/npz-final__20261030T081935391921Z__8c9f1b4ff028/result.json`，PASS；104 passed / 0 failed / 0 skipped；范围：final NPZ reference-clock/source-identity alias guards and native empty-panel label layout; NPZ/magnetic/CSV/ledger/render targeted regression; original raw/metrics unchanged。重复测试不合并计数。
- 补充验收：`artifacts/auv-evidence/checks/inspection-final__20261103T151537007251Z__e8c8992aef88/result.json`，PASS；45 passed / 0 failed / 0 skipped；范围：final inspection meter-scale/missing-motion/reference-axis display and shared rendering/ledger regression; original raw/config/metrics unchanged; initial full suite and CasADi recovery scopes remain separate。重复测试不合并计数。
- 当前审计：`artifacts/auv-evidence/audits/audit__20261111T150652227831Z__e93e65cc1478/audit.json`，integrity_status=PASS；0 个完整性错误；31/31 实验、66/66 预登记资产保留。
- 最小离线链：31/31 实验，P0 18/18、P1 12/12、P2 1/1；图 43/43 个逻辑 F，表 16/16 个 T。7 个 P/V 全部 BLOCKED_DATA。REAL主记录来源1/31（含本地主机计时/资源1/31，不能当艇载数据）；非主机REAL来源0/31，实物结论覆盖仍0/31。
- 这是最小 fixture/解析/指标/图/报告覆盖；并不表示每张原计划卡的所有指标、对照、现场条件和长时工况都已实现。
- 最小完整示例：`artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae`；raw、manifest、derived、figures、paper/defense、claim_links 与 checksums 同包。单图定位先 `resume --id AE-S3-02 --dry-run`，新派生版本不重做 raw。
- 论文可引用 AE-S3-02-C01 作为“离线记录/分析流程实现”，配合 AE-S3-02-F01、M01–M06 的明确 synthetic 边界；不得写作真实撤权或物理停止验证。
- Jetson、ROS集成回放、真实PC104/STM32被动采集、真实执行器、水域与真实照片/视频采集：NOT_RUN。Jetson单列 HANDOFF / AE-S3-04-G001；本地SYNTHETIC视频读取/PTS证据单独列示。
- 31卡均有最小离线recipe；PCAP原件/严格帧及来源绑定已实现（PCAP.md），未知来源仍仅UNVERIFIED；真实仪器原件/尺度频响标定、真实外部参考原件/标定及空间输入、目标tegrastats实采与部分科研对照仍有缺口。TEGR前台进程/原文接收生命周期已补离线替身入口（TEGRASTATS.md），目标profile、测点、native源钟与额外开销仍HANDOFF。AE-S4-03保留原水平链，另有显式空间ENU/SO(3)与分量资格入口（SPATIAL_REFERENCE.md），同版验收以实际acceptance为准；真实独立来源、时钟、外参和垂向基准仍需实际证据。CSV显式profile、ADC NPZ原件与MCAP/SQLite只读导入已实现；真实原件/标定、参考跨时钟映射与独立来源仍待核；媒体索引/有界同步已实现，真实媒体与现场同步仍缺。
- AE-S0-02-T01已接入已核SHA的Python线字段/条件/时钟角色；S0-01/03/04、S2-02/04已接入源码责任、初始采集包恢复及声明分组汇总，S6-05只补量单位/角色；状态见各同版acceptance/OUTPUT。其余5张表的有界fixture内容已逐项核对，不等于实际设备或独立物理重复。
- AE-S3-03-F02 已显示完整失败分母和可用耗时分布；压力/基线匹配对照仍 BLOCKED_DATA。AE-S5-01 已有任意有向折线/进度窗口的日志评估入口（ROUTE_FOLLOWING.md），保留近距分支歧义和完整失败分母；真实任务profile/锚/源钟/独立导航仍待核，不是自主控制或实物验收。
- 图像：最新43个逻辑F保留逐run导出格式与来源sidecar；AE-S5-01有向折线及G003补充诊断采用PDF/600dpi PNG，旧诊断PNG/SVG不升格。实际PNG/PDF看图范围逐项见OUTPUT；缩略检查不等于论文发布审查，NEEDS_REVIEW保留。
- 优先三个gap：AE-S3-02-G003（源采样失鲜保护范围的离线核实）；AE-S3-02-G002（同会话独立执行/运动反馈与时钟）；AE-S3-04-G001（Jetson只读profile、测点、采集生命周期和开销 HANDOFF）。
- 下一条安全操作：补核已有PCAP原始来源/固件/profile与时钟/独立反馈证据，或推进既有卡剩余科研合同；AE-S6-06 已有原有宽度方法配对/三段拆分入口，真实数据、counter与独立实物重复仍须按ATTRIBUTION.md补采；AE-S6-04 已有完整纯v2 API的标签隔离回放，真实源标签/clock/动作仍须按DEGRADATION.md补采，不能把缓存几何或假峰当命名目标身份。AE-S6-03 真实同次观测/执行/运动与目标线仍须按INSPECTION_ROUTE.md补采。真实NPZ原件按INSTRUMENT_NPZ.md另建profile/来源见证，CSV按CSV.md建立实际profile与来源证据。媒体原件可直接index-media，缺标记不推断同步。不执行bag play、不启动bridge/router、不连接艇网。
- 本任务明确禁止自动commit/push，因此源码和配置按授权保留未提交；未删除/覆盖其他会话资料，两个子模块未修改。

| 离线组 | 本轮证据与范围 |
|---|---|
| OT01–OT04 | ID/路径/版本、golden与坏包、漂移/重启/UTC跳变、显式单位/坐标转换通过 |
| OT05–OT09 | 六类失效、无反馈/矛盾反馈、全计划周期分母、独立参考门槛、单侧/断段/错模型通过；负结果保留 |
| OT10–OT14 | tegrastats变体/x86降级、已知频谱、低磁盘/分片/真实自身SIGINT/TERM、来源/session、重复冲突通过 |
| OT15 | 空输入拒绝、图像实际渲染/缩略复核已做；长中文/缺字体专用图测试 PARTIAL |
| OT16–OT19 | 双台账/缺ID/原始篡改、重现、socket/bridge拒绝、临时registry扩展及旧ID保留通过 |
| OT20 | S0–S6每阶段至少一条最小synthetic链已实际运行；未实现的0卡与目标测试单列 |
<!-- AE:CHECKPOINT:END -->

## AE-C02 实际续接产出：历史 bag 只读导入（2026-10-24）

代码：`bags.py` 与 CLI `inspect-bag` / `import --format rosbag`；profile、可选依赖固定清单、`run_bag_acceptance.py` 已落地。当前Python仅缺lz4，已安装 `lz4==4.3.3`；pip日志为 `artifacts/auv-evidence/development/bag-reader/pip-lz4.log`。其他实际版本：mcap1.4.0、mcap-ros2-support0.5.7、rosbags0.10.11；完整可选版本见 `requirements-bag-reader.txt`，未升级系统/ROS。

首批测试发现SDK动态消息同时有空`__dict__`和有字段的`__slots__`，初版取错导致String被判缺字段；已修正并用实际包确认typed ArbiterStatus/JSON均正确解码。初轮4失败/13通过不作为验收通过依据；后续全量为 **138 passed / 0 failed / 0 skipped**，命令、stdout/stderr、XML及源快照保存在：

`artifacts/auv-evidence/bag_acceptance/bag-offline__20261024T082048480551Z__5028682eaec2/`。

截断容器的追加目标测试另 **1 passed**，保留失败inventory和ABORTED导入包的行为已验证，日志在 `artifacts/auv-evidence/checks/bag-truncation__20261024T082537559013Z__d9d927938430/`。测试中对不可变源字节和文件集合进行核对，没有创建源SQLite journal/shm。正常导入源包哈希在前后及后续审计保持一致。

| 实际run | 原始来源与处理 | 全部/所选消息 | 质量与结果 |
|---|---|---|---|
| AE-S0-02__20261024T082053786820Z__6cb6fdee1905 | 20260917_171838 SQLite；SIMULATION/REPLAY | 17964 / 7023 | 所选解码失败0；缺shadow两topic，PARTIAL |
| AE-S0-02__20261024T082117280472Z__ad5a074084e6 | 同一原始run转换MCAP；SIMULATION/REPLAY | 17964 / 7023 | 与SQLite逐条多重集合一致；不是独立重复 |
| AE-S0-02__20261024T082142534593Z__3ad6cb4347ef | 20260917_172857 MCAP；SIMULATION/REPLAY | 16913 / 3037 | 所选解码失败0；缺shadow两topic，PARTIAL |
| AE-S3-02__20261024T082157502622Z__40cf423480ee | 同一20260917_172857 MCAP；SIMULATION/REPLAY | 16913 / 3037 | 原生状态可观察；故障响应M01–M06均null |

以上run均在 `artifacts/auv-evidence/simulation/<run_id>/`，`raw/bag_messages.jsonl` 保存编码payload/base64/hash和解码状态，`raw/bag_inventory.json` / `schemas.json` 保存完整计数/schema/QoS，`config_snapshot/provenance.json`及`origin_evidence/`保存来源依据，`manifest.final.yaml`和checksums封口。`derived/r001/`有规范JSONL/CSV、记录间隔、质量、指标、关联表；`figures/`有对应F01/F02 PNG/SVG/sidecar，`reports/`有paper/defense/gaps/claim_links。未复制为不同“实物试次”。

原始SHA-256：SQLite `d92920df115d746d131fe8089a8668db1cecf4b8e3c37f6ada0f4c0820b2c3e6`；同源转换MCAP `873085e1258e588c636503de791c6d34112e558bacd6f979afb7f4e5d648fb96`；另一MCAP `4b9d4e25d72e4efddc54fbdd916707ecea6fffb74b6d6fba8da8daa6921f02f5`。原SQLite与转换MCAP共用canonical session `AES__20261024T082053454554Z__c8f7f1cf98c1`，7023条所选消息无缺失、无额外，校验分母包含重复消息；详见验收目录 `storage_parity.json`。

schema历史比对的实际Git命令、退出码和两侧SHA保存在 `artifacts/auv-evidence/development/bag-reader/schema-check/comparison.json`，SHA完全相同。视觉复核实际打开了历史S3时序和S0记录间隔PNG；修复空反馈面板与有数据面板横轴范围不一致，按原raw追加新版图/报告，9条命令全部退出0，日志为 `artifacts/auv-evidence/checks/bag-visual-refresh__20261024T082826228480Z__538c5afc4723/`。图仍为NEEDS_REVIEW，不作为实测论文图自动发布。

**实际缺口 `AE-S3-02-G004`：** bag没有故障触发标记、可信源采样时钟映射与独立动作反馈；shadow_cmd/shadow_telemetry没有消息。源码显示shadow发布依赖passive分支，所以仅新增录制topic不足以补齐正常发送命令；未切换模式、未改执行链。下一步应先核实已有只读fan-out/镜像原帧或独立日志，再安排同session最小补采。源码和实际记录都不支持在此把撤权、接纳、回显和停稳合成一个结论。

软件最小链覆盖仍为22/31；本次新增的是已有编号下的历史输入变种，不凭导入数量提升实验或独立重复覆盖。真实数据/实物覆盖仍0/31。其余8个P1、1个P2、CSV/PCAP/仪器适配、媒体索引、目标Jetson采集生命周期及科研对照继续保留缺口；目标继续active。


## AE-C09 实际续接产出：媒体索引与同步（2026-10-24）

新增 `media.py`、`tests/test_media.py`、`run_media_acceptance.py`、`MEDIA.md`；ae.py增加index-media，core.verify增加所有媒体revision与外部源哈希核查，pipeline.audit和ledger.py增加媒体清单事实；P/V实物覆盖和独立试次不增加。所有新增代码均为离线文件处理。Pillow使用现有环境，未安装新依赖；版本在验收environment.json。

初批28项媒体测试通过。追加中止/未完成/损坏媒体revision和缺输入的处理后，`python3 -m pytest -q tools/auv_evidence/tests/test_media.py tools/auv_evidence/tests/test_ledger.py` 实际 **33 passed**（30媒体+3台账），退出0，日志：`artifacts/auv-evidence/checks/media-final-contract__20261024T114811753904Z__fc2380e75773/`。测试覆盖明确原点的ns手算、两端禁止外推、未知拍摄时间、无标记、视频仅签名不能声称解码、源字节未改、原件/编辑版分离、跨session/source/boot/clock/host、无效事件、重复标记、重置/UTC跳变/混时间、浮点ns、缺界、坏PTS、LFS指针、源篡改和重复revision。

实际CLI复用既有 `AE-S0-01__20261024T073304175868Z__246c92e45214`，未新建试次。验收目录 `artifacts/auv-evidence/media_acceptance/media-offline__20261024T114630387999Z__0ab83e4ea558/` 保存环境/代码、命令/退出码/stdout/stderr、JSON输入、SYNTHETIC库存表预览和源表哈希。媒体清单类型layout_fixture_image，绑定P01仅测索引合同，不称实物照片，captured_utc=null、sync=UNVERIFIED、P01仍BLOCKED_DATA。冻结raw/config/manifest的逐文件前后校验在preservation.json。

实际打开初图发现通用元数据列过多且文字重叠；原件/r001未覆盖。改为feature、attribution、evidence_path、confirmed四个语义列并换行，追加 `media/r002/`。刷新命令退出0，日志与新版PNG位于 `artifacts/auv-evidence/checks/media-layout-refresh__20261024T114938890602Z__e25611ce691c/`；新版已实际打开，未见原有重叠。完整原始CSV仍可追溯；无实拍/现场内容审核，所有清单保持NEEDS_REVIEW。

历史SIMULATION/REPLAY图AE-S3-02-F01本次实际复核路径为该run的 `figures/r003/AE-S3-02-F01.png`（F02在r004；revision按每次plot调用递增，并非每图独立r002）。上下层横轴已对齐；缺命令NOT_RECORDED、缺动作反馈NOT_EVALUABLE可见。没有将记录时间当跨主机同步或物理停止。

一次py_compile在共享挂载的__pycache__原子替换遇Errno26，非源码语法错误；随后所有31个Python源由ast.parse成功解析，结果及哈希位于 `artifacts/auv-evidence/checks/media-static__20261024T115227943445Z__97f23a84965f/result.json`。全量回归结果与最终审计另由检查点回填，不用静态检查替代运行测试。

可引用的实现说明：AE-C09媒体记录/同步接口；AE-S0-01-P01仅索引软件的synthetic预览，不能放作实物照片。下次直接 `index-media --run RUN_ID --manifest ACTUAL_MEDIA.json`，详细输入见MEDIA.md。优先未闭合项仍为AE-S3-02-G003源失鲜保护范围、G002独立反馈与时钟、AE-S3-04-G001目标Jetson HANDOFF；另有CSV/PCAP/仪器适配和8个P1专用链。目标保持active。


## AE-S3-02-G003 实际源码审计（2026-10-24）

新增audit_freshness_scope.py并实际执行，退出0，8个独立期望的纯函数/guard检查通过：包重复、倒退、推进、过旧包stamp、启用/禁用IMU锚点检查、收包age及纯guard许可。命令/退出码/stdout/stderr：`artifacts/auv-evidence/checks/freshness-scope__20261024T115713360470Z__774d75fdedde/`；完整函数原文、行号、两份生产源码原字节/哈希、配置扫描范围、环境与封口：`artifacts/auv-evidence/freshness_scope/scope__20261024T115713630982Z__89f811e0c113/`。

结果支持PLAN中的接收age、可选IMU包时间/锚点门禁及缓存confidence的精确范围。该8项是源码审计检查，不加到pytest分子，也不算ROS/实物覆盖。有效部署profile与nav/MPC/arbiter端到端失鲜传播尚未验；G003明确OPEN。生产代码和执行许可未改。下一条操作为只读核实实际profile及后续纯core时间门禁，不能直接切换现场配置。


媒体整体验收完成：`artifacts/auv-evidence/media_acceptance/media-offline__20261024T114630387999Z__0ab83e4ea558/acceptance.json` 为PASS；4条命令含预期拒绝live-passive，1个复用run，未新增试次。全量XML/001.stdout.log实际 **167 passed / 0 failed / 0 skipped**，耗时1117.98s；进程期间持续观察到Git状态/差分快照子进程，未重启或中断。中途追加的未完成/损坏清单处理及台账幂等修复另作目标验证：`artifacts/auv-evidence/checks/media-ledger-final__20261024T120224877908Z__9620a90b1aee/` 为 **31 passed**（30媒体+1幂等台账），与此前33项目标检查有重复，不相加为独立测试覆盖。

台账刷新原先会累积卡片尾部空行，已修复；连续刷新字节一致且人工说明保留的测试通过。既有人工正文/实验编号均保留，只规范卡片尾部空白。实际PNG视觉复核与源哈希记录：`artifacts/auv-evidence/visual_review/media-layout__20261024T120514438240Z__69a39bbd33aa/layout_review.json`；当前完整性审计 `artifacts/auv-evidence/audits/audit__20261024T120525435589Z__95fdb1c65dfd/audit.json` 为PASS、errors=[]，最终检查点会另存最新审计。

当前主机另已只读发现`/usr/bin/ffprobe`、`/usr/bin/ffmpeg`，未发现av/cv2 Python包。现有视频索引只查签名，实际视频解码/自动PTS提取仍为明确软件缺口，可优先利用现有本地工具补齐，不需要依赖实物到场；本轮未把它归为硬件阻塞。外部真值误差专用链和其余8个P1/1个P2仍保留，未缩小原任务完成标准。


## AE-C09 实际视频解码/PTS产出（2026-10-24）

实现video.py和probe-video，扩展media索引以锁定完整探测证据；core离线钩子仅开放固定本地ffprobe argv。实际沿用ffprobe/ffmpeg4.4.2，不安装新依赖。最初合成CFR含B帧片独立探测PASS：`artifacts/auv-evidence/development/video-reader__20261024T121311426025Z__bb3851a94be9/`记录生成/探测argv和退出码；`artifacts/auv-evidence/video_probe/video__20261024T121311673835Z__a59b3bb612fb/`保存原输出、5帧原生PTS、time_base1/10240及封口。

整体验收 `artifacts/auv-evidence/video_acceptance/video-offline__20261024T121730757765Z__41ad7a5238d1/acceptance.json` **PASS**。实际9条命令含2次预期拒绝，CFR5帧[0,200,400,600,800]ms；VFR4帧[0,200,600,800]ms；均实际存在B帧且逐项与预设一致，不根据标称fps生成PTS。完整哈希/期望/实际见pts_assertions.json，CFR SHA=`ede7448750249679e29884270fbd976786b0ec8d40abe67508c019313801c21e`，VFR SHA=`f86c8a1ee671aba04cb616c527cbf90fb375e54a0fa0a2ed6e2b244a4217f606`。

同目录007.stdout.log/XML记录 **74 passed / 0 failed / 0 skipped**，范围为video/media/ledger/offline针对性回归，不是所有stages全量重跑。后续补齐PTS舍入向参考映射传播，`artifacts/auv-evidence/checks/video-rounding-final__20261024T122957219060Z__83ee698e635b/`另 **50 passed**（20视频+30媒体，与74有重复，不叠加）。手算a=2、人工界3ns，加两次PTS换算和参考映射舍入得到5.5ns界，旧人工整数PTS测试仍3.5ns。

实际复用AE-S1-01__20261024T073326180529Z__c25a980809c1，在media/r001登记两条layout_fixture_video；来源SYNTHETIC，拍摄时间null，无同步标记，不称通道动作视频实拍。preservation.json确认22个原raw/config/manifest文件SHA未变，新增独立试次0。坏MP4与HLS播放列表均退出2；原输出/ABORTED探测包保留。HLS stderr明确Format not on whitelist；没有启动网络播放器/router或ROS。

诊断图video_pts_preview为AE-C09辅助预览，不新增原31实验的F/P/V覆盖；可用plot-video-preview从冻结验收输入重画新目录，sidecar含原件/工具输出/PTS哈希、实际命令、列/参数、Git/dirty与完整源码。所有预览NEEDS_REVIEW，不能引用为真实帧同步或相机掉帧结果。

## AE-S1-04 实际供电/热健康产出（2026-10-24）

新增health.py、tests/test_health.py、run_health_acceptance.py，接入stages的字段/两图recipe、pipeline的原始缺失原因保留和缺口分段绘制、ledger指标定义。registry合同更新到1.2.0，原注册字节按SHA归档；31实验/66资产不变。freeze命令退出0，日志 `artifacts/auv-evidence/checks/health-freeze__20261024T122650056527Z__68948b3bbf3a/`。

首次health目标测试 **17 passed**，日志/XML为 `artifacts/auv-evidence/checks/health-contract__20261024T122409102471Z__7c3b78af2f8b/`。实际六场景验收 `artifacts/auv-evidence/health_acceptance/health-offline__20261024T122721796164Z__4aa3fe96b307/acceptance.json` **PASS**，28条命令，6个SYNTHETIC run，全部分析/报告/指定图完成。针对health和既有纯stage指标回归 **32 passed / 0 failed / 0 skipped；22 deselected**（明确未重跑其他stage逐项fixture集成测试），XML/026.stdout.log同目录。与17项有重复，不合计为49项。

| 场景 | 实际run | signed energy Wh | 关键结果 |
|---|---|---:|---|
| default | AE-S1-04__20261024T122738156256Z__0f06a90c5c33 | 0.08166666666666667 | 平均49.25V，峰值2A，case最高23degC，温升3degC，覆盖3/3s |
| missing_temperature | AE-S1-04__20261024T122854009140Z__738355bb0990 | 0.08166666666666667 | M04/M05 null；不画假温度 |
| reverse_current | AE-S1-04__20261024T122950493840Z__5f794b256d4d | 0.0005555555555555557 | 保留后两点-2A，净面积2Ws，不取abs算能量 |
| sparse_sampling | AE-S1-04__20261024T123046127618Z__7dbb4ff8783c | 0.05472222222222222 | 9s缺口排除；覆盖2/11，图断开缺口 |
| unknown_current_sign | AE-S1-04__20261024T123141995325Z__906bc38d74b2 | null | 不猜电流方向，覆盖0，温度统计仍可算 |
| missing_baseline | AE-S1-04__20261024T123238636109Z__c9ef5ad5924e | 0.08166666666666667 | case最高23；M05 null，不拿后续第一点补空载基线 |

各run在artifacts/auv-evidence/synthetic/，raw/records.jsonl保留原始数值/单位与SI及共同时间/来源，manifest.final.yaml列全部原始SHA；derived/r001有规范JSONL/CSV、质量、M01–M07、关联和封口，figures有PNG/SVG/sidecar，reports有paper/defense/claim_links/gaps。全部M07 null、现场阈值UNSET，physical NOT_RUN，field_release_authorized=false。native/SI不一致、未知单位、混轨/测点/时钟、非有限值、缺V/I、缺基线等反例已测。

实际打开默认F01/F02、缺温度F02与稀疏F01，发现缺数据面板默认0–1横轴，与事件0–3s不一致。已修复共享本run时间轴和同测点断段保持同色；保留旧图，按原raw追加7张新版图及6套报告，刷新日志 `artifacts/auv-evidence/checks/health-visual-refresh__20261024T123628333810Z__39581dea5268/`（13条命令退出0）。新版另作实际PNG复核，不把自动生成当发布审查。

最小离线链现23/31，P0 18/18、P1 5/12、P2 0/1；逻辑F31/43、T12/16。六个health夹具变种不作为六次实物独立重复；真实数据/实物结论仍0/31，7个P/V仍缺真实原件与审核。余下7个P1、1个P2、CSV/PCAP/仪器适配、目标Jetson生命周期、真值与科研对照继续未闭合，目标active。


本轮后补缺失语义复核：温度全null只说明NO_VALID_TEMPERATURE_DATA，不自动断言传感器不存在。normalize_sample保留PERMISSION_DENIED、SOURCE_PARSE_FAILED等原始理由，M04增加field_missing_reason_counts。最终health目标回归 **18 passed**：`artifacts/auv-evidence/checks/health-missing-final__20261024T125316214978Z__2733cd2e708f/`。原missing_temperature run不重录raw，另追加derived/r002、figures/r003和报告，3条命令退出0：`artifacts/auv-evidence/checks/health-missing-refresh__20261024T125434874561Z__77f613f91939/`。旧r001的SENSOR_ABSENT是早期夹具解释，保留封口历史，不作为通用物理判断；当前新派生用无有效数据及逐原因计数。

最终视频/媒体回归 **51 passed**（21视频+30媒体）：`artifacts/auv-evidence/checks/video-rounding-final__20261024T124834642562Z__3b7b5c297e3b/`，包含PTS数值界传播、完整探测封口和“有效解码证据强于小型文件头白名单”的分支。后一分支为mock契约测试，不称真实Ogg视频解码验收。实际外部工具验证范围为上述MP4 CFR/VFR+B帧。

PTS诊断图实际CLI `plot-video-preview --acceptance artifacts/auv-evidence/video_acceptance/video-offline__20261024T121730757765Z__41ad7a5238d1` 退出0，命令/日志：`artifacts/auv-evidence/checks/video-preview-cli__20261024T124120991926Z__91c1b43e91ae/`；可追溯PNG/SVG/sidecar及完整生成源码：`artifacts/auv-evidence/checks/video-pts-preview__20261024T124121435390Z__0269d3327314/`。已实际打开，VFR中间400ms间隔清晰，不用统一fps替代。早期独立inline预览为布局原型，当前以此CLI版本为准。

实际PNG复核与SHA记录为 `artifacts/auv-evidence/visual_review/health-video__20261024T125810249745Z__25060634d7e3/review.json`，覆盖新版缺温度共享横轴、稀疏同测点同色/断缺口、PTS诊断。缺温度r003 PNG与已查看r002的SHA完全相同，因此像素内容相同；新派生/图源和报告仍分别封口。其余图保留NEEDS_REVIEW，未声称人工论文发布或现场签认。


报告归属与版本补充：health属于file-only analytic stage fixture，不将其写成生产控制核心夹具；S3故障harness仍单独标识production-core fixture。新report_manifest记录software_scope、完整生成环境/源码；无权限/命令字段的health只按电量/温度/测点合同陈述。最终18项health测试另验证报告归属及归档pipeline.py与环境记录SHA一致：`artifacts/auv-evidence/checks/health-missing-final__20261024T131220130566Z__447c7012befa/`。六个health run均按原数据再导出报告，命令/退出码见 `artifacts/auv-evidence/checks/health-report-refresh__20261024T131427589081Z__9b2e0a03c14c/`，6条退出0。之前报告保留封口历史；这些修正不新增数据或独立试次。


源副本逐字节复核：`artifacts/auv-evidence/checks/phase-source-capsules__20261024T131951365229Z__04add7d20d92/result.json` **PASS**，31个元数据/源码对应项、1353次源文件哈希比较，errors=[]。范围是当时六个health run的初始/最新分析/报告、当前图生成器SHA、视频探测包与CLI诊断图；不是对所有历史原型或并行源码修改隔离的泛化证明，亦不计入pytest分母。

台账/报告状态修正：已有有效raw和分析、已实现recipe但尚未画的图改为PLANNED并提示复用run；数据质量FAIL仍BLOCKED_DATA，未知recipe仍BLOCKED_CODE，P/V仍缺实际原件/审核。报告按每个登记图号列最新实例或明确待生成状态，旧revision保留，不重复列出多个版本冒充多张逻辑图。审计的pending_reuse_assets与下一操作明确优先复用数据，真实参考缺口独立保留。5项ledger回归通过：`artifacts/auv-evidence/checks/ledger-reuse-final__20261024T133400569445Z__57558897dbee/`；补充完整台账/审计PASS与错误单位/缺recipe反例1项通过：`artifacts/auv-evidence/checks/ledger-reuse-proof__20261024T133659937572Z__8400a7f5459f/`。两者有重复，不叠加。

状态修正后六个health run的最新图号清单/报告已刷新，6条命令退出0，日志 `artifacts/auv-evidence/checks/health-report-status-final__20261024T133843391648Z__ac8419a26152/`。有raw未生成的本变种图明确PLANNED；其他run已有该图的事实和全局逻辑图覆盖独立保留，不混成同次实物证据。


## 并行提交与本轮最终仓库状态（2026-10-24）

收尾观测HEAD由5c08821变为 `c06385672ddf32b3c20c2e35f2a07a02a8d6a9fc`（21:44:09+0800，Sync AUV thesis title and add standalone TeX builds）；本地相对origin/main为ahead1/behind0。23条路径为题名、TeX/PPT、构建入口及tools/generate_single_tex.py等其他会话变更，不涉及本任务包、configs/auv_evidence、common协议、bridge纯核心或所复用磁算法输入。对前一检查点全部source_hashes与当前文件复核，差异0；不据此宣称独立TeX/PPT提交的构建已由本任务测试。两个相关子模块仍干净且本地0/0。

本任务没有执行commit/fetch/push或暂存，没有回退该提交；AUV-EVID源码/配置按执行书继续保留未提交，其他本地资料未删除。提交/文件范围/源SHA复核记录：`artifacts/auv-evidence/checks/concurrent-head-review__20261024T134749657736Z__e6567b431e11/result.json`。以下阶段检查点以实际HEAD与源码哈希分别解释，旧run的5c08821快照不改写；最新检查点将重新记录c063856。

## AE-C02 实际续接产出：CSV显式映射（2026-10-24）

实现 `tools/auv_evidence/csv_input.py`、`tests/test_csv_input.py`、`run_csv_acceptance.py`、`CSV.md`，新增 `configs/auv_evidence/profiles/csv_health_fixture.yaml`；CLI支持inspect-csv及import --format csv。core校验包内冻结原件，metrics增加显式文件坐标验证，pipeline与台账分别标明fixture/导入分析和FAIL报告。全部使用已有Python标准库，未安装新依赖、未升级系统或ROS。

CSV原始cells、跨行物理行/字节范围/片段SHA、原生mV/mA/mC与SI、精确ns字符串、原件/profile/provenance/来源见证均冻结。没有记录的源采样/接收/UTC保持null，analysis_time_ns只表示文件内原生坐标；UNKNOWN录制host/boot不由本机填充。包内完整CSV使已导入版本可搬迁，原件副本篡改仍会失败。详细输入、失败状态与时钟合同见PLAN新增AE-C02节及CSV.md。

先行目标检查 **41 passed / 0 failed**（CSV23项+health18项），日志/XML：`artifacts/auv-evidence/checks/csv-contract-final__20261024T141928004472Z__7d9cd3ef3cd0/`。覆盖epoch最低位、Decimal精确转换、跨行/BOM/字节哈希、保护字段、未知单位/类型、布尔off、nullable原因、文件时钟角色、倒退/重置、坏数字、截断尾部、原件可搬迁、篡改检测和FAIL报告。

首轮整体验收 `artifacts/auv-evidence/csv_acceptance/csv-offline__20261024T142422147097Z__9c022b3f51a8/` 的五个数据场景和两份历史结构检查均符合期望，但末尾测试命令错指不存在的test_units.py，pytest退出4、未执行测试。因此该验收明确FAIL，所有命令、日志、原数据及结果保留；不能拿其先前成功命令宣称整体通过。已将路径修正为实际包含单位/坐标反例的test_contract_edges.py。

最终整体验收 `artifacts/auv-evidence/csv_acceptance/csv-offline__20261024T142624456860Z__7937e19ab9f5/acceptance.json` 为 **PASS**，19条命令含3次预期拒绝；同目录017.stdout.log/XML为 **99 passed / 0 failed / 0 skipped**，33.47s。范围CSV、health、clock、contract_edges、offline、ledger，属于针对性回归，不能当本次所有stage和媒体代码全量重跑；与41项有重复，不叠加为140项。

| CSV场景 | 实际run | 分析与实际结果 |
|---|---|---|
| 坏数字 | AE-S1-04__20261024T142627631613Z__f31454581255 | 保留4行/原token；捕获COMPLETE、quality FAIL、metrics空、plot退出2、报告FAIL/claim NOT_EVALUABLE |
| 时间重置 | AE-S1-04__20261024T142634845574Z__c80738d6c397 | 不排序/重基准掩盖；quality FAIL、metrics空、plot退出2，负结果保留 |
| 语法截断 | AE-S1-04__20261024T142642136636Z__b485580149b6 | 导入退出2、ABORTED；4行已解析数据及坏尾段共5条记录，原件完整保存 |
| 缺温度 | AE-S1-04__20261024T142644211902Z__7b56eddc4e60 | energy=0.08166666666666667Wh；温度/温升null，不填0；F02缺数据面板保留 |
| 正常 | AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3 | energy=294/3600Wh、最高23degC、温升3degC；F01/F02和paper/defense实际生成 |

全部CSV变种的原始来源仍SYNTHETIC、处理REPLAY，沿用 `AE-S1-04__20261024T122738156256Z__0f06a90c5c33` 的canonical session。源波形直接来自该已封口health raw，导出的arbitrary epoch1800000000000000001ns只是RELATIVE_COORDINATE；不是UTC或采集主机时间。新添独立试次0，physical NOT_RUN、M07=null、现场许可false。manifest.final.yaml和preservation.json保存原件与来源全体SHA前后比对。

两份实际历史CSV只读结构检查：`pvs_control_trace.csv` 3168行、`fwhm_live_samples.csv` 4331行，结构PASS、source_kind仍UNVERIFIED；没有推断单位/来源、没有导成实物/闭环或独立真值。实际库存入口见验收目录historical_inspections.json，原文件哈希前后相同。

可直接复用 `AE-S1-04-F01/F02`、M03/M05和AE-C02接口说明作为“CSV记录/映射/分析工作流”的软件证据，不能写作设备测量结果。真实仪器另建profile，补齐测点/校准/带宽/方向/时间角色与来源依据；当前示例profile显式拒绝REAL。AE-S3-02故障CSV事件适配仍BLOCKED_CODE，PCAP、原生仪器NPZ/标定、外部真值、7个P1和1个P2的专用链继续保留，不把CSV软件进展称为整个任务完成。

本轮开始HEAD为 `db8cce2`，相对本地origin/main ahead2/behind0；新增提交为其他会话的论文封面断行修正，不回退、不宣称由本任务完成TeX验证。两个子模块c71ca94/4439784工作区干净。本任务继续不暂存、commit、fetch或push，既有私有材料不变。

CSV图像续核：真实PNG观察确认轴外-0.5/3.5标签没有绘出，初版通用边界检查却把它们计成裁切。新增rendering.py区分locator的未绘刻度与真正越界文字，正向/反向轴及真实越界反例通过；CSV/health/ledger追加目标回归 **48 passed / 0 failed / 0 skipped**，日志/XML：`artifacts/auv-evidence/checks/csv-render-final__20261024T143238696095Z__dd701c468f04/`。与99项目标回归有重复，不合计为147项。缺温度图r004、正常F01 r003/F02 r004按原raw重画，5条plot/report命令退出0，原raw/config/manifest前后SHA一致：`artifacts/auv-evidence/checks/csv-visual-proof__20261024T143314906288Z__81f32805f7ab/`。三张完整PNG均已实际打开，标签/单位/原生CSV时间坐标与缺失面板可读；记录为 `artifacts/auv-evidence/visual_review/csv-layout__20261024T143517659771Z__253cdbcc8ddc/`。这只是agent布局检查，仍NEEDS_REVIEW，不替代最终人工发布审查。

辅助检查的失败历史未删：csv-visual-refresh__20261024T142925178070Z__f430bb201e2f因一次性日志脚本重复exclusive-create中止；csv-visual-final__20261024T143053422736Z__0ec943820dba记录了上述未绘刻度误报；csv-phase-final__20261024T143422316131Z__77158af8de4e的源核查在S3绘图成功后，因假设旧版S3分析都有environment字段中止。以上精确原因见各目录failure.json。这些不是新的数据试次，不能作为通过证据。后续修正按本轮新CSV元数据和S3新图的实际schema核查，不把历史字段缺失改写成完整新版本。

最终范围核查：`artifacts/auv-evidence/checks/csv-capsule-final__20261024T143548986869Z__5f386008adba/result.json` **PASS**，本轮5个CSV run完整性、12份分析/报告源码副本、各图生成器源码及另一次真实S3-F01绘图共 **745次SHA比较，errors=[]**；43个Python源ast.parse通过、8份JSON-compatible YAML解析通过。它只证明所列新包与源码字节对应，不泛化到全部历史schema。当前registry仍31实验/66资产；最小离线链仍23/31，真实数据/实物0/31，目标保持active。

## AE-S1-02 实际续接产出：阶跃、死区与幅值响应（2026-10-24）

新增 `tools/auv_evidence/actuator_step.py`、`tests/test_actuator_step.py`、`run_step_acceptance.py`、`ACTUATOR_STEP.md`，接入stages的真实字段/图recipe、pipeline逐试次输出/报告、ledger指标字典及core显式夹具反馈角色。CSV profile支持明确的feedback_unit物理单位，普通质量检查验证实际单位/非有限值及time_s与t_ns规范坐标，不把A或回显变成动作/力。未安装新依赖，未修改生产mapper、polarity recorder、执行许可或硬件。registry更新1.3.0，31实验/66资产不变，原字节SHA归档校验通过；冻结命令和日志为 `artifacts/auv-evidence/checks/step-freeze__20261024T145249005116Z__c6893d9e1d2b/`。

首批 **33 passed**，日志/XML：`artifacts/auv-evidence/checks/step-contract__20261024T144804135398Z__abffdfb21f8b/`。初次六场景CLI验收 `artifacts/auv-evidence/step_acceptance/step-offline__20261024T145251113141Z__aeed277472ef/acceptance.json` PASS、15条命令，**119 passed / 23 deselected**。随后两次复用同一套raw追加版本，分别在step-offline__20261024T145734244237Z__2ee8c24881a5及step-offline__20261024T150231422200Z__1693b6b06eb0，均PASS、10条命令、119 passed / 23 deselected；覆盖字段门禁、已知数值、现有纯stage/CSV/health/ledger/render，23项stage逐一集成在该选择器中明确未跑。这些重复检查不叠加计数、不新增独立实物试次。

最新六场景验收 `artifacts/auv-evidence/step_acceptance/step-offline__20261024T150231422200Z__1693b6b06eb0/` 保留实际命令/退出码/stdout/stderr/XML、源代码/环境、旧工具源码审计、每场景数值断言和原raw/config/manifest前后SHA。表内run均在artifacts/auv-evidence/synthetic/；每run预登记26个软件试次，数值复本不是实物重复。

| 场景 | 实际run | 主要结果 |
|---|---|---|
| no_feedback | AE-S1-02__20261024T145253123378Z__f98fe5334e4f | M01=1；M02–M07 null，合格平台0/26，保留命令 |
| current_only | AE-S1-02__20261024T145315668469Z__b67589b343a0 | A数据保留，CURRENT_IS_NOT_MOTION_OR_FORCE；无动作响应/推力曲线，0/26 |
| no_plateau | AE-S1-02__20261024T145338690125Z__32b7665f69bf | 非零模型响应无稳定平台，不取末点填稳态；安静幅值10/26合格，但响应时间均null |
| clock_unverified | AE-S1-02__20261024T145401904038Z__7edfed928100 | 原始数值保留，时钟未核使响应不可评价，0/26 |
| missing_trial | AE-S1-02__20261024T145423814917Z__2a949bb9a7d9 | raw只25个试次，计划仍26，M08=25/26；缺+20%复本使整组20%正反不对称配对排除 |
| default | AE-S1-02__20261024T145446166151Z__5246580c02c5 | 26/26；代表+20%试次t10=0.30s、rise10–90=1.10s、settling=2.20s；正/反起动采样括界(4%,6%] |

默认M02/M03按16个有响应的软件试次求均值为约0.30/1.10s；M04跨幅值均值2.1125s，不能与代表试次2.20s混用，低幅值的1rpm噪声带占比更大。M07约0.183908，仅为预设正反增益及饱和模型的数值结果。每个分母、基线/平台均值、交点采样括界、时钟界、失败/缺失/排除原因均在derived/trial_results.json/CSV和metrics.json；不能写成测得设备死区5%、推力标定或真实控制性能。

最终新增时间坐标/单位门禁后，实际执行 **整个当前 tools/auv_evidence/tests 包**：`artifacts/auv-evidence/checks/step-full-regression__20261024T150907938669Z__6193b2c9d337/`，**255 passed / 0 failed / 0 skipped / 0 deselected**，172.66s。完整argv、环境/源码、stdout/stderr、XML及退出0均保存；包括之前选择器排除的23项stage集成、袋/媒体/视频/CSV、原始校验、时钟、记录生命周期、健康、图和台账。不是根仓库/ROS/真实设备全量测试；不与旧167或119相加。

实际执行默认S1-02和原优先S3-02完整run命令（两个均退出0），复用原raw，不重造试次：`artifacts/auv-evidence/checks/step-final-cli__20261024T151445204992Z__49a676fd5c72/` PASS，97个raw/config/manifest等文件前后SHA未变。当时默认S1 derived/report r004、F01 r007/F02 r008；S3复用AE-S3-02__20261024T073222325197Z__c36e5e85b3ae，F01 r008/F02 r009，physical stop仍null。PNG/SVG/sidecar与生成环境/完整源码分别封口；sidecar明确实际单位、选择/时间窗、输入SHA和recipe源码SHA。旧revision保留，最终时间窗标注版本见后文。

源副本核对：`artifacts/auv-evidence/checks/step-capsule-proof__20261024T151233405974Z__da280f4e4579/` PASS，六个step raw/config及当时最新分析/报告/两图共30组、2010次SHA比较、errors=[]，registry历史字节均符合文件名原SHA。该检查先于最后默认/S3重派生，后续检查点另核当前文件；版本按自身环境快照比对，不用当前工作树冒充历史源码。

旧工具实际源码证据见验收existing_source_audit：polarity CSV缺同步指令/窗口/session与独立时钟；thrust_to_rpm为配置映射。它们尚不能闭合AE-S1-02-G001真实输入/反馈/校准缺口，本任务没有启动接收、注入或真实台架。Jetson/PC104/BMS和现场许可不变。HEAD仍db8cce2，两个子模块干净，继续按执行书不暂存/commit/push。

当前最小离线链 **24/31（P0 18/18、P1 6/12、P2 0/1）**，逻辑图33/43、表12/16；真实数据/实物仍0/31，7个P/V全部缺真实原件/审核。尚缺专用链AE-S3-05、AE-S4-03、AE-S5-02、AE-S6-01、AE-S6-03、AE-S6-04和P2的AE-S6-06；PCAP、原生仪器NPZ/标定、部分科研表与目标Jetson采集生命周期仍可继续。目标active，不能因本轮全包测试通过就宣布整个S0–S6任务完成。下一安全软件操作可先做AE-S3-05的同配置离线配对开销分析，或AE-C02的PCAP/原生仪器适配；源失鲜G003、独立真实反馈/时钟G002和Jetson HANDOFF G001仍保持优先缺口。

最终时间窗元数据修正：明确图中time_window_ns/analysis_time_window_ns属于规范t_ns坐标，另存相对step显示窗；不把它称为原生source_stamp_ns。数值模型、阈值与计算未改。全包255项之后，针对最终字段名/绘图再实际 **42 passed / 0 failed / 0 skipped**（step/render），以及默认step/S3两条完整CLI均退出0，日志/XML：`artifacts/auv-evidence/checks/step-timewindow-final__20261024T153332884235Z__73669fbbeeb9/`。最后42与255有重复，不合并。默认step最终derived/report r005、F01 r009/F02 r010；S3最终F01 r010/F02 r011。另按原分析重画五个负场景的两图/报告，15条命令退出0、370个raw/config/manifest等文件SHA未变：`artifacts/auv-evidence/checks/step-metadata-refresh__20261024T153825496197Z__c8d34d919f00/`。它们当前F01 r007/F02 r008，旧版继续保留，不重新采集raw。

最终源码/完整性范围核查：`artifacts/auv-evidence/checks/step-phase-final__20261024T154324820905Z__e35e6cc0a4df/result.json` **PASS**，六个step与原S3包的当前最新分析/报告/图及各自原始配置共35组，加全包测试源码副本共 **2361次SHA比较，errors=[]**。历史源码按自身冻结环境校验，不以当前工作树替换；尚未测试的ROS、Jetson和实物范围不在此分母。

实际打开正常两图、电流无独立动作反馈F01、无平台F01和S3时序F01五张完整PNG，已检查标签/单位、缺失语义及基线/平台窗；修复了图中声明step线穿过说明文字的可读性，文字加白底。当前版本PNG与所打开版本逐字节相同，见 `artifacts/auv-evidence/visual_review/step-layout__20261024T154335529674Z__9379216ee8c3/review.json`。其他图仍需人工细节复核；全部NEEDS_REVIEW，不宣称论文发布、实拍或现场安全验收通过。

## AE-S3-05 实际产出：记录与离屏预览开销（2026-10-30 收尾）

新增overhead.py、tests/test_overhead.py、run_overhead_acceptance.py、OVERHEAD.md及overhead_host.yaml，接入core/stages/pipeline/ledger/ae/freeze/checkpoint。实际复用既有record_jsonl，不修改生产记录器或控制；REAL主机计数与SYN输入分开，审计单列host_measurement_coverage/non_host_real_data_coverage，physical_claim_coverage仍0。registry 1.4.0、31实验/66资产，旧1.3字节按SHA封存；冻结日志 `artifacts/auv-evidence/checks/overhead-freeze__20261024T162353507685Z__111e3aec1c75/`。未装新依赖、未操作设备。

首批目标检查26 passed：`artifacts/auv-evidence/checks/overhead-contract__20261024T161931751845Z__e6d01b159cde/`。完整验收 `artifacts/auv-evidence/overhead_acceptance/overhead-offline__20261024T162355234653Z__81a53a0e1829/acceptance.json` PASS，13条命令，整个当时tools/auv_evidence/tests包 **284 passed / 0 failed / 0 skipped**，179.38s；argv、stdout/stderr、XML、退出码及源码/环境均保存。这是10月24日UTC（北京时间25日）的原始捕获，不是10月30日新测；不是ROS、根仓库或实物全量测试。

| 场景与来源 | 实际run | 结果 |
|---|---|---|
| default，SYN | AE-S3-05__20261024T162357082793Z__bd66d51a7dee | M01–M10依次为1、7、0、0.5、1、3、1、2、0、1；单位依次按合同ms/fraction/ms/MiB/fraction |
| missing_arm，SYN | AE-S3-05__20261024T162409799191Z__7d5688fe479e | 计划配对4仍保留，M10=3/4，M09=1/4，M03=1/2 |
| record_loss，SYN | AE-S3-05__20261024T162422305593Z__5fa697a7beef | M09=1/16，不丢计划分母 |
| unverified_observer，SYN | AE-S3-05__20261024T162434868284Z__83c1fe102d06 | M01–M08 null、M10=0，不用未知计时算性能 |
| host_microbenchmark，REAL主机计数/SYN输入 | AE-S3-05__20261024T162446688467Z__8f3d64e88fc0 | 18arm、360观察点、240可选日志完整，6组均同工作量/计算结果SHA；M09=0、M10=1 |

主机run在host_measurements/，其他四个在synthetic/。实测配对M01=1.7316454ms、M02=8.71805845ms，M03=0.075、M04=0.475（7.5/47.5个百分点），M05=3.8997005ms、M06=82.1024895ms进程CPU，M07/M08均0MiB采样RSS增长差。它们是同组差之中位数，不能从三模式汇总中位数相减重算。初次统一预热elapsed=0.914941595s，RSS23.66796875→64.04296875MiB，观察增量40.375MiB；它没有计入稳态窗口，各模式均保留预热分配，不是独占内存因果估计。内核write_bytes模式中位数均0，但durable/preview冻结日志文件字节数中位数均8440，minimal=0；这是两个不同口径，不能声称未落盘、吞吐为0或艇载可用。selected_for_target仍NOT_SELECTED。

后续仅追加派生/图/报告：加入冻结日志路径/字节/SHA清单与T01文件大小列，修复图例遮点、给标题留空间并按实际导出DPI检查；数值模型/原始计时未改。10月28日36项目标检查在 `checks/overhead-final__20261028T092821316423Z__a771dfe216cc/`；当日五run刷新 `checks/overhead-refresh__20261028T093009090463Z__eee72eabe97b/` PASS。另一个 `checks/overhead-final__20261028T093617633937Z__c397f511574e/` 被会话中断，已封存interruption.json，明确INTERRUPTED，无XML/通过结果；不删除或当成功。

10月30日最终检查 `artifacts/auv-evidence/checks/overhead-final__20261030T031733780584Z__359539802882/` PASS：**36 passed / 0 failed / 0 skipped**，31.35s；连同5次plot和5次report共11条命令退出0，410个raw/config/原始封口等受保护文件前后SHA一致。运行解释器为本机Conda py310，版本保存在该目录；不把此前/usr/bin/python3环境冒充本次。五run当前均derived r002、figures r003、reports r003，全部既有数值不变。284全包先于最终布局/文件清单改动，36是最终针对性回归，重复项目不相加。core.git另以保留父环境的GIT_OPTIONAL_LOCKS=0执行只读快照，避免状态采集刷新子模块索引；未删锁、未改全局Git配置。

最终源码核查 `artifacts/auv-evidence/checks/overhead-source-proof__20261030T032334957639Z__1343b02de24b/result.json` PASS、errors=[]：5run各自原始环境及最新分析/报告/图共20份源码胶囊，**1440次SHA比较**，按各自冻结版本核对；当前Python AST及registry历史SHA核查同包保留。实际查看主机、SYN默认、未核计时三张完整PNG，图例已移出数据区、符号/来源/缺失面板可读；五张1650×1050 PNG的标题像素均从y=22开始，未碰顶部。查看器预览疑似裁切不等于文件损坏。图像记录 `artifacts/auv-evidence/visual_review/overhead-layout__20261030T032340168591Z__2febcaceecce/review.json`；所有图仍NEEDS_REVIEW，最终人工发布审核NOT_RUN。

最小离线链现为 **25/31（P0 18/18、P1 7/12、P2 0/1）**、F34/43、T13/16；REAL主记录来源1/31仅为本地主机计数，非主机REAL来源0/31、实物结论0/31，7个P/V仍BLOCKED_DATA。缺专用链AE-S4-03、AE-S5-02、AE-S6-01、AE-S6-03、AE-S6-04及P2 AE-S6-06；PCAP、原生仪器NPZ/标定、部分科研表、任意路线投影、长中文/字体与目标采集生命周期继续保留。优先G003源失鲜实际部署保护链、G002独立真实反馈/时钟、S3-04-G001 Jetson HANDOFF；下一安全软件工作为AE-S4-03独立外部参考/误差界链，不能把估计轨迹对齐成真值。

本次HEAD仍db8cce257df2c73254fa41463d5afb26e1132639，相对本地origin/main ahead2/behind0（未fetch）；其他会话新增论文TeX/PDF/图像及私有材料均保留。按本目标执行书明确要求不暂存/commit/push，本任务源码/config保留未提交，不以AGENTS的一般收尾要求覆盖该授权。目标继续active，以上不是整个S0–S6任务完成声明。

## AE-S4-03 实际产出：独立参考平面评估（2026-10-30）

新增 `tools/auv_evidence/external_reference.py`、`tests/test_external_reference.py`、`run_reference_acceptance.py`、`refresh_reference_figures.py` 和 `EXTERNAL_REFERENCE.md`，接入stages/pipeline/ledger/checkpoint及README。既有independent_rmse与wrapped_error_rad实际复用；offline_ekf_benchmark、sensor_extrinsics和metrics原件/实际SHA在完整验收existing_source_audit/保存，未执行bag读取、设备接收或控制工具。未安装新依赖，使用当前Conda py310环境；没有修改生产导航/许可、固件或目标电源/频率/风扇。

registry合同最终1.5.0，31实验/66资产保留。最终含原生时钟字段的冻结日志 `artifacts/auv-evidence/checks/reference-final-freeze__20261030T033802645406Z__678b62af8b54/`；早期草稿冻结reference-freeze__20261030T033514515480Z__f07a919bf33b亦保留。每次旧字节按SHA归档，历史文件名与实际字节哈希核对通过，不用同名版本替换已封口run。

首批目标检查 `checks/reference-contract__20261030T033422223431Z__3d1113cfd455/` **38 passed / 39 deselected**；补齐原生epoch整数运算/观测区间/误差界门槛后，`checks/reference-native-clock__20261030T033657727041Z__9974a8e0dcab/` **42 passed**。它们先于最终布局和字段元数据，不与后续测试相加。

首轮编排 `reference_acceptance/reference-offline__20261030T033819098871Z__e878a5dcc268/` 明确 **FAIL**：主进程过早安装offline_guard，连固定本地Python子进程也被拒绝，实际执行命令0、run0；failure.json、acceptance.json及封口保留。已采用仓库现有验收编排模式，只启动固定本地CLI/pytest，ae.py子进程继续安装原离线钩子；没有放宽原guard或把失败当通过。

完整八场景验收 `artifacts/auv-evidence/reference_acceptance/reference-offline__20261030T033901986405Z__4db9b36a11e2/acceptance.json` **PASS**，19条实际命令，argv、退出码、stdout/stderr、源/环境及XML保存。017.stdout.log/XML证明当时整个tools/auv_evidence/tests包 **331 passed / 0 failed / 0 skipped**，1012.44s；末尾audit退出0、完整性PASS/0错误。耗时包含各实验封口/仓库快照，不是导航性能或目标端时延结果。全程等候同一实际进程，未因观察等待重启；不是根仓库/ROS/实物/Windows/macOS原生全量验证。

| 场景（均SYNTHETIC） | 实际run | 结果 |
|---|---|---|
| no_reference | AE-S4-03__20261030T033910825621Z__a5278eeee378 | 点/时间覆盖0；M03–M07 null，保留内部估计与无参考面板 |
| reference_dropout | AE-S4-03__20261030T034000945743Z__be0ff05c9b89 | 2/3/4号参考点缺，M01=4/7、M02=2/6；不跨失联段连线或算时长 |
| wrong_lever | AE-S4-03__20261030T034051278581Z__f85c363cf0f4 | 已知杆臂标定未核，全部误差撤回；不自动估计正确杆臂 |
| estimate_as_reference | AE-S4-03__20261030T034141810163Z__c6ac24e0ba63 | 同源/参与导航/内部估计标识均拒绝，无伪独立真值 |
| fitted_alignment | AE-S4-03__20261030T034234383936Z__bdd578973ec1 | 标定窗与评估段重合，拒绝泄漏；误差null |
| unverified_clock | AE-S4-03__20261030T034327052232Z__1bc889131cbe | 时钟未核，误差null，原生数字保留 |
| missing_navigation | AE-S4-03__20261030T034421242043Z__5efb9bf0e75a | raw6条、计划7点，M01=6/7、M02=4/6；规范占位不冒充第7条测量 |
| default | AE-S4-03__20261030T034515210325Z__21fff146925b | 七点有效、完整6s；水平RMSE=.5m、wrapped yaw RMSE=.02rad、最大水平误差=.5m |

所有run在artifacts/auv-evidence/synthetic/，各自记录session；这是八种软件反例/对照，不是八次独立实物试验。默认M06=0.1350000025m、M07=0.0150000005rad，是参考/标定/杆臂/1ns映射声明界在冻结运动上界下的条件结果；不是估计器CI、装置精度、概率覆盖或现场通过阈值。reference_summary.json保存完整排除、标定与有效相邻区间，planned_samples.json保留全部分母。未知参考只撤回科学误差，不把raw结构quality PASS误解为参考有效。

首次源副本核查 `checks/reference-capture-proof__20261030T034751866304Z__a33a9c936cd7/` PASS：8run各原始/分析/报告/两图40份源码胶囊，**3080次SHA比较、errors=[]**，按自己的冻结环境核查。实际打开早期无参考图发现空面板默认时间轴未保持0–6s；未在全包测试运行中改源码，先在独立 `checks/reference-layout-preview__20261030T040149969745Z__7d3150775c93/` 验证修复，预览不是登记证据版本。

随后正式修复：F02共享完整时间窗、无参考说明移出数据区，sidecar补齐真实两组航迹各自x/y字段与误差/参考界派生单位。新增有界复用脚本只追加plot/report，不重采raw、不重算指标。最终 `artifacts/auv-evidence/checks/reference-final__20261030T040610918775Z__dda1a9d49c94/result.json` **PASS**，**80 passed / 0 failed / 0 skipped**，70.243s；连同16次plot、8次report共25条命令退出0。覆盖reference/render/ledger/overhead，含共享图像writer回归；不是第二次全包测试，不与331/42/38相加。672个raw/config/原始封口/events等受保护文件及八份既有metrics.json前后SHA完全相同，详见preservation.json。

八run当前均derived r001、F01 r003/F02 r004、reports r002；初版/失败与中断历史不删。新增2个逻辑图号AE-S4-03-F01/F02，在八场景生成16张最新PNG及相应SVG/sidecar，不能按16张图计成16个新增资产。所有图NEEDS_REVIEW，没有插入论文/答辩或自动签发实物结论。

最终来源完整性 `artifacts/auv-evidence/checks/reference-source-proof__20261030T041508449700Z__8a9ae37a21b7/result.json` **PASS**、errors=[]：40份原始/最新分析/报告/图源码胶囊、**3104次SHA比较**，53个当前Python文件AST与registry历史SHA核对通过。版本分别按自己的源环境核对，不能以当前文件冒充旧代码。实际查看最终默认两图、无参考F02、掉线F02、缺导航F01共5张完整PNG，确认ENU/m/rad、参考与估计分离、时间窗、缺口及有效点/区间、图外说明/图例可读；其余变种未逐张细审。记录 `artifacts/auv-evidence/visual_review/reference-layout__20261030T041619370921Z__de60e81b9f9b/review.json`，最终人工发布审核NOT_RUN。

当前最小离线链 **26/31（P0 18/18、P1 8/12、P2 0/1）**，逻辑F36/43、T13/16。REAL主来源1/31仍仅既有本地主机计时，非主机REAL与实物结论均0/31，P/V七项仍BLOCKED_DATA。缺专用链为AE-S5-02、AE-S6-01、AE-S6-03、AE-S6-04和P2 AE-S6-06；PCAP、原生仪器NPZ/标定、真实外部参考/3D、任意路线投影、部分科研对照、长中文/字体和目标采集生命周期仍未完成。优先缺口继续是AE-S3-02-G003、AE-S3-02-G002、AE-S3-04-G001；下一安全操作是AE-S5-02安全系统能力矩阵与匹配配对分析，不混人工/自主、不删失败运行。

最终根HEAD仍db8cce257df2c73254fa41463d5afb26e1132639，对本地origin/main ahead2/behind0（未fetch）。子模块c71ca94/4439784工作区干净；根暂存区为空。其他会话论文TeX/PDF/图像、私有材料和原计划未提交代码均保留。按执行书不暂存/commit/push，本任务源码/config与永久文档保持未提交。当前只验证本机Linux离线能力，不能声称原生macOS/Windows、目标Jetson或水域验收通过；现场许可false。目标保持active，尚有可实施软件工作。

## AE-S5-02 实际产出：能力边界与匹配安全基线（2026-10-30）

新增 `tools/auv_evidence/baseline.py`、`tests/test_baseline.py`、`run_baseline_acceptance.py`、`refresh_baseline_figures.py`、`BASELINE.md`，接入stages/pipeline/ledger/ae/checkpoint与README。core环境快照补记当前已装casadi/py_trees版本；没有安装/升级依赖，没有修改生产算法、执行许可、固件或目标电源/频率/风扇。实际复用既有切线/LOS逻辑及同一运动学plant，不实例化MPC优化器、不启动ROS/艇网。

实际源码审计发现旧extreme benchmark的MPC有调速权限、变种可用不同plant yaw gain，旧基线时延含0占位；本次没有把它们导作同条件控制创新结论。原文件及SHA、现有控制基准与实际arbiter测试源码保存在完整验收existing_source_audit/。T01为五行代码能力/责任表，含协议枚举、仲裁、guard、任务发布与未核底层；CODE事实与主记录SYN/SIM分列，原设备/固件/PID/分配位置仍未验证。

registry最终合同1.6.0、31实验/66资产保持，冻结命令/日志 `artifacts/auv-evidence/checks/baseline-freeze__20261030T044421771579Z__ac0676cde85e/`，旧SHA历史核对通过。最初目标检查 `checks/baseline-contract__20261030T043606630723Z__4b802d65ab5c/` **42 passed / 1 failed**：未知latency_kind被过强归入整试次混域，错误撤回仍有效误差/控制。修正为独立时延门槛，同时保留真正混来源/时钟拒绝；失败日志未删。随后 `checks/baseline-contract-fixed__20261030T043707209252Z__29761fb9bf29/` **46 passed**（baseline/render）。

完整九场景验收 `artifacts/auv-evidence/baseline_acceptance/baseline-offline__20261030T044530853609Z__9c2ac3e31175/acceptance.json` **PASS**，23条实际命令，含一次预期plot退出2；argv、stdout/stderr、退出码、原始保护SHA、源码/环境及XML都保存。021.stdout.log/XML为 **169 passed / 26 deselected / 0 failed / 0 skipped**，253.38s，覆盖baseline、既有stage数值单元、ledger/render/overhead/reference/offline及现有arbiter实际7项纯软件测试；26个旧stage逐一集成选择器明确未跑，不是当前整包/根仓库/ROS/实物全量重跑。上一整包331项是S4-03版本，不能冒充新S5代码也已全包重跑；与46及后文128不累加。

| 场景与来源 | 实际run | 预期与实际结果 |
|---|---|---|
| config_mismatch，SYN | AE-S5-02__20261030T044547024429Z__dc3b29527ada | 排除第二对，设计匹配2/3；剩余误差差中位数+.25m，不隐藏反向结果 |
| manual_baseline，SYN | AE-S5-02__20261030T044701358210Z__31911ded1be7 | 匹配0/3、M02–M08 null，不把人工对照算成算法性能；CODE责任表保留 |
| missing_failed_run，SYN | AE-S5-02__20261030T044817550020Z__40ebbfa8ae1c | 候选已记录无干预success仍2/3；性能覆盖2/3，尝试记录5/6，缺失不伪称观察失败 |
| unsafe_baseline，SYN | AE-S5-02__20261030T044929387158Z__4db74f63dafa | 未启用声明保护的基线全部不匹配，性能null；没有实际关闭任何保护 |
| intervened_run，SYN | AE-S5-02__20261030T045042320053Z__236a9b55476d | 干预一次不计无干预success，候选1/3，性能覆盖2/3；剩余误差差+.25m |
| duplicate_copy，SYN | AE-S5-02__20261030T045152440388Z__cff52f5b3bc3 | 4个同源副本保留，但仍6个计划尝试，候选success2/3 |
| conflicting_duplicate，SYN | AE-S5-02__20261030T045258412353Z__1b5667f451e4 | 捕获COMPLETE、quality FAIL、metrics空；T01不生成、plot预期退出2，负报告保留 |
| default，SYN | AE-S5-02__20261030T045355434163Z__14e8a8e59c19 | 三对均完整，基线3/3、候选2/3；第三失败对仍参与性能；M05=−.5m、M06≈−.05rad/s、M07=1ms |
| existing_tangent_vs_los，SIMULATION | AE-S5-02__20261030T045509994861Z__b557911af30f | 实际运行已有代码，4对/8尝试/960记录，8份12s模型终态；条件及完整覆盖均1，没有实艇任务完成结论 |

八个SYN在synthetic/、实际模型在simulation/；它们是软件场景/模型输入实现，不增加实物独立试次。模型每臂推进12s，指标预登记只用0..11.9s的120个转换前点，控制速率只用119相邻区间；完整窗口完成不是完整计划路线或水下任务成功。两方法共享同对路径、初态、流场、固定模型输入/速度目标与yaw gain8，执行先后各两次。model_input不是已标定物理推力，模型坐标SCRIPT_LOCAL_XY不自动当ENU/NED；本机真实monotonic kernel计时从属SIM数据，不提升为REAL实物。原生source stamp无设备源为null，receive是实际主机观察点。

本次实际模型的候选LOS相对切线跟随 **M05=+0.5094762589164243m、M06=+0.001019715817479186rad/s、M07=+0.09285257083333334ms**（各为同组差的中位数）。没有调参数或选窗口把结果改好，没有为艇选择方法。全部四对误差差均正，控制变化有正有负；每对如下，不能用平均量代替配对中位数：

| 模型对 | 路点距离RMSE差m | 命令速率RMS差rad/s | 本机kernel均值差ms |
|---|---:|---:|---:|
| p0 | +0.5256614721 | +0.0037950099 | +0.0807795083 |
| p1 | +0.4932910457 | +0.0023185302 | +0.1037485417 |
| p2 | +0.6126538041 | −0.0020371038 | +0.0942218083 |
| p3 | +0.4791720136 | −0.0002790985 | +0.0914833333 |

这些数据只说明当前既有方法、短时模型/输入、离散前向索引路点误差及本机kernel条件下的结果。它们不是独立导航精度、控制创新、原艇PID/MPC实物比较或Jetson实时性证明；kernel不含plant、fsync/记录、首启或ROS调度。M02/M03均1、M04=0仅表示八个声明数值窗口完成，不意味着方法效果相同或现场成功率1。

初次来源核查 `checks/baseline-initial-source-proof__20261030T045812600621Z__bec04aca1e50/` PASS：35份原始/分析/报告/图源码胶囊、2870次SHA比对，另44份冻结能力/复用源码核对，errors=[]。图像复核后新增图上完成/未记录/非成功分母，先在 `checks/baseline-outcome-preview__20261030T045316912164Z__6df46072bbde/` 隔离验证（不计登记证据）。正式修正模型执行与手算夹具的analysis/图/报告/台账来源标签，并补负counter拒绝。

最终刷新 `artifacts/auv-evidence/checks/baseline-final__20261030T050557060771Z__601f91079406/result.json` **PASS**：**128 passed / 0 failed / 0 skipped**，79.009s，范围baseline/render/ledger/overhead/reference；连同模型来源说明重分析一次、8次plot、9次report，共19条命令退出0。没有重跑正式四对捕获或重采该run的counter；测试/等价核对中的临时数值执行不增加独立试次。857个raw/config/初始最终封口/events文件及九份原metrics.json SHA未变；模型新derived的metrics SHA亦逐字节等于原版。详见preservation.json，不用“布局改动”掩盖数值差异。

全部最终报告r002；八个有效场景F01 r002，冲突场景仍无图/T；模型derived r002仅补来源说明，八个SYN derived r001，旧版保留。新增1个逻辑F01和1个T01，不能把八张变种图算成八个新增资产。T01每版是五行能力/责任审计，原固件仍未知，不用逐周期原表冒充能力矩阵。所有图NEEDS_REVIEW，未插入论文/答辩。

最终完整性 `artifacts/auv-evidence/checks/baseline-source-proof__20261030T051359245961Z__3230145c2c97/result.json` **PASS**，errors=[]：35份胶囊、**2888次SHA比较**、另44份能力/复用源码核对、57个Python AST及registry历史SHA检查。按各版自身冻结环境核查，不用当前源码覆盖旧证据。实际打开最终默认、模型、缺失败记录、人工和参数不匹配五张完整PNG，检查签名差、未记录/失败分母、拒绝面板、局部时间与单位、SYN/SIM界限；默认完成标签与已查看预览对应像素完全相同，SVG包含完整文字。记录 `artifacts/auv-evidence/visual_review/baseline-layout__20261030T051820929694Z__30b528b5acd9/review.json`；其余变种未逐张细审，最终人工发布审核NOT_RUN。

本轮末尾发现其他会话新增original_photo/与software/下五张JPEG，文件名涉及原艇、通信/C#及PVS/HoloOcean；本轮仅验证解码/尺寸和读取前后SHA，没有作内容或来源真伪认证。source_kind=UNVERIFIED、NOT_IMPORTED，没有依文件名/EXIF推断session或真实验收，也没有改文件。库存 `artifacts/auv-evidence/inventory/parallel-thesis-media__20261030T051953229042Z__5dd228086dbc/inventory.json`。照片可用性不代替运行/来源/许可见证，P/V七项仍保留数据缺口。

当前最小离线链 **27/31（P0 18/18、P1 9/12、P2 0/1）**，逻辑F37/43、T14/16；主REAL来源1/31仅既有主机计时，非主机REAL和实物结论均0/31。剩余专用链AE-S6-01、AE-S6-03、AE-S6-04及P2 AE-S6-06；PCAP、原生仪器NPZ/标定、真实参考/3D、部分科研表/对照、任意路线投影、字体与目标采集生命周期仍有缺项。优先G003源失鲜部署保护链、G002独立真实反馈/时钟、S3-04-G001 Jetson HANDOFF；下一安全P1为AE-S6-01受控磁采集/标定及按独立会话留出。

根HEAD仍db8cce257df2c73254fa41463d5afb26e1132639，对本地origin/main ahead2/behind0（未fetch），两个子模块c71ca94/4439784干净、根暂存区为空。其他会话论文TeX/PDF及新增照片、私有草稿都保留；本任务按执行书不暂存/commit/push，源码/config和两份永久文档继续未提交。仅当前Linux离线验证，原生macOS/Windows、ROS/Jetson/PC104/STM32/水域仍NOT_RUN/HANDOFF，现场许可false。目标继续active，未把27个最小离线链当作全执行书完成。

追加既有方法等价核对：`artifacts/auv-evidence/checks/baseline-legacy-equivalence__20261030T052429784630Z__eb3a819a4478/result.json` PASS。在当前源文件SHA与原run一致后，按同路径/初态/流场/周期直接调用旧run_pid_yaw_only/run_pid_los，八条120×6状态轨迹、命令和输入数组与已封存记录逐项完全相同，最大状态差0；不采纳旧函数0ms占位，不新建run或时延测量。它证明适配忠实复用既有数值方法，不证明设备模型真实性。文档复核删去了一处未核路线长度，并澄清正式捕获与测试重算、文件名与媒体来源的区别；修订前文档按上一检查点SHA保留在 `checks/baseline-document-review__20261030T052541757218Z__de0d914c8577/`，没有改任何原始数据。

## AE-S6-01 实际产出：训练隔离、矢量反例与完整留出分母（2026-10-30）

新增 `tools/auv_evidence/magnetic_calibration.py`（fixture/prepare/analyze/render/freeze_sources）、`tests/test_magnetic_calibration.py`、`run_magnetic_acceptance.py`、`refresh_magnetic_figures.py` 与 `MAGNETIC_CALIBRATION.md`，接入stages/pipeline/ledger、registry 1.7.0和检查点。未修改供应ADC子模块、控制链或论文/PPT。源码审计复用五个固定文件，详见PLAN新合同与每run的raw/reused_sources/及raw/source_contract.json。

正式九场景验收：`artifacts/auv-evidence/magnetic_acceptance/magnetic-offline__20261030T061329022402Z__d7eb26508957/acceptance.json` **PASS**，25条命令（含两次预期plot退出2）；**167 passed / 0 failed**，另27个stage集成参数化用例未选，S6-01另有独立集成与九场景CLI验证，不称全包重跑。stdout/stderr/完整argv/退出码/XML及当时源码版本同目录保留，初查32项记录在development/magnetic，不与最终重复项相加。

| 场景 | 实际run | 关键结果 |
|---|---|---|
| default | `AE-S6-01__20261030T062205206807Z__98febabf1309` | 912点；M03约1.7443e-5 µT，M04约1.8266e-5 µT，M05约3.1288e-5 µT；M06/M07/M09=1；不是实测精度 |
| unknown_scale | `AE-S6-01__20261030T061340919389Z__d6b5a747e6e0` | 原计数/V保留；无µT拟合/参考误差，M06/M09=0 |
| axis_reversed | `AE-S6-01__20261030T061451251514Z__9ac1639f5030` | 训练/留出模长残差仍约1.7e-5/1.8e-5 µT，但M05=57.7392333711 µT、M07=0；保留反例 |
| wrong_version | `AE-S6-01__20261030T061557767957Z__0c33f663a960` | 错仪器标定版本拒绝µT拟合，原记录保留 |
| point_random_split | `AE-S6-01__20261030T061705553847Z__5a6db973a638` | quality FAIL，无metrics/profile；plot退出2，无图 |
| session_alias | `AE-S6-01__20261030T061749828374Z__c2ad055071cf` | quality FAIL，无metrics/profile；plot退出2，无图 |
| missing_holdout | `AE-S6-01__20261030T061832457916Z__0c093b36a371` | 记录784/912；参考528/656；M09=2/3；M07=1仅条件分母，不能当3/3 |
| saturated_samples | `AE-S6-01__20261030T061940361448Z__e99424b8b3c5` | 轨码2/912；参考655/656；训练1点/留出1点保留且排除，M09=2/3 |
| no_reference | `AE-S6-01__20261030T062051226100Z__7bf07b384fff` | 仅训练拟合有效；M04/M05/M07 null，M06/M09=0 |

默认session `AES__20261030T062205206884Z__c8f7863c83a3`；raw入口 `artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309/raw/records.jsonl`，完整raw哈希见同run manifest.final.yaml，不把摘要当全部原始包。五个数值采集含训练256点、留出656点/3会话；独立物理试次0。训练系数仅由TRAIN和声明50 µT产生，不消费留出或夹具真系数。改变留出和真系数不改变训练hash/矩阵/ID的回归已执行；反号证明低模长残差不能确立矢量符号。

最终图像修正：`artifacts/auv-evidence/checks/magnetic-final__20261030T063206062033Z__ec6448d4845c/result.json` **PASS**；**39 passed / 0 failed**，24条命令。空面板原有默认1秒坐标改为训练0–0.0635 s、留出0–0.1995 s的冻结计划范围，隐藏无观测Y刻度，非负矢量误差坐标从0开始。复用旧normalized，不重新拟合；`preservation.json`核对 **909** 个raw/config/初始最终manifest/events及9份原metrics字节不变。七个有效场景各两图新r003/r004，全部九个报告新r002，旧版保留；两泄漏场景仍无图。

来源完整性最终检查：`artifacts/auv-evidence/checks/magnetic-source-proof__20261030T064332987863Z__a53eb45cf73a/result.json` **PASS**，64份原始/分析/图/报告源码胶囊、5591次SHA核对、另45份复用供应代码核对、61个Python AST，errors=[]；各版按自身冻结hash核查，未用新源码覆盖旧版。初次41胶囊/3567次核对的检查保留。

F01/F02新增2个逻辑图，不把14张变种当14个新增资产；S6-01没有登记T资产，表覆盖仍14/16。M08总标定/模型不确定度全部null；默认ADC量化分量约5.71e-5 µT仅原生计数行适用，缺计数不估，库health不作设备放行。所有profile NOT_SELECTED，所有图NEEDS_REVIEW，最终人工发布审核NOT_RUN；未写入论文或答辩。实际PNG复核记录见visual_review/magnetic-layout目录对应review.json。

五张最终完整PNG实际查看与SHA索引：`artifacts/auv-evidence/visual_review/magnetic-layout__20261030T064538214684Z__816837cc48a1/review.json`；默认F01/F02、反号F02、缺会话F02、未知比例F02。其余变种未逐张细审，NEEDS_REVIEW保留。

原生数据准备审计：`artifacts/auv-evidence/checks/magnetic-native-source-audit__20261030T062111958981Z__4c4326750b4d/audit.json`冻结生产recorder/storage/pipeline及旧分析器，确认电压重采样、原计数/原fs/源时钟缺失和默认灵敏度风险。限定ADC目录与.auv_data、跟随符号链接的文件清单扫描未发现NPZ候选；不作全机器无数据声明。没有伪造原计数/时钟或把历史标定文件升级为本次实测。严格NPZ适配仍NOT_IMPLEMENTED；这不是整个S6-01科研验收完成。

当前最小离线链 **28/31（P0 18/18、P1 10/12、P2 0/1）**，逻辑F39/43、T14/16；主REAL1/31仍仅既有主机计时，非主机REAL与实物结论0/31，七个P/V仍BLOCKED_DATA。剩余专用链AE-S6-03、AE-S6-04和P2 AE-S6-06；其余原生适配/科研/目标缺项继续保留。优先仍为AE-S3-02-G003源失鲜部署保护链、G002真实独立反馈/时钟、AE-S3-04-G001 Jetson HANDOFF；下一安全软件动作先补原生仪器严格只读适配，随后接S6-03同次数据链，不能用合成曲线关闭实物缺口。

仓库HEAD db8cce2，对本地origin/main ahead2/behind0（未fetch）；两个子模块c71ca94/4439784未改。其他会话的论文、图像、草稿及本地私有内容保留，按执行书不stage/commit/push。仅Linux离线执行，无设备连接/动作、固件/电源/风扇修改；现场许可false。目标保持active，不将28条最小链当整个执行书完成。


## AE-C02 / AE-S6-01 原生 NPZ 实际产出（2026-10-30）

已实现严格只读ADC NPZ检查/导入及既有磁链回放；上一节“严格NPZ适配NOT_IMPLEMENTED”为实现前历史状态。新增instrument_npz.py、npz_fixture.py、test_instrument_npz.py、run_npz_acceptance.py、refresh_npz_figures.py、INSTRUMENT_NPZ.md，接入ae/pipeline/ledger/core.verify/write_checkpoint；命令、字段、单位、身份/时间与补采合同详见PLAN及工具文档。未安装新依赖、未改ADC子模块/控制链/论文/PPT。

正式验收：`artifacts/auv-evidence/npz_acceptance/npz-offline__20261030T073014602258Z__9e87b9effd9f/acceptance.json` **PASS**；51条CLI/测试/审计命令（含预期拒绝），**155 passed / 0 failed**，382.40s。范围是NPZ/magnetic/CSV/offline/ledger/render/contract_edges，非全包重跑；完整argv/stdout/stderr/XML/每版源码保留。全部SYNTHETIC / REPLAY，session=`AES__SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42`，原run声明=`SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42`，独立物理试次0。

| 场景 | 实际run/拒绝 | 结果边界 |
|---|---|---|
| recorder | `AE-S6-01__20261030T073027463250Z__f7409fd0813a` | 实际调用生产Recorder，缺原计数/源Ns/独立参考；M03约1.7443e-5µT，M02/M05/M08 null，M06/M09=0；旧header标定未重复施加 |
| storage | `AE-S6-01__20261030T073136571843Z__aeafd8e6f81b` | 实际调用生产DataStorage纯写入函数；原fs/计数/源Ns未知，显式profile尺度；M03同上、M02/M05/M08 null |
| unknown_scale | `AE-S6-01__20261030T073243952121Z__30206b2cd6b3` | 原件/V保留，M03/M05 null；无默认µT尺度 |
| clock_mismatch | `AE-S6-01__20261030T073352502720Z__feb788dc90bf` | 原计数/原Ns保留、TRAIN拟合可用；参考时钟不一致，M05 null、M06/M09=0 |
| no_reference | `AE-S6-01__20261030T073501495670Z__cbb6a6eaf3b5` | 仅训练拟合，M05 null、M06/M09=0 |
| missing_acquisition | `AE-S6-01__20261030T073612489176Z__1acdc291055b` | 784/912点；参考528/656，M09=2/3，完整计划五采集保留 |
| nonfinite_voltage | `AE-S6-01__20261030T073724795972Z__cfad17146d54` | 库存PARTIAL、quality FAIL、metrics={}，不产出profile/图；FAIL报告保留 |
| duplicate_content | `REJECTED_BEFORE_RUN` | 相同电压内容改头/改名不能成为新独立采集，分配run前拒绝 |
| canonical_alias | `REJECTED_BEFORE_RUN` | canonical身份别名泄漏，分配run前拒绝 |
| object_array | `REJECTED_BEFORE_RUN` | inspect冻结原件并FAIL，pickle不执行；分配run前拒绝 |
| wrong_sensitivity | `REJECTED_BEFORE_RUN` | NPZ头与显式尺度冲突，无默认回退；分配run前拒绝 |
| extended | `AE-S6-01__20261030T075304133501Z__9c81aa24d25e` | 912点，精确首Ns=1800000000000000001；M03约1.7443e-5µT、M05约3.1288e-5µT、M09=1；仅合成数值一致性 |

失败与恢复没有抹除：初次驱动在nonfinite_voltage的预期plot退出2后，对空stdout调用json.loads而退出1；实际数据分析已正确FAIL。这是验收驱动错误，不能报告“所有尝试均PASS”。旧驱动/日志/命令封口保存于同验收目录 attempts/initial-driver-failure/；修复后以 --resume 继续同一未封口任务，attempts/resume__20261030T075234242517Z__4561b37653d0/保存修正版源码/环境。原输入、已完成run/分析直接复用，未重采/重导旧raw。最终51命令的完整套件PASS与该失败尝试分别保留。

最终定向回归与仅图/报告追加：`artifacts/auv-evidence/checks/npz-final__20261030T081935391921Z__8c9f1b4ff028/result.json` **PASS**，**104 passed / 0 failed**，16条命令。新增来源身份/参考clock借用拒绝及缺计数面板label包围盒测试；范围NPZ/magnetic/CSV/render/ledger，与155项不叠加。七个有效run F01新r003，原F02r002保留；八个报告新r002，坏电压仍无图。复用normalized，不重导原件/重拟合；**1004**个raw/config/manifests/events/原metrics字节核对不变，preservation.json逐项保留。

来源完整性：`artifacts/auv-evidence/checks/npz-source-proof__20261030T083215062065Z__cd44d94b539f/result.json` **PASS**，**56**份各版本源码胶囊、**5168**次源码SHA、**48**份供应源码、**124**份冻结原件、**675**条验收/最终/失败尝试封口核对、**66**个Python AST；errors=[]。旧版按自身归档核对，未要求与最新源码相同。原件的哈希证明字节完整性，不证明物理独立性/真实性。

首次来源审计 `checks/npz-source-proof__20261030T082858202847Z__572e474bd5dc/result.json` 为FAIL：检查脚本把initial-driver-failure的3条相对验收根路径再拼接到子目录，形成重复路径；不是原件哈希不匹配。修正检查脚本的显式base后执行上列新审计PASS，首次FAIL和当时脚本/结果保留，未改原件或旧seal。

最终PNG实际查看及精确路径/SHA：`artifacts/auv-evidence/visual_review/npz-layout__20261030T082933932350Z__761f20e76365/review.json`。Recorder缺计数、extended原Ns/计数/留出、clock不符和缺采集等代表图已打开复核；其他变种不冒充逐张审查，NEEDS_REVIEW/最终人工发布审核NOT_RUN保持。所有M08总不确定度null；缺原计数不估ADC量化分量，所有profile NOT_SELECTED，现场许可false。


当前最小链仍28/31（P0 18/18、P1 10/12、P2 0/1），逻辑F39/43、T14/16；NPZ变种不重复增加资产/科研/真实覆盖。REAL主来源1/31仍仅既有本地主机计时，非主机REAL和实物结论0/31，七个P/V仍BLOCKED_DATA。真实ADC原件、尺度/频响/方向/温度/参考标定、跨时钟映射、更多格式/大文件分片、PCAP、3D外部参考和目标采集生命周期等保留NOT_RUN/缺口。下一可安全实施P1：AE-S6-03同次有限路线、AE-S6-04退化/重捕；AE-S6-06 P2保留。G003源失鲜实际部署链、G002真实独立反馈/clock、AE-S3-04-G001 Jetson HANDOFF仍优先，不因离线回放关闭。

本次仅Linux x86_64离线执行，不能签发macOS/Windows原生GUI/打包或Jetson/实艇验收。HEAD db8cce2、本地origin/main ahead2/behind0（未fetch），两个子模块未改。其他会话论文、图像、新硬件照片与私有草稿保留；没有将其自动当来源证据，按执行书不stage/commit/push。目标仍有可做的软件缺项，未完成声明。

## AE-S6-03 实际产出：同次有限路线与分层记录反例（2026-11-03）

上一个目标回合判为PROGRESS：用户追加的桌面辅助验证、可移植入口和Beamer修正实际落盘，但AE-S6-03尚未写入永久收口记录。本轮恢复证据主任务时HEAD为ae34d5aaed31b40040e2f5e2e5570c317d0c733e，对本地origin/main ahead6/behind0，未fetch；辅助子任务与治理会话提交不包含本证据包源码。三份根文档按全字节/逐行读取并记录SHA及章节数，回执为development/inspection-route/resume-read-receipt-20261103T1518.json；随后新增本节。论文/架构drawio/PDF/PNG等其他会话修改保留，不导入为本轮实物证据；子模块c71ca94/4439784未改。早先根vboxsf readdir曾报EPROTO；本轮直接枚举恢复可读（66项）且git status可列未跟踪项，未修改mount。本任务不清理他人未提交内容，不宣称全工作区干净；源码/正式交付、再生成证据和私有材料分别保留。

环境恢复：当前shell无python入口，旧conda py310已变为numpy2.2.6且缺Pillow/pytest/mcap。新建 `/home/zmem063/.cache/auv-evidence/venv310-20261103`，固定numpy1.24.4/scipy1.15.3/matplotlib3.10.9/pytest7.4.3/PyYAML6.0.3/Pillow9.5.0及MCAP/rosbags/lz4/py_trees，最初漏装CasADi导致原全包三项失败，随后在同一venv补casadi3.7.2；pip check通过，完整pip freeze/安装日志在development/inspection-route，恢复验收另存安装日志。仅该venv的sitecustomize按明确文件名查找共享根模块，避开EPROTO枚举；其他目录正常导入，实际源码仍来自原仓库，没有修改共享conda、系统Python或mount。每个新run冻结该兼容文件和SHA，preflight另存故障/环境/三文档哈希和Git快照。

新增inspection_route.py、test_inspection_route.py、run_inspection_acceptance.py、INSPECTION_ROUTE.md，接入stages/pipeline/ledger/checkpoint和registry1.8.0；检查点额外保留并核对原FAIL的SHA/493通过3失败，与恢复48项和最终45项分列，实际执行及读回另存；README补充完整回归所需CasADi，HANDOFF更正已实现CSV/NPZ/平面参考的旧描述，并补同次巡检的实际字段/clock/反馈缺项；前版字节保留history/registry-4dd0011fe6811815ed0392691f6529130108e1b2198b282c81e567da40b2d9c0.json。每run冻结五份现行供应代码，实际执行检测/状态/修正；完整v2感知、真实PC104/STM32/运动和水域巡检没有执行。共9份现有源码（5份供应组件、2个ROS节点和2份历史工具）已审计；后4份只读审计，未启动节点或复用旧70m数值作本次结果。

原正式验收 `artifacts/auv-evidence/inspection_acceptance/inspection-offline__20261103T142917650398Z__0b1d66d001e6/acceptance.json` 保持 **FAIL**：24条命令，前23条含十场景链均满足预期，最后原全包 **493 passed / 3 failed / 0 skipped**（共496项，954.80s），三项均为test_baseline.py导入CasADi失败。此目录/pytest XML/原源码/FAIL封口未覆盖，不写成496或498项全量PASS。

环境恢复验收 `artifacts/auv-evidence/inspection_acceptance/inspection-recovery__20261103T151246392347Z__2f8760e6b376/acceptance.json` **PASS**：3条命令、**48 passed / 0 failed / 0 skipped**，范围为整个test_baseline.py、pip check、原十个run/原FAIL seal与断言复核、项目审计。复用旧run/raw/派生指标，不重新采样、重导或重分析；这不是成功的全包重跑。所有run仍SYNTHETIC/DIRECT，canonical_input_id相同，独立物理试次0。完整argv/退出码/stdout/stderr/XML和各版源码分别归档。

| 场景 | 实际run | 关键结果与分母 |
|---|---|---|
| mixed_session | `AE-S6-03__20261103T142924545618Z__beb8e60bfb1d` | quality FAIL，metrics={}；预期plot退出2、无图；FAIL报告保留 |
| missing_pc104 | `AE-S6-03__20261103T142947541019Z__9db95310e40a` | PC104及下游资格撤回，仍960层记录/96核心计划分母；M07=0 |
| preset_route | `AE-S6-03__20261103T143024588781Z__8655984d3e28` | 预设路线不成为观测驱动证据；M05/M07=0，保留轨迹/负结果 |
| unverified_clock | `AE-S6-03__20261103T143101114267Z__e44a6ef74bb6` | motion域未映射，M04/M03 null，M07=0；不直接减跨clock时间 |
| no_reference | `AE-S6-03__20261103T143139311221Z__a2e2dd4ac81c` | 层记录覆盖1、M05=1；M04/M06 null、M07=0，未拿估计线当独立目标 |
| missing_core_sample | `AE-S6-03__20261103T143217283017Z__00efd3e53dae` | 119/120；M08=952/960，M05=94/96（后一tick不跨缺口验算），M04 null，M07=0 |
| human_intervention | `AE-S6-03__20261103T143256917239Z__08e0c58e1b11` | 1个标记干预样本，保持样本/指标，M07=0；不是独立事件统计 |
| wrong_parent | `AE-S6-03__20261103T143335985715Z__d9025290d2fe` | 父请求不对应，相关层及下游撤回，M07=0 |
| altered_motion | `AE-S6-03__20261103T143415471461Z__1f2c752bbed2` | 位置与payload/模型位移不一致，原值保留，M07=0 |
| default | `AE-S6-03__20261103T143455897650Z__7299da37f2b6` | 120/120；核心96/96；M04=0.07739269502516286m（合成目标）；占格20/20；M07数值trace=1，M11物理null |

default为120个0.2s计划tick、24s有限直线；阶段采样M01=1.8s、M02≈0.2s、M03=0s仅同模型tick开始，不能当通信/执行器响应精度。M04对固定96核心点计算，独立手算分段饱和+0.84递推核对；没有仅保留低误差片段。M07仅数值记录合同/模型终态，未升级C01为物理闭环证明，M11全部null，所有现场许可false。

首次定向单元检查35 passed/1 failed保留在development/inspection-route/initial-pytest.log/xml：测试对零横偏preset路线期望全20格，实际上前两格在SEARCH阶段经过，因此Track采样占格18/20=0.9；修正测试期望，未改分析窗口/公式/门槛。正式全包在此期望修正后执行，仍留下另述的CasADi三项环境失败；不能称所有历史尝试均PASS。

实际打开初版缺PC104的F01发现：没有合资格运动时，目标估计舍入差被自动纵轴放大至1e-17m；显示缺陷，不是M04数值或实际精度。后续仅显示修正为冻结corridor/初始条件/可用值的米尺度，缺motion明确标原因且不借未关联motion坐标放估计；无参考F02隐藏虚构Y刻度，新增F01显示场景/物理试次0。原图保留，不覆盖raw/拟合/指标。

最终定向回归/追加图报告：`artifacts/auv-evidence/checks/inspection-final__20261103T151537007251Z__e8c8992aef88/result.json` **PASS**，**45 passed / 0 failed / 0 skipped**，21条命令，**1120**个raw/config/manifests/events/原metrics字节不变。九个有效场景F01新r003；仅no_reference的F02新r004，其余F02r002保留；十个报告新r002，混session仍无图。未重采/重导/重分析。原全包失败、恢复模块和最终定向检查分开，不相加。

来源核对：`artifacts/auv-evidence/checks/inspection-source-proof__20261103T152230848803Z__ac0f5bed84a2/result.json` **PASS**；71份各版本源码胶囊、6887次源码SHA、50份供应代码、10份兼容帮助文件、442条封口及1120个保护文件核对；69个Python AST，errors=[]。来源SHA证明字节一致，不签发物理真实性。

最终实际PNG查看及逐图SHA：`artifacts/auv-evidence/visual_review/inspection-layout__20261103T152232088960Z__0f0c3a72406f/review.json`。代表图之外的变种不冒充逐张审查；全部NEEDS_REVIEW，最终人工发布审核NOT_RUN；没有写入论文/PPT，V01缺真实原视频。


当前最小离线链 **29/31（P0 18/18、P1 11/12、P2 0/1）**，逻辑F41/43、T14/16；七个P/V仍BLOCKED_DATA。REAL主来源1/31仍仅先前主机计时，非主机REAL/实物结论0/31。尚缺专用P1 AE-S6-04和P2 AE-S6-06；既有卡的真实原件、PCAP、真实参考/3D、模型/标定、任意路线投影、科研表、字体及目标采集生命周期仍未全部收口。G003源失鲜部署保护、G002真实独立反馈/clock、AE-S3-04-G001 Jetson HANDOFF继续优先。下一安全软件动作先实现AE-S6-04的标注退化窗口/无源假峰/重捕分母；已完成5份既有v2源码只读冻结审计，证据为checks/degradation-source-audit__20261103T151906529285Z__7c7f1fc1044d/audit.json，未建立该卡run/recipe，不增加覆盖计数；不关闭实艇保护，不因本次29条夹具链宣告目标完成。

本轮无actuation/真实故障注入、设备/执行许可改变、固件、PC104重启、BMS、Jetson电源/频率/风扇操作。本证据包源码/配置依执行书保留未提交；本次证据续接没有stage/commit/push，也不重置/覆盖其他会话改动。此前用户追加的桌面辅助任务提交ae34d5a不含本证据包，不把该提交误写为证据链已交付。仅当前Linux x86_64离线测试，macOS/Windows原生GUI/打包与真实设备NOT_RUN。

## AE-S6-04 实际产出：完整纯v2 API退化与重捕（2026-11-05）

续接分类为PROGRESS：AE-S6-04已有十二场景原始记录、分析、首版图与显示修正；全包中断未计通过。此前AE-S6-03恢复、图/报告追加、来源核对、双永久文档和检查点读回均有独立证据。本次继续剩余P1，未把目标缩为已覆盖项。11月5日续接已核对前次进程终止并修复公共元数据，当前HEAD仍为ae34d5aaed31b40040e2f5e2e5570c317d0c733e，对本地origin/main ahead6/behind0，未fetch；两子模块c71ca94/4439784无改动。三份根入口全字节/逐行读取及SHA/环境/范围回执位于development/degradation/preflight__20261103T152759526358Z__3c82963a696c。原论文、架构图、治理与其他未跟踪研究源码/私有资料保留，本证据包继续依执行书不stage/commit/push。

新增degradation.py、tests/test_degradation.py、run_degradation_acceptance.py、DEGRADATION.md，接入stages/pipeline/ledger/registry1.9.0。直接执行完整原有AuvMagTrackingPipelineV2.step_with_guidance，不再仅用孤立检测/状态组件。固定原dataclass测试profile、382个脚本导航/磁输入tick；算法完全不消费独立源/目标适用性标签。完整输入与tracking/guidance输出、模式/资格/原生理由、来源/参数/供应源码冻结，非有限原生数用显式repr保留，不造零。没有运行ROS、实际通信、执行器或闭环运动；导航含位置重置，不能解释成真实可行航迹。

沿用隔离venv310-20261103与既有依赖，无新增全局安装。venv的导入兼容帮助文件当前字节另存development/degradation/execution-helper-observation（已在S603冻结过，当前记录不是逐run启动捕获）；未改挂载/生产配置。先前5份源码审计是本次复用依据，RobustnessSupervisor的toy corridor/锁存边界没有被扩成通用恢复策略，也没有关闭该保护。此次实际执行的是原完整v2 API及其检查；供应包的无关__init__跳过，实际执行依赖清单另记executed_sources。

原正式验收 `artifacts/auv-evidence/degradation_acceptance/degradation-offline__20261103T154440780305Z__a87d7a7a35e7/acceptance.json` 为 **INTERRUPTED**：12场景和27条已返回CLI命令均满足预期，之后driver工具会话48545以143退出，原pytest PID42401确认消失；没有XML/最终计数，不能推断通过数或测试FAIL数，终止原因未建立。原源码/断言/日志全部保留并补封口。没有重建12个raw。

第二次验收 `artifacts/auv-evidence/degradation_acceptance/degradation-recovery__20261103T160353661954Z__15266bfcec24/acceptance.json` 同为 **INTERRUPTED**：driver45966及pytest46066已确认消失，流式日志保留到约54%以后，没有XML/最终计数。原job.json保留RUNNING历史启动值，terminal-observation.json明确其已失效；另存acceptance后，旧driver试图覆盖exclusive-create的job.json产生FileExistsError，修复后的driver以独立job.terminal.json写终态。SIGTERM原因仍NOT_ESTABLISHED。两次中断均不冒充完整FAIL或通过计数。

单独最小复现 development/degradation/direct-recipe-failure.log/xml 为1 failed（4.40s）：stages.fixtures→stages.analyze直接调用缺session_id；CLI会补齐，所以十二场景未暴露该接口缺陷。现仅修复fixture生产session_id/source_kind及bind_session同时绑定两种会话键，严格issues校验完全不放宽；移除测试夹具人工补字段，直接验证生产端。原raw/config/算法输出与指标复用，不重新采集。恢复验收先跑该失败单例，再跑完整包；次数分别记录，不累计。

独立恢复验收 `artifacts/auv-evidence/degradation_acceptance/degradation-metadata-recovery__20261105T081549770543Z__997f57d009b0/acceptance.json` **PASS**：4条命令（pip check、原失败单例、完整当前证据包pytest、项目审计），复核并复用原12个run/原中断seal，完整 `tools/auv_evidence/tests` **529 passed / 0 failed**，已包含最终布尔轴/输入质量面板测试。这不是根仓库/ROS/设备全量。使用单独受控后台进程，命令启动和stdout/stderr直接落盘，避免原capture_output在外部终止时丢失未返回输出；启动PID/状态/日志均保留。没有对仍活着的任务重启。

本轮跨本地2026-11-03至11-05，run使用UTC日期。原始时间戳不回填；所有物理试次0，M07始终null。

| 场景 | 实际run | 关键结果 |
|---|---|---|
| source_absent | `AE-S6-04__20261103T154454260459Z__c266f0650546` | 已知目标源缺席：M01/M02=0；未初始获取/恢复条件不足，恢复指标null |
| false_peak | `AE-S6-04__20261103T154539774501Z__90bc2651523e` | 目标缺席时磁异常检测39/40，几何接受40/40；不能把几何当目标身份 |
| multiple_sources | `AE-S6-04__20261103T154624238106Z__62a35841dfa9` | 原确认/重捕过程中未获得横向跟踪资格，M02=0；保持原生模式/原因 |
| low_quality | `AE-S6-04__20261103T154709260474Z__f6ddd9f01ec4` | 导航sigma10m超冻结2m门槛：退化20/20 hold/零制导；恢复32.8s |
| short_loss | `AE-S6-04__20261103T154753904793Z__96904c13196a` | 2s源消失时10/10缓存几何接受；没有退化期撤回，不能算成功重捕 |
| background_change | `AE-S6-04__20261103T154840716509Z__640dab223dd8` | 退化20/20几何继续接受；不把后续周期刷新当异常恢复 |
| unknown_labels | `AE-S6-04__20261103T154926873691Z__f65eb5383129` | 输入/原生输出与default相同；错误率/恢复不可评价，标签覆盖0/40 |
| labels_from_estimate | `AE-S6-04__20261103T155012907100Z__e7c6200deb3b` | 执行后由算法输出派生标签，明确不独立；错误率/恢复null，标签覆盖0/40 |
| missing_recovery_sample | `AE-S6-04__20261103T155059065802Z__b3ab1e420da1` | 381/382记录；恢复164/165，M04/M05 null，完整分母保留 |
| mixed_session | `AE-S6-04__20261103T155144792539Z__0043c08bdcef` | quality FAIL、metrics={}，预期拒绝图，T01不生成；FAIL报告保留 |
| no_recovery | `AE-S6-04__20261103T155219324189Z__739de4917a65` | 退化输入延续，未声明恢复成功；恢复null，几何接受7/30，后窗零制导 |
| default | `AE-S6-04__20261103T155304267444Z__56d3aed14bc9` | 退化窗20点，缓存几何接受7/20；hold/零制导13/20；完整165点恢复后M04=32.8s、M05=1/1，仅软件API |

字段、固定五窗/40评估点、M01–M09全部分母和排除条件已完整写入PLAN及DEGRADATION.md；T01为五窗任务结果，包含未记录/未知/负结果，不用逐样本通用表冒充。标签未知或算法派生不算错误率；缺评估点保留完整分母、撤回精确比例并列已观察上下界。没有在退化期观察到撤回就不能填重捕成功，恢复窗口缺一条记录也不挑成功片段计时。M01描述目标缺席时的磁异常检测，不把本算法改称命名目标身份分类器。M02的负结果相对声明场景适用性，不能直接断言实艇安全保护失效。

实现期一次分析探测报TypeError: metric() got multiple values for argument denominator；保留development/degradation/initial-probe-analysis-failure.json（正式raw run分配前）。移除冗余关键词，完整计划分母仍按位置参数传入，未改窗口/公式改善结果。初轮27项通过，日志/XML在development/degradation/initial-pytest；之后加强T01五窗/382点及退化7点CSV断言，由正式全包再验。

实际打开初版假峰图后发现已知全false布尔标签使用自动小数刻度，且原输入年龄/导航sigma虽已保存但未显示。原验收确认终止后仅改显示：布尔轴固定0/1；增原API输入年龄(s)与导航sigma(m)独立单位轴及冻结profile预算，保留未知标签空刻度、缺记录断线和物理反馈空缺。原图r001保留，新r002，不重导、不重新执行算法或重算原指标。

最终追加图报告 `artifacts/auv-evidence/checks/degradation-final__20261105T084117083937Z__ade84f4cb9cc/result.json` **PASS**：23条CLI命令；1608个raw/config/manifests/events/原metrics字节不变。十一张有效F01追加r002，十二份报告追加r002；混session仍无图/表。显示修正、夹具公共元数据修复及其测试已进入恢复后的完整529项，不额外重复运行相同测试、不重复累计。AST核对表明degradation.py相对原十二场景版本只改render、fixture与bind_session：显示与公共会话/来源元数据生产修复；summarize/analyze/严格issues和原供应算法未改，原输入/算法输出/指标字节不变。

追加图外层工具会话6634的最终退出码为143，原因NOT_ESTABLISHED，记录在development/degradation/final-wrapper-terminal.json。它与result.json的聚合检查exit_code=0分开：23条CLI均已有实际返回0，保护/渲染/产物result与完整checksums已写出；随后独立来源proof再次复核这些封口/原始保护和各版本源码。这里只称产物检查通过，不主张驱动OS进程退出0，不重做raw或掩盖工具退出143。

来源审计 `artifacts/auv-evidence/checks/degradation-source-proof__20261105T084944439864Z__f3290cbbab9e/result.json` **PASS**：74份当版源码胶囊、7474次源码SHA、288份冻结供应源码、180条实际执行依赖绑定、587条封口、72个Python AST；errors=[]。来源SHA仅证明字节完整性，不证明标签物理真实性或独立现场采样。

实际最终PNG查看及SHA见 `artifacts/auv-evidence/visual_review/degradation-layout__20261105T084934672653Z__65c91c00e200/review.json`；只声明列出的代表原图已打开，其他变种不冒充逐张审查；全部NEEDS_REVIEW，最终人工发布审核NOT_RUN。


当前最小离线链30/31（P0 18/18、P1 12/12、P2 0/1），逻辑F42/43、T15/16；7个P/V仍BLOCKED_DATA。此覆盖仅是软件最小链，不表示每张原计划卡的全部科研指标/对照、真实接口和实物条件都满足。REAL主来源1/31仍只含原本地主机计时，非主机REAL与实物结论0/31；不把12个场景当独立物理重复。

剩余专用卡AE-S6-06；PCAP、真实采集profile/标定/clock、真实外部参考/3D、任意路线、部分科研表/字体与目标采集生命周期继续缺项。下一安全软件动作是AE-S6-06配对/留出归因入口或AE-C02严格原帧PCAP适配，不能关闭保护获取好对照。优先仍G003源时刻的实际部署传播、G002独立动作/运动反馈和clock、AE-S3-04-G001 Jetson HANDOFF。直接API按magnetic.time_s拒绝旧数据，不证明ROS回调保留了原采样时间；本轮不修生产许可策略。

AE-S6-06下一卡的9份既有方法/对照源码只读审计与封口位于checks/attribution-source-audit__20261105T081959080199Z__8c8df263983f/audit.json。可复用既有常数比例与仿射宽度标定，保留模型/有效域与模拟来源门；发现vendor仅检查scan_id、尚未覆盖原采集内容别名。后续需canonical身份、内容去重及独立TEST，不能把用于接受的方法HOLDOUT再次当最终独立验证。该审计未新增run/recipe，不增加覆盖。

全程只在Linux x86_64离线执行，无设备/执行许可/固件/BMS/Jetson电源频率风扇操作，不修改论文/PPT或其他会话资料，不自动提交/推送。目标保持active，未把最小链覆盖宣布为整个执行书完成。

检查点补充记录器在全包终止后增加additional_interrupted_acceptances的SHA/终态检查，分别列出两次无XML中断；这是仅报告归档的变更，以实际write_checkpoint执行及独立读回（含归档PLAN/OUTPUT字节）验证。完整pytest的版本以其环境/源码胶囊为准，不把后续归档小改冒称经过同一全包重跑。

## AE-S6-06 实际产出：已有宽度方法配对与最终TEST（2026-11-05）

上一目标回合为PROGRESS：AE-S6-04公共元数据修复、529项完整证据包测试、十二组raw复用、图/报告追加、来源审计及永久台账/检查点读回完成。本轮继续既有P2入口，没有把31个最小recipe当作整个执行书完成。开始HEAD ae34d5aaed31b40040e2f5e2e5570c317d0c733e，对本地origin/main ahead6/behind0，未fetch；两个子模块c71ca94/4439784干净。根三文件当前全字节/逐行索引与SHA、上一检查点文档SHA复核和环境见development/attribution/preflight__20261105T085935860329Z__5cc5e777e447。其他会话论文、图、治理和本地私有改动保留；本任务不stage/commit/push。

新增attribution.py、tests/test_attribution.py、run_attribution_acceptance.py、ATTRIBUTION.md，接入stages/pipeline/ledger/registry1.10.0/checkpoint，docs/INDEX与HANDOFF同步。沿用隔离venv310-20261103，没有新增全局依赖或生产配置修改。

直接执行原calibrate_shape_factor与calibrate_affine_width，再用原estimate_with_calibrated_models(单模型)和estimate_with_affine_calibration对相同TEST输入回放；没有发明新算法或控制器。四份实际供应模块及完整原生拟合/输出冻结。共同FWHM/profile与native形状/源/范围检查保留；simulation标定只在隔离API显式允许，不改称controlled_measurement，不选设备profile。

三组确定性程序条件，每组TRAIN5、接受HOLDOUT3、最终TEST3，共33扫描/9最终TEST；每扫描301空间点。生成器参数只作为相对估计独立的合成标注，不是物理真值。HOLDOUT参与native接受与不确定度下限，不能再称最终独立验证；TEST标注不进入拟合或运行时API。组装序号time_s/t_ns不是扫描持续时间/采样clock或kernel时延。物理独立试次始终0，M07/M08为null。

初轮定向 **25 passed**（含S606直接stage接口），日志/XML在development/attribution/initial-pytest；之后实际工作流 `artifacts/auv-evidence/attribution_acceptance/attribution-workflows__20261105T091655973010Z__61eb38149e69/acceptance.json` **FAIL**：out_of_range的三条CLI均实际退出0，common/semantic质量与数值正确，但图中末组NOT EVALUABLE文本超画布。失败原raw、derived/r001、图r001、报告r001和环境/源码/封口全部保留，不把它改写PASS，也没有未执行的pytest计数。

仅修render：固定组坐标左右留白，未知效应用axes坐标多行说明；输入/拟合/指标及供应方法均未改。development/attribution/layout-change-scope.json证明整个模块AST除render一致。两项真实canvas/未知参考显示回归通过，日志/XML为layout-recovery。没有调宽native门槛改善统计。

恢复工作流 `artifacts/auv-evidence/attribution_acceptance/attribution-workflows__20261105T092120568444Z__31d482f61c07/acceptance.json` **PASS**，34条实际命令含预期拒绝及项目审计，十三场景断言/原始保护通过。复用原out_of_range run，仅追加图r002/报告r002；其derived仍r001，其他十二场景新增各自run。该阶段故意不跑pytest，明确WORKFLOW_ONLY / pytest NOT_RUN，不能将0项测试写成通过。驱动命令启动、child PID、stdout/stderr、真实退出码、开始与独立终态文件均持久化。

完整回归 `artifacts/auv-evidence/attribution_acceptance/attribution-regression__20261105T093824767629Z__65257baa4935/acceptance.json` **PASS**：3条命令（pip check、完整tools/auv_evidence/tests、项目审计），**556 passed / 0 failed / 0 skipped**。回归复核并复用十三正式run，不重建它们的raw或重新执行其采集算法；pytest内部临时夹具另行执行，不计新正式run或物理试次。原25项、显示2项、旧529项、S603 493/3失败及恢复48/最终45分别保留，不相加。该全量仅证据工具包，不是根仓库、ROS或实物全量。

恢复工作流外层工具会话86890最终退出码143，原因NOT_ESTABLISHED，另存development/attribution/workflow-wrapper-terminal.json。34条CLI均已有实际预期返回（含6次预期拒绝2），聚合断言、项目审计、acceptance与checksums均已落盘；外层143不冒充OS进程0。完整回归与来源proof独立复核这些文件，不重做原始数据。

独立完整回归外层工具会话85339已实际以0退出，另存development/attribution/regression-wrapper-terminal.json；它与前一workflow外层143分开，后者仍保留。

实际原API参数观察见checks/attribution-argument-audit__20261105T092444412283Z__1afba19803e1/result.json：9个配对18次原API调用前后输入SHA均与计划相同，两方法数值输入一致，无输入修改，也未出现最终TEST真值参数。它是额外单独的合成API观察，不增加实验run或物理试次，也不是计时证据。

| 场景 | 实际run | 结果与完整分母 |
|---|---|---|
| out_of_range | `AE-S6-06__20261105T091714116631Z__f45918acf7a6` | 原constant输出覆盖9/9，原affine范围门拒绝9/9；主效果null，未把缺仿射误差填0；原run复用 |
| wrong_shape | `AE-S6-06__20261105T092216543229Z__6011705d48bc` | 两方法原生拒绝9/9；主效果null，原拒绝原因保留 |
| partial_native_failure | `AE-S6-06__20261105T092326364813Z__2200978348c7` | 每方法6/9已文档化valid、3个观测拒绝；主效果null |
| missing_test_record | `AE-S6-06__20261105T092437108554Z__4a60c2b36d50` | 32/33；原生valid与配对覆盖8/9、完整组2/3；主效果null，完整9 TEST/3组分母不删 |
| unknown_reference | `AE-S6-06__20261105T092550954419Z__6723e9a3119d` | 原生输出仍9/9；合格TEST参考0/9、主效果null，未用估计当参考 |
| leaked_test_label | `AE-S6-06__20261105T092657870145Z__36529ff9ef69` | 实际离线将TEST加入拟合，质量FAIL、metrics={}、无F/T，FAIL报告保留 |
| split_alias | `AE-S6-06__20261105T092749224454Z__c133f401b53e` | canonical采集跨split别名拒绝，质量FAIL、无F/T |
| duplicate_content | `AE-S6-06__20261105T092841196746Z__d672fd9b7eba` | 改名的相同原输入内容不能冒充独立留出，质量FAIL、无F/T |
| wrong_version | `AE-S6-06__20261105T092933304029Z__151138afdbbd` | 方法profile版本不匹配拒绝，质量FAIL、无F/T |
| mismatched_input | `AE-S6-06__20261105T093024105893Z__f663bfde5da5` | 两方法输入SHA不一致拒绝，质量FAIL、无F/T |
| mixed_session | `AE-S6-06__20261105T093113774777Z__276ce6a89c5f` | capture/common session不一致拒绝，质量FAIL、无F/T |
| missing_failed_test | `AE-S6-06__20261105T093203311123Z__92bc0ec51a29` | 移除三个已执行但未录失败记录后仍6/9已文档化valid；记录30/33，未变6/6；主效果null |
| default | `AE-S6-06__20261105T093308258852Z__49c2b6a437d9` | 33/33记录，9/9配对；主M01约−0.0615519088m（三组等权、仿射减常数），仅声明数值轮廓；M07/M08 null |

M01只有全部9个最终配对合资格才出主数值；缺一个也不由幸存组代替总体。组内条件差和原生拒绝/未记录分列。T01固定三组，报告收益/资格、native接受、1对2参数的模型复杂度事实、未知时序和SYNTHETIC证据等级；不是逐行通用表，不根据参数数目编造时延。全部图NEEDS_REVIEW，最终人工发布审核NOT_RUN。

来源审计 `artifacts/auv-evidence/checks/attribution-source-proof__20261105T101148265410Z__48b9796af06e/result.json` **PASS**：51份own-version源码胶囊、5355次源码SHA、52份冻结供应源码、52条实际执行绑定、444条验收封口、1522个原始保护断言、75个Python AST；errors=[]。原失败的out_of_range身份/原derived复用且整个数值模块除render不变；完整回归前后105个源码/配置字节未变。哈希不证明物理真实性或现场独立性。

实际最终PNG逐张查看及SHA见 `artifacts/auv-evidence/visual_review/attribution-layout__20261105T093924327286Z__4a770fad3acc/review.json`，仅列出的5张代表原图实际打开，其余变种不冒充逐张视觉审查。原出画布r001保留，不列为最终选用图。


当前最小离线链31/31（P0 18/18、P1 12/12、P2 1/1），逻辑F43/43、T16/16；原31实验/66预登记资产仍在，7个P/V仍BLOCKED_DATA。此覆盖仅表示每卡最小记录/解析/图表/报告存在，不是所有原计划指标/科研对照/真实接口都收口，更不是实物验收。REAL主来源1/31仍只有先前本地主机计时；非主机REAL、独立物理结论0/31。

先行PCAP只读审计见checks/pcap-source-audit__20261105T094709991731Z__cf1313b93cb9/audit.json，冻结5份当前源码/测试。console下两个pcapng均22992字节且同SHA 8cd0a39d5992dc2fee5df99bd3b0b13e63199c5d225625da0a295cee3f721b8f，只有1份独特内容；离线tcpdump读取每份138条输出，包含145字节UDP 57条及72字节UDP 46条。其余输出不强行当协议帧。长度匹配只是候选，未执行当前解码/协议真实性或真实clock核验，来源UNVERIFIED、不分配run/不增加REAL或物理重复。capture时钟与设备uptime/回显分别保留，原receive锚定映射不自动等于已校时。

下一安全软件动作：AE-C02严格原始PCAP解析/来源映射，或既有卡尚缺的科研合同/语义表、任意路线与3D参考。真实采集profile/单位/尺度/频响/clock/独立参考、目标只读采集生命周期及真实媒体仍缺。优先G003源采样传播、G002同次独立动作/运动反馈及clock、AE-S3-04-G001 Jetson HANDOFF继续保留。S606软件反例不关闭任何真实缺口或执行许可。

本轮Linux x86_64离线执行，不使用设备/执行许可、固件、PC104重启、BMS或Jetson电源/频率/风扇操作；不改论文/PPT或其他会话材料，不自动暂存/提交/推送。目标保持active，尚未完成整个执行书。

## AE-C02 实际产出：原生PCAP/PCAPNG文件观察（2026-11-08续接）

上一目标回合为PROGRESS：S606已有方法配对、556项完整证据包测试、来源/图像/台账与检查点读回完成。本轮补原生文件适配；目标保持active，不将最小recipe覆盖当整个执行书完成。

11月5日开始HEAD ae34d5aaed31b40040e2f5e2e5570c317d0c733e；11月8日续接HEAD cf00684，新增论文与图像规则提交，对缓存origin/main ahead7/behind0，未fetch。已读新AGENTS及WRITING_AND_FIGURE_RULES，保留其既有未提交修改。Mag/ADC子模块工作区干净（只对本次git命令增加safe.directory参数，未写全局配置）。根既有论文、图像、治理与私有未跟踪材料均保留，不stage/commit/push。根三文件完整字节/逐行索引与变化段复核见development/pcap/resume-preflight__20261108T112046127548Z__661e9e7a0c77；CODEX_PROMPT SHA保持f0f03145e616b250ed032f44d80ce36fa7851af3721dc899e20e23073cca8bd6。11月5日初始审计仍保留preflight__20261105T102607871540Z__f37e75eb5c6a。

新增pcap_container.py、pcap.py、pcap_fixture.py、tests/test_pcap.py、run_pcap_acceptance.py与PCAP.md；接入core原件校验/physics源码归档、pipeline分派、ae命令、ledger变种语义与缺图、registry1.11.0、checkpoint补充类别及README/HANDOFF/docs/INDEX。旧registry精确字节SHA bb099ead5b38902b6bb000c4600e96065ee82cff018b2ec811567ffbd738ee93保存在history，保留31个实验/66资产。沿用venv310-20261103，无新增依赖/全局升级，无生产源码或许可修改。

严格帧解析直接调用原common.protocol，冻结protocol/enums/physics三源码；原72/145字节帧的长度/头/尾/校验不由新适配器重写。容器与网络层有界解析，原件、偏移、原生时间精度/有理数、选择未知、坏帧及原始载荷均保留。JSON合同重复键与非有限拒绝，来源与profile/见证绑定；来源见证只绑定声明，不证明物理真实性。

初轮新增PCAP测试46 passed/1 failed：测试误读text_bounds返回字段，原失败日志/XML保留为development/pcap/initial-pytest。第二轮PCAP+ledger 55 passed/1 failed：测试把空CSV的换行误判为非空，修为实际无内容检查；原失败在contract-pytest。最终PCAP/ledger/render定向62 passed，见final-targeted-pytest；这些失败均为测试断言错误，不能写成原实现全通过，也不累加重复测试。随后空面板横轴显示修复另见下文和当前全包，62项不是后续改动的全量证明。

11月5日原工作流pcap-workflows__20261105T105539370499Z__7ca556a5ea52在用户中断/后续主机重启后没有driver终态：49个已启动child、48个有真实退出记录且符合预期；末个S3 F01绘图无退出码。11月8日实际核实原driver52712/child58758均不在运行，原S0九组全链完整、S3默认raw与derived/r001完整，figures/r001仅PNG/SVG而无sidecar/封口。原目录所有字节被OBSERVED_STOPPED观察记录绑定，原OS退出码仍null，不伪造为PASS/0，不因观察超时重启。

11月8日恢复工作流 `artifacts/auv-evidence/pcap_acceptance/pcap-workflows__20261108T112539310732Z__3106204e011b/acceptance.json` 原状态**INTERRUPTED**：29条数据/反例/文件检查命令已按预期返回，最后audit子进程真实-15、driver记录SIGTERM，信号来源NOT_ESTABLISHED。12场景/4份inventory及raw/指标均完整。该结果保留，不改写为PASS；没有pytest结果。随后只将最终审计与后续长回归移到临时systemd用户服务，未安装/启用常驻服务或触碰设备。

只补审计的工作流封口 `artifacts/auv-evidence/pcap_acceptance/pcap-workflows__20261108T113605403241Z__99c38a5c3e56/acceptance.json` **PASS**：1条实际audit命令。此前29条与最初48条分别保留；共78条符合预期终态（含13次预期拒绝2），另有一次真实-15的中断audit。复用原10个run（9完整+1已分析），只补S3缺的图/报告及其余两种S3数据；总12个SYNTHETIC/REPLAY run。5个合同/容器拒绝输入，实际捕获2个路径仅1份独特UNVERIFIED内容。工作流阶段pytest明确NOT_RUN，完整回归另列。driver/child PID、命令开始/终态、stdout/stderr与原始保护断言均封口。

| 实验 / 场景 | 实际run | 全捕获 / 已识别所选UDP / 原生帧成功 / 未决选择 |
| --- | --- | --- | --- |
| AE-S0-02 / backward_time | `AE-S0-02__20261105T110319955421Z__b3d6100e10dc` | 2 / 2 / 2 / 0 |
| AE-S0-02 / default | `AE-S0-02__20261105T105551546566Z__ecc007bf1673` | 5 / 5 / 3 / 0 |
| AE-S0-02 / empty | `AE-S0-02__20261105T110234070025Z__9cf1546e5105` | 0 / 0 / 0 / 0 |
| AE-S0-02 / fragmented | `AE-S0-02__20261105T110037565932Z__00c8b9639ddf` | 2 / 1 / 1 / 1 |
| AE-S0-02 / multi_clock | `AE-S0-02__20261105T105843327016Z__09db18f2d69f` | 2 / 2 / 2 / 0 |
| AE-S0-02 / nanosecond_big_endian | `AE-S0-02__20261105T105649034925Z__d09a43fff768` | 5 / 5 / 3 / 0 |
| AE-S0-02 / no_timestamps | `AE-S0-02__20261105T105940707302Z__d4e7973dfcd7` | 1 / 1 / 1 / 0 |
| AE-S0-02 / pcapng | `AE-S0-02__20261105T105745622721Z__c4c0178de0d9` | 5 / 5 / 3 / 0 |
| AE-S0-02 / unsupported_link | `AE-S0-02__20261105T110135710358Z__68816ecb159e` | 5 / 0 / 0 / 5 |
| AE-S3-02 / default | `AE-S3-02__20261105T110417633188Z__9aaa378405c0` | 5 / 5 / 3 / 0 |
| AE-S3-02 / multi_clock | `AE-S3-02__20261108T112714538358Z__38e4277a57da` | 2 / 2 / 2 / 0 |
| AE-S3-02 / no_timestamps | `AE-S3-02__20261108T112829968516Z__462c40f0c7cf` | 1 / 1 / 1 / 0 |

续接定向回归64 passed，日志/XML为development/pcap/resume-targeted-pytest，包含缺间隔时不造横轴及观察原件改变后拒绝恢复。原62项与当前64项分别记录，不相加。

default/大端纳秒/NG的S0 M01=3/5，M02=2；未知头与坏原生校验没有删掉。碎片与未知链路保留selected=null，不当成未选或坏帧分母。空容器保留0，不合成替代。binary多接口不拼clock；SPB保留缺时刻；不同帧类交错时的接口时间倒退也被质量门记录。wrong_source_hash、missing_origin、wrong_profile_version、origin_alias、truncated_container在分配run前退出2；两个失败inventory同时保留原件/错误。

S0 M03网络丢包率全部null：没有发送分母/boot/捕获丢失证明。S3六指标全部null，名义命令和echo不充当转速/推力/运动反馈。F02三次均BLOCKED_DATA；多clock/无时间戳的F01另各拒绝一次，无伪同步时间线。S3默认F01展示单捕获坐标下三个未知层与原始名义命令；不证明故障触发、撤权或停稳。

图像复核发现：没有同流间隔的上方面板仍显示默认0–1秒横轴。修pcap.plot在空面板同时隐藏默认横/纵刻度，原有数据曲线/指标未变；另补相应布局断言。第一次显示恢复pcap-display-recovery__20261108T114022286009Z__e603478dfffd原状态FAIL：首图成功，后台Latin-1环境使报告em dash编码失败；其空paper.md/中间JSON及原日志保留，不伪造成功。PCAP报告改为显式UTF-8，后续服务固定UTF-8环境，2项UTF8/空轴回归通过（utf8-tests），含模拟Latin-1默认仍能输出中文的反例。

显示恢复 `artifacts/auv-evidence/checks/pcap-display-recovery__20261108T114454892338Z__4d14a85494ae/result.json` PASS：复用原5个run的raw、derived/r001和metrics，只追加图/报告revision；复用先前已成功的multi_clock图r002，本次9条CLI，不再重绘它。旧图/失败报告仍保留。除plot与显式UTF-8写出参数外模块AST一致；原始保护全部通过。

当前完整证据工具包回归 `artifacts/auv-evidence/pcap_acceptance/pcap-regression__20261108T115023450053Z__cc1382bfa7b4/acceptance.json` **PASS**：617 passed / 0 failed / 0 skipped；pip check与项目audit通过。复用上述12个原run，不重建其raw。pytest内部临时夹具另行执行，不计正式run或物理重复。旧556、529及S603失败/恢复各自保留，不相加。这是tools/auv_evidence/tests包，非根仓库/ROS/实物全量。

来源proof `artifacts/auv-evidence/checks/pcap-source-proof__20261108T122816818418Z__ec2dc8d26246/result.json` **PASS**：65份own-version源码胶囊、7280次源码SHA、42份冻结协议源码、1298个验收封口条目、2210个原始文件保护、35条精确原包字节绑定、80个AST；完整回归前后112个源码/配置不变。原中断观察 `artifacts/auv-evidence/development/pcap/interruption-observation__20261108T112227052229Z__d24901386fb2/observation.json` 也复核，原始OS退出码仍未知；数值模块在排除plot及显式UTF-8写出参数后，AST与中断前一致。哈希不认证设备/固件/采样钟/反馈真实性。

当前实际文件检查（不分配实验run）：console_soft/auv_console_pyside6/PC104抓包结果.pcapng 与 PC104.pcapng各22992字节，同SHA 8cd0a39d5992dc2fee5df99bd3b0b13e63199c5d225625da0a295cee3f721b8f。各完整138包，其中103个UDP按当前严格parser通过（57 uplink、46 downlink），35为未选NON_IP；只是当前软件解释，不认证历史固件。各接口原生精度10^6 ticks/s；捕获时刻不写入源/接收钟，PC104/DVL/echo原始字段不作映射。两路径只算一个内容，不增加REAL或独立物理重复。
- `artifacts/auv-evidence/pcap_inventory/inventory__20261108T113039007718Z__3fa16948e033/inventory.json`；原件、packets、profile、协议源码、环境和封口同目录。
- `artifacts/auv-evidence/pcap_inventory/inventory__20261108T113100527605Z__01b64153f9b7/inventory.json`；原件、packets、profile、协议源码、环境和封口同目录。

初次独立native检查inventory__20261105T103626899239Z__f07e2fd7e974也保留，属于当时自己的源码版本，后续接口整数改为十进制字符串不覆写它。之前只用tcpdump长度观察的S606审计仍保留历史范围；本轮新增严格帧观察没有把旧“未解码”历史改成已执行。

实际打开的5张最终原始PNG及SHA见 `artifacts/auv-evidence/visual_review/pcap-layout__20261108T115135432220Z__818daee23fbf/review.json`，其余图不冒充逐张视觉复核。图均NEEDS_REVIEW，最终人工发布审核NOT_RUN。当前PNG/SVG仅为诊断证据；论文正式图的中文样式、PDF/600dpi及实际论文页未执行，不声称已按论文图交稿。docs入口检查的实际结果保存在development/pcap/docs-entry-check-resume.log，历史坏链不改写为本轮新失败。

最小离线链保持31/31（P0 18/18、P1 12/12、P2 1/1），F43/43、T16/16；7个P/V仍BLOCKED_DATA。REAL主记录覆盖1/31仍仅先前本地主机计时，非主机REAL与实物结论0/31。没有将SYNTHETIC夹具、UNVERIFIED文件、当前帧解析或Linux执行写成macOS/Windows原生/目标设备验收。

下一优先缺口：G003源采样时刻的实际部署传播；G002同次独立动作/运动反馈和clock；AE-S3-04-G001 Jetson只读采集生命周期/HANDOFF；本轮S0/S3 G005原始来源/固件/profile/标注故障与clock补核。先审已有资料，不把编号当设备动作授权。既有科研合同/语义表、任意路线与3D参考、真实媒体及单位/标定/频响仍可继续，不能以最小recipe齐全宣称所有卡完成。

全程Linux x86_64文件离线，无在线抓包、socket/网络回放、执行许可、固件/PC104重启、BMS或Jetson电源/频率/风扇操作；未改论文/PPT和其他会话材料，不自动提交/推送。目标保持active。

检查点记录器在617项完整回归后仅修正两处陈旧叙述：PCAP有界文件读取已实现，不再误报为待实现；下一步改为来源/固件/profile/clock/独立反馈补核。纯文字差异证据为 `artifacts/auv-evidence/checks/checkpoint-report-text-delta__20261108T123441844177Z__e552c40bf71c/result.json`：源码仅write_checkpoint.py与验证版不同，除两处明确字串替换外字节完全相同，其他111份源码/配置保持完整回归时的SHA。完整617项对应封口验收中的源码版本；当前记录器文字更新以实际生成检查点和独立读回验证，不重复跑数字/协议测试。先前检查点checkpoint__20261108T123244470388Z__32bdee38b2e3保留为旧文案版本，不作为最终选用入口。

最终审计恢复门的4项定向测试通过（finalization-tests.xml，57项未选择），并非额外57项跳过；全包617项已包含这些用例。最初48个有终态命令、第二工作流29个按预期返回及-15的audit、只补audit的1条成功命令均分别保存。Goal保持active；源码与正式交付尚未自动stage/commit/push，其他会话修改按原样保留。


## AE-S3-02-G003 实绩：源时间与原方法体（2026-11-08续接）

本阶段PROGRESS；G003保持OPEN，目标仍active。本机Linux x86_64，HEAD cf006843306ac4595030cbd9dc4ccb88cfec0f7d；origin/main仅读取本地缓存ahead7/behind0，未fetch。两个子模块pin和工作区维持前次状态。根三份执行书/双账已完整读回并冻结在development/freshness-chain/preflight__20261108T124722597495Z__fdf7ebd1f19b；不把其他会话的论文/治理修改纳入本任务。

新增独立源码`freshness_chain.py`、`audit_freshness_chain.py`及两个对应测试模块；模块合同见[FRESHNESS_CHAIN.md](tools/auv_evidence/FRESHNESS_CHAIN.md)。未修改生产控制/桥接/保护、有效部署参数、协议、registry或既有数值管线。原方法体AST选择、原纯仲裁/guard、IDL形状消息/clock/父类/发布器/连线替身及25%正向测试输入分别留证，未执行正向PID/MPC内核。

补充验收 `artifacts/auv-evidence/freshness_chain_acceptance/freshness-chain-acceptance__20261108T131351090026Z__58e1385efce1/acceptance.json` **PASS**：5条实际命令（pip check、相关pytest、完整CLI、真实reuse、项目audit），56 passed / 0 failed / 0 skipped，181.93秒；这不是全证据包重跑。此前617项全量基线仍仅对应此前封口版，不能当新模块全量执行，也不与重复测试相加。
原生消息对象测试`artifacts/auv-evidence/development/freshness-chain/native-message-final/` **26 passed / 0 failed**，0.90秒：原监督器/巡检控制器/巡检bridge纯方法，rclpy/Node/Context初始化尝试0；451份候选源码在该测试前后未变，51个实际加载仓库模块留有原件/哈希，其中49个有预运行绑定。不是ROS executor/DDS或目标机联调。
源码proof `artifacts/auv-evidence/checks/freshness-chain-source-proof__20261108T132255426625Z__2e39903829fe/result.json` **PASS**：7份own-version源码胶囊、812次SHA核对、918条封口文件、19份原源码、180处选定AST绑定；接手时10份原生产源码及前次检查点112份既有源码均未变，新增4个文件。哈希不认证物理真实性。
项目总审计 `artifacts/auv-evidence/audits/audit__20261108T132213901224Z__02ae02402751/audit.json` **PASS**，errors=[]。最小离线链仍31/31、P0 18/18、P1 12/12、P2 1/1，F43/T16、原66预登记资产及7个P/V BLOCKED_DATA不变。REAL主来源1/31仍仅既有主机计时；非主机REAL/物理结论0/31。

### 实际原始记录：scope__20261108T131716749378Z__ec929d743ca9

目录 `artifacts/auv-evidence/freshness_chain/scope__20261108T131716749378Z__ec929d743ca9/`：15条件，每条件321/321点，共4815/4815点；每条件窗口170点。完整表在`derived/r001/observations.csv`，合同/全AST在`raw/*.contract.json`，原逻辑观察`raw/*.jsonl`，原码全文`original_sources/`，工具`tooling_snapshot/`，根manifest与seal锁定原件。不是原生ROS线字节、真实传感器原件或15个物理重复。

| 条件 | 首次观察到零选择/脚本ms | 条件窗口非零选择 | 含义上限 |
|---|---:|---:|---|
| fresh | null | 170/170 | 新鲜基线，未声明故障 |
| frozen_magnetic / frozen_navigation | 500 | 各50/170 | 原监督器识别旧消息头；纯guard仍允许 |
| frozen_candidate / controller_source_gate | 350 | 各35/170 | 各自源时间门路径；不是默认有效参数认证 |
| supervisor_stops / controller_stops / fresh_pid_ignores_hold | 500 | 各50/170 | 所选原bridge/keepalive方法与声明父类替身 |
| future_magnetic / zero_magnetic_stamp / covariance_invalid / budget_latched | 0 | 各0/170 | 原原因分列；预算在恢复点仍锁存 |
| source_gates_absent / receipt_restamped_old_measurements / native_sample_time_unknown | null | 各170/170 | 缺门、重打头、真实采样未知不可混为已知新鲜 |

时间为预定10ms脚本网格的首次观察，原源码浮点秒边界可能相差一格，不报告为实际响应时延。全部条件窗口原纯guard仍允许170/170；下游命令被拒绝不称guard撤权，零选择不称物理停止。独立物理反馈始终null。

原适配器未保留源header，并将当前ROS时刻赋给磁/导航算法输入；V2又有独立监督器和后续门禁，因此旧guard反例不能证明整条部署链失效。fresh、旧测量重打头和采样未知三组除独立合成采样标注外，全部运行观察逐点完全相同；该标注从未传给运行方法，只展示不可辨识性，不是物理真值。

### 原数据排版恢复与最终导出

首次自动canvas通过但实际看图发现编号遮挡/首尾贴边，`visual_review/freshness-chain-initial__20261108T131957647219Z__a37fe4aeb2ba/`保留NEEDS_LAYOUT_FIX；r001/r002不作为最终选用。仅修改绘图函数两处位置/留白，其他115份源码未变，AST排除plot后完全一致。`artifacts/auv-evidence/checks/freshness-chain-layout-final__20261108T132323741309Z__d1418be571a6/result.json` **PASS**，最终32 passed / 0 failed / 0 skipped，33.26秒；真实`--reuse`再次正常退出，raw及derived/r001逐字节不变，不重造数据或改变统计。
最终图 `artifacts/auv-evidence/freshness_chain/scope__20261108T131716749378Z__ec929d743ca9/figures/r003/`：`g003-header-versus-receipt`和`g003-all-conditions`各PDF+600dpi PNG及JSON sidecar，报告`artifacts/auv-evidence/freshness_chain/scope__20261108T131716749378Z__ec929d743ca9/reports/r003/report.md`。图为未登记诊断，不增加F/T；SYNTHETIC、脚本时间、无独立动作反馈均明确。
两幅原PNG及两份PDF的实际Poppler渲染均已打开，来源/PNG DPI/pdfinfo/导出SHA见`artifacts/auv-evidence/visual_review/freshness-chain-final__20261108T132549021539Z__2c9b9b2f463f/review.json`。状态AGENT_VISUAL_CHECKED_DIAGNOSTIC；人工发布审查和论文页终审NOT_RUN，未改论文/PPT。

### 接手与保留缺项

G003继续OPEN：先核实际有效启动profile/监督器接线、源采样clock/boot/sequence与header生成处、源/接收时钟映射和误差，才能评审保护改动。G002同次命令接纳/独立动作反馈、Jetson HANDOFF仍缺；本工具不改许可、不做在线故障注入、不执行bag play或网络/设备操作。
本轮没有新增依赖；pip check通过。macOS/Windows原生运行仍NOT_RUN，已有依赖锁/目标wheel与本机桌面、MCAP、TeX/Beamer验证见[跨平台辅助验证](docs/experiment/auxiliary_cross_platform_20261103.md)，不将历史或Linux结果升级为目标系统验收。
当前文档入口检查assets=486、broken_active=0、broken_in_scope=0；5个历史断链仍原样保留。模块README、HANDOFF、docs/INDEX和根永久入口/PLAN同步。
补充检查点及独立读回位置 `artifacts/auv-evidence/checkpoints/g003-supplement__20261108T132708540561Z__103a4d39e55b/`；原全量检查点保留。根CODEX_PROMPT原字节不变，本执行书明确禁止自动commit/push，因此本任务及其他会话修改均保留未提交，未自动暂存。field_release_authorized=false。


## AE-S5-01 实施与运行中验收（2026-11-08）

本阶段PROGRESS。新增route_following.py、test_route_following.py、run_route_acceptance.py及stages/pipeline/ledger接入，core快照加入原几何源码；不改生产代码/子模块。完整合同见PLAN同名段及[ROUTE_FOLLOWING.md](tools/auv_evidence/ROUTE_FOLLOWING.md)。旧default/M01原义保留，新adapter单列M04–M13及F01/F02中文PDF/600dpi PNG；registry1.12.0、31实验/66资产不变。

根三份执行书/双账已按前次完整读回检查点核对原字节，接手原件与116份旧源码在development/route-following/preflight__20261108T135059507875Z__3fcea922ada0。HEAD仍cf00684，本地缓存origin/main ahead7/behind0，两个子模块保持原pin和干净；未fetch/commit/push。

首批新模块32项、补充后40项分别通过；启动前最终route/ledger/render组 **47 passed / 0 failed / 0 skipped**（44.94s），见development/route-following/ready-pytest.*。重复测试不相加，不能当完整证据工具包全量。

实际CLI probe `AE-S5-01__20261108T140136667016Z__35ff5c1088de` 的fixture及run正常退出，raw、分析、双图、paper/defense与双账实际生成，日志见development/route-following/probe-*.stdout/stderr。已实际看首版两图；后续将任务状态和许可/干预分轴，工作流只复用该probe原raw追加派生，不重新生成它。

附加原生API审计`artifacts/auv-evidence/checks/route-native-api-audit__20261108T141959911624Z__f5ec04e075bd/result.json` **PASS**：15个合成条件、1431次原函数调用（15缓存/830全局/566窗口/20标量线段），前后输入SHA均相同，原参数/输出在calls.jsonl。它是独立附加API观察，不冒充正式工作流同一进程、计时、run或物理试次。

独立标量几何oracle `artifacts/auv-evidence/checks/route-geometry-oracle__20261108T142331092192Z__def99f053f76/result.json` **PASS**：seed18441事先冻结100个查询，300项全局/窗口/刚体变换检查通过，逐项误差留存；仅几何数值性质，不是任务执行或实艇精度。

实际接口审计`artifacts/auv-evidence/checks/route-interface-audit__20261108T141646271594Z__a725528cf9c7/audit.json` **PASS**：11份原件、声明topic/AST定位，另3项既有inspection_task_status纯方法测试通过（0.11s），未导入rclpy。已有SOFTWARE_ROUTE_COMPLETE及失鲜回UNKNOWN逻辑，但不直接映射为独立实物完成或已核per-task终止事件；任务发布器不拥有任务状态，人工topic缺失不等于零干预，frame/源钟/任务锚仍须实际profile。

### 运行中句柄（UTC 2026-11-08T14:28:06.480355+00:00）

临时用户service `auv-route-workflows-20261108T1410.service`，MainPID=94930，已实际查询active/running。运行中的ExecMainStatus=0不作为终态退出。目录`artifacts/auv-evidence/route_acceptance/route-workflows__20261108T141332817859Z__fe906cfc9187/`，日志`artifacts/auv-evidence/development/route-following/workflows-service.log`。18个预定条件中，当前至少6个已有独立断言：

| 条件 | 实际run | raw/计划点 |
|---|---|---:|
| polyline_crossing | `AE-S5-01__20261108T141613387011Z__bc142b9a92eb` | 93/93 |
| polyline_gap | `AE-S5-01__20261108T142456089142Z__3cd711f69e9e` | 50/53 |
| polyline_missing_point | `AE-S5-01__20261108T142240066063Z__5f8bc09f2e6c` | 52/53 |
| polyline_near_parallel | `AE-S5-01__20261108T140136667016Z__35ff5c1088de` | 67/67 |
| polyline_revisit | `AE-S5-01__20261108T141827816185Z__4c093bfcc6b8` | 81/81 |
| polyline_turns | `AE-S5-01__20261108T141356674832Z__b320d940c8a4` | 53/53 |

这些M03结果只描述合成记录/门槛，物理任务M11恒null。完整18场景工作流、内置相关回归和项目audit尚无终态；完整tools/auv_evidence/tests回归 **NOT_RUN**。前次617项和G003的56/26/32项仍是各自封口版，不能替代本轮变动后的完整回归。

当前源码/registry冻结直到原工作流终止；先轮询原unit/子进程，不因等待重启或fixture。终态后核raw/config保护及真实退出，再补共同来源身份非空/UNKNOWN拒绝边界与检查点旧S501文字，针对性复核后执行regression --reuse，不重采原raw。失败/中断原件保留，最终源/图/账审计另行封口。

AE-S5-01真实有效任务profile/锚/事件与独立导航/动作仍待核；G003/G002和Jetson HANDOFF继续OPEN。无ROS节点/网络/设备操作，无执行许可、固件、PC104重启、BMS或Jetson电源/风扇变更。field_release_authorized=false，目标active。

## AE-S5-01 工作流终态、边界修复与完整回归中（2026-11-08）

以下续接前述14:28 UTC运行中快照，保留旧记录的当时范围。本节截至15:53 UTC的完整包回归仍为RUNNING，不能将下列已封口的工作流/定向检查当作完整包终态。

### 已封口工作流与原件保护

`artifacts/auv-evidence/route_acceptance/route-workflows__20261108T141332817859Z__fe906cfc9187/acceptance.json` **PASS**：18个预定场景全部完成，92条实际命令，包含坏单位/退化几何/源码版本不匹配各两幅图的6条预期exit=2；相关测试 **129 passed / 0 failed / 0 skipped**，XML所记测试用时1133.10秒。该工作流总elapsed=3698.65秒，不等于pytest耗时。完整argv/PID/开始与退出、stdout/stderr、18份`*.assertions.json`及raw/config/原指标的保护SHA同目录。near_parallel继续复用原probe，不冒充新采集。工作流结束后的项目audit `artifacts/auv-evidence/audits/audit__20261108T151522567790Z__6894a31a866a/audit.json`通过、errors为空。

临时unit `auv-route-workflows-20261108T1410.service`已实际确认退出0，再停止；终态/122份源码不变的读回在 `artifacts/auv-evidence/development/route-following/workflow-terminal__20261108T152119177847Z__7b684466c337/result.json`。原工作流、失败/负结果和所有旧派生均保留，没有改写其版本或原结论。

### 终态后实际发现并修复的边界

来源反例 `artifacts/auv-evidence/checks/route-provenance-counterexample__20261108T143242979757Z__61ddbd207604/`保存8个原记录副本：共同身份中的host/boot/clock/source设为null或UNVERIFIED时，旧分析错误地保留可用指标。修复只在日志适配器拒绝空值和UNKNOWN/UNVERIFIED/NONE等身份，session/clock/boot/host/source须齐全；纯数值函数调用不充当文件来源见证。未修改原run。

大坐标浮点反例的完整可复现入口为 `artifacts/auv-evidence/checks/route-float-window-reproducer__20261108T150839010482Z__64b0fc2a59ff/`，预先冻结seed20261108、1000次查询、原输入/输出/驱动及旧源码：10个原投影舍入越界见证，其中6个触发旧模块异常。修复窗检查使用max(1e-9, 8 ULP)数值容差，原投影值不截断，真实1m越窗仍拒绝；这是浮点容差，不是物理容差、走廊或成功门槛变更。10个见证最终均仍不满足关联走廊，不把异常修复改写为任务成功。

最终route/ledger/render定向回归 **75 passed / 0 failed / 0 skipped**，76.948秒，`artifacts/auv-evidence/development/route-following/final-targeted-pytest.xml`及同名log留存。此前32/40/47/129项与此75项有重复，不合计。修复后的规范原数据核对/真实重绘验收 `artifacts/auv-evidence/checks/route-final-validation__20261108T153053848705Z__57c16d00f27d/result.json` **PASS**：18个原run全部metrics逐值一致、raw/config/原指标字节不变；8个身份副本均拒绝、1000次冻结浮点查询及6个异常见证恢复检查通过；6条重绘/报告CLI实际退出0，期间122份源码不变。

### 缺数据图的实际重绘与看图

首版实际看图发现空面板文字与曲线/默认刻度可能混淆，原观察 `artifacts/auv-evidence/visual_review/route-missing-input-initial__20261108T143733774438Z__9a9c61a057bb/`保留NEEDS_LAYOUT_FIX。仅在新派生将缺数据文字移开曲线、撤去无数据值轴刻度，完整任务窗口不变；没有补造零值。

最终选用unknown_anchor的run `AE-S5-01__20261108T142934255205Z__a7ac7fd95f02`、unknown_clock的run `AE-S5-01__20261108T144615643251Z__02fdf38a755f`，各自`figures/r003/AE-S5-01-F01.{pdf,png,json}`和`figures/r004/AE-S5-01-F02.{pdf,png,json}`，报告`reports/r002/`。其他条件保留工作流生成版，不重跑raw。四幅原PNG与四份PDF的实际Poppler渲染已打开检查；四条PDF渲染命令的真实exit=0、导出SHA与约600dpi元数据在 `artifacts/auv-evidence/visual_review/route-missing-input-final__20261108T154530294842Z__e99c933d6dca/review.json`及`development/route-following/pdf-final/render_commands.json`。状态AGENT_VISUAL_CHECKED_DIAGNOSTIC；人工出版审查和论文页终审NOT_RUN。

来源独立读回 `artifacts/auv-evidence/checks/route-source-proof__20261108T154636400501Z__81904794e48d/result.json` **PASS**：96份own-version源码胶囊、11707次源码SHA检查、12815项seal条目、2537项原数据/保护绑定、36项样式绑定、106份不同Python文本AST；当前122份源码保持不变。该检查明确不覆盖尚运行的完整回归。原Mag两份几何源码及生产代码未改，工作流后仅route模块、其测试、验收驱动和检查点记录器四份工具源码不同；所有原版本各自比对其冻结环境，不用新源码哈希替换旧证据。

### 完整包仍运行，继续原句柄

临时用户unit **`auv-route-regression-20261108T1536.service`**，实际查询MainPID=229292、active/running；运行中的ExecMainStatus=0不作为最终退出。argv为本地venv Python `-X utf8 -u tools/auv_evidence/run_route_acceptance.py --phase regression --reuse artifacts/auv-evidence/route_acceptance/route-workflows__20261108T141332817859Z__fe906cfc9187`；显式UTF-8环境、MPLBACKEND=Agg、禁pytest自动插件。输出目录 **`artifacts/auv-evidence/route_acceptance/route-regression__20261108T153623909990Z__dd1b32df0a2c/`**，service日志`artifacts/auv-evidence/development/route-following/regression-service.log`。pip check已退出0；`001.stdout/stderr`为完整`tools/auv_evidence/tests`的实时原日志，目前没有完整pytest终态/计数，不推算通过数。

源码/配置继续冻结，先轮询该unit及原子进程；实际终态后核XML、全部命令退出、源码和18份原件保护，再运行已更新的write_checkpoint.py及独立读回。未因等待重启、不enable常驻服务。两份永久账的当时快照另封口；本节RUNNING不提前升级PASS。

实现与入口文档、README/HANDOFF/docs/INDEX已补充。依赖无新增，生产门禁/参数无变更；macOS/Windows原生执行仍NOT_RUN。G003/G002、真实任务profile/锚/源钟/独立反馈和Jetson HANDOFF继续OPEN，field_release_authorized=false，整个目标仍active；本执行书禁止自动commit/push，所有相关源码/配置保留本地未提交，不覆盖其他会话修改。


### 18场景实际读数（原工作流SYNTHETIC，修复后指标相同）

下表按原断言文件逐项读出，数值显示保留六位小数，精确数值/单位/分母见同名assertions与run中的metrics.json。quality=PASS只表示输入质量检查通过；M03是合成任务文档结果，M11物理结果全部null。M04为有限路线距离RMSE/m；M06为合格位置/全部计划点，M07为被点占用的弧长单元比例；M13为全局/窗口进度分离比例，不是真实分支错误率。FAIL三行的metrics为空，表中破折号表示无指标，不是零。

| 场景（polyline_前缀） | 实际run | raw/计划 | quality | M03 | M04/m | M06 | M07 | M13 |
|---|---|---:|---|---|---:|---:|---:|---:|
| ambiguous_window | `AE-S5-01__20261108T143147776288Z__7ec1805d1353` | 93/93 | PASS | null | null | 0.172043 | 0.173913 | null |
| backtrack | `AE-S5-01__20261108T144334406512Z__305a5ebdedea` | 53/53 | PASS | false | 0.196190 | 1.000000 | 0.538462 | 0.000000 |
| bad_geometry | `AE-S5-01__20261108T145018719139Z__2d5bf419e0fa` | 53/53 | FAIL | — | — | — | — | — |
| bad_source_version | `AE-S5-01__20261108T145152248668Z__f387651e4c45` | 53/53 | FAIL | — | — | — | — | — |
| bad_units | `AE-S5-01__20261108T144848524221Z__57e25b064be0` | 53/53 | FAIL | — | — | — | — | — |
| crossing | `AE-S5-01__20261108T141613387011Z__bc142b9a92eb` | 93/93 | PASS | true | 0.194645 | 1.000000 | 1.000000 | 0.021505 |
| early_abort | `AE-S5-01__20261108T143832908877Z__515754bbe763` | 27/53 | PASS | false | null | 0.509434 | 0.538462 | null |
| gap | `AE-S5-01__20261108T142456089142Z__3cd711f69e9e` | 50/53 | PASS | null | null | 0.490566 | 0.500000 | null |
| invalid_navigation | `AE-S5-01__20261108T143356846983Z__9e1706908a5d` | 53/53 | PASS | null | null | 0.490566 | 0.500000 | null |
| manual_intervention | `AE-S5-01__20261108T143609683735Z__d37f8ef19cd3` | 53/53 | PASS | false | 0.196881 | 1.000000 | 1.000000 | 0.000000 |
| missing_point | `AE-S5-01__20261108T142240066063Z__5f8bc09f2e6c` | 52/53 | PASS | null | null | 0.490566 | 0.500000 | null |
| near_parallel | `AE-S5-01__20261108T140136667016Z__35ff5c1088de` | 67/67 | PASS | null | null | 0.492537 | 0.515152 | null |
| reanchor | `AE-S5-01__20261108T142716371157Z__c9c02c1c05cd` | 50/53 | PASS | null | null | 0.943396 | 0.961538 | null |
| revisit | `AE-S5-01__20261108T141827816185Z__4c093bfcc6b8` | 81/81 | PASS | true | 0.194999 | 1.000000 | 1.000000 | 0.320988 |
| teleport | `AE-S5-01__20261108T144053193333Z__a9a2ebd83649` | 53/53 | PASS | null | null | 0.490566 | 0.500000 | null |
| turns | `AE-S5-01__20261108T141356674832Z__b320d940c8a4` | 53/53 | PASS | true | 0.196881 | 1.000000 | 1.000000 | 0.000000 |
| unknown_anchor | `AE-S5-01__20261108T142934255205Z__a7ac7fd95f02` | 53/53 | PASS | null | null | 0.000000 | 0.000000 | null |
| unknown_clock | `AE-S5-01__20261108T144615643251Z__02fdf38a755f` | 53/53 | PASS | null | null | 0.000000 | 0.000000 | null |

## AE-S5-01 完整包中断读回与原件复跑（2026-11-10）

本次先重新检查当前仓库、三份根文件、模块文档和原进程。HEAD仍cf006843306ac4595030cbd9dc4ccb88cfec0f7d，缓存origin/main ahead7/behind0；两个子模块保持原pin且工作区干净，暂存区为空。根目录论文/架构/文档治理及私有材料的并行修改保留，未fetch/暂存/commit/push。执行书禁止自动commit/push的本任务要求继续适用。

11月8日完整回归目录 `artifacts/auv-evidence/route_acceptance/route-regression__20261108T153623909990Z__dd1b32df0a2c/` 的 `failure.json`明确记录 **INTERRUPTED**、`InterruptedError('driver observed signal 15')`；`job.terminal.json`时间为2026-11-08T16:05:28.054112+00:00。旧unit现在not-found/inactive/dead，原driver PID229292和pytest PID230663均不存在。该unit消失后show的默认ExecMainStatus=0不是历史退出见证；pytest没有最终XML、没有子进程终态退出码，**计数与退出码均不可用**。保留已退出0的pip check及所有原始流日志；不按90%进度或点号数推算passed。

恢复读回 `artifacts/auv-evidence/checks/route-interruption-recovery__20261110T131524322617Z__edb6df2531e3/result.json` **PASS_REUSE_SAFE**：完整保存旧中断目录副本、全部原文件SHA、实际unit/进程观察及根三份文件逐字节副本/行数/标题清单；当前122份源码与旧完整回归启动快照完全一致，18个原run的2393个保护文件SHA逐项一致，CODEX_PROMPT原字节未变。此检查只证明复用安全，不替代完整pytest。真实驱动为`development/route-following/recover_regression.py`，原stdout在`development/route-following/recovery-20261110.log`。

确认原进程已终止后才启动新临时用户unit **`auv-route-regression-20261110T1316.service`**，实际查询MainPID=7461、active/running；pytest PID=8828，开始UTC2026-11-10T13:16:30.660936+00:00。argv继续为隔离venv Python `-X utf8 -u tools/auv_evidence/run_route_acceptance.py --phase regression --reuse artifacts/auv-evidence/route_acceptance/route-workflows__20261108T141332817859Z__fe906cfc9187`；UTF-8/Agg/禁pytest自动插件环境保持不变，无新依赖。输出 **`artifacts/auv-evidence/route_acceptance/route-regression__20261110T131611226114Z__12d0b9eb20c9/`**，实时service日志`artifacts/auv-evidence/development/route-following/regression-recovery-20261110-service.log`。

目前pip check实际退出0，完整pytest仍RUNNING；工作流18条件及最终75项定向结果保持原范围，不升级为全量通过。原18个raw/config/指标不重做，新验收只追加复核/审计。源码/配置继续冻结到新job真实终态，继续轮询原句柄；随后运行检查点记录器并独立读回。未修改生产控制/许可、ROS/网络/设备，未重启PC104、烧写固件或更改BMS/Jetson设置；G003/G002与Jetson HANDOFF继续OPEN，field_release_authorized=false，目标active。

### 同版本源码的本地移交包

`artifacts/auv-evidence/handoff_packages/evidence-source-overlay__20261110T132157173074Z__93db44e77fca/`已实际生成并封口，`result.json`状态ARCHIVE_READBACK_PASS；`evidence-source-overlay.tar.gz`为902608字节，SHA-256 `cc1633a5392d7a448b35028194f3ac4f1f53799c74e4595d8b49a16607213921`。147个压缩成员逐字节读回，包括122份冻结源码、17份模块文档/已有bag依赖说明、打包时根三文件的records副本、环境/清单及29包观察版本。另从压缩成员直接核对122份源文件与完整回归冻结SHA逐项相同。

这是指定HEAD和子模块pin的完整checkout之上的相对路径overlay，不是独立软件发行包。只包含已审核命名空间及records，不复制实验raw、旧run、媒体、私有材料、论文成果或Git内部配置；目标现行双账不被records自动覆盖。本地依赖元数据按Linux CPython3.10实际marker递归核对29包/30条生效依赖边，全部已安装版本满足约束；`observed-linux-py310-requirements.txt`不是wheel哈希锁或跨系统解析证明。当前没有全新checkout安装/运行验证，macOS/Windows原生运行继续NOT_RUN。

打包驱动`artifacts/auv-evidence/development/route-following/package_overlay.py`及`source-overlay-package.log`保留；包内README说明先取得相同完整仓库/子模块、核清单、建立独立环境，再运行原workflows命令。原18run如需复用须单独取得其完整封口包；不能把新生成的SYNTHETIC run当成原实物重复。此打包不更改正在回归的源码/配置/依赖，也不作为该job终态。

### 已实际补做：新checkout应用覆盖包的完整smoke

包封口时的新checkout状态NOT_RUN保留为当时记录；随后已实际从本地Git对象恢复指定根HEAD及两个子模块pin，应用覆盖包并运行fixture→run完整链。最终独立证据 `artifacts/auv-evidence/checks/restored-checkout-smoke__20261110T133102599176Z__9bb39972809b/result.json` **RESTORED_CHECKOUT_SMOKE_PASS**，13条实际命令退出0（11条Git恢复/核对、2条file-only CLI），122份源码与原完整回归启动SHA完全一致。全程使用现有Linux Python环境、无远端fetch或安装依赖，不是新环境安装或macOS/Windows原生运行。

隔离证据根下实际run **`AE-S5-01__20261110T133118314861Z__f06d2af51a8d`**，原件在上述目录`generated_evidence/synthetic/RUN_ID/`；raw/计划53/53，全部指标与原polyline_turns断言逐值一致，SYNTHETIC来源保留，M11仍null。F01在`figures/r001/`、F02在`figures/r002/`，各有PDF/600dpi PNG/sidecar；`reports/r001/`有paper/defense、来源和结论限制。不是规范主证据根的新物理重复，不增加31卡/66资产分母。临时checkout已经删除，生成证据、全部实际argv/PID/退出码/stdout/stderr及源码胶囊保留，原工作区与两子模块未改。

恢复过程的三次失败原件分别保留于`checks/restored-checkout-smoke__20261110T132631379592Z__b8696af306fd/`、`...__20261110T132825534656Z__caf76d6d3b93/`和`...__20261110T132951806890Z__93de7fd34f98/`，均已封口：前两次Git因root所有源.git的信任检查退出128；第三次克隆实际成功，但本地恢复辅助脚本将结构化Git结果当commit字符串，checkout退出128。修正只在忽略目录的恢复驱动读取实际stdout、通过进程专用临时Git配置精确信任原路径；真实全局Git配置未改。最后复用第三次已克隆的对象继续，不重做正式raw或覆盖失败记录。

最终两幅原PNG和两份PDF的实际Poppler渲染已打开复核，`artifacts/auv-evidence/visual_review/restored-checkout-final__20261110T133341691194Z__2d791dcb3b8c/review.json` **AGENT_VISUAL_CHECKED_DIAGNOSTIC**；每幅PDF确认为1页、两条实际pdftoppm命令退出0、PNG约600dpi、完整53点窗口/中文/来源/结论限制可读。人工出版与论文页终审NOT_RUN，未写入论文/PPT。完整工具包回归继续原unit，尚未据本smoke宣称全量终态。

## AE-S5-01 当前软件完整基线封口（2026-11-10）

上述复跑已实际正常终止。`artifacts/auv-evidence/route_acceptance/route-regression__20261110T131611226114Z__12d0b9eb20c9/acceptance.json` **PASS**，终态UTC2026-11-10T13:43:39.490027+00:00：pip check、完整证据工具包pytest、项目audit三条实际命令均exit=0。XML实际 **715 passed / 0 failed / 0 skipped**，26个测试模块，1473.035秒；验收总elapsed=1639.659秒，包含源码快照/原件保护/审计，不能把总时长当pytest时长。全部argv、PID、开始/退出、stdout/stderr/XML、环境、源码胶囊与seal同目录。

这是当前`tools/auv_evidence/tests`的完整包回归，包含68项route、G003的20项纯方法和10项制品测试及既有解析/指标/出图/证据组件；不是整个仓库、原生ROS消息26项、DDS、目标平台或硬件的完整回归。原617项为此前版本历史基线；129项工作流相关、75项最终定向及其他重复组均保留各自范围，不相加。11月8日SIGTERM中断原件继续INTERRUPTED，最终计数仍不可用，不被本次PASS覆盖。

18个原场景raw/config/原指标的2393项保护SHA均未变，所有规范指标与原工作流相同，没有重采或重标原raw。项目audit `artifacts/auv-evidence/audits/audit__20261110T134339313986Z__d252b3c27066/audit.json` integrity_status=PASS、errors=[]。工作流父seal SHA仍为4cac5a55a349c79cc1c9b50be860f54a475d50937f6bf840f1b99d9648d389b1；当前122份源码与新验收自身胶囊及恢复前快照相同。源码覆盖包、同机恢复smoke、原失败记录和两轮视觉审查各自独立保留，不冒充715项中的额外通过数。

终态独立读回 `artifacts/auv-evidence/checks/route-regression-terminal__20261110T134416053274Z__cb87994ecace/result.json` **PASS**：逐项核XML/三条退出、父工作流、当前/封存源码、18run保护、旧中断原件、覆盖包的122项源绑定、实际恢复smoke及三次失败seal、视觉结果。先实际确认MainPID=0/SubState=exited/ExecMainStatus=0/Result=success，再停止本轮临时unit；停止后unit not-found/inactive/dead。此停止是清理已退出临时服务，没有中止测试或系统更新。

最后检查点/独立读回的固定接手索引为 `artifacts/auv-evidence/development/route-following/checkpoint-writer-20261110.log` 与 `checkpoint-readback-20261110.log`；两条命令在主回归真实终态后依次执行，实际输出给出新检查点和读回目录。检查点更新AE:CHECKPOINT当前基线，归档当时双账字节与122项源码；独立读回再核原账/快照、715项XML及全部父证据，不改旧run、旧seal或原中断结论。

AE-S5-01有向折线的本轮软件日志合同已OFFLINE_VERIFIED；M03仍仅已核文档结果，M11物理结果null，V01仍缺数据。31个最小recipe不是整个执行书完成：独立3D参考、部分科研对照/语义表、目标只读采集生命周期仍有软件工作；真实有效profile/源clock/任务锚、G003/G002、Jetson HANDOFF及实物结论继续OPEN/NOT_RUN。下一安全软件工作优先完善AE-S3-04只读采集器的生命周期/时间与原文字节记录并用离线替身验收，再补3D参考与科研表；实际目标接口/profile继续待核，不运行设备或更改设置。目标保持active，field_release_authorized=false。

## AE-S3-04 只读进程与原文接收补充（2026-11-10，验收进行中）

接手冻结 `artifacts/auv-evidence/development/tegrastats/preflight__20261110T140158143565Z__57b8162855b5/` 保存原三根文件、122份源码、根/子模块Git状态、cached origin差异及旧Jetson benchmark原件；根HEAD仍cf006843306ac4595030cbd9dc4ccb88cfec0f7d，cached ahead7/behind0，未fetch，两个子模块pin与工作区均未改变。既有论文/治理/私有未提交内容保留，未自动暂存/commit/push、未安装或升级依赖。

实际新增 `tegrastats_capture.py / tegrastats_fixture.py / run_tegrastats_acceptance.py / tests/test_tegrastats_capture.py`，接入ae/core/pipeline/ledger，入口和字段见[TEGRASTATS.md](tools/auv_evidence/TEGRASTATS.md)。固定本地生产者与目标精确绑定分开；保留原`collect --live-passive`拒绝，目标x86主机在Popen前拒绝。已有parser、信号上下文与不可变证据链被复用，旧ROS benchmark只读冻结、没有运行。仅本次owned process group的TERM/KILL/wait；原文双流、read偏移/哈希/实际接收钟、全部坏行与部分退出保留。native源钟/计数/丢失未知，采样/时钟/计算关联及目标开销对照未闭合。

首轮非最终诊断真实exit=1，**29 passed / 2 failed / 0 skipped**，127.21秒；两项失败是测试把Python3.10的Signal枚举字符串与日志中的十进制编号直接比较，实际中断与子进程回收已有收据。已改为整数编号比较；原日志/XML与信号复诊封口在`development/tegrastats/initial-diagnostic__20261110T142028311291Z__eeda8471b3f3/`，不改写PASS，初诊未全局冻结源码，不冒充最终验收。

当前实际工作流 `artifacts/auv-evidence/tegrastats_acceptance/tegrastats-workflows__20261110T141534323346Z__435c44489a74/`，driver PID36162，工具会话50912，日志`development/tegrastats/workflows-20261110.log`；冻结126份源码，仍RUNNING，不能据当前进度宣称完整通过。已实际产生四个SYNTHETIC run：

| 场景 | run | 实际采集终态 |
| --- | --- | --- |
| normal | AE-S3-04__20261110T141559279849Z__4a76c6411426 | EOF / child0 / CLI0 |
| invalid | AE-S3-04__20261110T141826272938Z__e8e5fd571068 | EOF / child0 / CLI0；6行全部保留，CPU可用2行 |
| nonzero | AE-S3-04__20261110T142054572921Z__8e4657ad358d | NONZERO_EXIT / child7 / CLI2，部分证据保留 |
| ignore-term | AE-S3-04__20261110T142322067418Z__62013f65833f | STDOUT_IDLE_TIMEOUT / child-9 / CLI2，TERM后KILL并wait |

normal M01=42℃/3行，invalid M01=42℃/2可用行（全部6行）；末尾未终止`cpu@99C`没有计入峰值。四场景M02/M03因缺native源钟/同次求解而null，不将批量接收间隔当采样间隔。公共结构校验与逐测量可用性分开，分析总状态PARTIAL，不构成Jetson或实物验收。

normal/invalid的四幅原600dpi PNG和四份PDF实际Poppler渲染均已打开审查，`visual_review/tegrastats-capture__20261110T142201253186Z__51f40f21222a/review.json` AGENT_VISUAL_CHECKED_DIAGNOSTIC；四条实际pdftoppm正常退出，PDF各1页，中文可读，无伪造连接线/多GPU频率平均或空求解填零。人工出版/论文页终审NOT_RUN，未写入论文/PPT。其余两场景当时仍在工作流出图/报告阶段，未据此补写实际看图结论。此时715项仍是修改前基线，新模块相关/完整回归须继续读取实际job终态，不与初诊或旧结果相加。

### 工作流终态与长文本修正

上述driver已实际exit=0，`tegrastats-workflows__20261110T141534323346Z__435c44489a74/acceptance.json` PASS：29条命令均符合预期，其中nonzero/ignore-term的CLI2和目标/live-passive拒绝2共4条；XML **116 passed / 0 failed / 0 skipped**，pytest1005.58秒，验收elapsed1732.646秒。四个原run均完成两次analysis、F01/F02 PDF/600dpi PNG及双报告，全部保护不变；旧18路线的2,393项保护SHA和126份当时源码一致。该116项包含40项新采集测试，仍不代表后续修正版本完整回归。

补充隔离复诊 `development/tegrastats/parse-bound-original__20261110T144001404221Z__a85c582109c7/`：实际固定未知长token输入，在2秒wait上限后kill/wait，真实child exit=-9，elapsed2.006秒，原adapters SHA694410040c5fcd480a075e45be3b0d9999ce6223a6d76d5304993ace27fe9626。原helper的input_bytes标为64009多计1字节，实际argv字符串为64008字节；保留原封口值并在此更正，不改变原超时/退出结论。

`adapters.py`现以完整标签边界避免逐字符重试，capture在调用parser前排除超长/未终止尾行；原标准字段和旧default指标不改。新目标gate另拒绝setuid/setgid，未来通过实际硬件/profile核对的只读REAL路径为read_only_measurements（本机没有生成此类run）。复诊 `development/tegrastats/parse-bound-fixed__20261110T144815578862Z__efc395902b00/` 同64008字节输入实际exit=0，elapsed0.252244秒，新adapters SHAdc68c2bb447a325d9618f0bfa7bf724f329f6b0b3a228bc6cbf861b4f829d450；仅一个具体反例的修复检查，不声称所有输入/目标CPU的性能界。

`development/tegrastats/final-boundary.log`与XML实际 **13 passed / 0 failed / 0 skipped（31 deselected）**，25.29秒，工具进程exit=0：11种只检查合同、不执行工具的目标绑定/权限条件，实际隔离长token，以及实际子进程超长尾行→规范run→analysis原件保留。最新源码完整包回归尚未据此宣称完成；下一步仅复用上述四原run追加analysis并验证原指标一致，再跑完整包。检查点writer已新增该验收分类和精确父工作流绑定；不重采、不重做旧图或覆盖报告，目标保持active。


最终版本完整回归已实际启动：`artifacts/auv-evidence/tegrastats_acceptance/tegrastats-regression__20261110T144931900419Z__ce3e2a590a2e/`，driver PID81742，工具会话26726，启动UTC2026-11-10T14:49:45.511574+00:00，126份源码已冻结。日志`artifacts/auv-evidence/development/tegrastats/regression-20261110.log`。当前RUNNING，继续同一job；只追加四原run的analysis并逐值核原指标，不重采或覆盖原件/旧图/报告。此前116和13不是本job最终结果，最终XML/退出/审计/封口及检查点尚待记录。


### 本轮源码移交与文档入口复核

新源码覆盖包 `artifacts/auv-evidence/handoff_packages/evidence-source-overlay__20261110T145235206718Z__674038f384a6/` 的 result.json 为 ARCHIVE_READBACK_PASS。压缩包911579字节，SHA-256 `88540f1643a2b379dc1f17ee2063ab937e6f48913520495e6cd433e6d4af5f1b`；152个成员逐字节读回，包含126份与正在完整回归的冻结源码一致的文件、18份模块文档及根三文件当时的records副本。Linux CPython3.10环境下观察29包、30条生效依赖边全部满足；这不是wheel哈希锁或跨系统依赖解析证明。

该包打包时完整回归仍RUNNING，原包明确保留RUNNING_SEPARATE_JOB，不事后改写。需要相同完整根HEAD和子模块pin后应用overlay；不包含raw、媒体、论文、私有材料或Git配置。新126份源码包的全新checkout运行尚NOT_RUN；此前122份包的同机恢复smoke仅保留原范围，不能升级为本版本或macOS/Windows原生通过。

`artifacts/auv-evidence/development/tegrastats/docs-entries.log` 实际命令exit=0：文档资产488，历史断链5，当前活动入口与本轮范围断链均0。根/子模块再次只读检查：暂存区为空，两个子模块工作区及pin不变，cached origin/main ahead7/behind0，无fetch。既有论文/治理/私有并行修改原样保留；本任务执行书禁止自动暂存/commit/push的要求继续适用，不能将当前根工作区称为干净。


### 完整回归失败与实际信号吞失修复（非PASS记录）

`tegrastats-regression__20261110T144931900419Z__ce3e2a590a2e/` 已实际退出1，XML **757 passed / 2 failed / 0 skipped**，2311.82秒。两项均为实际SIGINT/SIGTERM测试，捕获结果STDOUT_IDLE_TIMEOUT而非INTERRUPTED；driver在第5号pytest失败后停止，第6号audit未运行，没有acceptance.json。原failure.json、job终态、XML/全部流和126份冻结源码已封口；不得把这个目录继续称为RUNNING或全量PASS。独立观察 `artifacts/auv-evidence/development/tegrastats/full-failure-observation__20261110T153205043727Z__87f86c76bcf1/` 保存实际会话26726退出1及两份失败采集原字节、read和退出收据。

不改源码复诊：完整collection仅执行双信号2失败（757 deselected，12.66秒），单模块1通过/1失败（42 deselected，6.42秒），带独立信号状态插件2失败（757 deselected，12.90秒）。对应日志/XML及signal-probe-events.jsonl在development/tegrastats；目标SigBlk=0、双处理器均已安装，信号实际发向collector，不是目标未回收或枚举字符串错误。不能归结为完整测试collection或单纯放宽超时解决。

根因已实际复现：`development/tegrastats/selector-signal-original__20261110T153403834866Z__8c2739d3b20d/` 中两种真实self-signal都被selectors.EpollSelector.select内部的except InterruptedError捕获，调用者仅得到空事件。原标准库方法文本、实际PID/信号/时长/修复前源码SHA已封口，probe实际exit0表示成功复现缺陷，不表示采集器通过。

现为采集器新增CaptureInterrupted(RuntimeError)，共享recorder.interruption_handlers接受可选exception_type，其他记录器默认InterruptedError不变；采集器只捕获专用异常为INTERRUPTED。新增两项实际selector等待信号测试，并保留原双信号collector测试。`development/tegrastats/signal-fixed.log`/XML实际 **6 passed / 0 failed / 0 skipped，45 deselected**，2.36秒，工具会话12816退出0。该定向范围含原记录器双信号、collector双信号与新selector双信号，不相加为完整回归。

修复后原126项源码包不再与当前三个已修改源文件一致；保留旧包原seal及当时RUNNING_SEPARATE_JOB声明，不升级为当前版本。下一完整回归另建目录、冻结新126份源码并复用四个原run，仅新增analysis；原raw/图/报告不重做。新完整结果、覆盖包与检查点尚待实际执行，目标active、field_release_authorized=false。


修复后的新完整回归已实际启动：`artifacts/auv-evidence/tegrastats_acceptance/tegrastats-regression__20261110T153615098647Z__b42ccc6aabc9/`，driver PID105885，工具会话51279，日志`artifacts/auv-evidence/development/tegrastats/regression-signal-recovery-20261110.log`。126份源码冻结，新增采集测试现46项；最终总数只读实际XML，不按预期推断。当前RUNNING，继续同一job，不重采四原run，不改旧失败seal。定向复诊的原日志/XML/插件与新源码胶囊由`development/tegrastats/signal-recovery-targeted.log`给出封口位置；该记录仅为6项修复验证，完整回归另算。


修复版本源码覆盖包 `artifacts/auv-evidence/handoff_packages/evidence-source-overlay__20261110T153706533850Z__3996fb116923/` 已实际exit0并逐字节读回152成员，915702字节，SHA-256 `160e020cf90dfdc294fb01b6e86fe688e3a2b976b695cf06f09516bc62edc896`；126份源码与新完整回归冻结清单相同，18份模块文档、29包/30条生效依赖边保留。旧覆盖包对应旧版本，不能替代本包。新包打包时完整回归仍RUNNING，继续保留该历史声明；新checkout/全新环境及macOS/Windows原生运行NOT_RUN，物理重复0。实际日志`development/tegrastats/source-package-signal-recovery.log`，工具会话34969退出0。

信号修复定向证据 `artifacts/auv-evidence/development/tegrastats/signal-recovery-targeted__20261110T153648394995Z__975d6e545824/` 已实际exit0封口，保存三组失败/间歇复诊、独立插件、6项通过XML和126份新源码胶囊。该封口状态TARGETED_FIX_PASS_FULL_PENDING不冒充完整回归终态。新的最终独立读回将同时检查原完整2项失败、修复前selector反例及修复后6项范围，不删除原负结果。


### 修复包的隔离checkout实际恢复与smoke

新包生成时fresh_checkout_runtime=NOT_RUN保留为当时事实；随后已实际完成本地新checkout验证。`artifacts/auv-evidence/checks/restored-tegrastats-checkout-smoke__20261110T154046607860Z__e76ebe0e5393/result.json` **RESTORED_CHECKOUT_SMOKE_PASS**，工具会话85465实际exit0。13条命令全部0（10条本地Git恢复/核pin，1条pytest，2条CLI），126份源码与新完整回归冻结清单逐项一致。pytest实际6 passed/0 failed/0 skipped；这6项与原定向相同范围，不相加。只使用现有Linux CPython3.10环境与本地Git对象，无fetch、依赖安装或实际设备，不是macOS/Windows原生验证或全新环境安装。

隔离证据根run `AE-S3-04__20261110T154058121147Z__864765b66aac` 保存于上述目录generated_evidence/synthetic：固定normal生产者正常EOF、直接子进程exit0且已回收，原文3行，M01=42℃/3行，M02/M03仍null。实际CLI完整链生成AE-S3-04-F01/F02的PDF/600dpi PNG/sidecar与paper/defense报告，source_kind=SYNTHETIC；此隔离smoke不增加主31卡/66资产或物理分母。临时checkout已删除，源工作区/子模块未变；精确信任只在进程专用临时Git配置，真实全局Git配置不改。

随后实际打开两幅原PNG及两份Poppler PDF渲染；`artifacts/auv-evidence/visual_review/restored-tegrastats-capture__20261110T154341657868Z__4c3bed5a03dd/review.json` **AGENT_VISUAL_CHECKED_DIAGNOSTIC**。两条pdftoppm实际exit0，PDF各1页，PNG约600dpi；中文/单位/来源可读，CPU和模块功率只画接收钟散点，多GPU频率不取平均，空求解层不填0，无标签重叠/裁切。smoke原result中的看图NOT_RUN是封口当时状态，不改写其seal；本独立审查补充后续观察。人工出版/论文页终审仍NOT_RUN，未修改论文/PPT。完整回归继续同一job，本恢复smoke不冒充完整终态。


## AE-S3-04 中断后的同源码恢复（2026-11-11）

上轮已修复selectors吞掉InterruptedError的实际缺陷并完成6项定向及隔离恢复smoke，这是已落地进展；末次轮询曾确认原回归活跃。当前重新接手核对发现原会话51279为Unknown process id，driver PID105885与pytest PID114310均不存在，原目录 `tegrastats-regression__20261110T153615098647Z__b42ccc6aabc9/` 无job终态、failure、acceptance或最终XML。原stdout停在85%后一部分，**最终pytest计数和OS退出码均未知**；不能据点数、旧RUNNING段落或工具句柄消失写PASS。当前机器boot起点实际为2026-11-11 12:58:13本地时间；此观察不用于猜测原退出信号。

`artifacts/auv-evidence/checks/tegrastats-interruption-recovery__20261111T050025556858Z__b840507eee00/result.json` **STOPPED_WITHOUT_TERMINAL_RECOVERABLE**：完整复制旧中断目录，逐文件SHA相同；归档当前根三文件字节，126份当前源码与旧冻结完全一致，四原run/旧18路线2393项保护均未变。保留已实际退出0的pip check和四条原件追加分析；不重采raw、图或报告。恢复脚本及实际exit0日志在`development/tegrastats/recover_interruption.py`和`interruption-recovery-20261111.log`。

再次只读核根Git和相关子模块：HEAD仍cf006843306ac4595030cbd9dc4ccb88cfec0f7d，cached origin/main ahead7/behind0，暂存区空，两个子模块工作区干净；既有论文/治理/私有改动保留。本轮未fetch、安装/升级依赖、自动暂存/commit/push或操作设备。

确认旧进程已不存在后启动临时用户unit **auv-tegrastats-regression-20261111T0501.service**，实际MainPID=4369、ActiveState=activating/SubState=start（Type=oneshot），这表示执行中而非PASS；ExecMainStatus的初始0不能作终态。原CLI仍regression --reuse同一已封口四场景工作流，UTF-8/Agg/禁pytest自动插件环境不变，源码保持冻结。实际日志 `artifacts/auv-evidence/development/tegrastats/regression-recovery-20261111-service.log`；systemd-run工具会话88812仅用于观察启动客户端，最终以unit真实终态、job终态和XML一起核验。此服务只运行离线证据测试，不自动重启或调整系统设置。新验收目录由最新job.started.json对应PID4369定位；稍后仅追加实际目录，不改旧封口。仍保持field_release_authorized=false，目标active，3D参考/科研表及真实目标缺口未完成。


本次用户unit对应的新完整验收目录为 `artifacts/auv-evidence/tegrastats_acceptance/tegrastats-regression__20261111T050055475355Z__3e48320bbe40/`，job.started.json实际PID4369。继续该job并冻结126份源码；现有修复包/6项定向/隔离checkout smoke与当前源码仍逐项一致，因此不重建覆盖包或再次采集。最终源码包仍为`evidence-source-overlay__20261110T153706533850Z__3996fb116923`，包内原RUNNING_SEPARATE_JOB为打包当时历史，不代表旧中断回归终态。最终独立读回将另核本次PASS及完整中断副本、两组原失败和原始seal。


## AE-S4-03 剩余3D参考的软件接手审计（2026-11-11，尚未实现）

只读审计 `/home/zmem063/auv_console_python/AUV-Master-Project/artifacts/auv-evidence/checks/reference-3d-gap-audit__20261111T050609726134Z__3c6d8e19f035/result.json` **SOFTWARE_GAP_CONFIRMED_NOT_IMPLEMENTED**，实际脚本exit0，原脚本 `artifacts/auv-evidence/development/reference-3d/audit_existing_reference.py`。冻结现行平面评估器/说明/测试和 `common/sensor_extrinsics.py` 原字节。实际执行确认：显式空间scope、平面profile的三元素杆臂/平移均拒绝；仅在平面记录追加nav_up/reference_z仍只得到原水平RMSE=.5m，不能据此声称3D评估。

实际复用原 `base_position_to_sensor_world` / `depth_at_sensor` 做独立手算检查：body ENU=(10,20,-5)m，杆臂body=(1,2,3)m，R_nav_body=[[0,0,1],[0,1,0],[-1,0,0]]，输出sensor ENU=(13,22,-6)m、正向下传感器深度6m，均与手算一致。此单例是已有函数方向/符号核对，不是新3D算法、pytest组或物理参考验证；不增加31卡/66资产分母。

后续实现合同：保持旧平面scope/指标定义，显式新增空间profile/单位和指标；严格验证SO(3)方向、三维外参/杆臂及3×3协方差。用独立参考姿态回收body原点，不能使用被评导航姿态消除误差；传感器位置协方差与参考/标定/姿态/时间比较界分开。保留原生整数ns/clock/boot及映射区间、来源独立/同session/分离标定窗口、全部计划缺测与失败分母和不跨失联邻接时长。近竖直body前向轴的ENU yaw需显式可观测门槛，未定义不能填0。实际复用common函数时须把其原源码纳入run胶囊；当前冻结126份验收源码未依赖新3D入口，不在回归期间修改它。

状态仍PLANNED/NOT_RUN_FOR_SPATIAL_ADAPTER；需要空间夹具→raw→严格校验/指标→图/报告→台账及同版测试，才能标OFFLINE_TESTED。真实装置/标定/独立参考、Jetson/源clock/独立反馈缺口仍OPEN/HANDOFF，field_release_authorized=false。当前主线继续等待同版本AE-S3-04用户服务回归终态；本审计不替代完整测试或关闭3D缺口。


临时服务的实际启动配置已封口于 `artifacts/auv-evidence/development/tegrastats/service-launch-observation__20261111T051127658808Z__34cde61daeac/`：两条systemctl命令实际exit0，保存unit原文、ExecStart、工作目录、显式UTF-8/Agg/PYTHONPATH环境、无限启动超时和RemainAfterExit。状态START_CONFIGURATION_OBSERVED_NOT_TERMINAL，仅证明启动配置，不作通过证据。最终终态/清理固定日志入口为`development/tegrastats/service-terminal-20261111.log`；只有job/XML和unit实际正常终态匹配后才运行观察脚本并停止已退出的本任务unit，不停止执行中的测试或系统更新。


## AE-S3-04 当前软件完整基线终态（2026-11-11，Asia/Shanghai）

完整回归 `artifacts/auv-evidence/tegrastats_acceptance/tegrastats-regression__20261111T050055475355Z__3e48320bbe40/acceptance.json` 实际 **PASS**，终态UTC 2026-11-11T05:29:11.950381+00:00，driver PID4369已不存在；临时用户unit auv-tegrastats-regression-20261111T0501.service 的真实终态已核为正常退出0。7条实际命令全部exit=0：pip check、四个原run追加analysis、完整工具包pytest、项目audit。最终XML **761 passed / 0 failed / 0 skipped**，27个测试模块，其中新采集模块46项；pytest XML时长1433.975秒，验收总elapsed=1675.401858秒，两者范围不同。

验收仅覆盖当前 `tools/auv_evidence/tests`，不是整个仓库、原生ROS/DDS、目标硬件或macOS/Windows原生回归。此前116项工作流、13项定向和旧715项是各自历史范围，不相加。最初29通过/2失败的诊断、原parser超时及修复后收据继续保留，不被新PASS覆盖。

四原run仅新增派生analysis，原指标逐值相同；raw/config/原来源胶囊/旧图/报告未重做。旧18路线2393个保护SHA均未变，126份当前源码与本次冻结胶囊逐项相同。实际审计 `/home/zmem063/auv_console_python/AUV-Master-Project/artifacts/auv-evidence/audits/audit__20261111T052911765855Z__b2cdad30dadd/audit.json` integrity_status=PASS、errors=[]，31卡及既有资产分母不变；原始来源仍SYNTHETIC，M02/M03继续null，没有新增物理重复。

检查点和最终独立读回固定日志入口为 `artifacts/auv-evidence/development/tegrastats/checkpoint-writer-20261111.log` 与 `artifacts/auv-evidence/development/tegrastats/checkpoint-readback-20261111.log`。在主回归实际终态后依次执行；日志给出实际生成的检查点/读回目录及退出结果。检查点归档本双账和126份源码；独立读回核XML/7条退出、父工作流/4条预期拒绝、四原run及旧路线保护、源码覆盖包、视觉审查、原诊断失败与两份永久文件精确字节。只有这些实际命令终态可作为检查点完成依据，本段不是预先断言通过。

本轮AE-S3-04前台采集生命周期与原文/接收钟分析软件合同已OFFLINE_TESTED；真实Jetson/profile/测点、源采样钟、同次计算关联/额外开销以及macOS/Windows原生运行仍HANDOFF/NOT_RUN。独立3D参考与科研/语义表仍有软件工作；G003源时刻、G002独立执行反馈及真实物理结论继续OPEN。下一安全软件工作优先补既有参考评估的3D合同或科研表；不连接设备、不启动ROS/控制链、不改变许可/固件/BMS/电源/频率/风扇。保持field_release_authorized=false，目标active，不宣称整个执行书完成。


终态独立观察 `artifacts/auv-evidence/checks/tegrastats-regression-terminal__20261111T052938329273Z__3f17072fd090/result.json` 已实际exit0封口：清理前unit的MainPID=0、active/exited、Result=success、ExecMainCode=1（正常退出）、ExecMainStatus=0；原systemd-run会话88812实际退出0。随后只停止已退出的本任务临时unit，查询为not-found/inactive/dead，三条观察/清理命令均实际0。没有中断执行中的测试或系统更新。主acceptance SHA为48c49c1d4ac4ec24f5bc8e66fc8bffcef540f7e36c01f8fa4f189dbd4714973f，原757/2失败和后续无终态中断仍按各自状态保留。

工作区收尾 `artifacts/auv-evidence/checks/tegrastats-worktree-closeout__20261111T053119059542Z__7039216a9a74/result.json` PASS_WITH_TASK_AUTHORIZED_UNCOMMITTED_WORK：源码126份与本次验收相同，根暂存区空、cached ahead7/behind0，两个子模块保持原pin且工作区干净。根工作区仍含本任务和其他会话的未提交工作；执行书禁止自动暂存/commit/push，未将其称为干净，也未改动并行论文/治理/私有内容。源码覆盖包及实际隔离恢复smoke为本地移交入口。重启后再次核当前29个已安装依赖版本，均与包内观察版本一致；未安装/升级依赖。

以下检查点/独立读回完成状态仅以固定的checkpoint-writer-20261111.log和checkpoint-readback-20261111.log真实退出及其封口result.json为准；此后不再追加双账，保证检查点副本可逐字节读回。3D参考接手审计保持SOFTWARE_GAP_CONFIRMED_NOT_IMPLEMENTED，接下来按上述合同实现空间评估/科研表，不能以本次761项代替这些尚未写出的软件能力。


## AE-S4-03 空间参考实施开始（2026-11-11）

先冻结 `artifacts/auv-evidence/development/reference-3d/preflight__20261111T053946136725Z__9b07854c0707/`：根三文件完整字节、此前761项PASS的126份源码胶囊及8个原平面run的5320项全文件保护SHA。当前HEAD与子模块pin不变、cached ahead7/behind0、暂存区空，其他会话论文/治理/私有内容保留。新阶段允许在旧检查点已归档的基础上继续追加双账；旧检查点是历史版本，不再声称其双账副本等于后续新阶段当前文件。

新增spatial_reference.py及test_spatial_reference.py，接入原fixture/analyze/plot/report/ledger；旧八个平面场景和default不变，新spatial_*显式adapter与空间scope。原common/sensor_extrinsics.py只读复用，加入今后run源码冻结。原CLI命令不增加设备操作，空间字段/公式/图号/前提与负例见tools/auv_evidence/SPATIAL_REFERENCE.md及docs/INDEX。

位置、完整SO(3)姿态、ENU航向按量独立资格；共同来源/时钟/标定失效撤回共同参考，位置或协方差缺失可保留已独立合格的姿态；近竖直/角界无法限制航向时仅该量null。保留M03水平、M04条件yaw、M05水平最大误差；M08三维RMSE、M09垂向RMSE、M10三维最大误差、M11姿态夹角RMSE、M12姿态界，M13/M14航向/姿态点覆盖，M15/M16各自邻接时长覆盖。所有分母含完整计划缺测/失败，不拟合/插值或跨缺口。

矩阵方向R_NB=R_NL R_LS R_SB，原杆臂函数只用独立参考姿态；位置协方差仍仅传感器，不伪装body总协方差/估计器CI。比较界含源/标定/杆臂与有界时差项；yaw界依据前向水平投影而非把SO(3)角界直接当yaw界。ENU上向不是已核水面深度。实际字段和数值容差/来源前提在模块说明，真实装置/标定/原件/clock映射仍NOT_RUN/HANDOFF。

当前IMPLEMENTING：新旧参考模块定向测试已实际启动，日志development/reference-3d/initial.log、XML同名；真实终态待核，不把761旧基线当当前新代码通过。后续需新空间场景CLI完整链、原平面原件复算、实际PDF/PNG审查、充足同版回归和检查点。field_release_authorized=false，目标active，未接触控制/设备或安装依赖。


### 空间字段登记与定向结果

initial.log/XML实际89 passed/0 failed/0 skipped，80.21秒（空间45、旧平面44）；后续registered.log/XML实际98 passed/0 failed/0 skipped，79.54秒（空间54、旧平面44），包括近零/近pi姿态夹角、variant登记保留旧字段/图号及缺失profile结构拒绝。association-final.log/XML实际2 passed/0 failed/0 skipped、52 deselected，69.69秒，仅原件复用/报告与竖直F02/分量CSV制品范围。重复组不相加，尚非全量。

登记初次temp.replace实际exit1，errno26 ETXTBSY；原registry SHA与preflight仍相同。保存原归档/新提案后逐字节比较、定向写入/fsync、解析与全内容核对，实际update_registry.py退出0；记录在development/reference-3d/registry-update-20261111.json/log。原子失败不计pytest失败或改成成功，原始工具未提供PID故明确null。新scope_variants只追加AE-S4-03空间字段/公式/renderer，metric_ids追加至M16，31卡/66资产和所有原F/T/其他卡保留；旧平面field_contract/公式不覆盖。临时提案文件保存副本后删除自己的可再生成temp，其他会话内容未动。

新增run_spatial_reference_acceptance.py支持workflows/regression分阶段：全部14个空间数值场景、每例CLI分析+完整run并验证两次派生一致，原8平面run仅追加分析、逐值比指标并保护所有既有文件。相关模块定向与整包回归分别保存XML/每命令实际PID/argv/退出、全局冻结源码、原件保护和父seal。write_checkpoint接入新分类，workflows相关测试不能升级为整包，regression不重建raw。源码即将冻结到workflows终态，尚未宣称该阶段通过；field_release_authorized=false，真实参考与Jetson等目标仍HANDOFF。


### 未知原生时钟的实际负例、中断与修复

额外边界复诊 `development/reference-3d/unknown-native-clock-reproduction__20261111T061901462935Z__c9d49d01de20/` 实际发现：reference_clock_map与记录的原生clock/boot均None仍被apply_map按“相等”接受，位置覆盖1、三维RMSE=sqrt(.29)m。原结果/旧spatial_reference与clocks源码已封口；这是实际缺陷，不作正确时钟关联证据。

因此主动向本任务unit auv-spatial-workflows-20261111T0611.service 的main发SIGTERM，driver捕获InterruptedError并保存failure，实际父进程exit1；没有停止系统更新或设备。`spatial_reference_acceptance/spatial-reference-workflows__20261111T061204352058Z__feab15ef9dc7/` 原工作流保持INTERRUPTED，15条已启动命令仅14条有退出0收据，第15条子进程最终退出未知；未执行pytest，无最终测试计数，不写完整14场景PASS。原8平面兼容复算均已完成、原始5320文件SHA未变；新原型仅no_reference完整链完成，dropout中途停在图revision，原件/图/派生保留。

中断观察与完整目录副本封口在 `artifacts/auv-evidence/checks/spatial-clock-interruption__20261111T062449552818Z__33090e815f28/`。原型run为AE-S4-03__20261111T061555981723Z__67a5302be84e和AE-S4-03__20261111T061803907411Z__c15c723adb14，后者figures/r002未封口，作为未完成诊断保留；不能重写raw补新字段或升级为新schema验收。新工作流将保护这些已有文件，但不把缺原生导航绑定的原型当当前合同重新分析。

共享clocks.apply_map现在要求非空且非UNKNOWN/UNVERIFIED/None等占位的clock/boot；相等未知不成立，旧平面/媒体调用同样受保护。空间profile另要求native_clock_binding_version=1、navigation_native_clock_id/boot_id，每行须匹配；reference_clock_map目标clock/boot必须绑定该导航原生域。接收COMMON钟、两侧原生钟和规范评价域分开，不把接收boot当导航boot。registry定向追加字段并升至1.8.1，旧1.8.0及最初1.7原件归档，其他卡/资产不覆盖。

`native-clock-fixed-probe.log`给出修复后独立封口目录：同样未知参考身份被空间profile拒绝，旧平面相应覆盖0、误差null。`native-clock-fixed.log/XML` 实际139 passed/0 failed/0 skipped，73.66秒，覆盖空间、旧平面、共享clock与video。一次拼错venv路径的启动实际shell exit127，根本未执行pytest；原错误单列clock-fix-path-error.log，随后使用已核实venv310-20261103，没有安装/换环境。

下一次新工作流才验证完整明确绑定的数据；原失败/原型/中断不改写PASS。SourceKind仍SYNTHETIC，实际装置/原生钟身份与标定未知项Handoff不关闭，field_release_authorized=false。


修复后的完整工作流由临时用户unit auv-spatial-workflows-20261111T0639.service实际启动，MainPID65874，Type=oneshot的activating/start表示运行中而非PASS。目录 `artifacts/auv-evidence/spatial_reference_acceptance/spatial-reference-workflows__20261111T064019015834Z__451b8d728e60/`，日志development/reference-3d/workflows-native-clock-recovery-20261111-service.log。源码冻结到该job真实终态；旧原型全部文件也纳入prior_reference_protected，不删除、不补写原始字段，只有修复后的新合成场景可用于当前明确原生绑定的验收。启动命令--no-block返回0只表示排队成功，终态须读unit/job/XML/acceptance。旧已退出失败unit在保留真实exit1后reset-failed，现not-found/inactive/dead；没有停止执行中的其他服务或系统更新。


### AE-S4-03｜完整空间工作流终态与实际绘图修复

`spatial_reference_acceptance/spatial-reference-workflows__20261111T064019015834Z__451b8d728e60/`实际PASS：53条命令exit0，14种空间SYNTHETIC完整链与8份既有平面复算一致；相关8模块pytest实际197 passed/0 failed/0 skipped，301.95秒，不是全工具包。源码冻结132项、既有7838文件保护不变，31卡最终审计errors0，`audits/audit__20261111T072421735789Z__cab64e8a5969/`。acceptance SHA=68c370620c435d6a4ceac8981d35a331d83bb4cd10ca8df0a15675ad94abc1ad。unit MainPID0/active-exited/Resultsuccess/ExecMainCode1/Status0已实读封口后才清理自己的已退出unit，见checks/spatial-reference-workflows-terminal__20261111T072434692095Z__693135ad7c60。

冻结期间额外复诊发现NED导航被指标撤回，却仍画在ENU轴下；旧复现保留development/reference-3d/invalid-nav-plot-reproduction__20261111T065415593168Z__370fb1c46630，不能解释为正确坐标证据。终态后修复新旧F01自身位置资格、缺点断线和空间profile校验；缺参考或缺导航姿态不隐藏有效位置。视觉检查还发现missing-nav-attitude/position的F02说明压参考界线，现移到轴外，不删仍成立的参考界。模块文档/INDEX/HANDOFF已同步。

首轮新旧模块定向实际133 passed/2 failed/0 skipped，102.27秒；两失败为新增测试误将所有原生stamp设为1s，1s计划点真实合格却被预期全空。仅将该测试输入改为窗口外100s后，实际135 passed/0 failed/0 skipped，109.90秒；首轮日志/XML保留render-gate-fixed.*，修正后render-gate-corrected.*，重复范围不相加。独立修复复诊复用已封口default原件副本改NED，绘图有限导航点由7降0、覆盖0；复用missing-nav-attitude派生验证注释移出数据区。原PNG与PDF实际渲染共4图已打开，无裁切/压线，探针及看图封口development/reference-3d/render-gate-fixed-probe__20261111T073048589837Z__9a4d51ae6ffd。第一版诊断helper误用不存在core.write_records退出1，错误和空目录观察保留，不计pytest或掩码失败；修正后实际exit0。人工出版/论文页NOT_RUN，无TeX/PPT改动。

全量复用已由用户unit auv-spatial-regression-20261111T0733.service启动，MainPID203614；目录spatial_reference_acceptance/spatial-reference-regression__20261111T073133384440Z__9cd29dbcc884，日志development/reference-3d/regression-render-gate-20261111-service.log。当前RUNNING，启动--no-block返回0仅是排队；等待真实XML/acceptance/OS退出，不能预填全量计数。SOURCE_KIND仍SYNTHETIC、physical_trials0、field_release_authorized=false。


### 当前空间源码覆盖包与独立checkout恢复

新覆盖包 `artifacts/auv-evidence/handoff_packages/evidence-source-overlay__20261111T073406977681Z__17ebbaa00033/`实际压缩成员读回PASS：160成员、1008416字节，SHA256=28e5fb9f5004438a19b757c4dfb9fb05568b32e4a6ff448f4b9a4e1abab02d2f；包含同版132源码/配置、20文档/依赖辅助及打包时三份根记录。已安装29包的30条生效依赖约束满足，仅本机版本观察，不是wheel哈希锁或新环境安装。打包时全量job仍RUNNING，包内状态保留该历史事实，不能改写为已通过。

`checks/restored-spatial-checkout-smoke__20261111T073503174760Z__7d3f3b6c2b78/`实际PASS：13条命令exit0（10条本地Git、26项navigation_plot测试、fixture和完整run），同HEAD/两个pin与132源码SHA一致；沿用已安装Linux Python环境，不fetch、不改全局Git信任。新的spatial_default SYNTHETIC原件7条，水平.5m、垂向.2m、三维sqrt(.29)m、SO3/yaw .02rad，双图PDF/600dpi PNG和报告齐全，封口完整，临时独立checkout已清理。26项是135定向组的子集，复跑不累加独立用例或物理次数。恢复图原PNG与实际PDF渲染共4图已打开，文字/单位/口径可读、无裁切，见visual_review/restored-spatial__20261111T073703941630Z__f383e4568269。人工出版/论文页、macOS/Windows原生与真实装置仍NOT_RUN。


### AE-S4-03｜同版全量复用真实终态与空间软件阶段收口

`artifacts/auv-evidence/spatial_reference_acceptance/spatial-reference-regression__20261111T073133384440Z__9cd29dbcc884`实际PASS：25条命令均exit0，8份原平面与14份已封口空间原件只追加分析，指标与父工作流逐值一致。完整tools/auv_evidence/tests实际858 passed/0 failed/0 skipped，XML为同目录pytest.xml，实际总job耗时3784.077秒，逐命令argv/PID/stdout/stderr/退出均保留。该同版全量替代“当前RUNNING”状态，不把此前197相关组、135定向组或26恢复子集相加。acceptance SHA=c62c4ed86cc588aa5b35018475bb2ae471c854aad7cd650597cc1723dced33a4。

全量父workflow的14场景仍为SYNTHETIC，不新增物理重复；原型时钟缺陷的中断/未封口派生和全部失败收据仍保留。源码132项与全量冻结一致；已有7838文件保护不变。最终审计`artifacts/auv-evidence/audits/audit__20261111T083451193531Z__b7b765e0c639`errors0，31卡/66预登记资产保留。已实际观察unit退出0后才清理自己的已退出unit，见`artifacts/auv-evidence/checks/spatial-reference-regression-terminal__20261111T083833741276Z__4871ef2141b9`，没有停止其他运行任务或系统更新。

全部14场景按当前renderer只追加F01/F02与双报告，`artifacts/auv-evidence/checks/spatial-current-figure-refresh__20261111T074353995471Z__96efb84e9afa`实际FIGURE_REPORT_APPEND_PASS，42命令exit0；逐值指标不变，原件及全部旧文件13692项SHA不变，旧图不覆盖。该unit也已真实exit0后清理，见checks/spatial-figure-refresh-terminal__20261111T080949707715Z__62ce85aaf78a。最新F01包含独立导航绘图资格/逐点排除原因，F02注释已移出数据区，声明参考界不删改。

当前8类代表场景（default/no_reference/dropout/整条导航缺失/仅缺姿态/仅缺位置/竖直/坏协方差）的16幅图、原PNG及实际PDF渲染共32图均已打开；读回索引`artifacts/auv-evidence/checks/spatial-current-visual-index__20261111T081253591741Z__6fc5cbe02dbd`。其他6种负例仅声明自动导出/画布/哈希/指标检查，不声称逐一人工看图。独立恢复checkout的26项测试、完整默认CLI与4图视觉证据及同版132源码覆盖包另见上条记录；包内RUNNING/NOT_RUN为打包时历史状态，后续恢复和同版全量证据单独附上，不重写旧包。人工出版/论文页仍NOT_RUN，无TeX/PPT修改。

Git收尾`artifacts/auv-evidence/checks/spatial-worktree-closeout__20261111T083834232501Z__1c88b0a90f75`：HEAD不变、index空、两个子模块pin/工作区干净，按执行书禁止自动commit/push保留本任务及其他会话未提交更改。SOURCE_KIND=SYNTHETIC、physical_trials=0、field_release_authorized=false；空间软件合同阶段通过，真实装置/独立来源/标定/原生钟与垂向基准仍HANDOFF，整个执行书目标保持active。

下一项仍是语义表及原字段/时钟责任核对。只读盘点16表中12表仍直接导出normalized，不能当科研汇总全部完成；协议预审checks/protocol-table-source-preaudit__20261111T074608082289Z__11e2a810dad0冻结72个parser返回字段、69个wire表达式，确认现行二进制指南与解析器存在字节序/帧头偏移/校验范围/参数类型冲突。该预审不构成T01验收，也未改生产协议或现行指南，后续按冻结源码与独立golden字节整理，不沿用指南中的错误映射。G003、G002、Jetson G001及macOS/Windows原生等既有缺口不关闭。


## AE-S0-02-T01 新阶段开始：字段/时钟语义表

已保存新阶段preflight：artifacts/auv-evidence/development/protocol-table/preflight__20261111T084807320947Z__ac73bd31f957。前序132源码/两永久记录与上一检查点均无变化，两个旧测试unit已实际inactive/dead，不重启旧任务。当前HEAD cf006843306ac4595030cbd9dc4ccb88cfec0f7d，缓存origin/main ahead7/behind0，未fetch/index空。

CODEX执行书完整重读；PLAN/OUTPUT原件与前次封口逐字一致，复核本卡、PCAP/bag合同和当前状态。已复核原解析器：BE、5字节帧头、header包含在checksum范围、混合int32/int16参数；上下行舵角现有缩放不同、orientation/internal_pressure和告警字节/32位字重叠，均应作为源码语义/别名展示，不自动认定固件错误或改生产协议。T01目前多为逐packet或interface汇总，完整字段/时钟角色表尚未实现；开始补代码/文档与测试，当前IMPLEMENTING，不引用858旧基线证明本阶段新代码。


### AE-S0-02-T01｜已执行工作流通过，同版完整回归待终态

实际代码 `protocol_table.py` 已接入 generic/PCAP T01 与双报告；`freeze_contracts.py`/registry 1.8.2 只追加本表合同，31卡/66资产/既有field_contract/metric_ids/其他变种保留。registry变更前原字节、提案和并发SHA检查见 development/protocol-table/registry-update__20261111T091110614770Z__4c6e05005499。原 common/protocol.py、enums.py、physics.py 和生产控制链未修改。

当前源码表152行：WIRE_FIELD72（下19/上53）、FRAME_RULE8、PARAMETER_SLOT24、RAW_ONLY3、CONSTANT8、EXTERNAL_CLOCK_OR_EVIDENCE8、ENUM_VALUE29；PCAP另加各捕获接口行并保留capture_interfaces.csv。字节依赖自带protocol.py源路径/行，枚举声明源行指向enums.py。已审SHA变化拒绝沿用旧语义；单位是源码声明，firmware_match=UNVERIFIED、physical_unit_verified=false。generic维持原下行范围，PCAP沿用raw冻结源/selector/decoded，bag仍为topic/schema/log-time表。

前置相关回归实际134 passed/0 failed/0 skipped，257.00s，development/protocol-table/pre-workflows.xml/log；其中新表29、PCAP61、bag18、ledger5、offline21。正式冻结工作流 `artifacts/auv-evidence/protocol_table_acceptance/protocol-table-workflows__20261111T091858354846Z__a5e16880d392` 实际PASS：32命令均exit0、108定向用例0失败0跳过，XML104.29s、总job1060.668568s；136源码/配置冻结。108是134的子集，不相加；初始22与扩展29也是开发迭代，不增加独立用例。

复用13份既有S0-02原件（generic1、PCAP9、历史bag3），不新建验收raw、不增加物理重复。全部旧M逐值不变、6221旧文件SHA不变，generic M01仍1/3，PCAP保持已选子集/未知选择分列、M03无精确丢包率。总审计 audits/audit__20261111T093638741875Z__2c594e608465 实际PASS/errors0，31卡/66资产保留。acceptance SHA=1b4f6f42c2bd0db0424b746b410211eb169b79e1bfdbe32e6db49edbfa55f558。

真正终态见 checks/protocol-table-workflows-terminal__20261111T093659798027Z__7e5019301e7a：unit MainPID0/active-exited/ExecMainCode1/Status0/Resultsuccess，原PID329704已不存在，才清理本任务已退出unit。独立进程 checks/protocol-table-workflows-readback__20261111T093700967337Z__5828d637aeac 实际PASS，再核136源、13表/合同/观测、每个字段跨度/类型/别名来源、全部旧文件和108 XML；未把启动时Resultsuccess当终态。

三个代表F01（bag/generic/PCAP）实际重绘并打开原PNG，visual_review/protocol-table-cli-figures__20261111T093114101279Z__42dce869873e 已封口：标签/单位/来源/边界可读，PCAP三有效/两拒绝保留。沿用150dpi PNG/SVG诊断recipe，不称PDF/600dpi论文发布验收，最终人工出版复核仍NOT_RUN，无TeX/PPT修改。docs/internals/05_binary_protocol.md已按实际BE、5字节header、含header的checksum和混合整数槽重写；移除无来源“7处固件偏差”，旧指南保留preflight。README、docs/INDEX、internals/INDEX及PROTOCOL_TABLE.md同步；docs_governance --check-entries exit0，490资产、active/in_scope断链0（全库5项历史断链未修）。

补充非默认比例development探针：nonzero-profile-normalized-probe__20261111T092342388598Z__851f1990f6cd，手工120RPM帧、原PCAP decoder与profile scale30、字段表均保留nominal4%，不是实测推力。前两个开发helper因缺profile schema/id、以及把尚无record_id的pre-normalization记录传给规范API而exit1；各自failure.json/原字节已封口保留，未修改生产代码或验收raw，失败不改写为PASS。

同版完整验收已启动：unit `auv-protocol-regression-20261111T093803`，启动收据 development/protocol-table/regression-launch__20261111T093803288541Z__7a67298b7408。该job先真正复用13份原件追加分析/报告，再执行完整tools/auv_evidence/tests及总审计；当前RUNNING，无完整XML/最终退出，不沿用前空间阶段858当本阶段通过。运行期间不改136项冻结源码。旧检查点仍是历史，待完整终态后才运行新checkpoint/readback。

G003源采样传播、G002同会话独立动作/钟、Jetson G001、真实固件/原始来源/单位与macOS/Windows原生仍OPEN/HANDOFF。当前11张其他generic表仅列待逐项语义审计，不能因generic导出就一概判失败或称全部完成。physical_trials=0、field_release_authorized=false，整个执行书目标保持active。按执行书禁止自动commit/push，保留本任务及其他会话未提交内容，无全局Git信任修改、依赖升级、ROS/DDS/网络或设备动作。


源码交接新包 `artifacts/auv-evidence/handoff_packages/protocol-source-overlay__20261111T093919770508Z__88cb3bdfc2e2` 实际ARCHIVE_READBACK_PASS：172成员、1576236字节、136源码/配置及26文档辅助；archive SHA=a6d05829c40b0143fab127ae7ffbe7bc17b7cebe6f0acb8640ca4d2803ed8d47。打包时三份根记录保留完整回归RUNNING/未有终态的事实；包内工作流PASS108不是完整回归结论。旧Linux29包/30边观察的每包版本在打包时仍匹配，未做全新环境安装。本新包未做独立checkout执行或macOS/Windows原生运行，不沿用旧空间包的恢复测试证明本包。

真实运行观察 `checks/protocol-table-regression-running__20261111T093920493382Z__67c39786b17b`：unit auv-protocol-regression-20261111T093803、PID372339实际存活/activating，136源与父工作流一致；当时完整pytest尚未开始，最终acceptance/XML均不存在。当前regression目录 `artifacts/auv-evidence/protocol_table_acceptance/protocol-table-regression__20261111T093804026017Z__b24378f0199e`，保留原job继续，不重启、不改冻结源码；后续须核对真实退出、XML与所有原件，再刷新检查点。


### 协议表源码包独立恢复，以及重启后的全量验收恢复

`checks/restored-protocol-checkout-smoke__20261111T094422010806Z__c9ef99d9c1b2` 实际RESTORED_CHECKOUT_SMOKE_PASS：本地固定HEAD与两个pin恢复、覆盖包逐成员校验、136源码/配置完全相同；14命令均exit0（10条本地Git、pip check、29项protocol_table测试、fixture和完整run）。新SYNTHETIC默认run AE-S0-02__20261111T094437714678Z__ccbcec5e4845位于该check/generated_evidence，仅为恢复smoke，3原始帧、1解析成功/2拒绝、M01=1/3/M02=2/M03=null；152行T01和双报告齐全，原图PNG已打开，见visual_review/restored-protocol-png__20261111T120858934667Z__a34166bc4b6e。29项为已知134相关组子集，不增加唯一用例或物理重复。临时checkout已清理，复用现有Linux环境；fresh install/macOS/Windows原生仍NOT_RUN。新包内创建时NOT_RUN是历史事实，后续成功另记，不改包内旧记录。

前条“完整验收RUNNING”已成为历史：原regression__20261111T093804026017Z__b24378f0199e在2026-11-11T09:48:09Z收到SIGTERM，failure.json为INTERRUPTED，job.terminal.json记录FAIL；unit历史journal明确driver退出1，当前unit已不存在，不能把默认MainPID0/Status0当成功。没有pytest命令/XML；24条已开始命令中23条实际exit0，11run断言完成，最后analyze子进程408789的OS退出码未知。旧失败目录与其未封口derived/r003（14文件，无analysis_manifest/seal）原样保留，不升格PASS。

真实停止观察 `checks/protocol-regression-interruption__20261111T120545411343Z__53e5bb665c0d` 已封口：driver372339及最后子进程均不存在，136源与全部旧文件未变、原failure/terminal哈希及user unit journal齐全。信号发起者UNKNOWN。只读开机观察 `checks/protocol-recovery-boot__20261111T121047966924Z__5e90be276450` 显示之前boot ed69130a8e0b4ec1bca4ccc74eb42c6b的用户journal截止17:48:09 CST，新boot e595bb2d-d1c1-48fa-8742-d7dee6878305起于20:02:02 CST；本任务未执行重启。恢复job与旧job分别保存耗时，不据此组合连续本机钟或性能统计。

未因观测超时重启；在已证实真实停止后，新增外部恢复驱动development/protocol-table/resume_interrupted_regression.py，原136项canonical源码保持不变。恢复目录 `artifacts/auv-evidence/protocol_table_acceptance/protocol-table-regression__20261111T120842431147Z__7bf37f6c14cc`，unit `auv-protocol-regression-recovery-20261111T120841`，新driver PID4573。它核对父workflows、停止观察和partial封口，复用11个完成run及23份完成命令收据，只追加2个未完成PCAP的分析/报告，再实际执行完整tools/auv_evidence/tests与总审计。未完子进程不推定exit0，旧partial保留NOT_FINALIZED；外部驱动字节另存验收目录并校验，不混入136项已冻结源。

当前恢复RUNNING，无最终完整pytest/acceptance；需等真实终态、完整XML、独立读回后才刷新checkpoint。整个执行书目标保持active，G003/G002/Jetson G001及原生目标缺项不关闭，physical_trials=0、field_release_authorized=false。


### 剩余表的内容核对与S0-04原档恢复预审（冻结源码外执行）

`checks/semantic-table-current-content-audit__20261111T121943145796Z__299b405b1497` 已完成只读逐项核对：11张原表、57条既有SYNTHETIC记录全部保留，原CSV/sidecar/metrics逐份快照；原件不改，136项协议阶段源码不变。该审查不是新的完整回归，也不扩大实物证据。

- 5张现有夹具内容已支持其有界声明：S1-01两通道身份/方向反例，S1-03完整请求/撤权/零命令/数值反馈时间线，S4-01五项未确认/无签名现场条件，S5-03完整恢复前提示例及改善质量仍HOLD，S5-04六行/五唯一ID/2成功+失败/中止/无效各1及duplicate标记。M01=2/5的无效尝试仍在分母，重复导入不当独立重复。不要仅因输出normalized就重写这些表；实际控制链、原生设备和物理独立性仍HANDOFF。
- 5项内容缺口：S0-01需把责任声明绑定实际冻结class/API与未知原PID/STM32；S0-03需分开四条声明转移和真正源策略/有效部署缺项；S0-04需真实哈希/可读/恢复检查记录；S2-02需区分观测值与量程/带宽/标定/阈值来源；S2-04需明确时间/流覆盖/drop/restart汇总及缺失的目标运行期/阈值。优先一起补有意义的表合同，不借此变更旧M或生产保护。
- S6-05已有axis/cover值、原生条件列和拒绝原因，四行axis=[null,2,null,null]、cover全null、M01=.25/M02=0/M03=null正确；缺的是axis_depth/cover显式m单位与角色/假设元数据，适合小幅补充，不重写公式或称真实声磁融合。

`checks/s004-existing-archive-preaudit__20261111T121228642138Z__783a596f55e8` 实际LOCAL_ARCHIVE_RESTORATION_PREAUDIT_PASS：原S0-04档案105文件/1118280字节恢复到临时目录、逐文件SHA/既有seal/JSONL可读性通过；8条SYNTHETIC原记录仍6收到/2未收到、声明drop最大1、声明余量最小1000000字节。这些数是夹具输入，不是实际队列/磁盘传感。仅对临时副本追加坏JSON和删raw文件，core.verify均拒绝、坏JSON独立解析失败；恢复原字节后再过seal。原105文件不变、临时副本已清理。该预审未替代正式AE-S0-04-T01 dispatch，断电持久性/现场采集完整性/全新平台仍未验。

协议恢复job已复用11run/23旧收据并实际完成两份剩余PCAP的4条追加命令，完整pytest已启动（子PID12590，进程需随时再次核实）；当前没有最终XML/acceptance。外部恢复目录/源码/中断历史沿上条记录，保持136冻结源不改，待同版全量终态后再进入上述5项内容+1项元数据的集中修改。G003/G002/Jetson G001、真实数据/原生目标及field_release_authorized=false边界保持，目标active。


### 完整pytest期间的台账隔离缺口（不改当前冻结源）

只读观察 `checks/protocol-ledger-isolation-finding__20261111T123249241887Z__0b87c0ad931f` 已封口：协议覆盖包中既有正文/非自动单元格仍完整保留为当前文档前缀，新增说明继续追加。AE自动块以及ledger.update_cards源码明确维护的9个旧种子表字段另算；当前全量pytest会暂时让这些字段指向隔离测试run，不可拿中间状态作为用户最终台账。最初只排除AE块的内联检查断言失败，因为漏识别了源码明确自动更新的旧种子run/status行；该失败假设及修正后的准确检查范围均保留，没有改变文档或把所有旧单元格说成未变。

具体源码依据：test_spatial_reference.py::test_actual_run_reuse_preserves_raw_and_freezes_original_helper设置临时AUV_EVIDENCE_ROOT后调用pipeline.report，但未隔离sync_ledgers；相邻报告测试一般已patch该副作用。下一源码阶段补该测试的隔离，保留test_ledger对临时文档的真实更新验证；候选补丁development/scientific-tables/spatial-test-ledger-isolation.patch仅起草，未应用。当前136源码及外部恢复驱动字节保持冻结。

本次完整回归真实结束后必须先对真实root数据运行pipeline.sync_ledgers，再写新checkpoint/独立读回，核对31卡/66资产、真实run路径和永久手写说明。旧已封口材料和未封口中断目录均不删改。该测试副作用是软件收尾项，不是实物阻塞，也不能用“全量PASS”替代台账一致性核对。


同类隔离缺口追加：`checks/tegrastats-test-ledger-isolation__20261111T123908275050Z__5fde3c0a02a3` 冻结test_tegrastats_capture.py源码，canonical夹具只改AUV_EVIDENCE_ROOT，test_canonical_invalid_lines_all_retained_no_energy_or_compute_claim调用report仍会更新真实root台账。仅从自己的pytest子进程读取PYTEST_CURRENT_TEST单一键确认当前用例，未导出全部环境。下一源码阶段同时隔离spatial报告测试和该canonical夹具；候选patch追加第二段，仍未应用。当前全量测试继续，结束后统一重同步真实台账。


### AE-S0-02-T01｜同版完整回归与独立读回已通过

`artifacts/auv-evidence/protocol_table_acceptance/protocol-table-regression__20261111T120842431147Z__7bf37f6c14cc` 实际PASS：完整tools/auv_evidence/tests共887 passed/0 failed/0 skipped，29测试模块，XML/实际pytest1637.72秒；恢复job总2134.127814秒。6条本次命令（两份PCAP的analyze/report各2、完整pytest、总audit）均exit0，另有23份前boot成功命令收据与11份已完成run断言逐SHA/内容复用。两个开机周期耗时不拼接，不推断旧最后子进程退出；旧failure仍INTERRUPTED，旧未封口r003/14文件保持NOT_FINALIZED。

136项canonical源码/配置与父workflows完全相同；外部恢复驱动独立归档SHA16c891e8b77715ec662731b1eb47d59f946eabb2625268e6c4cf1a12529def96。13份既有原件（generic1/PCAP9/bag3）全部旧指标逐值不变，恢复前12857个文件SHA不变；M03没有sender/boot/drop见证仍null，回显不是独立动作反馈。acceptance SHA938a1a6a76e9e6f3551cb0d2500823dccceed3098a168c4cd4be2c23e423b518；pytest.xml SHAfa44e59ebc1d64185389d441f2fbbc1370aa9fb977bb59e4977b78b0aa8e207b。887包含此前134/108/29相关组，不相加为新增独立用例或物理次数。

总审计 `audits/audit__20261111T124416151955Z__c76ccd34c4c3` PASS/errors0，31卡/66资产保留。终态 `checks/protocol-table-regression-terminal__20261111T124601116894Z__9ec5c1365826` 已实际观察MainPID0、active/exited、ExecMainCode1/Status0/Resultsuccess和旧PID4573不存在，才清理自己的已退出unit；现在not-found/inactive是清理后状态，不作原始成功证据。独立读回 `checks/protocol-table-regression-readback__20261111T124601770402Z__e2d1da649766` PASS：136源、13张表/源快照/观测/旧M、12857文件、887 XML、23旧收据、11复用run、旧SIGTERM/未知child及未封口残留的完整链均再核。

完整pytest进程12590真实结束后，`checks/protocol-real-ledger-resync__20261111T124259222214Z__49244340aa49` 实际REAL_EVIDENCE_ROOT_RESYNC_PASS：两账按真实185个已登记run重建、31卡/66资产可定位、自动卡/运行索引中测试临时路径为0；除明确自动区域和9个源码维护的旧种子字段外，正文/说明逐字不变。该185是已有文件run索引数，不是独立物理试次。此处及其后显式追加会使观察时根文档SHA成为历史，最终以随后的checkpoint封口为准。

协议表软件阶段完成记录 `checks/protocol-table-stage-completion__20261111T124858153221Z__3fc6e34ab895` 已封口；新覆盖包172成员与136源的独立checkout14命令/29项测试和原PNG复核仍有效，包内创建时RUNNING/NOT_RUN不反写。字节指南和字段/时钟角色合同的源声明与真实固件/标定仍分列，生产协议/控制未改。此阶段之外的5张表内容缺口、1项派生单位元数据和2处测试台账隔离补丁仍未实施；下一阶段先保存/核对新检查点，再集中修改，不能用本阶段887证明新代码。G003/G002/Jetson G001、真实原件/源钟/独立动作以及macOS/Windows原生仍OPEN/HANDOFF。physical_trials=0，field_release_authorized=false，整个目标保持active，未自动commit/push。


## 科研表内容与台账测试隔离补全（2026-11-11，新阶段）

前序协议阶段checkpoint__20261111T125124450019Z__b2b86a2100b6及其887项同版全量/独立读回保持历史不改。新阶段preflight `development/scientific-tables/preflight__20261111T130021940230Z__e5d37f565614` 已核136源/配置及两账与该检查点逐字一致，当前HEAD cf006843306ac4595030cbd9dc4ccb88cfec0f7d、缓存远端ahead7/behind0、index空、两子模块pin/工作区干净；旧unit已inactive/dead，保留其他会话论文/治理/私有更改。此后追加使旧两账SHA成为历史，不把887自动当作本阶段新代码验证。

本阶段复用baseline.freeze_capabilities/capability_table的已有AST责任审查、core的封口/hash/JSONL与临时复制检查，不重新发明控制/磁算法。目标是5项内容和1项元数据：S0-01责任绑定冻结class/API并保留原PID/STM32未知；S0-03分开声明转移与源码/有效部署的权限范围；S0-04输出真实初始采集包seal/可读/临时恢复检查结果（不把流覆盖率当档案完整），仅复制初始封口包含的raw/config/source/manifest/events，排除当前在写派生与后补媒体，不冒充整包迁机或断电持久性；S2-02逐rail描述观测值、未知量程/带宽/标定/阈值；S2-04按声明source/host/boot/clock分组保留覆盖、drop/restart及未知计划时长/阈值。S6-05只补axis_depth/cover等派生量m单位、角色及未知共同误差/独立埋深参考，原值/分项撤回/M03保持。

表用record_kind区分原观察/源责任/检查/分组汇总；保留全部原观察、无效/未知和所有分母，不把源声明、文件哈希或模拟接收计数当设备资格。S0源审查冻结到新derived内，不修改原raw。恢复只在本任务临时目录进行，文件数/字节/路径受限，异常保留FAIL/BLOCKED/NOT_RUN，绝不对原档做破坏测试。计数器最大观测值不是跨重启总丢失；时间窗仅声明分析坐标，不推断目标uptime或源时钟同步。

保持31卡/66资产、原M/F定义/数值及旧raw/派生不变；注册表只追加5表合同与1元数据合同，留原版本。已有5张满足有界fixture语义的表继续保留，避免无意义变换。接口仍用ae.py analyze/report，后续报告明确每表实际范围。同步模块README、docs/INDEX、验收和两账。

修正spatial报告测试和tegrastats canonical夹具的sync_ledgers副作用，保留独立test_ledger真实临时文档更新验证。独立测试覆盖源成员缺失/固件未知/任意路径拒绝，完整复制/缺seal/篡改/缺文件/边界与临时清理，分组/零值/负或重置计数/未知范围和阈值、S6量单位与旧值不变；保存实际命令/XML/退出。随后复用现有6类run追加CLI/代表F01/双报告、逐文件保护/逐值旧M核对，按实际改动运行充分相关及必要完整回归，再做审计/封口/独立读回。当前IMPLEMENTING，不预写PASS。

默认离线/硬件只读，无依赖升级、ROS/DDS/抓包/设备控制或生产保护修改，不自动commit/push。G003源时间传播、G002独立动作/时钟、Jetson G001、原始来源与真实标定及macOS/Windows原生继续OPEN/HANDOFF；field_release_authorized=false，整个目标保持active。


### 科研表首次正式流程的历史图像断言失败

首次workflows `semantic_table_acceptance/semantic-table-workflows__20261111T134149737550Z__07164cbc6393` 已真实退出1，封口FAIL；11条实际CLI命令全部exit0，前三类run断言完成，但AE-S1-01报告引用旧figures/r003，其旧render_check保留6个越界刻度标签，导致后续断言失败。pytest尚未启动，无XML，不能报告为测试通过或忽略失败。观察 `checks/semantic-old-figure-acceptance-failure__20261111T135438433722Z__0a99eb2d5028` 保存真实unit MainPID0/ExecMainCode1/Status1、原driver SHA与失败原因；只清理本任务已停止的失败unit。

该旧图的CSV/指标/原件检查已过，不是新表数值错误。调整正式验收驱动：11类复用run的所有适用F均通过当前生成器追加版本，五张兼容T及S6-05 CSV继续逐字核对，全部旧文件继续保护；不静默降低越界门槛、不改旧图。新驱动需要重新冻结，第一次140源仅作失败历史。随后重新正式workflow/同版全量回归，状态仍IMPLEMENTING；field_release_authorized=false。


### 初始根seal符号链接的已复现缺口与修复

只在临时SYNTHETIC夹具将根checksums.sha256换成指向相同外部临时字节的符号链接，观察 `checks/semantic-root-seal-link-probe__20261111T135800832430Z__5c7cc49b89ed` 显示旧实现错误PASS；真实既有run原件不改。第二workflows `semantic-table-workflows__20261111T135502823093Z__d285562c1e57` 因此由本任务显式SIGTERM停止，failure=INTERRUPTED，真实driver退出1。停止观察 `checks/semantic-root-seal-fix-interruption__20261111T135905389119Z__6aeb48b9eb65` 已核所有记录PID消失、保存启动/完成命令数；最后未记录的子进程OS退出码仍UNKNOWN，不伪造0；未开始pytest，无XML。已结束自己的unit后才修改canonical源，旧部分派生与FAIL历史保留。

archive_checks现于读取seal目标前拒绝根seal符号链接，已有普通成员/目录链接拒绝仍保留；新增存在/断开链接两例，检查不得读取链接目标。定向完整test_semantic_tables现45项，实际结果见development/scientific-tables/root-seal-fix.xml/log；须真实exit0后才据此升级。后续新140源workflow需重新冻结并执行所有11输入/适用图/双报告，之后必要同版全量及独立checkout。旧43项和前两workflow不证明当前版本；不减少分母、不改旧M/原件/生产保护，field_release_authorized=false。


### OT15现有导出入口的三类边界实跑（冻结源码不变）

`checks/ot15-font-and-long-label-probe__20261111T140257371116Z__468fcb0d361f` 独立外部驱动实际调用现有save_stage_figure/text_bounds；三条件为显式绘图刺激，不是新的登记实验/物理试次，不增加canonical pytest用例。临时测试证据使用专用AUV_EVIDENCE_ROOT，snapshot/sync_ledgers替身明确，未污染真实run索引或冻结的140源。正常Noto Serif CJK长中文标签换行后0缺字告警/0越界；故意将同一中文标签放到画布右外侧，检查器准确记录1条真实越界；DejaVu Sans无CJK字形时保存203条缺字告警出现次数（不是203个不同字形），边界0不等于字体可读。三种输出均保持NEEDS_REVIEW/human_visual_review=NOT_RUN。

实际打开三份完整PNG的观察 `visual_review/ot15-long-label-and-font__20261111T140343327194Z__83135f543b25` 已封口：正常标签可读；负例文字完全在画布外、缺字负例为方框，后两者明确不可发布。现有导出器尚无自动缺字门，告警由外部probe保存；本次不把一般text_bounds无越界当缺字检测，不声称跨平台字体或论文页终审通过。该实跑补充先前OT15 PARTIAL描述下的长中文/缺字行为观察；不是旧PNG重存为新实验，也不修改论文/正式图。

根seal链接修复后的45项科研表测试已真实exit0（2.44s，root-seal-fix.xml）；新workflow仍运行中，最终CLI/相关pytest/full结果均须以其后真实终态另记，field_release_authorized=false。


### 科研表workflows正式PASS与下一同版全量

`semantic_table_acceptance/semantic-table-workflows__20261111T135943899685Z__6ccc38600998` 已真实完成，34条命令全部exit0，11份既有SYNTHETIC输入、九份新F01 PNG/SVG、双报告及81项相关pytest（129.99s，0失败/跳过），job总耗时1211.433s；140项冻结源当前未变。3808份旧文件保护、全部旧M相同、兼容5表/S6-05 CSV逐字相同；两账pytest前后SHA一致。acceptance SHA `835fa1e6bbbe17ae42f78a43703a8b15fbe839861674d8477d8a390de7fe2835`。真实unit终态MainPID0/ExecMainCode1/Status0/Resultsuccess已由 `checks/semantic-table-workflows-terminal__20261111T142100937936Z__57d01695a6d7` 封口，然后仅清理自己的已完成unit。

九张新PNG均已实际打开，观察 `visual_review/scientific-table-cli-nine-figures__20261111T141353868363Z__0b0058fae255` 保存逐图SHA/sidecar与范围；S6-05只一个axis=2m点、cover全不可评价，原负例与声明分母保留。旧150dpi诊断PNG/SVG不升级出版图。接下来基于此PASS工作流真正复用11份结果启动完整tools/auv_evidence/tests，另做独立读回/源码覆盖包/本地新checkout；当前完整结果NOT_RUN，不以81代替全量，field_release_authorized=false、整个目标active。


## 科研表同版CLI、完整回归与源码覆盖包验证（实际终态）

workflows `semantic_table_acceptance/semantic-table-workflows__20261111T135943899685Z__6ccc38600998` 已PASS：34条实际命令全部exit0，11份既有SYNTHETIC原件复用，81项相关pytest / 0失败 / 0跳过，实际job耗时1211.433s。五张新内容表、S6-05只补元数据及五张兼容表逐项核对；全部旧M逐值相同，兼容5表和S6-05的CSV SHA逐字相同。九份适用F01均用当前生成器追加PNG/SVG，报告引用当前版本；旧图/原件/派生不改。当前分析源与采集时源分列，源码API不认证有效部署或原PID/STM32。

regression `semantic_table_acceptance/semantic-table-regression__20261111T142126464507Z__e791ba72a3f0` 已PASS：同一140项冻结源码/配置，真正复用上述11份已完成结果，不重建raw、不重复analyze/plot，新增3条pip check/完整pytest/audit命令全部exit0。实际XML 932 passed / 0 failed / 0 skipped，pytest时长2015.126s，job总耗时2390.994s；XML SHA `48e7fb8a42014bac77f1765a1b01a27066354570560c3240fcff6b3ed51aa5fc`。45项新科研表用例已包含其中，相关81和独立checkout45均为重叠子集，不相加。两份真实永久记录在相关与完整pytest前后SHA分别一致，spatial/tegrastats测试台账隔离得到实跑证明。

完整回归acceptance SHA `3c02f5d04cab64a03f354998461b47d6d1e2d91bd38217871ceb76173f7b6841`；独立读回 `checks/semantic-table-regression-readback__20261111T150155536968Z__0c30be35b885` 已核XML、每命令terminal/argv、8371个既有文件、11表/原记录/冻结源及父workflow seal。S0-04实际恢复仅初始采集包，保留三条文件检查PASS与清理结果，不把原接收比例.75当档案完整；根seal存在/断开符号链接均在读取目标前拒绝。S2分组完整记录/未知门槛、计数回退与量程未知，S6-05条件null与m单位全部保留。

新覆盖包 `handoff_packages/semantic-source-overlay__20261111T142126292550Z__f3b7301fa12b/semantic-source-overlay.tar.gz`：177成员、140源码文件、1549979字节，SHA `acb471e355a3abde64d2d4300c88dcd7d7fcf1e1ba45bbf3592a04dd1fcf20da`；压缩成员逐字读回。`checks/restored-semantic-checkout-smoke__20261111T142204411328Z__53110a631908` 在同HEAD/两子模块pin的独立本地checkout合并本包，实际14条命令、45项相关测试、8行S0-04 fixture到完整CLI及有界临时恢复均PASS；旧已有11份原件不在包内，该新fixture不是物理重复。临时checkout已清理。复用已有Linux依赖环境；requirements仅已安装版本/依赖边观察，不是wheel哈希锁/新安装。包创建时full/checkout NOT_RUN是历史事实，不反写包；新成功另由此独立记录绑定。

此前首次旧图断言FAIL及第二次根seal漏洞修复前主动INTERRUPTED均保留原seal/failure/未完成派生；未启动pytest、无最终XML的尝试不推算通过数。OT15三条件真实导出与实际完整PNG观察另见上文，不将缺字告警或NEEDS_REVIEW升格出版通过。上述图为旧诊断PNG/SVG，不声称新论文PDF/600dpi/TeX页终审。

此阶段仅软件/文件与合成声明验证，physical_trials=0，field_release_authorized=false。G003有效部署/源时间传播、G002独立动作与时钟、Jetson G001，以及真实原始来源/标定和macOS/Windows原生仍OPEN/HANDOFF；整个执行书目标与其剩余逐项完成审计分列，不自动关闭。无依赖升级、ROS/DDS/设备控制、生产保护更改或commit/push。下一步写最终检查点并独立读回当前两账/140源/审计，不修改已封口历史。


## 离线软件交付范围的最终核对

执行书§11 Round D明确“不要求当前有硬件才完成软件交付”，同时§13及用户约束禁止借此改变生产安全策略或操作设备。按这一授权边界，本次记录/导入/分析/绘图/报告/审计/交接的软件交付已完成：八项最低交付条件逐项核验见 `checks/execution-book-software-delivery-audit__20261111T150158538774Z__fdaae2bb40a2`，同版完整pytest 932 passed / 0 failed / 0 skipped，实际验收 `semantic_table_acceptance/semantic-table-regression__20261111T142126464507Z__e791ba72a3f0`。此前阶段中的active/NOT_ACHIEVED为当时状态；本条在实际完整回归、独立读回和交付检查完成后更新软件范围，不反写旧封口。

31卡/66资产、全部43个F和16个T的最小离线样例有文件与版本来源；7项实拍照片/视频仍BLOCKED_DATA。合成数据、已有SIMULATION回放、本机资源测量与非主机REAL数据严格分开，不能据此声称任何真实水下任务完成。图像NEEDS_REVIEW、人工出版/TeX页审查与跨平台字体资格不由此次检查签发；已完成的PNG实查范围单独保留。

AE-S3-02-G003仍OPEN：既有源码/方法体审计及反例已交付，旧链重打时间戳的问题及有效部署保护范围须独立评审；生产保护修复不在本次授权内，不能为清空BLOCKED_CODE标签擅改。AE-S3-02-G002仍需同会话原生clock/误差和独立动作反馈；AE-S3-04-G001仍需Jetson实际profile/测点/生命周期/开销。macOS/Windows原生、ROS目标集成、实物/水域和真实来源/标定仍NOT_RUN/HANDOFF。现有源码覆盖包与本机独立checkout只证明其实际Linux环境，不是原生目标验收。

后续可直接引用 AE-S3-02、F01、G003/G002 或 AE-S3-04-G001。下一条安全操作是 `python tools/auv_evidence/ae.py resume --id AE-S3-02 --dry-run`，按输出只读核已有原件/来源/profile/clock及反馈；不得由编号自动触发设备操作。physical_trials=0，field_release_authorized=false。源码/配置按执行书要求保留未提交，不自动commit/push；既有其他会话与本地私有材料保持原状。
