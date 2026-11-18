# AUV-EVID-S0S6｜计划侧详细内容

> 固定ID：`AUV-EVID-S0S6` · 初始版本：1.0.0 · 日期：2026-10-23  
> 当前性质：**正在实施的软件离线证据计划**。每张卡的“本轮接口与实施增补”和末尾运行索引记录当前接口；种子规划保留用于检查范围，不能视为实物完成。  
> 执行规范：`AUV-EVID-S0S6_CODEX_PROMPT.md`；实际产出：`AUV-EVID-S0S6_OUTPUT.md`。

## 1. 维护规则与事实边界

2026-10-24 仓库核实：HEAD `5c08821`，main 相对本地 origin/main 领先 2 次提交；未 fetch，远端服务器当前状态未确认。初始工作区仅根目录未跟踪说明，无已跟踪文件修改；两个相关子模块分别为 `c71ca94`、`4439784`，均干净（使用单次 safe.directory 参数查询，未改全局配置）。当前路径是 `/home/zmem063/AUV-Master-Project`，实际解析到 `/home/zmem063/auv_console_python/AUV-Master-Project`，主机 x86_64 Linux。本任务不自动提交、推送或公开项目。

本轮入口为 `python tools/auv_evidence/ae.py`；按执行书显式要求建立独立包，未移动 tools 原有脚本。新增文件/配置限定在 `tools/auv_evidence/`、`configs/auv_evidence/`；run、日志、图保存在忽略提交的 `artifacts/auv-evidence/`。`AUV_EVIDENCE_ROOT` 可以临时指向本地测试目录，不依赖 `/auv_data`。

收尾只读复核：HEAD 仍为 `5c08821`；本地 origin/main 已同指该提交，远端跟踪 reflog 在 2026-10-24 15:21:03 +0800 显示 `update by push`。本任务没有执行 commit、fetch 或 push；这是会话期间观测到的引用状态变化，不改写起始“ahead 2”的历史快照。

已复用：`common/protocol.py` 的解码/校验；`brain_linux/src/auv_bridge/auv_bridge/{arbiter,autonomy_guard}.py` 的纯核心；`AUV-Master-Mag/src/auv_mag_tracking/v2/fwhm.py` 的空间剖面算法。bridge 的 LOST 锁定仅按源码在夹具中显式建模，未启动 ROS 节点、bridge、Zenoh router 或任何执行链。现有 `tools/experiment_contract.py` 已审计，但其目录可覆盖和 worktree_state=not_evaluated 不满足本合同，保留原工具，新增 exclusive-create 和封口机制。

初轮待办为CSV/PCAP/仪器映射、实测时间映射与专用分析；现已补有界CSV/NPZ/PCAP、水平独立参考及31卡最小recipe，具体版本和边界见下表及各续接合同。真实来源/固件/profile/标定、跨主机时钟、3D参考与各卡完整科研条件仍缺。不可确认：STM32 独立转速/推力接口、当前目标固件、真实声学/海床参考、目标 Jetson 测点/权限及现场安全签认。全部保留缺项；历史 Jetson 日志只用于格式审计，本轮没有把历史包升级为目标验收。

实现合同：run.initial/final 使用 JSON 兼容 YAML；raw/config_snapshot 初次封口后校验 SHA-256，新分析/图/报告采用 r001/r002。每个 run 保存代码与配置的字节副本和环境版本；分析及图源另记当前代码哈希。CLI 离线审计钩子拒绝 socket connect/bind/sendto、shell 和 bridge 子进程；这是应用层隔离检查，不等于操作系统网络命名空间认证。`collect --live-passive` 因目标 profile 未核实明确拒绝，不计 PASS。

Jetson 尚未收口：**HANDOFF / AE-S3-04-G001**，详见 `tools/auv_evidence/HANDOFF.md`。本轮不改电源模式、频率、风扇、BMS、固件、PC104 或真实执行许可。

本文件回答“准备做什么、依赖什么、怎样记录、怎样算、怎样画、怎样验收、能说到哪里”。OUTPUT回答“实际做过什么、文件在哪里、哪些结论已经有证据”。二者必须同时维护，不能用规划替代产出。

先读取真实仓库AGENTS和已有入口，保护未提交修改。当前所有路径、命令、采样率、阈值、topic与设备能力均以Codex后续核实为准；本种子没有审计过真实仓库。已有历史数据不等于本账已经登记，台账未登记也不等于历史实验不存在。

原系统PC104/VxWorks与STM32的分工按源码和现场记录核验；用户已明确STM32主要推力分配。原有、本人新增、尚未确认的功能分开。新增记录工具不自动获得控制权；默认只做离线/被动读取。

### 1.1 固定编号

- 项目：`AUV-EVID-S0S6`，不随版本变化。
- 阶段/实验：`S0`–`S6` / `AE-Sx-yy`。
- 资产：`AE-Sx-yy-Fnn/Tnn/Pnn/Vnn`；指标Mnn；结论Cnn；缺口Gnnn。
- `AE-S3-02`固定为失鲜、断链与安全撤权；`AE-S3-02-F01`固定为对应的分层同步时序图。
- `AE-S3-04`固定为Jetson温度—功耗—计算时序关联。
- 图缺失先检查已有数据；补图不重编号。新aspect追加，历史版本保留。

### 1.2 所有实验通用数据合同

每次run记录session/run/experiment、UTC及本地时区、设备/固件/Git/dirty patch、参数/标定/阈值版本、场地/介质/负载、采样率、实际源文件、人工干预、退出原因和数据质量。原始数据不可覆盖，分析和出图写到r001/r002。

时序共同字段：`source_id, host_id, boot_id, clock_id, record_id, source_seq, source_stamp_ns, receive_monotonic_ns, receive_utc_ns, timestamp_kind, value_valid, missing_reason, source_file, source_offset`；拿不到就是null+原因。不同主机单调时间不得直接相减；无同步只算本机可证明的指标。

每个量明确原单位/转换、坐标系、测量或估计、来源、有效性、参考。无实际反馈不计算物理停止；无独立真值不报告绝对定位误差；无同基准海床参考不发布绝对埋深。synthetic图只供软件测试，必须显式标注。

### 1.3 阈值、重复和准入

阈值必须有来源/单位/版本/审查记录；未确认则UNSET，不能判通过。建议重复数只为实验规划，不是可靠性认证标准。成功、失败、中止、无效、人工接管全部登记，按run统计独立重复。

实物安全准入由现场人员确认，记录系统不签发安全许可。离线模型故障注入和真实动作隔离；不得因为软件已通过就进入下一真实阶段。

## 2. 共用底座与实施进度计划

| ID | 目标 | 当前计划状态 | 实际路径/接口待核实 |
|---|---|---|---|
| AE-C01 | registry、版本、run/session与来源追踪 | IMPLEMENTED | core.py；registry.yaml；保留旧版与 exclusive-create |
| AE-C02 | 文件/rosbag/被动协议/硬件适配 | IN_PROGRESS | bags.py只读MCAP/SQLite、csv_input.py显式CSV、instrument_npz.py有界ADC和pcap.py/pcap_container.py原生捕获文件/来源绑定已实现；真实来源/固件/标定/跨时钟及live-passive仍缺 |
| AE-C03 | 单位、坐标、时间与字段质量校验 | IMPLEMENTED | metrics.py、clocks.py、units.py；目标映射 UNVERIFIED |
| AE-C04 | 解码、分段、数据导出 | IN_PROGRESS | common/protocol.py + pipeline.py + recorder.py + instrument_npz.py + pcap_container.py；NPZ/PCAP有界回放已实现，大文件/分片与其他仪器仍缺 |
| AE-C05 | 指标定义、分母、前提检查 | IN_PROGRESS | safety.py、metrics.py、stages.py、health.py；31/31实验最小离线recipe；inspection_route.py补同次八层记录关联 |
| AE-C06 | 标准图、sidecar、视觉检查 | IN_PROGRESS | pipeline.plot/stage_plot；43/43 F图夹具；仍需语义/发布审查 |
| AE-C07 | PLAN/OUTPUT一致性与缺口审计 | IMPLEMENTED | pipeline.audit/sync_ledgers、ledger.py；不代表所有科研合同已满足 |
| AE-C08 | 合成夹具、隔离与离线回归 | IN_PROGRESS | 历史全量与后续分组测试分开保留；当前PCAP/UTF8恢复后完整证据包617项通过；旧方法配对556、529、493/3失败与恢复及本轮中断/Latin-1失败均按原范围另存，不累加重复项；OT15仍部分未测 |
| AE-C09 | 媒体与外部参考索引/同步 | IN_PROGRESS | media.py、video.py、external_reference.py：原件/PTS索引、有界同步及水平ENU/航向参考离线链已实现；真实独立参考、现场同步和3D评估仍缺 |
| AE-C10 | 论文包/答辩包与结论映射 | IN_PROGRESS | pipeline.report；31 实验有最小链和报告，未自动编辑论文/PPT |

执行顺序：先以AE-S3-02跑通一条最小纵向链；随后铺开S0–S6各阶段P0；再补硬件/磁数据P1与P2入口；最后审核缺图、实际接口与现场接手信息。

## 3. 全阶段登记表

| 阶段 | 定义 | 核心证据 |
|---|---|---|
| S0 | 原艇基线与记录基础 | 原有/新增边界、协议与时钟、原始记录完整性 |
| S1 | 单执行器调试 | 映射、实际响应、停止与已有健康测点 |
| S2 | 多执行器和整机集成 | 分配、并发供电、磁卫生、持续运行 |
| S3 | Jetson–PC104跨层联调 | 同会话链、失鲜撤权、deadline、温度功耗、记录开销 |
| S4 | 受控水域基础运动 | 条件记录、运动响应、独立参考、实际接管 |
| S5 | 自主导航和任务 | 航点/Zig-zag、能力与算法对照、恢复、重复性 |
| S6 | 磁感知与自主巡检 | 标定、主动横切、同次巡检、退化处置、绝对参考 |

阶段软件可并行；实物按人工准入递进。所有硬件能力和原始API映射尚待仓库/设备核实，不能将本表当完成度表。

## 4. 31个实验的详细计划卡

### S0｜原艇基线与记录基础

确认原系统边界、接口、时钟和记录完整性；不假定原艇已完成自主任务。

#### AE-S0-01｜原系统/新增系统与版本快照

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 哪些功能原艇已有，哪些由本人新增，哪些尚未核实？

**原始记录与实际映射：** 设备型号、接口与固件版本/哈希；Git commit 与 dirty patch；实际 PID 所在单元；STM32 推力分配配置；软件依赖；接口文件证据；照片索引。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 必需信息覆盖数/应有数；已确认、未确认、冲突项数。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：混入互相矛盾的旧说明、缺失固件版本和未提交代码，检查不能自动选最新文案作为事实。

**硬件接入前提：** 设备铭牌、舱内布局、实际接线与人员确认。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S0-01-T01` | 原有/新增/待核实功能与责任矩阵 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |
| `AE-S0-01-P01` | 原艇与新增设备原始照片索引 | 仅导入真实原图/视频及run同步索引；未拍摄时保持PLANNED |

**结论边界：** 可支持“完成版本盘点、功能归属与未知项登记。”；不能写“凭拓扑图宣称原 PC104 已有全部实时控制/安全功能。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S0-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S0-01 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S0-01
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S0-01-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S0-01:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `feature` | text |
| `attribution` | enum |
| `evidence_path` | path |
| `confirmed` | bool |

**指标定义：** M01=confirmed count / registered information items; M02=unconfirmed count. No firmware inferred.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S0-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S0-01 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```


**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。

**媒体索引（不增加独立试次；P/V实物验收仍未完成）：**
- `artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/media/r002/media_index.csv`；1项；SYNTHETIC；INDEXED_NEEDS_REVIEW。同步映射和区间/误差见同目录sync_marks.json；未知拍摄时刻不推断。
<!-- AE:CARD:AE-S0-01:END -->

#### AE-S0-02｜协议、时间基与数据质量基线

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 在不改变旧协议的前提下，原始包能否被准确解析并定位到时间域？

**原始记录与实际映射：** 原始包/pcap、捕获时间、方向、地址、长度、校验、现有序号、boot_id、clock_id；源采样时间和到达时间分开。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 解析覆盖率、有效/非法包计数、可验证的丢包率或仅到达间隔；时钟映射残差；错误单位与时间戳数。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：截断包、错误长度、校验错、序号回绕/重启、时钟跳变、未知字段；已知原始包 golden fixtures。

**硬件接入前提：** 已有协议/源码；只读分流或抓包权限。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S0-02-F01` | 包到达间隔与异常事件 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S0-02-T01` | 协议字段与时钟能力映射 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“对已核实协议实现解析及数据完整性评估。”；不能写“没序号仍声称精确丢包率；接收时间冒充采样时间。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S0-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S0-02 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S0-02
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S0-02-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S0-02:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `packet_hex` | hex_bytes |
| `direction` | enum |
| `arrival_s` | s |

**指标定义：** M01=valid packet count / all packets; M02=invalid count; M03=null without verified sender sequence/count. Delta arrival uses local fixture clock only.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S0-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S0-02 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S0-02-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S0-02-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。

**原生PCAP回放变种（本段指标语义优先于上方通用fixture公式）：** 严格解析冻结文件和显式selector所选UDP；原字节、偏移、坏帧、未知流量、profile/来源见证/协议源码均保留。S0 M01仅已识别所选UDP中的原生帧解析比例，M02仅该子集的拒绝数，M03网络丢包率不可评价。S3 M01–M06全部null；F01仅单捕获接口的观察坐标，F02因缺故障/时钟映射BLOCKED_DATA。
原始run：`SYNTHETIC_WIRE_CAPTURE_backward_time`；捕获SHA：`cdf1179c6f2405b3ffb221d083753b14d95c971925978bb6489ea9daa50c0710`；原件raw/original.capture。源采样/接收monotonic/UTC均null；设备uptime/DVL/echo不充当同步或独立动作反馈。来源声明不等于物理认证；完整合同与命令见tools/auv_evidence/PCAP.md。
<!-- AE:CARD:AE-S0-02:END -->

#### AE-S0-03｜原艇模式、人工操作与权限基线

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 原艇的指令来源、模式和接管边界是什么？

**原始记录与实际映射：** 指令来源/模式、人工事件、原始故障字与已核实语义、授权状态；反馈类型。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 合法/非法转移计数；可测切换延迟；未定义转移与状态缺失数量。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：合成正常/非法模式切换、状态缺失、人工接管事件；不能自动添加生产模式。

**硬件接入前提：** 原上位机操作说明和现场确认。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S0-03-F01` | 原艇模式与指令来源时间线 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S0-03-T01` | 原有权限及需补充的能力清单 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“复原已有模式与操作链，为新增自主能力提供基线。”；不能写“把人工遥控路线等同于自主算法性能对照。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S0-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S0-03 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S0-03
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S0-03-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S0-03:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `mode` | enum |
| `source` | enum |
| `transition_allowed` | bool |

**指标定义：** M01=count of explicitly declared disallowed transitions. Codes are fixture labels, not new production modes.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S0-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S0-03 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S0-03-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S0-03-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S0-03:END -->

#### AE-S0-04｜记录器完整性与归档恢复

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 记录能否开始、停止、异常中断后保留可检查证据？

**原始记录与实际映射：** run/session 元数据、记录器 PID、队列/丢弃计数、磁盘余量、分片、日志、启动终止与异常事件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 必需流覆盖率、内部丢弃量、文件可读率、缺失窗口、恢复结果、哈希一致性。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：空数据、低磁盘模拟、SIGINT/TERM、部分文件、进程崩溃模拟、同名输出；严禁填满真实磁盘。

**硬件接入前提：** 本地存储可先完成；不依赖艇体。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S0-04-F01` | 数据流覆盖与缺失时间窗 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S0-04-T01` | 归档完整性及恢复检查表 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“记录基础设施在已测试异常下保持可追溯。”；不能写“文件生成等于采集完整；元数据存在等于实验通过。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S0-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S0-04 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S0-04
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S0-04-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S0-04:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `stream` | text |
| `sample_received` | bool |
| `queue_dropped` | count |
| `free_bytes` | byte |

**指标定义：** M01=received scheduled samples / all scheduled samples; M02=maximum cumulative recorder drop count.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S0-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S0-04 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S0-04-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S0-04-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S0-04:END -->

### S1｜单执行器调试

逐通道检查映射、响应、停止和健康；软件先准备采集与分析，实物动作由现场授权操作。

#### AE-S1-01｜单执行器映射与方向

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 通道、物理推进器和方向是否对应？

**原始记录与实际映射：** channel_id、指令值/单位、现有接纳/回显、独立 rpm/位置或视频观察、手工事件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 映射核对结果；方向一致次数/有效动作次数；可观测反馈级别。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：交换两个通道、反号、只有命令回显无反馈；应识别证据限制。

**硬件接入前提：** 安全介质、物理隔离、现场急停和批准的动作方案。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S1-01-T01` | 执行器编号与正反方向核对表 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |
| `AE-S1-01-F01` | 指令与可用反馈时序 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S1-01-V01` | 通道标识与同步动作视频 | 仅导入真实原图/视频及run同步索引；未拍摄时保持PLANNED |

**结论边界：** 可支持“在已测试通道和介质条件下核验映射与可观察动作。”；不能写“回显值等于实际转速或推力。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-01 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S1-01
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S1-01-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S1-01:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `channel` | text |
| `expected_actuator` | text |
| `observed_actuator` | text |
| `command` | percent |
| `feedback` | rpm |
| `feedback_kind` | enum |

**指标定义：** M01=matched observed/expected actuator count; M02=command and independent synthetic RPM sign agree count. Echo-only denominator is 0 and result null.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-01 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S1-01-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S1-01-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。

**媒体索引（不增加独立试次；P/V实物验收仍未完成）：**
- `artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/media/r001/media_index.csv`；2项；SYNTHETIC；INDEXED_NEEDS_REVIEW。同步映射和区间/误差见同目录sync_marks.json；未知拍摄时刻不推断。
<!-- AE:CARD:AE-S1-01:END -->

#### AE-S1-02｜阶跃、死区与幅值响应

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 已知输入下的实际响应是否具有可测特征？

**原始记录与实际映射：** 指令、独立 rpm/位置/推力测量（实际有其一才用）、V/I、事件窗、负载介质。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 实际反馈的延迟、上升/稳定时间、死区、正反不对称；没有反馈时仅命令覆盖。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：已知一阶响应、带死区/饱和、无稳定平台、只有电流无推力；验证指标前提。

**硬件接入前提：** 安全阶跃幅值由现场/厂家确定；测力装置为条件项。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S1-02-F01` | 单通道阶跃输入与响应 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S1-02-F02` | 幅值—独立反馈特性及重复性 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“表征特定负载下可实测的执行器响应。”；不能写“PWM—电流曲线冒充推力标定；干转结果外推水中负载。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-02 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S1-02
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S1-02-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S1-02:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `trial_id` | text |
| `repeat_id` | text |
| `channel` | text |
| `command` | percent |
| `feedback` | explicit_feedback_unit |
| `feedback_unit` | enum |
| `feedback_kind` | enum |
| `feedback_independent` | bool |
| `command_source_id` | text |
| `feedback_source_id` | text |
| `command_clock_id` | text |
| `feedback_clock_id` | text |
| `mapping_verified` | bool |
| `mapping_id` | text_or_null |
| `mapping_error_s` | s |
| `calibration_id` | text_or_null |
| `voltage` | V |
| `current` | A |
| `load_medium` | enum |

**指标定义：** M01=finite recorded command samples/all recorded samples; M02=mean first observed 10% response time after declared step; M03=mean observed 10–90% rise; M04=mean first 2%-or-noise band entry remaining inside through full window with declared dwell. M05/M06=positive/negative sampled onset upper bracket with quiet lower bracket, not exact deadzone. M07=equal-weight signed asymmetry across fully eligible matched +/- amplitudes; M08=stable independent-feedback trials/ALL declared trials. Per-trial threshold brackets, clock bounds, missing/failed trials and baseline/plateau windows retained; current/echo/unknown clock cannot become motion, force or timings.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-02 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S1-02-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S1-02-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S1-02-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S1-02-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S1-02:END -->

#### AE-S1-03｜单执行器停止与撤权响应

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 撤销请求后，命令、驱动和真实动作分别何时变化？

**原始记录与实际映射：** 请求停止/急停事件、授权、输出命令、驱动状态、rpm/位置或带同步标记视频。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 撤权/命令归零延迟、实测转动衰减时间；视频估计附时间不确定度。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：命令立即归零但转动延迟停止、无动作反馈、不同时间域；禁止输出虚假的物理停机时间。

**硬件接入前提：** 低风险工况，现场操作，不自动发停止/急停指令。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S1-03-F01` | 停止请求—输出—实测动作时间线 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S1-03-T01` | 停止证据与缺失环节 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“分别报告软件撤权和已观测到的实际动作变化。”；不能写“零命令等于立即停转；单机停转等于整艇停稳。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-03 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S1-03
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S1-03-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S1-03:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `stop_requested` | bool |
| `permission` | bool |
| `command` | percent |
| `feedback` | rpm |
| `feedback_kind` | enum |

**指标定义：** M01=first permission false minus stop request; M02=first zero command minus request; M03=first zero synthetic measured RPM minus request. No measured RPM yields null.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-03 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S1-03-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S1-03-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S1-03:END -->

#### AE-S1-04｜单执行器供电与热健康

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 在已批准运行范围内有无可记录的供电/温度异常？

**原始记录与实际映射：** 已有电压/电流/温度、传感器位置/量程/采样率、负载状态、保护事件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 均值/峰值/温升/能耗；缺采样区间；阈值来源与状态。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：mV/V 与 mA/A 换算、缺温度、反向电流、采样稀疏和阈值未设置。

**硬件接入前提：** 现有传感器；不默认购买/改装或拆高功率电路。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S1-04-F01` | 单执行器电压、电流与负载事件 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S1-04-F02` | 实际温度测点与运行时序 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“描述已有测点和采样带宽内的健康数据。”；不能写“低速BMS遥测证明高频纹波合格；没测温仍生成温升曲线。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-04 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S1-04
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S1-04-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S1-04:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `voltage` | V |
| `current` | A |
| `temperature` | degC |
| `rail` | text |
| `electrical_point` | text |
| `temperature_point` | text |
| `current_sign_convention` | enum |
| `load_active` | bool |
| `voltage_native` | explicit_native_numeric_or_null |
| `voltage_native_unit` | enum |
| `current_native` | explicit_native_numeric_or_null |
| `current_native_unit` | enum |
| `temperature_native` | explicit_native_numeric_or_null |
| `temperature_native_unit` | enum |

**指标定义：** M01=per-sample mean V; M02=peak abs I with signed samples preserved; M03=signed same-rail trapezoid V*I Wh with explicit direction and maximum-gap exclusion; M04=max observed case temperature; M05=max temperature minus predeclared unloaded baseline mean; M06=valid integration seconds / entire declared window seconds; M07=null without reviewed field thresholds/independent acceptance. Native mV/mA/mC and conversion retained; no waveform ripple/force or winding-temperature inference.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-04 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S1-04-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S1-04-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S1-04-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S1-04-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。

**当前CSV输入变种：** `csv_input.py`按冻结profile显式映射；完整原件在raw/source.original.csv，源行字节范围、原始单元格、原生单位和ns字符串均保留。analysis_time_ns只代表文件内坐标；未记录的源/接收/UTC时钟为null。不增加独立试次或升级原始来源。
原始run：`AE-S1-04__20261024T122738156256Z__0f06a90c5c33`；原CSV SHA-256：`1243138cd7073a72ae68fe0ce66a706b6d6dd8534051738dea7ef57210d12e04`；profile/provenance和来源见证在config_snapshot/；具体命令和边界见tools/auv_evidence/CSV.md。
<!-- AE:CARD:AE-S1-04:END -->

### S2｜多执行器与整机集成

检查分配、并发供电、磁卫生与运行持续性。

#### AE-S2-01｜推力分配与多通道约束

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 既有 STM32 分配输出是否符合配置及限幅规则？

**原始记录与实际映射：** 目标广义力或控制量、现有分配矩阵/配置、各通道命令、饱和标志、实际反馈（如有）。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 配置一致性、归一化/符号错误、指令饱和率；实际推力残差仅有标定测力时算。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：已知分配矩阵的可手算样例、秩不足、通道故障、饱和；不改写生产分配算法。

**硬件接入前提：** 原 STM32 配置/协议与低风险多通道试验。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S2-01-F01` | 自由度请求与各执行通道输出 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S2-01-F02` | 指令限幅与饱和时间分布 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“核查既有分配配置和软件约束在已测试输入下的行为。”；不能写“无推力传感器仍声称分配后的实际合力精度。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S2-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S2-01 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S2-01
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S2-01-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S2-01:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `request` | normalized |
| `expected` | normalized |
| `command` | normalized |
| `saturated` | bool |
| `channel` | text |

**指标定义：** M01=max absolute observed command minus clipped frozen matrix result; M02=saturated channel-samples / all channel-samples; M03=null without calibrated force.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S2-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S2-01 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S2-01-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S2-01-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S2-01-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S2-01-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S2-01:END -->

#### AE-S2-02｜并发负载与电源裕量观测

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 多个设备/执行器并发时已有供电测点表现如何？

**原始记录与实际映射：** 分路/总线V/I、设备运行状态、BMS已有故障、各传感器带宽、开启/关闭事件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 测得电压跌落、采样可见峰值、分段能耗、报警；不重复累计包含关系电源轨。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：重复电源轨、单位错、时基不同、稀疏采样漏瞬态示例。

**硬件接入前提：** 现场批准负载顺序与供电保护；仪器读数只读。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S2-02-F01` | 并发负载事件与电压电流 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S2-02-T01` | 供电测量范围和阈值检查 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“报告已测范围内的并发供电表现及缺口。”；不能写“证明未测线路/瞬态都安全；绕过BMS或自动设电流阈值。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S2-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S2-02 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S2-02
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S2-02-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S2-02:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `rail` | text |
| `voltage` | V |
| `current` | A |
| `power` | W |
| `temperature` | degC |

**指标定义：** M01=sum((Pi+Pi-1)*dt/2)/3600 Wh, only intervals <= maximum_gap_s; M02=sampled max(V)-min(V); M03=null without temperature sensor. Inclusive rails never summed.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S2-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S2-02 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S2-02-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S2-02-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S2-02:END -->

#### AE-S2-03｜艇载磁卫生与设备干扰

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 推进器及电子设备状态会怎样改变弱磁记录？

**原始记录与实际映射：** 磁三轴原始值/电压、标定、源频率/源状态、设备开关与负载事件、几何固定条件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 时域RMS、PSD/ASD、目标频带噪声和SNR；窗长/频分辨率/带宽明确。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：含已知正弦及宽带噪声的样例、不同采样率、饱和、掉样；结果检查单位和频带。

**硬件接入前提：** TMR/ADC可用、状态可同步；真实电机动作必须人工授权。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S2-03-F01` | 设备工况配对磁场时间序列 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S2-03-F02` | 同处理参数下的噪声频谱/目标频带对照 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“在固定几何和声明采样/处理条件下量化干扰变化。”；不能写“单次频谱证明整艇绝对定位精度；ADC等效噪声当传感器实际精度。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S2-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S2-03 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S2-03
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S2-03-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S2-03:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `magnetic_off` | nT |
| `magnetic_on` | nT |
| `sample_rate` | Hz |
| `saturated` | bool |

**指标定义：** M01/M02=sqrt(mean(B^2)) for off/on nT; M03/M04=sum(one-sided PSD)*df nT². Frozen boxcar window, 128 samples, fs=128Hz, no overlap, no detrend, observed bandwidth 0–64Hz. Reject gaps, saturation and changing sample rate. Target-band/SNR field analysis still pending.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S2-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S2-03 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S2-03-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S2-03-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S2-03-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S2-03-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S2-03:END -->

#### AE-S2-04｜整机持续运行与资源健康

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 整机联合运行能否持续产出完整数据，异常发生在哪里？

**原始记录与实际映射：** 已有设备健康/重启计数、CPU/RAM/磁盘/网络、队列、温度、电源、启动与关停事件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 有效运行时长、断流窗口、重启/错误数、资源峰值/趋势；记录器开销独立评估。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：持续合成流、间歇断流、重启、计数器回绕和队列溢出。

**硬件接入前提：** 台架联合运行；温度阈值有来源，禁止自动压力升档。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S2-04-F01` | 整机健康与断流时间线 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S2-04-T01` | 设备稳定运行和数据完整性汇总 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“在实际持续时间和负载范围内描述运行稳定性。”；不能写“30分钟零故障证明长期可靠或水下可用。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S2-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S2-04 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S2-04
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S2-04-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S2-04:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `cpu` | percent |
| `ram` | MB |
| `queue_dropped` | count |
| `stream_received` | bool |
| `restart_count` | count |

**指标定义：** M01=received scheduled samples / all; M02=max CPU utilization; M03=max cumulative restart count. Duration and load remain fixture-only.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S2-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S2-04 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S2-04-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S2-04-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S2-04:END -->

### S3｜Jetson–PC104 跨层联调

同次会话贯通请求、接纳、反馈；验证失鲜撤权、期限、算力和记录负担。

#### AE-S3-01｜同会话输入—接纳—反馈链路

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 同一条任务输入如何经过自主层、PC104及执行反馈？

**原始记录与实际映射：** input_id/关联依据、采样/接收、估计、决策、求解、发送、PC104接纳、可用STM32/运动反馈、时钟映射。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 可证明各段时延、完整链覆盖率、p50/p95/p99、未关联/时钟不确定样本数。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：已知时延流水线、多时钟偏移/漂移、缺接纳事件、重复请求；不改旧UDP格式。

**硬件接入前提：** 同次记录、原协议可读分流、有效关联及同步条件。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S3-01-F01` | 同次跨层瀑布/事件时序 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S3-01-F02` | 各可测链路延迟分布与不确定度 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“仅在关联和时钟有效的环节报告端到端或分段延迟。”；不能写“把独立磁测/求解/PC104测试拼成同次整艇闭环。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-01 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S3-01
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S3-01-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S3-01:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `input_id` | text |
| `start_ns` | ns_string |
| `accepted_ns` | ns_string |
| `start_clock` | text |
| `accepted_clock` | text |
| `map_valid` | bool |
| `map_offset_ns` | ns_string |
| `map_error_ns` | ns_string |

**指标定义：** M01=clock-valid unique associated requests / all planned inputs; M02=mean((accepted-offset)-start)/1e6 ms over valid requests. Negative results rejected; clock-map error retained.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-01 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S3-01-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-01-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S3-01-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-01-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S3-01:END -->

#### AE-S3-02｜失鲜、断链与安全撤权

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 失鲜或通信故障如何触发权限变化，影响哪些实际输出？

**原始记录与实际映射：** 故障触发、最后有效包、接收age、任务状态、授权、撤权原因、原故障字、命令与独立执行反馈。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 检测/撤权/命令更新/实测动作延迟；错误持续授权次数；恢复条件与状态抖动。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：冻结旧值但持续发包、断链、乱序、恢复、求解超时、只有软件状态无物理反馈；实物故障注入禁自动执行。

**硬件接入前提：** 现场批准的故障场景和独立保护；先在无执行器/仿真验证。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S3-02-F01` | 失鲜/断链—撤权—命令—实际反馈同步时间线 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S3-02-F02` | 各故障条件的分层响应延迟统计 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“分别证明已观测的安全状态链和动作变化；未观测环节列缺口。”；不能写“零输出冒充艇体停稳；模型故障注入冒充真实断链；恢复后默认自动重授权。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-02 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S3-02
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S3-02-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S3-02:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `sample_age_ms` | ms |
| `receive_age_ms` | ms |
| `command_percent` | percent |
| `feedback_value` | nullable; unit requires sensor provenance |

**指标定义：** M01/M02/M03=first detected / revoked / zero command event minus injected fault start (ms), window ends at fresh-data recovery. M04=null without independently measured feedback. M05=count(permission and synthetic sample age>=200ms)/all samples. M06=count(permission after recovery and before explicit fixture confirmation)/all samples in that window. Fixture thresholds, no field acceptance.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-02 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S3-02-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-02-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S3-02-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-02-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。

**原生PCAP回放变种（本段指标语义优先于上方通用fixture公式）：** 严格解析冻结文件和显式selector所选UDP；原字节、偏移、坏帧、未知流量、profile/来源见证/协议源码均保留。S0 M01仅已识别所选UDP中的原生帧解析比例，M02仅该子集的拒绝数，M03网络丢包率不可评价。S3 M01–M06全部null；F01仅单捕获接口的观察坐标，F02因缺故障/时钟映射BLOCKED_DATA。
原始run：`SYNTHETIC_WIRE_CAPTURE_no_timestamps`；捕获SHA：`aa4c5d93c4da39472b8669a7144f9d309576b7356d08056e3dff99d8fad04a81`；原件raw/original.capture。源采样/接收monotonic/UTC均null；设备uptime/DVL/echo不充当同步或独立动作反馈。来源声明不等于物理认证；完整合同与命令见tools/auv_evidence/PCAP.md。
<!-- AE:CARD:AE-S3-02:END -->

#### AE-S3-03｜控制期限与回退有效性

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 超时、不可解和状态过期时记录是否能解释控制实际采用了什么？

**原始记录与实际映射：** 每个计划周期、求解start/end/status、deadline、采用/丢弃的解、fallback原因、发送结果、输入age。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 求解与全周期延迟分开；deadline miss率含超时/无解周期；回退次数、采用旧解age。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：超时、异常退出、空解、迟到解、周期漏执行；分母不能只算成功解。

**硬件接入前提：** 目标端同会话计时；控制频率和安全期限须从配置核实。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S3-03-F01` | 每周期计算耗时、期限与回退标志 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S3-03-F02` | 正常/压力条件延迟分布和失败分母 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“当前硬件和配置下的时序与回退行为。”；不能写“一次p95小于50ms等于全栈硬实时保证。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-03 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S3-03
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S3-03-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S3-03:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `cycle_id` | count |
| `elapsed_ms` | ms |
| `deadline_ms` | ms |
| `status` | enum |
| `fallback` | bool |

**指标定义：** M01=late+timeout+empty+not-scheduled cycles / ALL planned cycles; M02=fallback count. Configured 50ms is a fixture deadline, not a hard-real-time certification.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-03 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S3-03-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-03-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S3-03-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-03-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S3-03:END -->

#### AE-S3-04｜Jetson温度—功耗—计算时序关联

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 目标Jetson负载与温度、频率、求解时序怎样共同变化？

**原始记录与实际映射：** tegrastats原文、动态thermal/hwmon映射、CPU/GPU频率/负载、实际功耗轨、nvpmodel查询、风扇(若有)、求解与记录器事件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 温度/频率/功率统计、带覆盖率的能耗、延迟分布；有关联不作热因果结论；节流仅有依据时判定。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：多版本tegrastats文本、离线CPU、缺GPU温度、字段重排、mW/W与mC/C、x86无Jetson接口。

**硬件接入前提：** Jetson实测与载板/BSP识别；只读，不锁频、不改风扇/电源模式。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S3-04-F01` | 实际温度测点、频率与运行事件 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S3-04-F02` | 功耗/温度区间与求解延迟关联 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“已测芯片/模块指标与当前任务负载的关联及运行边界。”；不能写“芯片温度当舱温；VDD_IN当整艇电池功耗；频率降低必然热降频。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-04 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S3-04
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S3-04-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S3-04:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `tegrastats_raw` | text |
| `solver_ms` | ms |
| `same_session_timing` | bool |

**指标定义：** M01=max available profile CPU-labelled chip temperature in degC, not cabin/full-native-window peak; M02=trapezoid integral of VDD_IN W to Wh only with valid source-time intervals, otherwise null; M03=max solver ms only with declared same-session timing. Existing default fixture unchanged. Process adapter retains raw stdout/stderr/read clocks and all bad-line counts; receipt times are not source sample times, M02/M03 remain null. Never sum inclusive rails or claim thermal causation; target live monitor NOT_RUN/HANDOFF.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-04 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S3-04-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-04-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S3-04-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-04-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S3-04:END -->

#### AE-S3-05｜记录与可视化的扰动评估

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 加入完整记录/可视化后，是否改变时延和数据丢失？

**原始记录与实际映射：** 相同负载的最小记录/完整记录配置、每周期时延、队列/丢样、CPU/RAM/IO、视频/GUI开关事件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 配对时延差、miss率差、资源开销、记录损失；保持独立最低计时器。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：可控文件流和人工开销夹具；生产端不开压力测试；无目标设备只记主机离线性能。

**硬件接入前提：** 目标机负载与最低独立计时；非侵入式被动采集。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S3-05-F01` | 记录配置之间的时延与资源对照 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S3-05-T01` | 记录器影响与所采用配置 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“在测试平台与负载下选择可承受的记录方案。”；不能写“在PC上的开销结论直接外推Jetson。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-05 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-05 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S3-05
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S3-05-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S3-05:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `pair_id` | text |
| `mode` | enum |
| `cycle_id` | count |
| `status` | enum |
| `scheduled_ns` | ns_string |
| `start_ns` | ns_string |
| `end_ns` | ns_string |
| `period_ns` | ns_string |
| `observer_verified` | bool |
| `profile_fingerprint` | text |
| `workload_sha256` | text |
| `measurement_kind` | enum |
| `log_present` | bool |
| `arm_cpu_ms` | ms |
| `arm_wall_ms` | ms |
| `arm_rss_start_mb` | MiB |
| `arm_rss_peak_mb` | MiB |
| `arm_write_bytes` | byte |

**指标定义：** M01/M02=median paired durable/preview minus minimal mean response ms (completion minus planned schedule); M03/M04=paired miss-or-unobserved fraction deltas over ALL declared cycles; M05/M06=paired process CPU ms deltas; M07/M08=paired sampled RSS growth MiB deltas (shared warmed process, not exclusive allocation); M09=lost optional-log records/all expected durable+preview records; M10=eligible paired comparisons/ALL planned comparisons. Startup separated, signed results retained, no target config selected or Jetson timing inference.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S3-05 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-05 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S3-05-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-05-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S3-05:END -->

### S4｜受控水域基础运动

检查下水条件、基础响应、外部参照和真实接管/恢复。

#### AE-S4-01｜下水条件与静水状态证据

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 本次水试所依赖的实际现场条件有没有记录？

**原始记录与实际映射：** 现场检查表、场地/水深/环境、密封/浮力实测或检查记录、漏水状态、安装照片、回收安排与责任确认。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 检查项已确认/未确认数量；真实记录的深度/泄漏状态持续性。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：缺签认、缺照片、未测量密封、范围外场地；软件不得自动签发安全许可。

**硬件接入前提：** 现场负责人确认；回收、隔离、通信和应急方案。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S4-01-T01` | 下水前现场条件及未关闭项 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |
| `AE-S4-01-P01` | 场地、测量装置与艇体安装照片 | 仅导入真实原图/视频及run同步索引；未拍摄时保持PLANNED |

**结论边界：** 可支持“说明实验环境与人工确认的准入条件。”；不能写“检查表全绿等于设备安全认证或防水等级证明。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S4-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S4-01 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S4-01
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S4-01-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S4-01:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `check` | text |
| `confirmed` | bool |
| `human_signoff` | text_or_null |
| `evidence_path` | path_or_null |

**指标定义：** M01=count(confirmed and human signoff and evidence path); M02 always null: this code cannot issue field release.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S4-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S4-01 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```


**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S4-01:END -->

#### AE-S4-02｜基础运动响应

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 真实航行对既定运动请求的响应如何？

**原始记录与实际映射：** 运动设定值、控制/执行命令、姿态/速度/深度、状态来源、环境与人工事件。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 航向wrap后的误差、上升/稳定/超调、速度/深度响应；是否独立测量注明。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：跨±pi航向、不同ENU/NED/FLU/FRD、偏置、无稳态、传感器失效。

**硬件接入前提：** 安全限幅、现场接管；反馈传感器与坐标系已核对。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S4-02-F01` | 目标与实测/估计航向速度深度响应 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S4-02-F02` | 对应航迹与输入事件 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“特定受控水域的基础运动和控制响应。”；不能写“自身估计作独立真值；一次水试证明复杂海况性能。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S4-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S4-02 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S4-02
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S4-02-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S4-02:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `heading` | rad |
| `target_heading` | rad |
| `velocity` | m/s |
| `depth` | m |
| `target_depth` | m |
| `east` | m |
| `north` | m |
| `frame` | enum |
| `reference_kind` | enum |

**指标定义：** M01=sqrt(mean(wrap(heading-target)^2)) rad; M02=null for absolute navigation without independent truth. Only explicitly verified ENU accepted.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S4-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S4-02 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S4-02-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S4-02-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S4-02-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S4-02-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S4-02:END -->

#### AE-S4-03｜外部真值与导航评估

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 有没有不参与待评估算法的有效外部参考？

**原始记录与实际映射：** 外部定位原始值/质量/协方差、测量装置和标定、时间同步/杆臂/坐标变换、内部导航状态。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 独立参考有效窗口内位置/航向误差与覆盖率；无参考仅一致性或重复性。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：无真值、真值掉线、杆臂错、估计轨迹冒充参考、先对齐整条结果导致泄漏。

**硬件接入前提：** 根据场地现有设施确定参考；不强制新增昂贵设备。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S4-03-F01` | 外部参考与内部航迹叠加 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S4-03-F02` | 误差、参考不确定度与有效时间窗 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“声明参考误差和坐标/时间标定条件下的导航评估。”；不能写“水下默认有GNSS；没有独立参考仍报告绝对定位精度。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S4-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S4-03 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S4-03
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S4-03-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S4-03:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `sample_id` | text |
| `nav_east` | m |
| `nav_north` | m |
| `nav_up` | m |
| `nav_valid` | bool |
| `nav_orientation_valid` | bool |
| `nav_R_nb` | matrix_body_FLU_to_ENU |
| `nav_source_id` | text |
| `nav_frame` | enum |
| `nav_origin_id` | text |
| `nav_body_frame` | enum |
| `reference_x` | m |
| `reference_y` | m |
| `reference_z` | m |
| `reference_R_ls` | matrix_sensor_to_local |
| `reference_valid` | bool |
| `reference_kind` | enum |
| `reference_source_id` | text |
| `reference_independent` | bool |
| `reference_used_by_navigation` | bool |
| `reference_frame` | enum |
| `reference_sensor_frame` | text |
| `reference_quality` | enum |
| `reference_covariance_local_m2` | symmetric_3x3_m2 |
| `reference_position_bound_m` | m |
| `reference_orientation_bound_rad` | rad |
| `reference_time_s` | s |
| `clock_mapping_verified` | bool |
| `clock_mapping_id` | text |
| `clock_mapping_bound_s` | s |
| `reference_mapped_clock_id` | text |
| `navigation_clock_id` | text |
| `reference_native_stamp_ns` | ns_string |
| `navigation_native_stamp_ns` | ns_string |
| `reference_native_clock_id` | text |
| `reference_native_boot_id` | text |
| `navigation_native_clock_id` | text |
| `navigation_native_boot_id` | text |

**指标定义：** M01/M02=position-eligible points and adjacent duration / full frozen plan; M03 horizontal RMSE, M04 eligible wrapped ENU yaw RMSE, M05 max horizontal error; M06/M07 declared position/yaw comparison bounds. M08 3D position RMSE; M09 vertical RMSE; M10 max 3D error; M11 SO(3) attitude RMSE; M12 max attitude bound; M13/M14 yaw/attitude point coverage and M15/M16 adjacent duration coverage. Separate quantity eligibility; unknown yaw is null, not zero. No fit/interpolation; independent reference attitude alone corrects the original 3D lever helper. Sensor covariance is not full body covariance or estimator CI; ENU up is not water depth.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S4-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S4-03 --scenario spatial_default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S4-03-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S4-03-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S4-03-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S4-03-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S4-03:END -->

#### AE-S4-04｜真实接管、减速与回收过程

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 接管/退出后艇体实际怎样运动，而非软件状态怎样显示？

**原始记录与实际映射：** 人工/安全事件、权限、输出、独立或声明来源的速度/深度/位置、回收视频和环境。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 接管延迟、实际减速/位移/深度变化、恢复/回收结果；不可靠部分保持null。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：撤权后继续惯性漂移/下沉、无运动反馈、失败退出。

**硬件接入前提：** 现场核准动作与回收；不在水域自动制造危险失效。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S4-04-F01` | 接管事件—指令—真实运动响应 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S4-04-V01` | 接管及回收连续视频 | 仅导入真实原图/视频及run同步索引；未拍摄时保持PLANNED |

**结论边界：** 可支持“指定场地和工况下实际接管及处置结果。”；不能写“撤权必定停稳、上浮在任何场景都安全。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S4-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S4-04 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S4-04
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S4-04-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S4-04:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `takeover` | bool |
| `command` | percent |
| `velocity` | m/s |
| `east` | m |
| `depth` | m |
| `feedback_kind` | enum |

**指标定义：** M01=last east-first east after takeover; M02=last depth-first depth after takeover; M03=null for real stop without independent real motion feedback.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S4-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S4-04 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S4-04-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S4-04-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S4-04:END -->

### S5｜自主导航与任务运行

验证航点、直线、转弯、Zig-zag、任务切换和重复性。

#### AE-S5-01｜自主航点、直线与Zig-zag

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 新增自主层能否在无隐藏人工操控下执行目标路线？

**原始记录与实际映射：** 任务版本、航点/目标路径、任务状态、实时设定值、实际或估计轨迹、授权、人工干预。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 完成结果、有效覆盖、横偏/航向误差(注明参照)、时间、干预次数、控制变化率。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：含转弯/横切、多次进入同一路段、最近点误匹配、人工干预/提前终止。

**硬件接入前提：** S4基础能力、原控制链和人工接管已核验。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S5-01-F01` | 计划路线、执行航迹和阶段切换 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S5-01-F02` | 误差、控制与自主状态时间线 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S5-01-V01` | 自主任务连续实拍 | 仅导入真实原图/视频及run同步索引；未拍摄时保持PLANNED |

**结论边界：** 可支持“在当前环境和观测范围内执行自主导航任务。”；不能写“沿预设线航行等于基于海缆观测自主巡检。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S5-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S5-01 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S5-01
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S5-01-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S5-01:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `sample_id` | text |
| `task_id` | text |
| `route_id` | text |
| `nav_east` | m |
| `nav_north` | m |
| `nav_heading` | rad |
| `nav_valid` | bool |
| `frame` | enum |
| `nav_mapped_t_ns` | ns_string |
| `nav_mapping_verified` | bool |
| `nav_mapping_id` | text |
| `nav_mapping_error_ns` | ns_string |
| `task_state` | enum |
| `autonomy_allowed` | bool |
| `intervention` | bool |
| `heading_command` | rad |
| `speed_setpoint` | m/s |
| `anchor_event_id` | text_or_null |
| `terminal_event_id` | text_or_null |
| `terminal_event_kind` | enum_or_null |
| `terminal_event_verified` | bool |
| `fixture_declared_progress_m` | m |
| `fixture_declared_segment` | count |

**指标定义：** Legacy M01 remains north-axis RMSE for the old declared-segment recipe, and is null for this polyline variant. M02 counts marked intervention samples, not independent events; null on missing planned records. M03 is documented unassisted task outcome only with a verified terminal event, all planned observations and qualified route association/coverage; an explicit abort/failure remains false. M04=planar finite-directed-route distance RMSE over ALL frozen evaluation points including holds/manual/corrections, null if any association is missing; not absolute navigation accuracy. M05=wrapped navigation-to-local-route-heading RMSE on the full planned grid, null at unresolved corners/missing headings. M06=qualified position associations/all planned points. M07=point-occupied route arc cells/all frozen route cells, no interpolation or gap bridging. M08=recorded/all planned points. M09=RMS adjacent wrapped heading-command rate rad/s on the complete planned grid; missing samples withdraw the value. M10=observed verified task termination minus planned start seconds, including abort, not successful completion time. M11=null physical autonomous task success NOT_RUN. M12=qualified heading comparisons/all planned points. M13=global-vs-windowed arc disagreement/all planned points only with complete associations; disagreement is not a physical misclassification rate. Generator progress/segment annotations never enter either runtime projection. Source code, route, initial/reanchor events, clocks and all samples are frozen before analysis; conservative loss needs an explicit predeclared task anchor to resume.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S5-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S5-01 --scenario polyline_turns --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S5-01-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S5-01-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S5-01-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S5-01-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S5-01:END -->

#### AE-S5-02｜系统能力与安全基线对照

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 新增自主层带来了什么能力，算法效果如何公平比较？

**原始记录与实际映射：** 原艇/新增层配置、同一底层固件；若比较制导则锁定其余参数、路线/环境/速度、run配对和干预。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 系统能力矩阵；算法对照仅算匹配条件下的误差、平滑、时延和成功/失败分母。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：参数/场地不匹配、人工与自主混作性能基线、失败运行被删除。

**硬件接入前提：** 基线均安全；高风险消融仅仿真或隔离回放。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S5-02-T01` | 原系统—新增系统能力与责任对照 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |
| `AE-S5-02-F01` | 匹配且安全基线的控制/跟踪结果 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“新增能力及条件匹配的算法性能差异。”；不能写“把自动化能力提升直接写成控制算法创新；实艇关闭安全保护做消融。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S5-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S5-02 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S5-02
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S5-02-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S5-02:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `attempt_id` | text |
| `pair_id` | text |
| `arm` | enum |
| `canonical_attempt_id` | text |
| `cycle_id` | count |
| `cycle_elapsed_s` | s |
| `profile_sha256` | sha256 |
| `route_sample_distance_m` | m |
| `heading_command_rad` | rad |
| `solve_start_ns` | ns_string |
| `solve_end_ns` | ns_string |
| `solve_clock_id` | text |
| `solve_clock_verified` | bool |
| `latency_kind` | enum |
| `attempt_outcome` | enum |
| `intervention_count` | count |
| `state_x` | m |
| `state_y` | m |
| `state_heading` | rad |
| `state_speed` | m/s |
| `thrust_command` | model_input |

**指标定义：** M01=matched safe autonomous pairs/ALL planned pairs; M02/M03=documented unassisted baseline/candidate successes/ALL matched planned attempts including failure/abort/invalid/missing; M04=candidate-baseline documented success fraction. M05/M06/M07=median signed paired candidate-baseline sampled-route RMSE m/heading-command rate RMS rad/s/declared host-kernel ms on each metric's complete unassisted windows; full-window failures included. M08=complete error+control+timing pairs/all matched pairs; M09=observed attempts/all planned attempts. Duplicate canonical copies retained but not independent repeats; mismatched/manual/unsafe comparisons excluded with reasons. T01 is frozen repository source capability/responsibility evidence, not firmware/device verification, algorithm innovation or field mission success.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S5-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S5-02 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S5-02-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S5-02-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S5-02:END -->

#### AE-S5-03｜任务暂停、恢复与状态切换

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 任务级异常处置能否解释行为和执行权限变化？

**原始记录与实际映射：** SEARCH/HOLD/TRACK等实际状态定义、切换原因、观测质量、授权、运动目标、反馈、人工确认。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 切换延迟/抖动、恢复时长、拒绝不合法恢复次数、失效期间行为。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：阈值边缘抖动、长期失鲜、恢复缺确认、目标身份变化；不凭简单confidence自动全授权。

**硬件接入前提：** 经批准的低风险场景；硬件保护独立保留。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S5-03-F01` | 质量—任务—授权—运动时间线 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S5-03-T01` | 恢复前提与实际处置结果 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“声明任务策略下状态与行动的联动。”；不能写“界面状态变化即实际安全恢复。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S5-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S5-03 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S5-03
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S5-03-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S5-03:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `quality` | fraction |
| `state` | enum |
| `permission` | bool |
| `confirmation` | bool |
| `command` | percent |

**指标定义：** M01=count task-state transitions; M02=count(permission and no explicit confirmation). Fixture policy only.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S5-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S5-03 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S5-03-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S5-03-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S5-03:END -->

#### AE-S5-04｜独立重复与失败运行汇总

**优先级：P0；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 结论是否来自可追溯的全部尝试，而非最好的一次？

**原始记录与实际映射：** 所有尝试run_id、预设条件、成功/失败/中止原因、干预、代码参数版本、有效/排除规则。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 按run汇总的成功率、误差分布、时间、干预；样本数与适当不确定度。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：故意混入失败和无效run、相同run重复导入、参数变更；禁止按大量时间样本冒充独立重复。

**硬件接入前提：** 预先确定安全的重复方案；3次/5次仅规划建议非认证门槛。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S5-04-F01` | 各次运行结果与离散性 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S5-04-T01` | 全部尝试及排除原因 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“现有重复数和工况范围内的结果与离散性。”；不能写“3/3通过等于普遍可靠；隐藏失败运行。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S5-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S5-04 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S5-04
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S5-04-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S5-04:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `attempt_id` | text |
| `outcome` | enum |
| `configuration` | text |
| `interventions` | count |
| `error` | m |

**指标定义：** M01=success / all unique attempt IDs including failure, abort and invalid; duplicate imports retained but not independent repeats; M02=distinct configuration count.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S5-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S5-04 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S5-04-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S5-04-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S5-04:END -->

### S6｜受控海缆感知与自主巡检

从受控标定、主动横切到有限巡检，并分别核查几何输出和绝对参考。

#### AE-S6-01｜受控磁采集、标定与留出数据

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 真实输入的单位、几何和适用标定是否可复核？

**原始记录与实际映射：** ADC原始计数/电压/三轴磁场、采样时钟、频率与源电流(可得)、几何/杆臂/时延、标定文件、独立训练/留出会话。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 饱和/掉样、噪声/拟合残差、参考误差、留出表现；以测试会话为拆分单位。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：已知解析磁信号、未知比例、反号、标定版本错、按逐点随机切分造成泄漏。

**硬件接入前提：** 安全隔离模拟源；不得接触运行高压海缆；几何参考明确。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S6-01-F01` | 原始磁信号与受控几何记录 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S6-01-F02` | 标定/留出残差与不确定度 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S6-01-P01` | 受控目标、传感器及参考装置 | 仅导入真实原图/视频及run同步索引；未拍摄时保持PLANNED |

**结论边界：** 可支持“受控目标与相应标定条件下的采集/模型一致性。”；不能写“标定拟合好就证明真实三相海缆埋深准确。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-01 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S6-01
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S6-01-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S6-01:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `acquisition_id` | text |
| `canonical_acquisition_id` | text |
| `split` | enum |
| `sample_index` | count |
| `sample_time_s` | s |
| `sample_native_ns` | ns_string_or_null |
| `acquisition_clock_id` | text_or_null |
| `sample_time_role` | enum |
| `instrument_profile_id` | text |
| `scale_verified` | bool |
| `reference_kind` | enum |
| `reference_valid` | bool |
| `reference_frame_verified` | bool |
| `magnetic_source_id` | text |
| `reference_source_id` | text |
| `reference_independent` | bool |
| `reference_used_for_fit` | bool |
| `reference_clock_verified` | bool |
| `geometry_verified` | bool |
| `reference_bound_ut` | uT |
| `source_current_a` | A |
| `excitation_hz` | Hz |
| `source_x_m` | m |
| `source_y_m` | m |
| `source_z_m` | m |
| `sensor_x_m` | m |
| `sensor_y_m` | m |
| `sensor_z_m` | m |
| `reference_delay_s` | s |
| `counts_x` | count_or_null |
| `counts_y` | count_or_null |
| `counts_z` | count_or_null |
| `voltage_x` | V |
| `voltage_y` | V |
| `voltage_z` | V |
| `reference_x_ut` | uT |
| `reference_y_ut` | uT |
| `reference_z_ut` | uT |

**指标定义：** M01=recorded/full declared sample coverage, not unknown hardware loss probability; M02=rail-code fraction among native-count observations or null if counts unavailable; M03=sample-weighted TRAIN norm RMS to independently declared scalar target. M04/M05=equal-session median norm/vector RMSE over complete independent-reference HOLDOUT sessions; M06=eligible holdout reference points/ALL planned holdout points; M07=complete holdout sessions meeting predeclared numeric vector gate/complete holdout sessions, not physical acceptance; M08=null total calibration/model uncertainty NOT_ESTIMATED; M09=complete eligible holdout sessions/ALL planned holdout sessions. Train-only sphere fit uses existing vendor code, rejects canonical/file aliases and point-random split. Unknown scale/version, saturation and reference validity are explicit gates. Norm fit cannot certify sign/orientation/AC response; ADC rounding is only one uncertainty component; profile NOT_SELECTED and field release false.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-01 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S6-01-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-01-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S6-01-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-01-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。

**原生NPZ回放：** 原件/数组dtype与shape/头部IEEE字节/采集身份和参考绑定在raw/instrument_inventory.json；存储坐标不冒充源时钟或网络接收时间。
原始run：`SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42`；bundle SHA：`f708a80e8f52e9b3ef9f38ad6e5fad32743b9bf80627653ee21c88fdeb973e1d`。原始来源与实物真实性不由文件哈希认证，计数/采样时钟/参考缺项不重造。
<!-- AE:CARD:AE-S6-01:END -->

#### AE-S6-02｜主动横切与几何分项输出

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 空间剖面能否支持中心、测宽和有条件的相对距离？

**原始记录与实际映射：** 空间位置与姿态、三轴/复I-Q、背景处理、左右交点、模型/标定ID、各分项value/valid/reason/uncertainty。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 完整剖面比例、接受/拒绝及原因；独立真值存在时中心/W/相对垂距误差。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：变速、单侧覆盖、断段、错模型、同形异宽、位置失鲜；复用现有算法不另造新方法。

**硬件接入前提：** 可以先台架受控扫描；进入水域需已批准自主运动。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S6-02-F01` | 空间剖面、背景、半高交点/模型拟合 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S6-02-F02` | 几何分项输出、许可及参考误差 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |

**结论边界：** 可支持“指定结构/标定/导航条件下的几何输出及保守拒绝。”；不能写“一个置信度同时证明定位、绝对埋深和执行许可。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-02 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S6-02
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S6-02-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S6-02:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `x` | m |
| `envelope` | nT |
| `leg` | text |
| `position_valid` | bool |
| `calibration_id` | text |
| `model` | enum |

**指标定义：** M01=background-corrected FWHM centre; M02=right crossing-left crossing in spatial m; M03=existing model-qualified shape_factor*W; M04=null without co-located seabed reference. Reject disjoint legs, spatial gaps, stale positions, wrong calibration/model and one-sided profiles.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-02 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S6-02-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-02-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S6-02-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-02-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S6-02:END -->

#### AE-S6-03｜同次有限路线自主巡检

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 实际观测是否在同次运行中改变任务并驱动沿目标运动？

**原始记录与实际映射：** 原始磁观测、估计与许可、任务切换、路径/设定值、PC104/STM32链、真实运动、独立目标线、人工干预。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 搜索/确认/接入时间、全核心Track横偏、覆盖率、完整任务结果；每环节证据覆盖。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：仿真全链夹具、混入不同session、缺一个执行环节、仅预设路线；拒绝错误完整闭环声明。

**硬件接入前提：** S5能力与目标条件；全部核心流同次采集。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S6-03-F01` | 真实/估计目标、实际航迹与任务阶段 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S6-03-F02` | 观测—授权—执行—横偏同时间轴 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S6-03-V01` | 同次巡检原始视频 | 仅导入真实原图/视频及run同步索引；未拍摄时保持PLANNED |

**结论边界：** 可支持“在声明目标/水域/参考条件下的有限自主巡检。”；不能写“把历史70m仿真指标写成本次实测；独立子链相加等于整艇验收。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-03 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S6-03
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S6-03-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S6-03:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `sample_id` | text |
| `magnetic_nt` | nT |
| `observed_offset_m` | m |
| `detected` | bool |
| `detection_score` | fraction |
| `estimated_target_y_m` | m |
| `observation_qualified` | bool |
| `task_phase` | enum |
| `geometry_allowed` | bool |
| `autonomy_allowed` | bool |
| `surge_setpoint_mps` | m/s |
| `lateral_setpoint_mps` | m/s |
| `guidance_origin` | enum |
| `pose_east_m` | m |
| `pose_north_m` | m |
| `motion_kind` | enum |
| `reference_y_m` | m |
| `reference_valid` | bool |
| `reference_independent` | bool |
| `reference_source_id` | text |
| `reference_kind` | enum |
| `frame` | enum |
| `intervention` | bool |
| `mission_result` | enum |
| `chain` | eight_explicit_layer_records |

**指标定义：** M01=sampled first associated CONFIRM minus planned start; M02=ordered TRACK minus CONFIRM; M03=first complete moving TRACK record minus TRACK (model tick onset only, not physical latency). M04=RMSE to declared independent synthetic target over ALL 96 fixed core samples, null if any motion/reference missing. M05=complete associated TRACK samples/ALL planned core samples; M06=sample-occupied within-corridor line cells/ALL declared cells (no continuous interpolation); M07=complete declared numeric trace/model outcome only, never causal or vehicle certification; M08=eligible layer records/ALL 8*planned samples; M09=recorded/ALL planned samples; M10=marked intervention samples, not independent events; M11=null physical inspection NOT_RUN. Same-session/source, unique parent IDs, exact native clocks/order and payload bindings required. Existing detector/state/correction executed, geometry and bridge/PC104/STM32/plant remain synthetic adapters; full perception, transport and independent real feedback NOT_RUN.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-03 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S6-03-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-03-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。
- `AE-S6-03-F02`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-03-F02`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S6-03:END -->

#### AE-S6-04｜无源、低质量、丢失与重捕

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 在不可靠观测下是否拒绝错误跟踪并按安全策略处置？

**原始记录与实际映射：** 源状态或独立目标标签、检测/质量、身份/几何许可、任务状态、实际动作、恢复原因。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 以已标注试验/时间窗为分母的误接受/拒绝、恢复时长、覆盖/退出结果。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：无源、假峰、多源、短暂丢失、背景变化；标签未知时不算检测率。

**硬件接入前提：** 源变化或退化由人工安全方案控制。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S6-04-F01` | 源/质量变化与任务、动作时间线 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S6-04-T01` | 无源及退化条件的任务结果 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“已测试退化条件下的拒绝和恢复行为。”；不能写“未标注数据算漏检率；实艇关闭保护追求对照。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-04 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S6-04
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S6-04-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S6-04:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `sample_id` | text |
| `capture_session_id` | text |
| `window_id` | enum |
| `target_present` | bool |
| `target_trackable` | bool |
| `magnetic_nt` | nT |
| `magnetic_time_s` | s |
| `navigation_sigma_m` | m |
| `detected` | bool |
| `detection_score` | fraction |
| `output_mode` | enum |
| `lateral_valid` | bool |
| `guidance_speed_mps` | m/s |
| `guidance_heading_deg` | deg |
| `safe_lock` | bool |
| `continuity_reason` | text |
| `input_payload` | json |
| `output_payload` | json |
| `guidance_payload` | json |
| `input_sha256` | sha256 |
| `output_sha256` | sha256 |
| `physical_feedback` | m/s |

**指标定义：** Full original pure v2 step_with_guidance executes scripted navigation/magnetic inputs, never labels. M01=anomaly detections during independently labelled named-target absence (not an onboard identity-classifier false-positive claim); M02=geometric TRACK+lateral_valid while annotated untrackable/all fixed untrackable evaluation points; M03=geometric rejection/all fixed trackable evaluation points. Rates use predeclared baseline/degradation/post-recovery windows, withhold exact ratios on missing/unknown native output, retain full denominators and observed bounds. Unknown or algorithm-derived labels withhold rates. M04=first observed recovered geometry time minus planned restoration start, only after initial Track, observed withdrawal during degradation and complete labelled restoration scan; M05=recovered/one full planned recovery attempt, ineligible remains explicit null with denominator=1. M06=recorded/all382 planned samples; M07=null independent physical recovery; M08=qualified labels/all40 planned evaluation samples; M09=locked zero computed-guidance output/all predeclared invalid-input stimulus samples, not a safety-release rate. T01 retains all five planned windows, missing records, modes/reasons and negative results. Cached geometry is not named-target identity, command application or actual motion; thresholds field UNSET.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-04 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S6-04-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-04-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S6-04:END -->

#### AE-S6-05｜声学/海床参考与绝对量许可

**优先级：P1；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 相对磁几何在海床参考接入、更新或撤回后应发布哪些绝对量？

**原始记录与实际映射：** 原声学/测高数据(若有)、同地点/原点/时间参考、标定、相对垂距、轴深、外半径、覆盖厚度及分项许可。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 参考可用率/时效、发布/撤回一致性；有独立埋深真值才算绝对量误差。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：无声呐、参考失鲜、不同坐标原点、共同测高偏差、未知外半径；缺项时输出null/原因。

**硬件接入前提：** 实际声学/高度参考按设备核实；未接入时软件准备不受阻。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S6-05-F01` | 相对垂距—海床参考—轴深/覆盖厚度分项时间线 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S6-05-T01` | 每个几何量的成立条件和缺项 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“可用参考条件下的分项发布及撤回逻辑；有真实声学时再陈述相应实测。”；不能写“没有声学输入却写真实声磁融合；把相对距离叫绝对埋深。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-05 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-05 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S6-05
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S6-05-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S6-05:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `relative_z` | m |
| `relative_valid` | bool |
| `height` | m |
| `reference_fresh` | bool |
| `same_origin` | bool |
| `radius` | m |

**指标定义：** M01=valid same-origin fresh-reference axis-depth rows / all rows; axis=z_rel-height. M02=valid cover rows / all, cover=axis-radius; absent radius withdraws cover only. M03=null without independent burial truth.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-05 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-05 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S6-05-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-05-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S6-05:END -->

#### AE-S6-06｜关键方法对照与重复性归因

**优先级：P2；当前：IMPLEMENTED（最小离线链）；真实接口与数据：UNVERIFIED。**

**要回答的问题：** 哪些已有方法机制获得了独立数据支持，而非仅可运行？

**原始记录与实际映射：** 冻结的算法/参数版本、相同输入的回放对照或匹配水试、独立会话留出、所有失败与拒绝。每个逻辑字段还须在此卡或对应映射表补充实际文件/topic/API、单位、是否原生测量、采样率、缺失语义及源码/文档依据；现阶段不得猜测。

**指标/统计计划：** 按预注册主指标比较误差/有效率/平滑/时序；效果量与独立run数；不选择性报告。具体M编号、公式、分母、窗口和输入有效条件由Codex按执行书第8节逐项登记。阈值默认UNSET；仅描述性指标不强加通过门槛。

**离线现在可以做：** 复用或实现读取器、字段/时间/单位校验、纯函数指标、表/图recipe、来源sidecar和运行报告。测试场景：已有方法回放夹具、样本泄漏、选择性过滤、不同版本混入；保留负结果。

**硬件接入前提：** 危险消融只离线；当前仅预建对照入口，不扩研究问题。 未满足时保持相关实测项NOT_RUN，软件离线工作继续。

**固定产出登记：**

| 资产ID | 预期内容 | 生成条件/缺项处置 |
|---|---|---|
| `AE-S6-06-F01` | 已有方法与安全基线的配对结果 | 所需实测/夹具字段及参考有效；不足标BLOCKED_DATA；夹具图显式SYNTHETIC |
| `AE-S6-06-T01` | 收益、代价、失效边界与证据等级 | 从真实登记/验证结果生成；未知项保留UNVERIFIED，不补结论 |

**结论边界：** 可支持“相应验证环境中的机制差异和适用边界。”；不能写“真实回放当真实闭环；无控制配对仍宣称因果改善。”。若输入只有synthetic，以上实物结论均不成立，只能报告软件测试结果。

**论文与答辩分工：** 论文包保留实验条件、定义、分母、对照/参考、全体尝试和限制；答辩包选最有解释力的图/表/实拍，附30–60秒讲述及一句限制。原始raw、处理参数和完整备份不因展示简化而删除。具体正文位置由后续论文版本决定，不硬编码旧图号。

**命令合同（待实现后核验实际入口）：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-06 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-06 --scenario default --seed 42
python tools/auv_evidence/ae.py analyze --run <实际返回的RUN_ID>
python tools/auv_evidence/ae.py report --run <实际返回的RUN_ID> --audience both
python tools/auv_evidence/ae.py audit --id AE-S6-06
```

每个图号必须另登记实际`plot --run ... --figure ...`命令及必需列；default场景按本卡问题选一个可验证小样例，不生成假照片。

**首个待核实项：** `AE-S6-06-G001`——实际接口、历史数据与原始参考尚未在本轮审计。先查仓库现有文件，再决定是否补码/补采，不直接要求采购。

**后续更新必须补入：** 代码路径/函数、实际topic/API与权限、字段字典、阈值来源、对照/重复方案、精确出图输入、离线预期值与通过日志、现场只读profile、补采条件和变更历史。

<!-- AE:CARD:AE-S6-06:BEGIN -->
**本轮接口与实施增补（覆盖种子中的待实现说明；保留原实验问题和边界）：**

- 软件：IMPLEMENTED；目标端：NOT_RUN；现场阈值：UNSET。
- 输入：UTF-8 JSONL；每行保留 core.COMMON 元数据。外部CSV须使用显式profile与来源证明；csv_input.py保留原件、原生时间、单位、缺失原因。当前实际验收profile为AE-S1-04 synthetic示例；其他映射须另验，禁止猜单位。
- 原始纳秒为十进制字符串；接收单调域由 host/boot/clock 确定。不得直接相减不同主机时钟。
- 归属：新增记录/分析工具；复用生产纯 core/协议或现有磁几何；不改控制、固件或许可配置。

| 实际字段 | 单位/语义 |
|---|---|
| `acquisition_id` | text |
| `canonical_acquisition_id` | text |
| `group_id` | text |
| `split` | enum |
| `capture_session_id` | text |
| `input_payload` | json |
| `input_sha256` | sha256 |
| `reference_m` | m |
| `reference_valid` | bool |
| `reference_independent` | bool |
| `reference_usage` | enum |
| `reference_kind` | enum |
| `reference_source_id` | text_or_null |
| `method_results` | json |
| `result_sha256` | sha256 |

**指标定义：** Existing constant-factor and affine-width calibration APIs share frozen scan inputs, FWHM profile and native release gates. TRAIN fits parameters, HOLDOUT controls acceptance only, final TEST labels never enter either runtime estimator. M01=mean of three group (affine MAE minus constant MAE), each group using all three planned TEST scans; null unless all nine final TEST pairs are recorded, natively valid and independently annotated relative to estimates. No selective survivor aggregate. M02/M03=documented valid constant/affine outputs/ALL nine planned TEST scans, with observed rejection and unrecorded counts separate; this is coverage, not unknown reliability. M04=eligible final TEST pairs/9; M05=fully paired groups/3; M06=recorded acquisitions/33. M07=null independent physical benefit, physical trials=0; M08=null native kernel timing not recorded; M09=qualified final TEST generator annotations/9. T01 keeps all groups, signed effects/withholding, fit acceptance, one vs two parameters, unknown timing and synthetic evidence grade. Canonical/input-content aliases, final-label leakage, unmatched versions/inputs and mixed sessions are rejected. Generator parameters are not physical truth; no device profile is selected or execution permission changed.

**冻结参数与补采条件：** 每 run config_snapshot/config.json、registry.json、environment.json、source/ 保存实际参数/代码和哈希；合成夹具 seed=42。阈值无现场来源则不判安全通过。实测前核实上方硬件前提及 topics/devices 映射、同会话时钟、参考和独立反馈。

**已实现命令：**

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-06 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-06 --scenario default --seed 42
# 用 fixture 返回的 run_id 替换 RUN_ID
python tools/auv_evidence/ae.py run --run RUN_ID
```

- `AE-S6-06-F01`：`python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-06-F01`；输入为该 run 最新完成的 derived/normalized.jsonl（AE-S3-02 使用已校验 raw），保留新 revision。

**版本变更：** 2026-10-24 首次仓库实施；原编号不变；本卡补充不升级任何实物结论。
<!-- AE:CARD:AE-S6-06:END -->

## 5. 硬件采集地图与最小采样策略

| 编号 | 设备/来源 | 预建能力 | 初始建议与边界 |
|---|---|---|---|
| AE-H01 | Jetson | tegrastats、thermal/hwmon动态映射、只读模式快照 | 约1Hz趋势起步；真实频率/权限待测；绝不写sysfs |
| AE-H02 | 主机/进程/存储 | CPU/RAM/IO/网络/磁盘、进程和队列 | 约1Hz趋势起步；瞬态不能由此证明 |
| AE-H03 | ROS2 | 按实际topic/type/QoS记录，原有速率优先 | 不盲目record -a，预估吞吐 |
| AE-H04 | PC104 | 原始帧、接纳/故障/模式、时间索引 | 原速率，不抢绑生产端口 |
| AE-H05 | STM32 | 现有命令/回显/反馈 | 没有rpm/推力接口就标不可观测 |
| AE-H06 | TMR/ADC | 原始计数/电压/磁场与采样时钟 | 保留原始带宽，采样率不擅改 |
| AE-H07 | 导航/声学 | 原始+估计+质量/参考 | 原始时间与坐标，不能造声学流 |
| AE-H08 | 电池/供电 | 已有BMS和分路遥测 | 只读，低速数据不证明纹波 |
| AE-H09 | 仪器/外部真值 | CSV导出、已验证只读接口 | 型号/校准/采样带宽/测点位置必填 |
| AE-H10 | 照片视频 | 原始文件、run关联、时间标记 | 真照片不合成，视频同步误差须明示 |

字段缺失后写capabilities与gap，不能影响其他有效流继续被动记录。数据采集频率由实际链路与开销验证调整，不能因记录器拖慢控制再掩盖延迟。

## 6. 图与结论的现场补充检查

每新增aspect检查：它属于哪个问题/实验？需哪个字段/测点？已有文件够不够？时钟/单位/参考能否成立？会新增哪个M/F/C/G编号？需要重跑还是只重绘？允许结论是否变化？两份台账是否同步？

新图从已有raw生成时写新revision。缺raw必须给出最小补采项。第三方报告只有截图则记录历史素材，不从截图虚构时间序列。所有真正视觉检查记录实际渲染结果，无工具时NEEDS_REVIEW。

## 7. 计划变更历史

| 日期/版本 | 变化 | 依据 | 影响 |
|---|---|---|---|
| 2026-10-23 / 1.0.0 | 建立S0–S6、31实验、固定资产与双台账合同 | 用户本轮要求与执行书 | 仅规划；无仓库代码/实物完成度升级 |

后续记录时用实际日期、修改原因、受影响ID与兼容性；不要覆盖此初始行。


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

## AE-C02 续接：MCAP / SQLite 原始记录合同（2026-10-24）

实际实现为 `tools/auv_evidence/bags.py`：`Reader.records`、`inspect_bag`、`ingest`、`analyze`、`plot`、`report`。沿用 `ae.py import/analyze/plot/report/run`，没有复制控制程序，也不启动 ROS、router、bridge 或网络回放。已审计 `tools/extract_cable_tracking_jsonl.py`；沿用其 mcap-ros2 schema 解码能力，但补充了原脚本缺少的坏/空 JSON 保留、原生纳秒字符串、schema归档、源哈希和来源分层。SQLite 复用 rosbags 类型库，不手写生产 CDR 协议。

**输入和版本：** MCAP 使用嵌入 ros2msg schema；SQLite 使用 `mode=ro&immutable=1`，遇 WAL 拒绝，避免忽略尚未封口的数据或在源目录创建 journal/shm。当前 profile 为 `configs/auv_evidence/profiles/bag_observation.yaml`，只映射 arbiter、shadow_cmd、shadow_telemetry、tracking。ArbiterStatus 的 SQLite override 锁定 SHA-256 `4764dc43815987d710484d8e1f4edea35ded44e0d467ebf7524234427a73f5f7`，已与原录制 Git `6e4632a` 中相同定义核对；未知类型/不兼容 schema、IDL、坏编码不猜解，原 payload 保留并标解码失败。

**来源前提：** 先 `inspect-bag`，只报告 UNVERIFIED 来源；导入必须提供 provenance，包含 source_kind、original_run_id、canonical session_id、精确片段路径和 SHA-256、来源证据文件与哈希。不能凭 topic 名推断 REAL。元数据声明的片段缺失、路径越界、相同片段重复、未取回的 LFS 指针均拒绝。源 bag 只读引用并逐次哈希复核；配置、来源文字、schema、全部通道计数及所选 payload 字节另封口归档。

| 字段/文件 | 类型、单位和解释 | 缺失处理 |
|---|---|---|
| bag_log_time_ns | 十进制字符串，原生记录时刻 | 不称为接收单调时刻或传感器采样时刻 |
| bag_publish_time_ns | MCAP原生字段，十进制字符串 | SQLite无对应字段时null；不拿log_time填补 |
| source_stamp_ns | 原生header.sec/nanosec整数合成 | 无header则null；其时钟域仍UNVERIFIED |
| receive_monotonic_ns / receive_utc_ns | 当前历史包没有足够语义证据 | null + NOT_RECORDED / BAG_CLOCK_NOT_VERIFIED_UTC |
| source_offset / source_record_index | 字节偏移拿不到时null；另存实际消息序号ordinal | 不把ordinal伪装成字节偏移；SQLite另存row_id |
| payload_base64 / payload_sha256 | 原始编码消息字节及哈希 | 解码失败仍保留，不能丢行 |
| schemas.json / bag_inventory.json | schema原文base64/hash、QoS、通道/片段、全部/所选计数 | 0条topic和未知定义保留 |
| decoded / decode_status / decode_issues | 明确类型后解码；JSON大整数保精度，非有限值null+原因 | 空/坏JSON、缺schema、类型不符逐条可追踪 |

**指标变种与图号：** AE-S0-02-M01为所选bag消息解码数/所选原始消息数，M02为失败数，M03无可核发送计数则null；不能称PC104线协议验收或业务丢包率。F01画native record间隔，显著注明不是传感器age或已验证网络到达间隔；T01为bag类型/schema/时钟能力映射，legacy线协议字段表仍为独立待整理项。AE-S3-02-F01仅把包中实际可读的guard reported age、permission、command snapshot按同一bag记录坐标观察；缺命令/独立反馈时留空，不以0替代。无标注故障触发、有效源时钟映射、独立执行反馈，M01–M06均不可评价，F02写明原因。

**测试和补采条件：** 手写CDR String/Float32小夹具、LZ4 MCAP、只读SQLite、分片复用schema ID、坏/空JSON、缺schema、类型/版本不符、源哈希变化、原生大整数、数据来源与session保持、截断包保留ABORTED包已覆盖。相同源的SQLite与转换MCAP用多重集合 `(topic, exact_log_ns, payload_sha256)` 校验，重复消息必须计数，不按集合去重。真实补采仍须先核实只读fan-out/镜像或独立日志、原帧与时钟、接纳/回显及独立反馈；不要为录到shadow topic切换passive_mode或改变执行链。

**可复核命令（均已实际执行）：**

```bash
python tools/auv_evidence/ae.py inspect-bag --source .auv_data/bags/20260917_172857/rosbag
python tools/auv_evidence/ae.py import --id AE-S3-02 --format rosbag --source .auv_data/bags/20260917_172857/rosbag --provenance artifacts/auv-evidence/bag_acceptance/bag-offline__20261024T082048480551Z__5028682eaec2/mcap.provenance.json --mode offline
python tools/auv_evidence/ae.py run --run AE-S3-02__20261024T082157502622Z__40cf423480ee
python tools/auv_evidence/run_bag_acceptance.py
```

阈值仍UNSET，原生时间不构成跨主机同步，历史仿真不升级为当前Jetson实时/实物验收。当前新导入manifest的反馈能力为UNKNOWN；首批历史导入初始快照继承了粗粒度COMMAND_ONLY，其含义不代表观测到命令或动作，必须以derived质量报告、缺topic和null物理指标为准，旧封口元数据不改写。


## AE-C09 续接：媒体原件、帧时间与有界同步（2026-10-24）

本轮新增 `tools/auv_evidence/media.py`（validate/index/frame_index/synchronization/verify/inventory），复用core的exclusive-create/revision/封口与clocks的仿射映射。CLI为 `index-media --run RUN_ID --manifest MEDIA.json`；不新增试次、不重做raw、不改运行初始manifest。输入完整格式与示例在 `tools/auv_evidence/MEDIA.md`，再生成验收入口 `run_media_acceptance.py`。本模块是媒体/同步部分实现，AE-S4-03外部导航真值评估仍BLOCKED_CODE，不能把AE-C09整体标成完成。

| 接口/字段 | 合同与缺失语义 |
|---|---|
| schema_version/run_id/session_id/entries | 明确版本1及已有run/session；整份清单为当次完整revision |
| media_id/asset_id/media_kind/source_kind | 唯一条目，本实验P/V编号，区分实拍、截图、录屏、回放、历史图、布局夹具；来源与run一致，不混入/升级 |
| original/origin_evidence/edited_variants | 实际路径及SHA-256；实拍归属或时间旁证必须有文件，编辑版附裁切/标注操作，原件另保留 |
| captured_utc/capture_time_confidence/imported_utc | 未知拍摄=null；声明可信度UNVERIFIED/DECLARED/CORROBORATED；程序不核实拍摄内容，不以mtime或导入时间替代 |
| observed_metadata/recording_metadata | 图片容器和尺寸可实际验证；视频仅签名，decode_validation=NOT_RUN；fps、持续时间、掉帧仅显式声明，绝不据此发明帧时间 |
| frame_timestamps | 锁定外部JSONL/CSV哈希；frame_number和media_ns严格递增，ns用整数/十进制字符串；明确DECLARED_MEDIA_PTS_NS、覆盖与导出工具说明 |
| synchronization/marks | 至少2个不同可见标记，逐个事件文件哈希/record_id/时钟/boot/host和配对误差；无标记则UNVERIFIED，仍可索引 |
| frame_index.csv/sync_marks.json | 保留全部声明帧PTS；标定区间内给映射及误差，区间外reference_ns=null；帧号缺口不冒称相机掉帧 |

同步复用 `clocks.fit_map/apply_map`：去除大整数原点后拟合 t_ref=a*(t_media-t0)+b+ref0；保存斜率、drift_ppm、每对残差、最大残差及区间。映射界为声明配对误差最大值+观测最大残差+0.5ns舍入；不保证区间外或未建模漂移。跨来源/session/主机/boot/clock、源/接收时间混用、重置、UTC跳变、重复事件、浮点ns、缺误差均拒绝。状态仅ESTIMATED_FROM_DECLARED_MARKS/NEEDS_REVIEW，不构成严格同步或物理因果结论。

每revision封口input_manifest、media_index/frame_index、sync_marks、quality、media_manifest、paper/defense、环境及源码。原件/编辑版/参考事件/帧表的外部字节在导入前后和core.verify/audit重核。中止或未完成revision明确报错；旧revision继续保留并审计。双台账及coverage显示媒体清单，但预登记P/V实物资产保守BLOCKED_DATA，直到原件内容、时钟和对应实验经人工验收。

已执行：30项媒体契约测试+3项台账测试，日志见OUTPUT；另启动全量回归，结果由实际XML回填。小数秒手算映射反例使用两对PTS 10/110ns→参考原点/+200ns，斜率2；中点映射+100ns，配对界3ns得到3.5ns界；两端区间外均null。禁止通过调用被测函数自造期望值。

最小补采：原始P/V字节和归属登记、镜头描述、拍摄时间及可信度、原件与标注版分离；视频导出实际逐帧PTS/覆盖/工具，至少两组可见标记和同session有效参考事件，记录识别/采样误差。不得用截图证明rpm/运动已停、用声画并排证明同步，或生成假照片。无原件只保留拍摄清单。所有现场许可仍false。


## AE-S3-02-G003 续接：源失鲜保护范围的有界源码审计

可重跑 `python tools/auv_evidence/audit_freshness_scope.py`。该脚本锁定当前bridge/localization文件SHA、函数行号和原文，编译执行其中4个纯函数体，另调用既有纯AutonomyGuard；不import/构造BridgeNode，不启动ROS或发布器，不改生产策略。脚本不是ROS executor或整链联调测试。

本次核实：`handle_protocol_telemetry`首先用time.time刷新latest_protocol_telemetry_ts；`_current_telemetry_status`据该收包时刻计算并覆盖遥测freshness，而不是从传感器采样时间计算。`protocol_imu_packet_time_check`可拒绝PC104包时间重复/倒退；可选`_publish_protocol_imu`年龄门禁抑制IMU发布。其时钟表征包生成时间，函数注释明确不等于传感器原生采样时间。localization的可选`imu_anchor_fresh`同时检查本机收包age与ROS stamp age，失效时_on_timer退出并抑制导航/status。bridge的_on_sensor_status只缓存confidence/leak，不缓存该消息年龄。

配置扫描限于config/**/*.yaml及brain_linux/config/**/*.yaml；不凭无命中断言运行时未启用，实际有效profile仍UNVERIFIED。需继续追踪已批准profile、nav/MPC有效性和超时、arbiter回退及缓存状态，再在严格隔离环境完成离线联调。G003保持OPEN；不得由纯guard负结果推断整条生产保护链失效，也不能因存在可选门禁就称源失鲜保护已全覆盖。


媒体续接验收已实际完成（全量167项；另31项目标验证不与重复项叠加，日志见OUTPUT）。视频解码/自动逐帧PTS提取仍缺代码；本机ffprobe/ffmpeg已存在，后续可只读验证工具版本/参数并实现本地文件探测，保留原始工具输出、原生PTS/time_base、精确整数ns转换与误差，不以标称fps发明时间。源媒体仍按实际SYNTHETIC/SIMULATION/REAL分层。


## AE-C09 续接：本地视频解码与原生PTS（2026-10-24）

新增video.py：probe、normalize、read_probe、allowed_subprocess、render_acceptance_preview；CLI为 `probe-video --source VIDEO --timeout-seconds 60`，将返回目录probe_manifest.json的SHA引用放入index-media条目的video_probe。MEDIA.md给出完整字段/拒绝条件。ffprobe/ffmpeg实际版本均4.4.2-0ubuntu0.22.04.1，沿用已安装工具，不加PyAV/OpenCV依赖。

| 输入/字段 | 类型、单位与合同 |
|---|---|
| source / tool / commands | 常规本地文件及SHA，ffprobe绝对路径/版本/二进制SHA，三条完整argv/退出/耗时/stdout/stderr；不接受设备/LFS指针 |
| metadata.stdout.json / frames.stdout.json | 原样工具输出；元数据全流保留，逐帧仅明确选择首视频流v:0；非motion封面不作视频 |
| native_pts / pts_field / time_base / origin_pts | 原生pts或旧版pkt_pts，整数字符串，显式正有理数time_base，首有效原生PTS零点；DTS/best_effort只保留，不替代缺PTS |
| media_ns / rounding_error_ns / rounding_bound_ns | Fraction精确计算(pts-origin)*time_base*1e9后ties-to-even为整数ns；保留有理数舍入差，界1/2ns；不经float epoch |
| frame_pts.jsonl/CSV / quality | 全部解码记录，不丢缺失/重复/倒退/舍入碰撞帧；错误、计数冲突、stderr均PARTIAL；容器fps不用于制造时间 |
| probe_manifest / media.video_probe | 只有PASS、完整封口、源哈希/三条命令退出、原输出与重算一致才能自动ALL_DECODED_FRAMES接入；其他仍可保守仅签名索引 |

离线钩子仅新增固定ffprobe形状（版本、限定file协议及容器的元数据/v:0读取）；不放行任意ffprobe/ffmpeg/桥接命令。坏文件、禁用播放列表、超时保留ABORTED目录与部分原输出；只清理自己创建的子进程。独立探测来源UNVERIFIED；接入run须单独锁定SYNTHETIC/SIMULATION/REAL及归属，不凭视频名/解码推断实拍。

自动PTS再映射到参考时钟时，除原有人工标记/残差/映射舍入界，给拟合标记与每个映射帧各加abs(slope)*0.5ns的数值贡献；实际可见标记、帧定位与设备时钟误差仍须人工声明和核实，不由数值舍入界代替。测试手算a=2、人工界3ns时总界5.5ns；区间外仍null。

可重跑 `python tools/auv_evidence/run_video_acceptance.py`；生成数值图样CFR/VFR含B帧夹具，逐帧与预设PTS比对，验证坏包/禁用播放列表拒绝、原件未改、媒体索引与针对性回归。诊断图可单独 `python tools/auv_evidence/ae.py plot-video-preview --acceptance ACCEPTANCE_DIR`；只供synthetic合同检查，不新增实验F编号或P/V实物覆盖。

## AE-S1-04 实施合同：单执行器供电与热健康（2026-10-24）

新增health.py，接入stages/pipeline/ledger/registry。登记仍31实验/66资产，contract_revision=1.2.0，原1.1登记字节按SHA保留在configs/auv_evidence/history；不修改任何控制/许可/设备配置。实际全链命令：

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-04 --scenario default --seed 42
# 使用fixture实际返回的run_id
python tools/auv_evidence/ae.py analyze --run RUN_ID
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S1-04-F01
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S1-04-F02
python tools/auv_evidence/ae.py report --run RUN_ID --audience both
python tools/auv_evidence/run_health_acceptance.py
```

字段：voltage/current/temperature为V/A/degC；voltage_native/current_native/temperature_native与对应_native_unit保留mV/V、mA/A、mC/degC原值/单位。normalize_sample显式换算并保留依据；分析复核canonical/native一致，拒绝未知单位/非有限值。mC在此明确为毫摄氏度，不是电荷单位。rail/electrical_point/temperature_point逐流固定；current_sign_convention明确POSITIVE_DRAW/POSITIVE_CHARGE/UNKNOWN；load_active为记录/夹具事件，不是由该工具驱动的负载。共同session/source/host/boot/clock必须一致才能积分，不跨轨求和或跨主机相减。实际测量API/topic、传感器标定/量程/方向仍UNVERIFIED，当前只有合成输入。

| 固定指标 | 定义、分母和缺项 |
|---|---|
| AE-S1-04-M01 | 有效电压的逐样本均值，V，分母有效V样本数；不是时间加权均值 |
| M02 | 有效电流绝对值的样本峰值，A；原有符号始终保留，峰值不作推力推断 |
| M03 | 同轨V*I按明确正耗电方向梯形积分Wh；max gap=2s仅夹具参数，缺V/I或超间隔不续算；符号未知null |
| M04 | 有效case测点最高温度degC，分母有效温度点数；无传感器null |
| M05 | 最高观测温度减预先规定空载窗口[0,1]s均值；保存基线点数/均值/窗口；缺基线或缺温度null，不能拿后续第一点代替 |
| M06 | 有效能量积分秒数/完整声明窗口秒数；稀疏夹具窗口11s覆盖2s，不能删掉缺口改善分母 |
| M07 | 未审现场阈值与独立验收时始终null；所有现场安全许可仍false |

F01=电压、带符号电流、声明负载事件；F02=case温度、相对预载基线温升、负载事件。两图仅取本run最新完成derived/normalized.jsonl，PNG/SVG/sidecar与源码/参数另封口。长缺口分段不连线，同测点不因缺口换色；缺数据面板仍共享本run时间范围，明确NOT_EVALUABLE。

离线六场景default、missing_temperature、reverse_current、sparse_sampling、unknown_current_sign、missing_baseline。default四点V=50/49/48/50、I=2，梯形面积(99+97+98)=294Ws；反向后两点I=-2时净面积99+1-98=2Ws；稀疏时只算首尾两段99+98=197Ws、覆盖2/11。温度20/20/21/23，基线20，最大温升3degC；这些是已知数值的软件期望，不是传感器或设备性能。

最小补采：现有传感器V/I/T原始导出、测点/量程/带宽/标定、签名方向、同源时间/负载事件、预载基线与退出/保护事件；无温度保留缺项，不新增/拆改高功率线路。低速遥测不证明高频纹波，case温度不称绕组温度，V/I不称推力，阈值UNSET不判健康安全。


AE-S1-04缺失语义补充：全null只报告无有效温度数据，不推断传感器不存在；权限不足、源解析失败等原因从原字段保留并在M04分组计数。原生单位或测点未知需补采依据，不能拿温度空白或低采样率当健康通过。当前缺温度run的新derived/r002采用这一解释；旧派生保留版本历史。

C10归属与版本：新报告区分S3生产纯核心夹具、其他解析阶段夹具、normalized-data离线导入；保存report生成器环境和源码字节。生成环境快照与源副本需按SHA核对；不把图/报告存在当成物理结论成立。

状态补充：已有raw且代码可用、尚未分析/出图的F/T记PLANNED，先复用现有run；质量FAIL记BLOCKED_DATA，缺recipe记BLOCKED_CODE，真实P/V无原件或审核仍BLOCKED_DATA。最新实例与历史版本分开，不能将未调用绘图当成需要现场补采。


## 并行提交与本轮最终仓库状态（2026-10-24）

收尾观测HEAD由5c08821变为 `c06385672ddf32b3c20c2e35f2a07a02a8d6a9fc`（21:44:09+0800，Sync AUV thesis title and add standalone TeX builds）；本地相对origin/main为ahead1/behind0。23条路径为题名、TeX/PPT、构建入口及tools/generate_single_tex.py等其他会话变更，不涉及本任务包、configs/auv_evidence、common协议、bridge纯核心或所复用磁算法输入。对前一检查点全部source_hashes与当前文件复核，差异0；不据此宣称独立TeX/PPT提交的构建已由本任务测试。两个相关子模块仍干净且本地0/0。

本任务没有执行commit/fetch/push或暂存，没有回退该提交；AUV-EVID源码/配置按执行书继续保留未提交，其他本地资料未删除。提交/文件范围/源SHA复核记录：`artifacts/auv-evidence/checks/concurrent-head-review__20261024T134749657736Z__e6567b431e11/result.json`。以下阶段检查点以实际HEAD与源码哈希分别解释，旧run的5c08821快照不改写；最新检查点将重新记录c063856。

## AE-C02 实施合同：CSV显式映射与原件冻结（2026-10-24）

当前接口与完整输入字典见 `tools/auv_evidence/CSV.md`；代码 `csv_input.py`，实际示例profile `configs/auv_evidence/profiles/csv_health_fixture.yaml`。无新增依赖，仅Python标准库csv/Decimal/Fraction。它是导出文件适配，不是仪器采集或标定。注册实验仍31、资产仍66；CSV变种不增加实验覆盖、真实证据或独立试次。

```bash
python tools/auv_evidence/ae.py inspect-csv --source /实际路径/input.csv
python tools/auv_evidence/ae.py import --id AE-S1-04 --format csv --source /实际路径/input.csv --profile configs/auv_evidence/profiles/csv_health_fixture.yaml --provenance /实际路径/provenance.json --mode offline
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/run_csv_acceptance.py
```

| 合同 | 必要字段、处理与边界 |
|---|---|
| 来源 | 显式source_kind、original_run_id、canonical session、精确原件SHA、来源见证路径/SHA；录制host/boot未知时保持UNVERIFIED；导入主机不冒充录制主机 |
| 映射 | encoding/delimiter/quotechar、列名或常量、类型、native_unit、目标合同unit、可空/缺失原因、布尔真/假token；必须覆盖stage合同，不推断单位或ADC标定 |
| 原生时间 | clock.column/unit/role/id；Decimal→Fraction→ns十进制字符串，保留epoch最低位；不能精确到ns则拒绝，不暗中舍入 |
| 分析坐标 | analysis_time_ns=native-first_valid_native；time_s仅显示；RELATIVE_COORDINATE可为负的预触发原生值，分析时间仍保存相对坐标；按文件顺序校验，不排序掩盖重置 |
| 时钟角色 | 仅声明SOURCE_STAMP或RECEIVE_MONOTONIC时填相应共同字段；其他源/接收/UTC为null并说明缺失。CSV_NATIVE_COORDINATE_ONLY不能支持跨主机延迟或源失鲜结论 |
| 冻结 | raw/source.original.csv完整原字节、每行原始所有cells/物理行/字节范围/片段SHA、csv_inventory；profile原字节/规范副本、provenance与来源见证均存包内并封口 |
| 可搬迁性 | 外部CSV路径是历史来源；包内完整副本保持导入版本。外部导出更新/移动不改原版本，包内篡改必失败；不同于bag大文件外部引用依赖 |
| 失败 | 坏单元格/重置保留所有行，捕获COMPLETE与分析FAIL分开；指标空、plot拒绝、报告FAIL/claim NOT_EVALUABLE。语法截断保留原件/已解行/坏尾部，ABORTED，退出2 |

当前只实际验收AE-S1-04 synthetic profile（mV/mA/mC→V/A/degC，固定虚拟测点与POSITIVE_DRAW、maxgap2s、分析窗[0,3]、空载基线[0,1]）。正常四点与已有health原raw共用canonical session：能量294/3600Wh、温升3degC；缺温度保留能量但温度/温升null；坏数字、重置、语法截断分别保留负结果。布尔off明确为False，不通过字符串truthiness转换。其他已实现stage可做显式映射，但每份实际profile、参考和字段语义必须单独验收，不能拿本例代替。

AE-S3-02故障CSV仍需独立事件/时钟适配，当前明确BLOCKED_CODE。历史控制/磁扫描CSV只结构检查，来源UNVERIFIED，不自动接成闭环或独立位置真值。现有仪器记录器输出NPZ及重采样，CSV适配不替代其原生数据/标定审计。PCAP、原生仪器NPZ和真实外部真值链仍是可继续的软件工作；Jetson生命周期保持HANDOFF，所有现场许可false。

最小实物前置：提供既有仪器完整导出、型号/固件/校准/测点/量程/带宽/电流符号依据、原生时间角色和同session原始事件；按真实字段另建profile与来源见证。无需改线路、驱动推进器或启动未知厂商命令。缺依据继续null/UNVERIFIED，不以CSV解析成功当实物验收。

科研图布局检查补充：`rendering.text_bounds`只将实际处于坐标显示范围内的刻度标签纳入越界检查；Matplotlib locator创建但Axis未绘出的轴外tick另记ignored_off_axis_tick_labels。真实画布外文字仍必须报错，不能一并忽略。正向/反向横轴与真实越界文字均有实际渲染测试。NEEDS_REVIEW与人工发布审查继续保留；自动边界检查不等于排版/语义审核。

## AE-S1-02 实施合同：阶跃、死区与幅值响应（2026-10-24）

完整字段、M01–M08、F01/F02、公式、窗口、误差/分母、实际命令和补采条件见 `tools/auv_evidence/ACTUATOR_STEP.md`；本卡工具块也保存实际字段合同与指标定义。实现 `actuator_step.py`，复用core/metrics/pipeline记录、封口、版本与报告。registry合同版本1.3.0，原1.2字节按SHA归档；仍31实验/66资产，不改原图号、不改生产控制/许可/固件。

现有polarity recorder实际只有接收墙钟、回传RPM和姿态/深度，没有同步指令、事件窗、canonical session或独立时钟依据；生产thrust_to_rpm是配置映射。前者不能直接作为完整阶跃记录，后者不能当实测标定。验收包existing_source_audit/保留实际源码与哈希，未运行网络接收或注入工具。真实反馈来源、厂家幅值、测点/标定/带宽和水中负载仍UNVERIFIED；不因为有回传字段就补成独立测量。

冻结输入包括全体planned_trials（trial/repeat、start/step/end、从零到指定幅值）、source/host/boot/clock、command百分比、独立feedback及rpm/N/m单位与角色、分立来源ID、校准ID、负载介质、共同域核实及误差界；电流A只作为CURRENT_ONLY，不进入动作/力响应。不同时间域未规范关联、未知校准、回显或同源输入均保留null。CSV动态物理单位必须由profile常量feedback_unit和目标unit显式一致；不能从电流/PWM猜推力。

当前真实运行软件场景default、no_feedback、current_only、no_plateau、clock_unverified、missing_trial。26个预登记软件试次（13幅值×2数值复本）、每次121点20Hz；缺失一次也保留26分母。baseline相对阶跃[-0.5,-0.05]s、plateau[4,5]s、最大间隔0.051s、noise_floor1rpm、稳定带/平台跨度2%或噪声限、dwell0.5s，仅为合成分析参数，现场阈值UNSET。

默认一阶模型tau0.5s、延迟0.2s，预设5%死区、正/反增益30/24rpm/%、900rpm饱和。+20%代表试次的首次10%观测0.30s，10–90%上升1.10s，稳定2.20s；原始交点前后采样区间及映射误差一并保留。网格只支持正/反|command|起动区间(4%,6%]，不把预设5%写成测得值；复本完全相同只测分组，不是独立实物重复或重复性认证。

F01按冻结代表trial只画该段命令/合格独立反馈并标基线/平台窗，sidecar保留实际选择、规范t_ns窗及相对step显示窗；这些不是原生source_stamp_ns。F02每试次只画一个合格平台，按repeat区分；缺失/无效平台不补0，全部尝试留在trial_results.json/CSV与分母。正反幅值对任一计划复本缺失即排除该组并登记，不选择幸存记录改善不对称性。没有平台不拿最后一点补稳态，没有足够保持窗不判稳定，只有电流不生成rpm/推力或延迟。

新增规范坐标门禁：stage输入time_s须为有限数，且与t_ns字符串的规范坐标一致（1.1ns或两倍浮点ULP的表示容差）；类型错误/矛盾在计算前quality FAIL。该数值表示校验不能替代设备时钟映射或采样误差。字段单位对feedback_unit实际解析并检查非有限值。所有当前证据包测试已整包重跑，结果见OUTPUT；不能把仅解析/静态检查当充分验证。

现场最小前置：批准的安全幅值和介质/通道、同session命令与真正独立的rpm/位置/力、核实共同采集时钟/标定/量程/带宽、预先声明基线/保持窗和全体尝试。可先接已有完整文件；无反馈只记录命令，不自动动设备、拆线路或增加厂商命令。所有实物性能仍NOT_RUN，field_release_authorized=false；Jetson配置与采集生命周期保持原HANDOFF。

## AE-S3-05 实施合同：记录与离屏预览开销（2026-10-30 收尾）

完整命令、字段、指标公式、单位、排除条件与目标端前置见 `tools/auv_evidence/OVERHEAD.md`；实现为overhead.py，profile为 `configs/auv_evidence/profiles/overhead_host.yaml`，接入既有fixture/analyze/plot/report/ledger/audit。registry合同1.4.0，原1.3.0按实际字节SHA归档，仍31实验/66资产。它评估现有同步record_jsonl逐条磁盘检查/JSON/flush/fsync及预热Agg离屏绘制；没有改变生产记录器或实际控制/可视化配置。

三配置minimal、durable、preview共享只读预载SYN工作负载及最低RAM观察器；后两者加既有同步日志，preview另按每5周期draw。预热/首次绘制的墙钟和RSS单列preview_startup.json；所有arm保留预热内存。最低观察器与被测循环同进程，不是外部独立计量设备；其RAM记录在计时结束后封口。输入实际JSONL字节SHA、完整arm计算结果SHA、执行顺序均冻结，结果不一致则中止。默认6配对×3模式×20周期、10ms周期、64次计算、256字节输入，六种排列均覆盖，各模式在每顺位出现两次；标称3.6s，上限标称60s/实际90s，拒绝控制/传输选项。

共同字段包括pair_id/mode/cycle_id/status，原生scheduled/start/end/period_ns十进制字符串，observer_verified、host/boot/clock/session、profile_fingerprint/workload_sha256、measurement_kind/log_present、arm_cpu_ms/wall_ms/rss_start_mb/rss_peak_mb/write_bytes。原生source_stamp_ns=null，没有设备采样；receive_monotonic_ns是真实主机观察点，UTC仅归档；t_ns/time_s为同源相对显示坐标。来源严格分为SYNTHETIC_TIMING_FIXTURE和REAL_HOST_COUNTERS；实际主机primary REAL放host_measurements/，其workload仍SYNTHETIC，不计入非主机REAL或实物结论。

M01/M02是同组durable/preview相对minimal的平均响应(end-scheduled，包含迟到)差之中位数；M03/M04为miss-or-unobserved比例的配对差，分母含全部计划周期；M05/M06为完整arm进程CPU毫秒配对差；M07/M08为采样RSS增长MiB配对差；M09为未恰好完整匹配的可选日志点/全部durable+preview预期点；M10为有效配对/全部预登记配对。全部保留符号；不删失败组改善分母，不用模式中位数相减替代配对指标。未知计时、缺失或失败arm不能生成响应/资源差，缺失事实继续进入全部计划计数。重复周期、跨host/boot/clock/session/profile/SHA、不一致日程、串行重叠与无效资源拒绝。中断封存已观察部分，资源/日志验证未知写null，ABORTED，不重试硬件操作。

CPU为process_time_ns过程差，RSS为/proc采样MiB（字段后缀_mb），IO为内核write_bytes差；均不是系统峰值、独占分配、存储吞吐、功率或目标端实时性认证。不支持的计数器null并注明原因。实际冻结日志文件另列路径/字节数/SHA，不能用write_bytes=0推断没有日志。人工default、missing_arm、record_loss、unverified_observer分别验证手算值、完整失败分母、日志丢失和未知时钟；fixture不预设主机实测应更慢或达到阈值。

AE-S3-05-F01展示所有计划组的有符号响应/CPU/RSS/miss配对差，缺值不补线；标题保留明确来源等级，图例置于数据区外，实际导出DPI检查文字边界。AE-S3-05-T01是三模式语义汇总，保留全计划/有效arm与周期、资源、记录策略及median_frozen_log_file_bytes；无效语义配对不产表。图/分析/报告保存各自源代码、环境、输入哈希与recipe；全部NEEDS_REVIEW，selected_for_target=NOT_SELECTED，不自动发布TeX/PPT。

目标端仍HANDOFF：先确认被动接口、同任务负载、同步/最低计时、完整计划与记录计数、启动及稳态资源、GUI/video事件和预先阈值；保持电源、风扇、频率与执行许可不变。主机微基准不能代替ROS/Qt/视频、Jetson/PC104或水域验收。下一可实施P1为AE-S4-03独立参考有效窗口、时间/坐标/杆臂与误差界的离线链；不从估计轨迹制造真值、不对整段待评估结果拟合对齐。G003源失鲜实际部署保护链、G002独立动作反馈/时钟、S3-04-G001目标采集生命周期继续优先保留。

## AE-S4-03 实施合同：独立参考与导航评估（2026-10-30）

完整字段、坐标/时间公式、M01–M07、图号、八场景与补采前提见 `tools/auv_evidence/EXTERNAL_REFERENCE.md`，实施为external_reference.py，验收入口run_reference_acceptance.py，旧raw复用绘图入口refresh_reference_figures.py。先审计既有offline_ekf_benchmark.py、common/sensor_extrinsics.py和metrics.py；复用independent_rmse/wrapped_error_rad，不把仿真truth topic或正确坐标数学当作外部装置独立与实采标定证据。registry最终合同1.5.0、31实验/66资产不变，历史按实际SHA封存。

范围只含水平ENU艇体原点位置和ENU yaw rad，不包含深度/3D/速度精度。每点保留sample_id、内部ENU位置/航向/valid/source/frame，参考原生x/y/heading、quality/valid/kind/source/independent/used_by_navigation/frame，2×2对称位置协方差xx/xy/yy及位置/航向界；两方原生ns十进制字符串、参考native clock/boot、冻结时钟映射及规范评估域。原生epoch先整数相减再转换相对秒；参考只在clocks.apply_map的观测区间和同clock/boot内映射，显示时间必须与原生值一致，保留舍入/映射界。共同receive角色不用于推断参考时间同步。

config预登记全部sample_id/time_s与完整评估窗口、最大邻接间隔/关联时间/映射界/参考界、速度/角速率界；transform冻结原点/旋转、body到sensor杆臂、安装yaw、标定总位置/航向界、id/provenance/verified及不接触评估段的独立标定窗口。位置校正使用独立参考航向旋转杆臂，不能使用待评估航向。总位置标定界须覆盖整个评估几何范围内原点/旋转误差，不是仅平移误差。不能自动拟合待评估轨迹的旋转、平移、尺度、时间或杆臂；verified和来源声明本身不证明真实标定正确。

M01=有效参考点/全部计划点；M02=相邻计划点均有效且未超间隔的秒数/完整声明窗口秒数，不跨缺失段。M03=有效点水平sqrt(mean(de²+dn²))，逐点等权；M04=wrapped yaw RMSE；M05=最大水平误差；M06/M07=最大声明参考比较位置/航向界。比较界包含参考/标定、杆臂与映射时间下的声明运动界，不是估计器CI或概率保证；旋转后的传感器协方差另存，不能冒充完整body协方差。现场性能阈值仍UNSET。

无参考、质量/协方差/界不足、参考参与被评导航、同源估计充当参考、时钟未知/外推/低报界、未核杆臂或评估段拟合时，该点误差null并保留原因；不补0、不挑最近/最小误差参考、不插值外推。混session/source/host/boot/clock/map、重复/未登记点或网格改变拒绝聚合。缺整条导航记录仍在分母，以PLANNED_GRID_NOT_OBSERVATION派生占位呈现，不能增加原始测量数。raw结构quality与参考科学有效性分开；无有效参考时M01/M02=0、M03–M07=null。

八场景default/no_reference/reference_dropout/wrong_lever/estimate_as_reference/fitted_alignment/unverified_clock/missing_navigation分别覆盖手算值、掉线、已知标定未核、参考污染/泄漏、未知时钟与全计划分母。人工默认七点偏置(.3,.4)m/.02rad，RMSE .5m/.02rad；位置/航向参考比较界0.1350000025m/0.0150000005rad包含1ns声明映射界，均非装置实测值。虚假声称正确的杆臂仍会产生偏差；程序不得从待评估曲线拟合消去它。

AE-S4-03-F01使用两组各自真实x/y列画内部/有效参考body原点轨迹、等比例ENU/m；F02画误差、声明参考界、有效点及实际相邻有效区间，缺失和大间隔断线。空误差面板仍保留完整声明时间窗，未评价文字在数据区外；sidecar保存实际列、派生单位、规范t_ns窗、排除、原始/派生/指标SHA及每版renderer/环境/命令，全部NEEDS_REVIEW。reference_summary.json/planned_samples.json及association表保留全分母、标定、区间与每点理由；不以通用表冒充未登记科研表。

实采前复用场地已有独立参考，补齐完整原件、装置/校准/质量/协方差/界定义、未参与导航的来源证据、同session两流原生clock/boot与映射、ENU原点/轴及分离标定的杆臂/航向。按真实格式另建profile与来源见证；当前只有SYN夹具，没有真实外部参考/3D验收或新的水域动作。Jetson/ROS/PC104/STM32仍NOT_RUN/HANDOFF，field_release_authorized=false。下一可实施P1为AE-S5-02的安全基线能力矩阵和完整匹配配对分母，不混人工与自主性能、不删除失败run；G003/G002/S3-04-G001继续优先保留。

## AE-S5-02 实施合同：能力归属与匹配安全基线（2026-10-30）

完整字段、锁定条件、M01–M09、F01/T01、实际命令、排除及补采条件见 `tools/auv_evidence/BASELINE.md`；实现baseline.py，run_baseline_acceptance.py执行八夹具/既有模型/目标回归，refresh_baseline_figures.py复用封口包追加派生/图/报告而不重跑模型。registry合同1.6.0，原31实验/66资产不变，旧字节按实际SHA归档，不改生产控制或任何许可配置。

已复用/审计：既有extreme benchmark的nearest_index、sample_by_s、initial_state、plant_step和切线/LOS制导逻辑，当前桥接纯core、协议枚举及任务发布源码。旧MPC基准可调速/使用不同yaw gain，固定速度基线权限不同；旧0ms占位不当成计时观测。新对照只比较已有切线与LOS，锁定其余模型条件，不实例化优化器，不启动ROS或设备。原艇固件、PID/分配位置和真实旧系统能力仍不可确认；不能由任务自动化/代码存在推断算法创新或设备验收。

输入保留attempt/pair/arm/canonical_attempt_id、cycle_id与局部cycle_elapsed_s、profile SHA、sampled-route误差、heading command、原生counter start/end/clock/verified与latency_kind、terminal outcome/干预数、模型位置/姿态/速度及model_input。共同文件记录t_ns与尝试局部模型时间分开；纳秒先整数相减，拒绝负counter/浮点epoch/倒退或未知计时，缺时延不撤回仍有效的误差/控制。全部尝试/每对两侧、canonical原始ID、完整窗口及cycles在config先冻结，不按结果追加/删除计划。

锁定low-level种类/SHA、模型参数、路线/环境/初始状态/输入实现SHA、目标速度/速度权限、周期/窗口/计划cycles、安全profile与enabled/verified、完成scope、测量主机、误差与计时定义；方法ID/参数是声明的处理变量。M01的匹配包括尚未记录但计划条件一致的尝试，不等于证明缺失运行实际执行过配置；已观察profile SHA必须一致。手动/自主、保护关闭/未核、任何锁定条件差异不算性能配对。REAL来源不能拿numeric/model身份代替固件；外部CSV/历史S5-02 profile尚未验收，缺冻结capability inventory明确FAIL，不偷用当前源码补历史证据。

M01=设计匹配安全自主对/全部计划对；M02/M03=两侧已记录、完整、无干预success/全部匹配计划尝试（保留failure/abort/invalid/not_recorded）；M04为这两个文档成功比例的有符号差，不是真实成功率或因果效应。M05/M06/M07分别是候选−基线sampled-route RMSE m、wrap相邻命令速率RMS rad/s、声明kernel平均ms的配对差中位数，分别保留合格配对分母。失败/中止只要原窗口完整仍参与性能；干预/invalid/缺点不插值补值。M08=误差/控制/时延全部合格对/全部匹配对；M09=有记录尝试/全部计划尝试。部分幸存窗口的性能只是条件子集，不能删除失败后宣称总体改善。

canonical循环相同副本留raw并标记，不增加独立试次；冲突副本、混来源/尝试内clock/host/boot、计划别名、未登记尝试/点、错profile拒绝并保留负报告。八SYN场景default/config_mismatch/manual_baseline/missing_failed_run/unsafe_baseline/intervened_run/duplicate_copy/conflicting_duplicate分别覆盖手算、混条件/人工、删失败、保护、干预、副本与冲突。默认第三候选失败且误差更差仍保留；删其记录后候选文档成功仍2/3，不能变2/2。

有界模型默认四对×两方法×120周期、dt=.1s；每臂完成12s逻辑推进，指标只用0..11.9s的120个转换前样本，另存12s terminal state。预定相同对内初态/流场/完整路径和固定thrust输入、相同1.35模型速度目标/权限、yaw gain8；先后各两次，最大4对/120周期，捕获循环墙钟60s截止。模型位置/路径为SIMULATION、counter为从属真实本机字段；source stamp无物理源保持null，receive是真实观察点。M06是模型时间、M07是本机counter，均不能外推实际地速、设备执行率、Jetson调度或完整航线/水下任务完成。实际结果不预设候选优胜，不调窗口/条件改善结论。

AE-S5-02-T01只生成五行能力/责任语义表，输入raw/capability_inventory.json及精确源码字节/AST/SHA；协议枚举、仲裁、guard和任务发布记SOURCE_PRESENT_NOT_DEPLOYMENT_PROOF，底层位置/原固件仍UNVERIFIED。CODE审计是从属来源，不能和SYN/SIM性能混作物理证据。F01显示所有计划配对的有符号差/匹配，预先选代表对的原始误差/命令；图上同时写完成分母、未记录和观察非成功数，不画拒绝条件对的性能时序。comparison_summary/attempt_results/pair_results及sidecar保存每对/每指标分母、outcome/intervention/计划点、文件与局部时间、来源/单位/环境/recipe SHA；全部NEEDS_REVIEW，不自动发布TeX/PPT。

最小实采前置：同一已核固件/底层参数、原/新增软件版本及责任来源、安全自主profile、匹配路线/环境/输入/速度策略、所有尝试的结果/干预和同步/参考证据。高风险消融只离线或仿真，不能关闭实艇保护；现场许可false，Jetson仍HANDOFF。其他会话新照片/截图先只读盘点，来源/session未核不补作实物验收。下一安全P1是AE-S6-01受控磁输入、单位/标定和按独立会话留出；G003/G002/S3-04-G001优先级不变。

## AE-S6-01 实施合同：受控磁采集、标定与会话留出（2026-10-30）

本轮新增 magnetic_calibration.py，接入 stages/pipeline/ledger 与 registry 1.7.0；登记仍31实验/66资产，旧1.6登记按实际字节SHA保留。固定F01/F02，P01仍缺真实装置原图。最小离线链不等于真实磁实验或本卡全部科研合同收口。完整操作说明在 tools/auv_evidence/MAGNETIC_CALIBRATION.md；以下直接保留核心合同。

**复用和归属：** 审计 hardware_wrappers/fangkong_adc 的 ActiveChannelDecoder、voltage_to_magnetic_field、fit_ellipsoid_calibration、MagnetometerCalibration.apply、fibonacci_sphere 及 wire_field_vector。只加载固定已审代码；wire 仅提取纯函数AST，避免旧CLI顶层副作用。每run的raw/reused_sources保留解码、标定、生成器、单导线函数和Recorder五份实际源码及SHA。ActiveDecoder有符号24位转换为 count×range/2^23，旧固定通道函数2^31尺度不能混用；独立手写半量程字节为±5 V的golden测试。没有修改供应子模块、控制或设备配置。

**完整计划与拆分：** 五个SYNTHETIC采集：TRAIN两组各128点，HOLDOUT两组各128点+交流400点，总912点，留出656点/3会话。50 µT球面目标、20 mV/µT灵敏度、±10 V、2000 Hz均为冻结数值夹具；交流源为理想z向单线、50 Hz、sensor x=1→1.2 m。球面方向列表不是物理旋转时序；线性频率无关转移及0–100 Hz域不是实际DC到AC校准证据。没有实测传感器噪声，不报告真实噪声性能。

**字段/单位：** 共同run/session/source/host/boot/clock/record和原始时间照常保留；采集内acquisition_id/canonical_acquisition_id/split/sample_index必须与完整计划一致。sample_time_s为声明样本坐标s；sample_native_ns为原生整数/十进制字符串ns或null，另有acquisition_clock_id和sample_time_role，禁止float epoch重造ns。counts_x/y/z为原生有符号24位整数或全部null；voltage_x/y/z为V。instrument_profile_id/scale_verified对应冻结通道、量程、灵敏度和频率域，未知比例/错版本不生成µT拟合。reference_x/y/z_ut、reference_bound_ut为µT，reference_delay_s为s；reference_kind/source_id/independent/used_for_fit/valid与frame/clock/geometry_verified分开。source_current_a为A、excitation_hz为Hz，source_x/y/z_m和sensor_x/y/z_m为m；不可得或非空间夹具则明确不参与空间量推断。

**训练与验证：** 以原始采集会话拆分；同canonical、同内容身份、重复样本、逐点随机拆分拒绝。拟合只消费TRAIN电压与独立声明球模长，不读HOLDOUT参考或夹具真系数；三维及九参数设计秩充分，矩阵有限/正定/条件数另核。供应库未暴露优化器终止，不称收敛认证。独立矢量参考须不同源、不参与拟合、坐标/时钟/几何和界有效；缺一则参考误差撤回。SYN参考不能验证REAL数据。

| 编号 | 定义、单位、分母和限制 |
|---|---|
| M01 | 已记录/全部计划样本，fraction；不是未知硬件丢样概率 |
| M02 | 轨码点/有原生计数点，fraction；缺计数则null，不补0 |
| M03 | 训练校正模长对声明球模长的样本加权RMS，µT；不是独立试次数 |
| M04/M05 | 完整有效独立参考HOLDOUT会话的模长/矢量RMSE等会话中位数，µT；条件分母与全计划另存 |
| M06 | 有效留出参考点/全部计划留出点，含整会话缺失 |
| M07 | 达预声明数值矢量门槛的完整留出会话/完整留出会话；0.1 µT仅SYN软件门槛，现场阈值UNSET |
| M08 | 标定参数/模型总不确定度，null/NOT_ESTIMATED；不是ADC量化界 |
| M09 | 完整有效参考留出会话/全部计划留出会话 |

ADC半LSB经灵敏度和矩阵范数传播，仅为保留原生计数行的分量界；无计数/重采样电压不伪造界。标定、模型、温度、坐标与频响总不确定度仍缺。库health仅留原义，不能变成现场许可或矢量/尺度准确度。

**图与报告：** F01固定预声明holdout_ac，显示原计数、V、校正三轴/独立Y参考、解析源电流及几何；F02分开TRAIN/HOLDOUT模长残差和每会话矢量RMSE，缺会话/参考不补曲线。空图采用冻结计划时间域并隐藏无观测值刻度，矢量误差不显示负范围；分母和未知总不确定度在图上明示。plot只用派生值不重拟合。图均NEEDS_REVIEW，calibration_profile为NOT_SELECTED，不调用供应库save写设备目录。

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-01 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-01-F01
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-01-F02
python tools/auv_evidence/run_magnetic_acceptance.py
python tools/auv_evidence/refresh_magnetic_figures.py ACCEPTANCE_DIRECTORY
```

九场景为default、unknown_scale、axis_reversed、wrong_version、point_random_split、session_alias、missing_holdout、saturated_samples、no_reference。质量泄漏两例拒绝出图/无指标；其余负条件保留原始值和明确门槛。测试额外检查留出变化不影响训练hash/矩阵、四方向不足九参数、原生大整数时钟/计数电压冲突和未录计数不能算饱和率。

**AE-S6-01-G002与后续补采：** 原生NPZ严格导入仍未实现；生产Recorder可能只存重采样2000 Hz电压，丢原fs/计数/每点源时钟；Storage快照另缺灵敏度。不能使用旧分析器默认灵敏度回退，也不能凭calibration_enabled头部当作电压已校正。多个NPZ可能仍属于同次采集/滚动窗口，文件名/文件SHA不同不等于会话独立。下一软件动作先实现只读schema/dtype/shape/hash、原件冻结和显式采集身份/来源profile，再接现有分析；原件若无计数/时钟继续null。实物另需安全隔离源、源电流/频率与频响标定、几何/杆臂/时延、独立参考及误差界、真正跨会话留出和总不确定度；不得接触运行高压海缆。P01需真实装置原件与人工核对。

可引用AE-S6-01-C01仅为软件链、训练隔离和拒绝条件实现，配F01/F02及M01–M09；不得写球拟合或合成AC曲线证明真实三相海缆埋深。现场许可false。下一P1为AE-S6-03同次有限路线、AE-S6-04退化/重捕，P2 AE-S6-06仍保留；PCAP、原生仪器、真实参考/3D、部分科研表、路线投影、字体与目标采集生命周期等缺口继续保留，目标active。


## AE-C02 / AE-S6-01 原生 NPZ 回放合同（2026-10-30）

本节替代上次磁链记录中“严格NPZ适配NOT_IMPLEMENTED”的当前状态判断；历史记录保留。新增 instrument_npz.py、npz_fixture.py、tests/test_instrument_npz.py、run_npz_acceptance.py、refresh_npz_figures.py，接入ae/pipeline/ledger/core.verify/checkpoint。完整可操作schema与命令见 [INSTRUMENT_NPZ.md](tools/auv_evidence/INSTRUMENT_NPZ.md)。沿用31实验/66资产、AE-S6-01-F01/F02及M01–M09，没有新增实物覆盖或独立试次。无需新依赖。

**复用边界。** 审计ADC Recorder和DataStorage现行格式；合成场景实际调用纯Recorder.start/feed/stop_and_save及提取的DataStorage.write_npz AST。只加载已审生产代码，不构造AcquisitionController、GUI、设备或传输层。保存先前磁链五份供应源文件及storage.py第六份；供应子模块不改。Recorder历史电压可能已重采样，Storage是快照窗口，两者不证明完整采集、原ADC fs、原计数或设备时钟。旧header的bias/matrix/sensitivity只库存，既有标定不自动重复施加，缺头部灵敏度不借默认值。

**三个显式合同。** bundle schema1每条仅绑定一个planned acquisition和canonical_acquisition_id，列instrument NPZ及acquisition_evidence的path/SHA，可另列reference NPZ及reference_evidence。profile schema1固定experiment_id=AE-S6-01，source_id、allowed_source_kinds、parameters及ALL planned acquisitions全部显式。parameters采用既有磁合同的split/session/计划点数/fs、仪器量程/尺度/版本/频域、目标及来源、vendor SHA、数值门槛、代表采集。spec列instrument_profile_id、scale_verified、sample_processing（ORIGINAL_UNFILTERED / RECORDER_POSSIBLY_RESAMPLED / SNAPSHOT_WINDOW_UNVERIFIED）、constants及array_fields。binding固定input=instrument/reference、key、column可选、unit；无猜键/自动三轴重排/截断/单位推断。provenance明确original_run_id/session_id/source_kind，精确SHA覆盖bundle、所有原件/见证及非空origin_evidence；来源是有哈希的声明，不是物理真实性认证。

**原始文件与有界检查。** 仪器voltage非空N×3实数、sample_rate_hz正有限标量、channels原生整数[0,1,2]；参考文件仅含真实绑定数组，不制造voltage。ZIP/NPY只读不解包，先查header/dtype/shape/载荷大小，再allow_pickle=False；拒绝object/pickle、重名/路径越界、LFS指针、损坏/不支持压缩与虚假超大shape。单件64MiB/展开256MiB/128成员，bundle原件256MiB/展开512MiB/64计划/100万计划点；超限拒绝，不截断。当前NPY v1/v2，其他头版本不猜读。inspect-npz独立保存原字节、成员SHA、dtype/shape、原生头repr/浮点IEEE；始终UNVERIFIED。坏容器FAIL退出2；非有限电压库存PARTIAL、分析FAIL，原件仍保留。

**字段和时间。** 每run raw/originals独占保存所有原件/见证，instrument_inventory.json记录原路径→冻结路径/SHA/数组行列；profile/provenance原字节进config_snapshot。counts_x/y/z只接受仪器原生整数三轴绑定，sample_index只接受仪器原生整数，sample_native_ns只接受仪器整数或十进制文本。无计数不从V反推；已重采样/未知处理电压不能用计数估量化界；无源时钟不把浮点start_timestamp或输出fs造为ns。Ns保留精确十进制字符串。压缩数组source_offset=null，source_record_index是存储行，不冒充包序号；source_seq及receive_monotonic_ns/receive_utc_ns缺失均null+原因。为共用分析生成的analysis_time_ns/t_ns/time_s来自计划fs和样本坐标，clock_id=NPZ_STORED_ARRAY_COORDINATE；与独立acquisition_clock_id/native ns明确分离，不能算源丢包/跨主机延迟。

**独立性及参考门槛。** 原始采集见证必须匹配canonical/source_kind/original_run_id；canonical别名、全计划重复、同电压内容改名/改头冒充新采集均拒绝。统一profile.source_id固定磁源，不能逐行覆盖magnetic_source_id；参考reference_source_id必须固定见证常量，不得从数组别名构造。独立矢量只能来自不同路径/不同SHA的参考NPZ，不能来自仪器原件/常量；reference_sample_native_ns必须来自该参考原件，不得借主测Ns。reference witness明确独立true、used_for_fit=false、source_id与clock_id。仅双方原生Ns逐点完全相等、同名已声明clock、reference_delay_s=0才保留reference_clock_verified；数值相等但clock ID不同同样撤回参考资格。无跨时钟映射或非零时延校正实现，原值/原因保留；声明相同clock本身仍非实测同步证据。

**指标与图。** 沿用M01完整计划点数分母、M02原计数轨码、M03仅TRAIN样本加权norm RMS、M04/M05完整独立留出会话等权norm/vector RMS、M06全部计划留出点分母、M07在完整合资格留出上的0.1µT数值门槛、M08总不确定度null、M09全部计划留出会话分母。TRAIN不消费留出/合成真系数；计数/尺度/参考不充分时相应数值null，未记录采集不从分母删除。F01显示计数/V/µT/声明电流的实际可用层；缺层保留真实计划时间窗和原因，F02展示拟合/留出，图注明原source_kind/REPLAY、device/field NOT_RUN。标签改分行以容纳缺数据说明，无重拟合/重算指标；所有图NEEDS_REVIEW、profile NOT_SELECTED，不激活设备标定。

**离线测试及补采。** 12场景：actual Recorder、actual Storage、extended原生计数/时钟+独立参考、unknown_scale、clock_mismatch、no_reference、missing_acquisition、nonfinite_voltage、duplicate_content、canonical_alias、object_array、wrong_sensitivity。拒绝伪计数/时钟/源身份、pickle不执行、头/单位/形状/大文件/精确Ns、已冻结后删除外部输入仍可验证、真实纯Recorder的4000→2000Hz重采样等测试。所有输入SYNTHETIC，同一声明原run/session，变种不算独立物理试次。后续实采须完整原始未处理计数/电压、真实fs/通道/量程/频响/温度/版本、同次采集身份与全计划、参考原件及标定/坐标/共同clock或已核映射和不确定度；仅有旧V文件只能提供受限回放。大文件/分片、PCAP、真实原件/标定、跨时钟参考仍缺。可引用AE-S6-01-C01描述导入/分析软件合同，不能写真实磁精度或水下海缆验收。现场许可false，Jetson HANDOFF继续；下一专用P1是AE-S6-03同次数据链和AE-S6-04退化/重捕，P2 AE-S6-06保留。

## AE-S6-03 实施合同：同次有限路线记录关联（2026-11-03）

当前新增 inspection_route.py / tests/test_inspection_route.py / run_inspection_acceptance.py，接入stages/pipeline/ledger和registry 1.8.0；旧registry 1.7.0按实际字节SHA留在configs/auv_evidence/history。仍31实验/66资产，固定F01/F02/V01，不通过删除缺项提高覆盖。完整可操作合同见 [INSPECTION_ROUTE.md](tools/auv_evidence/INSPECTION_ROUTE.md)，这里保留接口、字段、指标与实采前提。

复用五份现行AUV-Master-Mag v2源码：types/config/detection/state_machine/tracking。夹具实际调用MagneticDetector、V2StateMachine、compute_tracking_correction；几何确认是明确的数值偏移资格，bridge/PC104/STM32为数值适配器，运动为离散模型。**没有运行完整AuvMagTrackingPipelineV2、ROS或真实设备**，不把源码责任表、合成时间和动作回显当成真实观测到运动闭环。实际node、mission autostart、历史报告/提取工具只审计冻结，不启动。

冻结参数：120个计划tick，dt0.2s、样本末0.2–24s；核心Track窗[3,22]s固定96点。局部FIXTURE_XY有限直线x∈[0,10]m、y0，20个0.5m格，corridor半宽0.5m；初始模型位置(0,0.8)m。磁包络为检测器测试斜坡、偏移观测为声明数值输入，不是新磁反演。供应修正m经1s数值响应时间适配m/s并限幅，不作执行器标定。所有变种共canonical_input_id=SYN_FINITE_ROUTE_SEED42；seed不代表独立实物重复。

原始行保留core.COMMON/units/time_s/t_ns，新增sample_id、magnetic_nt(nT)、observed_offset_m/estimated_target_y_m(m)、detection_score(无量纲非概率)/detected、observation_qualified、task_phase、geometry_allowed/autonomy_allowed、surge_setpoint_mps/lateral_setpoint_mps(m/s)、guidance_origin、pose_east_m/pose_north_m(m)/motion_kind/frame、reference_y_m及valid/independent/source_id/kind、intervention、mission_result、chain。实际键与units在registry和stages逐项登记。当前参考仅SYNTHETIC_MODEL_TARGET，真实外部参考/标定适配仍缺；未把FIXTURE_XY叫ENU或真实目标线。

chain八层固定observation→estimate→mission→setpoint→bridge→pc104→stm32→motion；缺层保留键且值null。每层record_id/parent_id/session_id/clock_id/stamp_ns/source_kind/record_kind/recorded/payload显式。ID整run唯一，parent实际相接，载荷分别绑定原观测、估计、许可、逐层命令与运动。混session/source使quality FAIL，无指标/图；缺层、坏父ID、未知clock、时序/跨度异常、浮点ns、载荷矛盾撤回该层和下游，原件保留。当前只支持声明共同clock和冻结tick内次序，跨主机/clock映射缺失；原始ns十进制精确保留，首观测1800000000000000001，模型层起tick、motion末tick。规范行坐标与各层ns分开，不能当实测通信/执行延迟。

模型运动另检查本tick位移=应用命令×dt；缺前点不跨缺口验证。核心窗外的未授权非零命令也拒绝数值完整trace。独立目标参考必须另有资格；不存在时横偏/占格null。先验路线即使几何误差0，也不能因此称观测驱动闭环。记录关联、原件SHA和方程一致性不是物理真实性、因果证据或独立动作反馈。

M01首次关联CONFIRM−计划首样本(s)；M02正序TRACK−CONFIRM(s)；M03完整运动TRACK记录−首TRACK(s)，仅离散模型起点。M04固定96核心点对声明目标的RMSE(m)，任何计划核心motion/reference缺失即null；M05合资格完整且TRACK核心点/ALL96；M06corridor内已采样占格/ALL20，无参考null、不插值连续覆盖；M07完整计划/核心/全格、正序阶段、无标记干预/无未授权命令及MODEL_COMPLETED的数值trace布尔值，不是因果或实艇认证；M08合资格层记录/ALL8×120=960；M09记录/ALL120；M10干预标记样本数，非独立事件/试次；M11物理巡检始终null。现场门槛UNSET，阈值仅数值合同。各层分母120、缺记录和失败保留，不能只挑成功片段。

F01显示声明目标、合成估计、数值轨迹与阶段；F02同规范轴显示观测/许可/逐层执行记录/条件横偏。缺计划点断线，缺motion标原因且不借未关联位置放置估计；空间纵轴覆盖冻结corridor/初始条件/实际合资格值，不放大目标舍入差为精度；无参考面板无虚构数值刻度。source/processing/场景及device/field NOT_RUN可见；sidecar保留参数/全窗/单位/源码/数据SHA及排除项，全部NEEDS_REVIEW。derived提供inspection_summary.json、chain_association.csv与planned_samples.json，paper/defense报告明确八层资格和结论上限。V01缺原视频保持BLOCKED_DATA，不造视频。

离线十场景default/mixed_session/missing_pc104/preset_route/unverified_clock/no_reference/missing_core_sample/human_intervention/wrong_parent/altered_motion。测试覆盖逐层缺失、父/载荷/时间/身份异常、全计划分母、几何0误差仍拒绝preset、实际供应组件对输入扰动的响应、模型方程、窗外未许可命令、原始封口及图断线/缺数据轴。初次错误测试期望另见OUTPUT，不调门槛美化负结果。

实采前最少补齐同一canonical session：原磁和估计/资格、任务/许可、路径/设定值、实际请求/接纳/应用关联、PC104/STM32协议/固件来源、独立导航/运动和目标线、原生clock/boot及映射/误差、所有干预/结果、同次原始视频。现场不存在的ID/独立反馈先审计登记，不把fixture键当成已有设备接口。真实外部参考、完整v2感知/ROS/实艇仍NOT_RUN，field_release_authorized=false，Jetson HANDOFF不关闭。C01/F01/F02/M01–M11仅引用软件合同及数值流程，不能搬用历史70m指标作本次实测。下一专用P1为AE-S6-04，P2 AE-S6-06、PCAP和既有科研/目标缺项继续保留。

AE-S6-04前置源码审计已冻结5份既有v2文件，详见checks/degradation-source-audit__20261103T151906529285Z__7c7f1fc1044d/audit.json；尚未建立该卡recipe或run。V2StateMachine的TRACK→REACQUIRE由reacquire_requested或tracking_confidence<0.2触发，REACQUIRE可由detected回CONFIRM，状态机不自行确认源/目标身份。RobustnessSupervisor仅适用于有外部anchor/nav/magnetic界的surveyed_straight_toy_corridor，撤回是锁存，不得改称通用自动重捕。后续接口预留独立源/目标标签、冻结试验/时间窗、原观测/质量/几何资格、状态/原因、软件设定值/实际反馈来源；未知标签不算误检/漏检，失败恢复与未记录窗口不能退出分母，标签不输入算法。完整字段/M编号/F01/T01待实现时逐项登记，不能把此源码审计当成退化实验完成。

## AE-S6-04 实施合同：完整纯v2 API的独立标签退化回放（2026-11-05）

完整操作入口见 [DEGRADATION.md](tools/auv_evidence/DEGRADATION.md)。以下将同一合同完整保留到永久PLAN，原始历史卡和旧检查点不覆盖。


本模块实际调用现有 `AuvMagTrackingPipelineV2.step_with_guidance`，包含检测、横切确认、FWHM/横向资格、状态及制导的原始纯 Python API。导航为预先编写的输入序列（包括位置重置），不是动力学闭环或独立实测航迹；不运行 ROS、bridge、PC104、STM32、设备或执行机构，不改变生产配置/执行许可。输入、输出、参数及供应源码均冻结，实际运动恢复 M07 始终 null。

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-04 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/run_degradation_acceptance.py
```

使用对应验收环境中的 Python；依赖及具体版本见 environment.json。需要 NumPy、SciPy、Matplotlib、pytest，完整包回归还涉及 README 所列 CasADi 等可选基准依赖。固定 registry 仍31实验/66资产，本卡 F01/T01 沿用原编号。

### 原始执行与标签隔离

`degradation.py` 在独立命名空间加载原有 api/types、api/cable_map、math_utils 和 v2 算法模块；跳过无关包初始化导入，不改供应函数。每次新建流水线实例，逐 tick 只传 `NavigationInput` 和 `MagneticInput`，从未把源/目标标签传入算法。原始包冻结输入及完整 tracking/guidance dataclass 输出，数组转换为 JSON 数组，原生非有限数字保留显式 `nonfinite_repr`，不变为零。用于指标的命令、状态和资格分别绑定到这些原始 payload/哈希。

所有输入来源为 SYNTHETIC，canonical_input_id 固定 `SYN_FULL_V2_DEGRADATION_V1`；变种不算独立物理试次。每 run 的 `raw/reused_sources/` 和 `degradation_source_contract.json` 保存供应源码及 SHA。共同 session 与 capture_session 必须一致，混次直接 quality FAIL，不产出指标、T01 或 F01。

`target_present` 表示声明的目标源，而不是“存在任意磁异常”；`target_trackable` 是事先标注的场景适用性，不是算法自己的置信度。假峰可以来自非目标磁源。M01只描述目标缺席时仍检测到磁异常，不能说算法已实现目标身份分类。几何 Track/横向资格同样不证明目标身份、执行许可或实际运动。

独立标签见冻结 planned_samples：每个样本的源/适用性、窗口、输入刺激均先登记；未知为 null。`unknown_labels` 输入与 default 相同，只撤回标签。`labels_from_estimate` 是故意不合格的反例：执行后由算法结果派生标签，标 independent=false/derived_from_algorithm=true；算法仍不消费它们，分析不得据此算错误率。标签见证/原件的物理真实性需实采另核。

### 固定计划、字段与单位

固定382个 tick、dt=0.2s，规范时间为0–76.2s；它是调用输入坐标，不冒充真实采样/接收延迟。原始输入的 magnetic.time_s、输出自己的 time_s 分开保存；被拒绝输入时输出可能保留之前的导航时间，不能覆盖成新采样时间。

| 窗口 | 样本数 | 时间范围（左闭右开） | 用途 |
| --- | --- | --- | --- |
| prepare | 177 | [0,35.4)s | 基线预热、触发和首次横切，不计几何错误率 |
| baseline | 10 | [35.4,37.4)s | 固定几何评估窗 |
| degradation | 20 | [37.4,41.4)s | 固定退化评估窗 |
| restoration | 165 | [41.4,74.4)s | 完整预定恢复横切，独立计恢复时间/完整性，不混入几何稳态错误率 |
| post_recovery | 10 | [74.4,76.4)s | 固定恢复后评估窗 |

错误率分母来自预先指定的三个评估窗，共40样本；恢复的165点不能删除，缺一条就撤回精确恢复时间/成功点估计。表格仍保留全部五窗及382点分母。磁刺激采用声明的解析单峰/双峰/背景变化，不冒充海缆物理标定；样本块4×3 nT、50Hz是 API 输入合同，不是已实现的高速采样器。导航在局部NED中用固定x=5m、z=-10m及脚本y/heading，未形成实际巡检运动。

- 标识：sample_id、capture_session_id、window_id，以及共用 run/session/source/time/units。
- 独立标签：target_present、target_trackable（bool或null）；independent/used_by_algorithm/derived_from_algorithm/kind/source_id 在config中显式冻结。
- 输入：magnetic_nt(nT)、magnetic_time_s(s)、navigation_sigma_m(m)、完整 input_payload 与 input_sha256。
- 原生输出：detected(bool或null)、detection_score(无量纲，非概率)、output_mode、lateral_valid、continuity_reason；完整 output_payload/guidance_payload/output_sha256。
- 软件制导：guidance_speed_mps(m/s)、guidance_heading_deg(deg)、safe_lock(bool)。不会向设备下发；不能把搜索/横切中的非零制导叫作错误执行或物理动作。
- physical_feedback(m/s)始终null并有原因；不从制导或导航脚本逆造测量。

冻结测试 profile 启用原 inspection 合同，maximum_observation_age_s=6、maximum_input_age_s=1.5、maximum_navigation_sigma_m=2，完整参数来自原dataclass并保存。它们是数值测试条件，不修改生产 YAML，不作为现场门槛。

### 指标、缺失与结论

| ID | 公式与前提 |
| --- | --- |
| M01 | 目标源标注缺席评估点中detected=true / 全部此类计划点；描述磁异常检测，不声称目标身份分类准确率。未运行检测器的hold输出保持未知，不能当false。 |
| M02 | 标注不可跟踪评估点中(mode=track且lateral_valid) / 全部此类计划点；是相对场景合同的几何误接受。 |
| M03 | 标注可跟踪评估点中未接受 / 全部此类计划点；固定稳态窗，不能事后挑出好片段。 |
| M04 | 恢复窗首个合资格Track调用时刻−预定恢复起点，s；必须有初始Track、退化期间观察到撤回、独立已恢复标签及全部baseline/fault/165恢复记录，否则null+原因。离散样本时刻，不是物理恢复延迟。 |
| M05 | 满足上述可评估条件且在完整恢复窗内重新Track的结果 / 1个计划恢复尝试；不合格仍保留分母1、eligible_attempts=0与null，不伪造失败/成功或移出计划。 |
| M06 | 已记录样本 / 全部382计划样本，不是未知设备丢包率。 |
| M07 | null，独立物理动作/恢复 NOT_RUN。 |
| M08 | 合格独立标签点 / 全部40计划评估点；未知/算法派生标签不计合格。 |
| M09 | 已声明无效输入刺激点中(safe_lock且speed=0) / 全部此类计划评估点；仅观察软件锁零行为，不是安全放行率。 |

M01–M03/M09保留完整计划分母、observed_events、unobserved、unknown_output；缺记录或未知原生输出就不给精确比例，另列基于已观察事件的上下界。标签未知/不独立时不给错误率或伪造上下界。M06的记录完整性不提升标签/真实来源覆盖。所有现场判据UNSET。

默认失鲜刺激为4s磁时间冻结，实际会先出现7/20点缓存几何接受，再13/20点hold/零制导；恢复横切在32.8s后重新Track。这是原代码在声明profile下的行为。假峰的40/40几何接受、短暂源消失和背景变化的缓存接受均必须保留；没有退化时观察到撤回，就不能把稍后的刷新横切称作成功重捕。独立几何、源身份和控制许可需要分开处理。

本次直接 API 保留了 magnetic.time_s；ROS回调源采样时间的传播是否保留，仍是 AE-S3-02-G003 的独立缺口。此测试不能证明部署链已使用原始源时刻，也不改变现有保护。

### 图、表与实采交接

F01同时间展示磁输入、原API输入年龄(s)/导航sigma(m)、独立标签、检测/横向/几何接受、实际原生模式、软件制导和物理反馈空缺。输入年龄为声明的调用time_s减原magnetic.time_s，仅限这个合成共同坐标，不冒充跨主机实测延迟；质量面板用分开的左右单位轴并显示冻结API预算。退化/恢复窗固定着色，缺计划点断线，已知布尔轴只用0/1，未知标签不画虚构数值刻度，软件速度轴从0开始。所有图NEEDS_REVIEW；缩略检查不能代替最终人工审查。

T01是五窗的结果表：计划/记录/缺失、合格标签、几何接受/不可跟踪时接受、锁零计数、原生模式/原因及物理未观察。`degradation_summary.json`、`window_results.csv`、`planned_samples.json` 保留分母和恢复排除原因；不是逐样本通用表或实艇验收表。

十二场景：default、source_absent、false_peak、multiple_sources、low_quality（导航不确定度超限）、short_loss、background_change、unknown_labels、labels_from_estimate、missing_recovery_sample、mixed_session、no_recovery。失败和未知保留，不调算法改善统计。

实际补采需同次原磁/原生采样clock、导航质量/外参、原检测/几何/任务/制导、独立源开关/目标/退化标签及时间误差、完整预注册窗口、所有失败/干预/退出和独立动作/运动反馈。真实源切换/故障只由现场安全方案授权；不为对照关闭保护。真实原件/单位/标定、跨clock映射与设备协议另核；当前仅支持已执行的SYNTHETIC合同，不接受随意REAL标记。Jetson继续HANDOFF，field_release_authorized=false。

旧registry 1.8.0原始字节保存为configs/auv_evidence/history/registry-0d3d9bf7c0faea7613680a9ebe36ee9d387b23f7a5e8e0f0d8abd0606f707ed1.json；现为1.9.0，仍31实验/66预登记资产。本卡M01–M09、F01/T01不替代实际水域或同次动作验证。最后一项专用卡AE-S6-06及原生PCAP/科研/目标缺项继续登记，目标保持active。

下一卡AE-S6-06只读复用审计已保存于artifacts/auv-evidence/checks/attribution-source-audit__20261105T081959080199Z__8c8df263983f/audit.json，冻结9份源码/文档。既有calibrate_shape_factor与calibrate_affine_width可作为同输入方法对照；vendor只核scan_id不核原采集内容别名，须增加canonical采集/内容身份和TRAIN→接受HOLDOUT→独立TEST三分离。该审计没有新增recipe/run/覆盖，不把toy RobustnessSupervisor扩大成通用身份/恢复算法。

## AE-S6-06 实施合同：已有宽度方法配对与独立最终TEST（2026-11-05）

完整操作入口见 [ATTRIBUTION.md](tools/auv_evidence/ATTRIBUTION.md)。这里完整保留接口、字段、拆分、指标、图表与补采条件；不覆盖原卡和旧失败记录。


实现 `attribution.py`，接入既有登记/封口/质量/指标/F01/T01/报告/永久台账。只复用既有 `shape_calibration.py` 中的常数比例和仿射宽度标定，不提出新控制器、不改变生产参数或执行许可。所有输入 SYNTHETIC，物理试次 0，现场许可 false；不能把本合同解释成受控测量、实时闭环或现场方法收益。

### 方法和共同条件

- constant：原 `calibrate_shape_factor`，原 `estimate_with_calibrated_models` 的单模型发布路径。
- affine：原 `calibrate_affine_width`，原 `estimate_with_affine_calibration`。
- 同一组两方法消费完全相同的扫描/标签分配、FWHM配置、baseline/noise和空间坐标；方法来源、输入SHA、profile SHA与实际原生输出逐项绑定。
- 实际执行并冻结 config/types/fwhm/shape_calibration 四份供应源码；私有namespace跳过无关包初始化，实际执行依赖清单必须与冻结四份完全一致。子模块不改，算法不复制重写。
- `FwhmConfig(altitude_m=0, smoothing_window=3, minimum_prominence_nt=.1)`，其余原默认值；完整原dataclass进profile。原形状、模型竞争和发布检查分支保留。仿射原有训练宽度范围门仍生效，常数方法没有自动获得同样的范围门；资格差异是结果的一部分，不擅自补门使对照更好看。
- native接受参数为最少TRAIN 5、HOLDOUT 3、有效比例 .9、MAE .2m、P95 .5m；只是冻结的合成工程选择，现场阈值仍 UNSET。原标定 source=`simulation`，运行时显式 `allow_simulation_calibration=True` 仅供隔离离线API；不改称 controlled_measurement，不选设备标定。

### 预声明输入、标签与拆分

三组 g0/g1/g2，合成宽度偏移分别 0、+.35、−.25m。每组 TRAIN分离参数(2,3,4,5,6)m，接受HOLDOUT(2.5,4.5,5.5)m，最终TEST(2.25,3.75,5.75)m。每扫描301点、x∈[−30,30]m，baseline=2nT，声明noise=.02nT，幅度 `18+2*组序号+.2*组内序号` nT。默认包络是既有单元用的洛伦兹型数值轮廓 `2+A/(1+(x/(参数+偏移))²)`，不视为真实海缆或频响证据。

共33个预登记采集单元，15 TRAIN、9 HOLDOUT、9 TEST。它们是程序数值条件，不是33次独立物理采集或三个独立水试run。seed兼容元数据不改变这一确定性输入；不得用改seed或改文件名增加独立试次。

TRAIN才拟合参数；HOLDOUT只用于native接受检查及其原有不确定度下限，不能再称最终独立测试；最终TEST的参考不传入任何运行时估计API。HOLDOUT的原统计不当最终收益。分别记录实际train_ids/acceptance_ids及输入/参考摘要，TEST混入拟合即quality FAIL。

reference_m是生成器声明的分离参数，`reference_independent`只指没有从估计输出推导，不是独立物理仪器；kind固定 `SYNTHETIC_GENERATOR_PARAMETER_NOT_PHYSICAL_TRUTH`。输入生成依赖参数本身不等于实测真值。未知参考允许保留算法输出，但撤回误差/收益。埋深/海床、控制平滑和实际闭环不在这个静态宽度方法对照的可评价量内。

### 字段和原始记录

共同run/session/source/host/boot/clock/record与来源字段沿用core，均明确SYNTHETIC。`time_s`为0..32的记录组装序号坐标，t_ns为该坐标×10^9的精确十进制字符串，**不是扫描持续时间、采样时钟或kernel时延**。空间数组x才是每次扫描的米坐标。

| 字段 | 单位/语义 |
|---|---|
| acquisition_id / canonical_acquisition_id | 完整计划ID/原采集身份；别名和重复拒绝 |
| group_id / split | g0–g2；TRAIN/HOLDOUT/TEST，完整分配不能按输出改窗 |
| capture_session_id | 与common session绑定，混会话拒绝 |
| input_payload | 原x_m(m)、envelope_nt/baseline_nt/noise_nt(nT)数组/数值，301点，有限/有序 |
| input_sha256 | 上述完整规范payload摘要；跨采集同内容副本不能冒充独立留出 |
| reference_m / valid / independent / source_id / kind | 声明分离参数(m)及单独资格/来源；未知不填0 |
| reference_usage | FIT_TARGET / ACCEPTANCE_ONLY / FINAL_TEST_ONLY |
| method_results | TEST两方法各自原生完整FwhmResult、输入SHA和profile SHA；TRAIN/HOLDOUT为空，拟合结果另存 |
| result_sha256 | 完整原生结果摘要，拒绝丢失/伪造输出资格 |

完整计划、共同profile、实际executed_calibrations在config_snapshot/config.json中明确分栏冻结；后者是已执行算法输出而不是生产配置。raw/attribution_source_contract.json另存拟合输出和实际执行源码；raw/reused_sources保存原件。原生非有限数采用显式repr而非0。无计时counter，不用0填耗时。

在任何指标前核全33计划、3组×5/3/3拆分、canonical与输入内容去重、完整实际拟合输入及参考摘要、原生source/model、共同profile、逐行组装坐标/顺序、session/source、计划字段/输入和结果摘要。quality FAIL时metrics为空、无T01、拒绝F01，FAIL报告和原件仍保留。

### 指标、全计划分母与图表

| 编号 | 定义和评价边界 |
|---|---|
| M01 | 每组全部3个TEST的`mean(abs(affine−reference)−abs(constant−reference))`，再三组等权平均，m。只有全部9个TEST配对均合资格才给主数值；任意缺失/拒绝/未知参考则null，分母仍3组，不用幸存组替代全体效果。 |
| M02 / M03 | 已记录原生valid constant/affine输出数 / 全部9计划TEST。是已文档化输出覆盖，不是未知真实可靠性；observed_rejections与unrecorded分列，缺失不假装已观察失败。 |
| M04 | 双方法及参考合资格TEST配对 / 全部9计划TEST。 |
| M05 | 全部3点均合资格组 / 全部3计划组。 |
| M06 | 记录采集单元 / 全部33计划采集单元。 |
| M07 | null，独立物理方法收益 NOT_RUN，physical trials=0。 |
| M08 | null，原生kernel counter未录，不能根据参数个数猜时延。 |
| M09 | 合资格生成器TEST标注 / 全部9计划TEST。 |

所有现场门槛UNSET。完整组仍显示有符号条件差，失效组列出原因；主M01不能由条件子集的好结果升级。既有一个系数与仿射两个参数是复杂度事实，不是时间/资源/功耗或科学创新证明。不报告这个固定程序上的显著性或物理重复性区间。

F01三面板依次为全部计划TEST的已合资格绝对误差、原生valid/缺失、三组有符号MAE差；未知/拒绝不补0，无合资格误差隐藏虚构Y刻度。图注明SYNTHETIC/DIRECT、原方法、拆分、物理试次0和未测时序。T01为全部三组的收益/资格、native接受状态、参数数目、未知时延和证据等级；不是通用逐样本表。`attribution_summary.json`、`test_results.csv`、`planned_acquisitions.json`、`executed_calibrations.json`保留全分母与所有排除。图仍NEEDS_REVIEW，人工发布审核另行完成。

### 命令与反例

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-06 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-06 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-06-F01
python tools/auv_evidence/ae.py report --run RUN_ID --audience both
python tools/auv_evidence/ae.py audit --id AE-S6-06
python tools/auv_evidence/run_attribution_acceptance.py
```

上面的验收命令默认新建十三场景并跑完整回归。已有数据时分开执行，回归不会重建正式raw：

```bash
python tools/auv_evidence/run_attribution_acceptance.py --phase workflows
python tools/auv_evidence/run_attribution_acceptance.py --phase regression --reuse COMPLETED_WORKFLOW_DIRECTORY
## 仅在前次实际进程已终止、原封口可验证时恢复部分工作流
python tools/auv_evidence/run_attribution_acceptance.py --phase workflows --resume-partial TERMINAL_PARTIAL_DIRECTORY
```

部分恢复复用已完成raw；存在分析时只追加图/报告，保留原指标。原件ABORTED/损坏或同场景身份冲突时拒绝自动重采；不以一次观测超时当作进程结束。每次验收采用独立目录，真实子进程PID/argv/退出码和stdout/stderr直接落盘，启动与终态分文件，失败/中断不覆写。workflow-only阶段的pytest是NOT_RUN，不能解释成0项测试通过。

十三场景default、out_of_range、wrong_shape、partial_native_failure、missing_test_record、unknown_reference、leaked_test_label、split_alias、duplicate_content、wrong_version、mismatched_input、mixed_session、missing_failed_test。六个质量拒绝分别验证真实离线TEST泄漏、canonical别名、内容别名、版本不匹配、不同输入和混会话；其他反例保留native拒绝/未知/缺记录。删去三个已执行但未录的失败TEST仍6/9已记录有效覆盖，不能变6/6；主M01继续撤回。原始输入与失败不因显示或验收恢复被重建。

### 后续补采和允许结论

AE-S6-06-G001继续标原始真实数据、共同参数/模型域/独立标定/采集身份未核；本软件入口不自动关闭该实物缺口。实际比较须同原始输入/配置、已核安全基线、独立采集/clock/标定/参考和误差界、提前冻结的全计划、独立最终TEST，以及全部拒绝/失败/干预原件。有真实counter再单列同域kernel范围和实际记录开销。未知真实文件只可另建已核profile，当前适配严格SYNTHETIC，不随意改source_kind接入REAL。

可以引用C01/F01/T01/M01–M09描述已有方法配对、拆分、拒绝与完整分母的软件实现；当前数值只证明这组明确数值轮廓上原代码的输出差异，不证明通用算法因果改进、真实标定精度、受控水域重复性、物理闭环或实艇安全。危险消融不进入设备。AE-S3-02-G003源采样传播、G002独立动作/时钟及AE-S3-04-G001 Jetson HANDOFF继续保留。

下一项AE-C02原始PCAP准备审计见artifacts/auv-evidence/checks/pcap-source-audit__20261105T094709991731Z__cf1313b93cb9/audit.json：现有两份pcapng完全同SHA，只算一个独特内容；只读tcpdump每份138条输出，UDP长度145字节57条、72字节46条。仅长度匹配还不能确认当前解码/固件/来源，状态UNVERIFIED，不增加run/REAL/独立试次。下一步先做有界容器/链路/原始字节与显式来源profile，再用冻结的common.protocol严格核帧头/长度/校验；capture clock、PC104 uptime、DVL source uptime和接纳回显分开，receive锚定函数不证明跨时钟同步。

registry 1.9.0原字节保存为configs/auv_evidence/history/registry-ba3fef04f0943410f41c0bc763387f7c45b40b6109c97094909d2feec5c96fd8.json，现为1.10.0；仍31实验/66预登记资产。31/31只是最小recipe/报告覆盖，PCAP、原生真实profile/标定/clock、3D参考、部分科研合同/表格、任意路线和目标采集生命周期仍缺，目标active。

## AE-C02 实施合同：原生PCAP/PCAPNG文件观察（2026-11-08续接）

AE-C02 的离线适配器为 `pcap_container.py`、`pcap.py`；确定性原生帧夹具为 `pcap_fixture.py`。仅读取本地文件，不启动 sniff、socket、bag play、网络回放或执行链。Python 标准库解析容器/链路，严格帧解析直接调用当前 `common.protocol`，并冻结 protocol、enums、physics 三份源码；不重写生产协议，不修改许可。`field_release_authorized=false`。

合同与报告使用 UTF-8。非 UTF-8 默认环境以 `python -X utf8 tools/auv_evidence/ae.py ...` 或 `python -X utf8 tools/auv_evidence/run_pcap_acceptance.py ...` 启动，确保共享台账路径也按UTF-8处理；PCAP自身报告写出显式指定UTF-8。本机后台验收另外以仅对子进程生效的PYTHONUTF8/PYTHONIOENCODING和C.UTF-8 locale启动，不修改系统locale。

## 入口与来源

未知来源只检查，不分配 experiment run，不推断 REAL：

```bash
python tools/auv_evidence/ae.py inspect-pcap --source /绝对路径/input.pcapng
# 显式当前协议候选profile可用于严格帧观察，不是历史固件认证
python tools/auv_evidence/ae.py inspect-pcap --source /绝对路径/input.pcapng --profile PROFILE.json
```

输出 `pcap_inventory/inventory__*/` 包含原件 original.capture、部分或全部 packets.jsonl、inventory.json、profile、环境/源码和 checksums。每次追加新目录；坏容器返回 2，保留已完整读取的前序包和错误偏移。文件缺失、超过上限或 LFS 指针则记录失败，不造原件。所有 inventory 来源恒为 UNVERIFIED；文件名、地址、接口和帧解析成功均不证明实物来源。

正式导入目前只映射 AE-S0-02 和 AE-S3-02：

```bash
python tools/auv_evidence/ae.py fixture-pcap --output /新的本地目录/capture --scenario default
# 使用返回的source/profile/provenance路径；fixture始终SYNTHETIC
python tools/auv_evidence/ae.py import --id AE-S0-02 --format pcap \
  --source /新的本地目录/capture/fixture.capture \
  --profile /新的本地目录/capture/profile.json \
  --provenance /新的本地目录/capture/provenance.json --mode offline
python tools/auv_evidence/ae.py analyze --run RUN_ID
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S0-02-F01
python tools/auv_evidence/ae.py report --run RUN_ID --audience both
```

S3 使用同一导入接口，随后分别 analyze、plot F01、report。F02 因没有标注故障和已核时钟映射返回 `BLOCKED_DATA` / 2；不要使用遍历所有图的通用 `run` 假定该变种全部图可生成。F01 遇多接口或所选包无时间戳则 `BLOCKED_CLOCK`；空文件 `BLOCKED_DATA`。报告仍保留缺图和全部 null 指标。

## Profile / provenance

JSON 合同和每份来源见证限 1 MiB，拒绝重复键和 NaN/Infinity。profile schema_version=1；明确 profile_id、当前三份源码相对路径→SHA、正有限 `nominal_main_motor_rpm_scale`；这只是生产原有 RPM 名义换算，不是推力标定。1–32 个 selectors，每个明确：

| 字段 | 合同 |
| --- | --- |
| source_id | 声明流身份，非自动识别设备 |
| interface_key | section:interface 或显式 `*` |
| source_ip / destination_ip | 规范精确地址或显式 `*` |
| source_port / destination_port | 0–65535 整数或显式 `*` |
| frame_kinds | uplink / downlink 的显式非空列表 |

多个 selector 命中保留 AMBIGUOUS_PROFILE_SELECTION；不能自动挑好包、猜端口或只选帧头正确的负载。NON_IP/NON_UDP 可确认为未选；碎片、未知链路或端点不可知保留 selected=null，独立计入 unresolved。端点已知但 UDP 长度坏仍可计所选拒绝，不悄悄丢弃。

provenance 必须声明原始 source_kind（SYNTHETIC/SIMULATION/REAL）、original_run_id、canonical session_id、精确原件绝对路径→SHA、profile 原字节 SHA，以及 1–16 份本地 JSON 来源见证 path/SHA。每份见证 schema_version=1，绑定同一 source_kind/original_run_id/session_id/capture_sha256；重复见证内容拒绝。见证哈希只绑定声明，不认证物理真实性。原始 actuation_state 缺失保持 UNKNOWN，与本次离线回放无执行分开。现有来源不明抓包不得为通过门槛而编写 REAL 见证。

原件一次有界读取、内存解析并冻结；profile/provenance 原字节、来源见证、协议源码和全部 packet 元数据都封口。后续仅依赖冻结副本；外部原件删除不影响复算，冻结副本篡改会被拒绝。

## 容器、网络与时间

PCAP 限 2.4、四种 endian/微秒/纳秒 magic。PCAPNG 限 1.0，按 section 重置 endian/interface，检查重复块长、有限 section 长、IDB、EPB、旧 PB、SPB、ISB 及有界 TLV；未知块只导出 type/offset/length/SHA，原内容留在原件，不导出 secrets。最大文件 64 MiB、包 1 MiB、100000 包、200000 块、64 section、每 section 64 接口；超限显式失败，不截断冒充完整。

支持 Ethernet/至多4层 VLAN、SLL1/SLL2、RAW/直接IPv4/IPv6、有界 IPv6 扩展及完整 UDP。碎片不重组，source routing/ESP/jumbogram 等明确不支持；坏 IP/UDP 校验仅说明捕获字节，未知 offload 不推断线上丢包或送达失败。原生协议 parser 严格检验长度、帧头、帧尾及帧校验，非有限字段保留缺项原因。

| 原始/规范字段 | 语义 |
| --- | --- |
| source_offset / block_offset | 实际原文件包字节/块偏移，非人为序号 |
| packet_index / packet_sha256 | 完整包序号和精确 captured bytes SHA |
| captured_length / original_length | 捕获与声明原长度，截断标志分列 |
| interface_key / linktype / section endian | 容器原生接口能力，不认证设备 |
| capture_ticks / ticks_per_second / offset_seconds | 原生整数十进制字符串，NG 默认10^6或显式10/2幂，偏移为有符号秒 |
| capture_time_num / capture_time_den | 精确有理数秒；epoch 不经 float 相减 |
| capture_time_ns | 仅精确整数纳秒时为字符串；sub-ns 或无时间戳则 null，不静默舍入 |
| source_stamp_ns / receive_monotonic_ns / receive_utc_ns | 全 null，捕获时刻不冒充采样/接收钟 |
| boot_id / clock_id | boot UNVERIFIED；clock 按捕获 section/interface 分域 |
| decoded / source_seq | 当前原生 parser 字段与8位帧计数；uptime/DVL/echo 不当作同步或反馈 |
| frame_parse_valid / value_valid | 原生帧解析与数值/网络/截断质量分开 |

同一接口、声明流、帧类别的相邻记录计算精确有理数间隔；缺时刻即断开，不跨缺口连线。倒退时刻/非正间隔保留并使质量 PARTIAL。不同接口各自局部原点，无跨钟拼接。SPB 无时间戳保持 null；ISB 原生计数只做能力记录，不由部分 capture drop 值推出端到端丢包率。

## 现有编号的该变种含义

| ID | 输入、分母和结论上限 |
| --- | --- |
| AE-S0-02-M01 | 严格原生帧成功数 / 已识别所选 UDP 数；端点不可确认数量另列；不是整文件/网络送达率 |
| AE-S0-02-M02 | 同一所选 UDP 子集的原生帧拒绝数；坏校验和未知头均保留 |
| AE-S0-02-M03 | null；没有发送端完整分母、boot/计数器解释、捕获丢失见证 |
| AE-S0-02-F01 | 单接口/流/类别记录间隔与全部包序号的解析状态；不是源失鲜/网络延迟 |
| AE-S0-02-T01 | 原生接口/链路/计数、所选解析能力、原生时钟和缺项；不是固件认证 |
| AE-S3-02-M01–M06 | 全 null；故障/撤权/采样接收clock和独立反馈未建立 |
| AE-S3-02-F01 | 单捕获钟观察：源年龄未知、许可未知、已解码名义命令、物理反馈未知四层；不是已同步因果链 |
| AE-S3-02-F02 | BLOCKED_DATA；缺标注故障与可核时钟映射，不能造响应统计 |
| AE-S0-02-G005 / AE-S3-02-G005 | 原始来源/固件/profile、clock、故障及独立反馈补核；先找已有证据，不自动要求补采 |

quality PASS 仅局部文件解析条件满足，PARTIAL 保留缺失/坏帧/未知，不签发实物合格。图同时标具体来源及 REPLAY、NEEDS_REVIEW，最终人工发布审核 NOT_RUN。paper/defense、claim_links、gaps 和永久双账同步。

## 验证与后续

```bash
python -m pytest -q tools/auv_evidence/tests/test_pcap.py
python tools/auv_evidence/run_pcap_acceptance.py --phase workflows
# 仅当已独立核实原进程终止、并冻结部分证据的观察记录时恢复
python tools/auv_evidence/run_pcap_acceptance.py --phase workflows --resume-observation 观察目录/observation.json
python tools/auv_evidence/run_pcap_acceptance.py --phase regression --reuse 工作流验收绝对目录
```

验收驱动记录真实 child PID、开始/终态、argv、退出码、stdout/stderr、预期拒绝和保护断言；回归复用12个原 run，不重造 raw。容器损坏和来源/profile 错误必须保留失败记录。工作流阶段 pytest 明确 NOT_RUN，完整 regression 的 XML 单独计数，历史失败不改成 PASS。

部分工作流恢复需封口的OBSERVED_STOPPED观察记录绑定原目录的全部字节，核实原driver/child身份已不再运行；观察超时不等于终止。已完成原raw/指标/断言验证后复用；只为未完成阶段追加revision，保留原无终态日志及未封口图片，不伪造原退出码。当前验收图是诊断用PNG/SVG，并非论文正式图；纳入论文前按WRITING_AND_FIGURE_RULES完成中文样式、PDF/600dpi导出及实际论文页审核。

若12个场景和来源反例均已封口、仅最后audit收到中断，可用 `--phase workflows --finalize-from 原验收目录`：先核实前序每条真实退出与全部原件/断言/inventory，再只补audit。中断记录不改写PASS；其他命令失败或无终态不能用这个入口掩盖。

容器布局参考 [PCAP draft-09](https://www.ietf.org/ietf-ftp/internet-drafts/draft-ietf-opsawg-pcap-09.html) 与 [PCAPNG draft-06](https://www.ietf.org/ietf-ftp/internet-drafts/draft-ietf-opsawg-pcapng-06.html)，均为工作草案；本实现是有界支持子集，不声称标准认证或任意格式兼容。

现场前须独立核对捕获位置/接口、原固件、配置/单位/标定、发送/捕获分母、源采样与接收 boot/clock 映射误差、同次事件和独立动作反馈。当前没有在线采集生命周期、目标 Jetson/PC104 实测、macOS/Windows 原生验收或现场动作授权。

本轮已执行入口、来源/负例、实际run、测试和保护断言见OUTPUT同名小节。最小recipe覆盖仍31/31，不升级真实来源或实物覆盖；G003源时刻传播、G002独立反馈及clock、Jetson HANDOFF仍优先。后续安全软件工作可完善既有科研合同/语义表、任意路线与3D参考或只读目标采集生命周期；先核可用接口，不更改执行链。

检查点说明的两处PCAP旧文字在完整回归后更新；语句控制流/数字/协议/registry均未改变。完整617项对应封口版，报告文字差异与当前记录器实际执行/独立读回分别留证，见OUTPUT最新段和checks/checkpoint-report-text-delta__20261108T123441844177Z__e552c40bf71c。

## AE-S3-02-G003 补充合同：源时间与原方法体（2026-11-08）

在前次617项封口基线之上新增独立补充审计，不修改生产控制、门禁、参数、部署配置、registry、原指标或31卡/66资产分母。入口和字段详见 [FRESHNESS_CHAIN.md](tools/auv_evidence/FRESHNESS_CHAIN.md)。这是探索性源码范围核实及反例测试，不是盲法/独立物理重复或有效部署验收。

### 原码与替身

冻结19份原码：六个AST选择来源（旧磁跟踪、监督器、基础/巡检控制器、基础/巡检bridge），V2继承声明，纯仲裁与guard，common协议/枚举/物理及导入依赖，两个IDL，launch与passive YAML。合同分别列选定方法、直接执行的纯核心/导入依赖和仅作参考的文件。原始完整文本、每份SHA及被选AST同时留存。

只执行原选定方法体与纯核心；消息为IDL形状namespace，时钟、内存发布器、连线和父类发送/keepalive为声明替身。正向PID/MPC内核NOT_EXECUTED，25%是预定测试输入；负向保持调用原零指令发布体。guard刷新替身返回另行执行的原纯guard结果。任何结论均不外推executor、线程、DDS、网络、固件、有效启动profile或物理动作。

### 条件、字段与描述量

15条件：fresh、frozen_magnetic、frozen_navigation、frozen_candidate、source_gates_absent、controller_source_gate、supervisor_stops、controller_stops、fresh_pid_ignores_hold、future_magnetic、zero_magnetic_stamp、covariance_invalid、budget_latched、receipt_restamped_old_measurements、native_sample_time_unknown。每个321点、10ms网格；1–2.7s条件窗口170点。fault_active是评价窗口标志，包含未改变输入的新鲜基线；不声称发生了物理故障。

ROS/time.time脚本原点1000s、monotonic原点50s，无实测跨钟映射。原适配器50Hz字段仅名义参数。输入消息头、原算法输入时刻、接收坐标、监督器原因/交付、控制器问题/healthy、正向输入调用计数、纯guard许可、bridge原因、仲裁源、命令有效与选择百分比分列；协方差原IEEE位保留。独立合成采样标注从未传给运行方法，不能当物理真值；未知采样保留null。

描述量仅为全321点和全170条件点计数、首次观察到监督器/控制器问题或零选择的脚本相对ms、窗口内非零选择数及恢复点输入。缺首次观察保持null，物理停止保持null，不新增或重定义S3-M01–M06。原代码浮点秒边界可能落在相邻10ms点，不作为实际响应时延。纯guard许可与下游命令资格分开，不把后者称guard撤权。

### 证据生命周期与验收

`audit_freshness_chain.py --scenario all` 一次生成完整raw/contract/源码快照，根manifest和校验表锁定原件；derived、figures、reports和checks各按revision封口。`--reuse SCOPE` 先核原件、完整raw清单和派生绑定，再只追加图/报告；不得重做raw或假装重新采集。篡改原件/合同/源码/manifest/派生、额外raw、缺点、顺序变化及REAL/物理标签升级必须拒绝。

两幅未登记诊断图：`g003-header-versus-receipt`（旧消息头与旧算法时间、命令、纯guard/命令资格、空物理反馈四层），`g003-all-conditions`（完整15条件，null不填零）。采用中文统一样式、PDF/600dpi PNG和准确来源标记；不增加F/T覆盖。自动canvas检查、实际导出物看图、人工出版和论文页终审分开，后两者NOT_RUN。

补充验收运行pip check、新模块/制品/时钟/渲染/旧离线安全回归、完整CLI、真实reuse及项目审计；保存argv、PID、原始stdout/stderr、真实退出和XML，逐项核对raw/derived复用及源码前后哈希。另用原生ROS消息对象运行原监督器/控制器/bridge纯方法测试，禁止rclpy初始化、Node构造和Context初始化；此测试不是ROS集成。当前617项仅前次封口全量基线，不能当成新模块全量执行或与重复回归相加。

### 保留缺口

G003继续OPEN：原适配器不保留采样header不等于整条链没有监督器；监督器能拒绝旧header也不证明header等于真实采样时刻。后续核实际有效profile/接线、源采样clock/boot/sequence及header生成处、源/接收映射和误差；同次命令接纳与独立动作反馈仍归G002，Jetson仍HANDOFF。不得据本审计选择生产参数、修改许可、在线故障注入或现场放行。

本合同实际补充验收见 `artifacts/auv-evidence/freshness_chain_acceptance/freshness-chain-acceptance__20261108T131351090026Z__58e1385efce1/acceptance.json`（56项相关回归）、原生消息对象纯方法26项及 `artifacts/auv-evidence/checks/freshness-chain-layout-final__20261108T132323741309Z__d1418be571a6/result.json`（仅排版后32项）。最终诊断选用figures/r003，raw/derived不变；详情见OUTPUT同名续接段。补充检查点 `artifacts/auv-evidence/checkpoints/g003-supplement__20261108T132708540561Z__103a4d39e55b/`，不替换此前617项全量基线。


## AE-S5-01 补充合同：有向折线与完整任务分母（2026-11-08）

本阶段扩展原P0卡的“含转弯/横切、多次进入同一路段、最近点误匹配、人工干预/提前终止”离线要求；不是控制器或实物自主任务实现。当前根三份执行书/双账已按前次检查点逐字节复核，接手冻结见development/route-following/preflight__20261108T135059507875Z__3fcea922ada0。保留此前617项全量与G003三组测试的各自范围，不将旧结果当本轮新代码回归。

详细字段/公式/入口见[ROUTE_FOLLOWING.md](tools/auv_evidence/ROUTE_FOLLOWING.md)。新增route_following.py及测试/验收入口，接入stages、pipeline、ledger，复用原Mag math_utils.py的缓存、全局/进度窗口投影和标量线段投影；没有复制一套控制算法，不改子模块或生产源码。旧default和M01北向误差原定义保留；新adapter=directed_polyline_observation_v1只接polyline_*，M01明确null，新增M04–M13。registry 1.11.0原字节SHA 7ec97d5c0f6b311d1f96c5bb096bea2b77a167b76ea284d9b7e94951ae1e848e归档，现1.12.0；仍31实验/66资产，F01/F02/V01不变。

冻结二维ENU米制有向顶点/路线SHA、任务/路线ID、全部sample_id/t_ns和评价窗、初始及重锚事件、映射源时刻/ID/误差及速度、走廊、歧义、覆盖单元等数值门。2–1000个顶点、2–20000计划点；相邻段不得退化，坐标绝对值限1e8m保证数值域；允许非相邻重合/自交。门槛仅合成分析参数，现场UNSET，不做拟合调参使负例通过。

输入为记录导航位置/航向及有效性、映射后的源时间、任务状态/自主许可/人工标记、航向/速度设定值、预定锚和已核任务终止事件；共同来源/clock/boot/session保留。fixture_declared_progress_m/segment是生成器审计标注，从不传入投影或资格判断，不是物理真值。源时间和接收时间分列，缺时钟不能自称已同步。

窗口由前次合格进度、实际整数时间差和冻结速度/前后余量构成，显式阻止原native函数无交集时退回全局投影；返回值须仍在窗内。对非相邻候选做距离近似/弧长分离审计，近距平行或宽窗不一定可辨，保留歧义。缺点/失效/未知钟/歧义使关联失效，仅预定、已核任务锚可恢复；没有自动沿最近点重锚、跨缺口插值或单调最大值伪造进度。

M02保留干预样本计数（非事件，缺标记/点则null）；M03仅已核任务文档结果，COMPLETED须末评价点、全观察/关联、完整许可且无干预、全部弧长单元被走廊内合格点占用及终点容差，未知保留null，明确ABORTED/FAILURE为false。M04为全计划有限路线距离RMSE，含端部纵向分量，不当绝对定位精度或纯横偏；缺一个关联即null。M05为完整wrap局部切向航向RMSE，顶点不唯一/缺值则null。M06=合格位置关联/全部计划点；M07=点占用弧长单元/全部单元，不推出连续覆盖；M08=记录/计划；M09=完整相邻航向设定值wrap变化率RMS，不填缺点；M10为已核终止相对开始时长，含中止，不叫成功完成时间；M11物理自主任务恒null；M12合格航向点/全部计划；M13全局/窗口弧长分离点/全部计划，仅完整关联时出值，不叫真实分支错误率。保持/手动纠正/中止/失败/缺测均保留全计划分母。

18场景：polyline_turns/crossing/revisit/near_parallel/missing_point/gap/reanchor/unknown_anchor/ambiguous_window/invalid_navigation/manual_intervention/early_abort/teleport/backtrack/unknown_clock/bad_units/bad_geometry/bad_source_version。前三几何例核对完整有界关联；近距分支、宽窗、缺测/未知和中止等负结果必须保存。坏单位/几何/源码版本应质量FAIL、metrics空并拒绝F01/F02，仍保存失败报告；不能调门或删样本换通过。

raw保存原生成逻辑记录、原生源码全文/哈希、全部配置/registry/source胶囊及根seal；派生层才加入明确planned-not-observed行，不逆造raw。F01计划路线/记录导航和全局对窗口进度，F02距离/航向/设定值、任务状态与许可/干预分轴。完整窗口和nan断线；中文统一样式PDF+600dpi PNG，sidecar绑定raw/normalized/metrics、源码、样式和选择规则。机器canvas、实际PNG/PDF看图、人工出版和论文页终审分别列证，后两者NOT_RUN。

验收入口run_route_acceptance.py：workflows运行18个真实CLI链与预期拒绝、相关回归及项目audit；regression --reuse复用全部原run执行完整tools/auv_evidence/tests，不重采raw。可用--reuse-run绑定本轮已生成的near_parallel probe原run，仅追加analysis/图/报告。保存argv、PID、开始/实际终态、stdout/stderr/XML、全部raw/config保护哈希、own-version源码和source前后检查。长任务使用临时用户service，仅记录生命周期，不enable服务、不改设备；未终止时轮询原handle，不因等待重启。

现场仍缺实际任务版本/有效参数、前序S4与接管证据、原始导航/权限/干预/任务事件、采样/接收clock映射及独立动作/导航参考和实拍。本轮无ROS/网络/设备操作，不改执行许可。AE-S3-02-G003/G002及Jetson HANDOFF继续OPEN；field_release_authorized=false，目标active。

补充边界合同（2026-11-08）：文件共同身份session/clock/boot/host/source齐全且非空、非UNKNOWN/UNVERIFIED/NONE；无来源身份的纯数值测试不能替代文件验收。进度窗仅允许max(1e-9,8 ULP)数值舍入误差，保留原投影、不放宽物理门；真实越窗继续拒绝。所有投影/全局数据都缺失时保留任务时间窗、缺数据说明和断线，隐藏无数据值轴刻度，不把默认刻度当观测。

实际18场景工作流已封口PASS（129项相关回归）；终态后8个身份反例和1000个冻结大坐标查询的修复、75项最终相关回归及原run指标/原件不变另有独立验收。96个源码胶囊及四幅重绘PDF/PNG实际读回通过，范围和入口见OUTPUT最新节；重复计数不合并。完整包目前仍运行在`auv-route-regression-20261108T1536.service`，输出`artifacts/auv-evidence/route_acceptance/route-regression__20261108T153623909990Z__dd1b32df0a2c/`；先等真实终态再更新基线检查点，不重启原件或复采fixture，不把该进度写作完整PASS。

2026-11-10续接：上述11月8日完整job已实际收到SIGTERM中断，旧unit与进程均不存在，没有最终XML或可用pytest退出码/计数。原件/日志及三根文件完整副本已在`checks/route-interruption-recovery__20261110T131524322617Z__edb6df2531e3/`封口，当前122份源码、18run共2393项保护哈希均未变。确认终态后仅复用原工作流启动`auv-route-regression-20261110T1316.service`，输出`artifacts/auv-evidence/route_acceptance/route-regression__20261110T131611226114Z__12d0b9eb20c9/`；当前RUNNING、pip check退出0。旧中断不改写PASS、不推算部分计数；继续该新句柄直至真实终态并记录检查点，不重采raw。

本地可移交源码补充：`handoff_packages/evidence-source-overlay__20261110T132157173074Z__93db44e77fca/`保留冻结122份源码的相对路径overlay、17份模块文档/依赖说明及当时三根记录快照，147个压缩成员已实际读回。只能合并到相同完整HEAD/子模块pin的新checkout，records不覆盖目标现行双账。29包/30条生效Linux依赖边的版本观察不等于跨平台wheel锁或全新安装验证；无实验raw/媒体/私有材料，旧run原件另行按原seal移交。本轮仍未做新checkout或macOS/Windows原生运行，源码冻结与完整回归门不变，详见OUTPUT最新移交段。

后续已实际补做同版本新checkout恢复smoke：`checks/restored-checkout-smoke__20261110T133102599176Z__9bb39972809b/`封口PASS，使用本地Git对象、相同既有Linux环境及覆盖包，13条实际命令正常退出；原根/子模块pin和122份源码SHA一致，隔离53/53点路线CLI、全部指标及PDF/PNG/双报告通过，临时checkout已清理，失败恢复记录与视觉审查另留证。此证据只升级“同机新checkout源码可恢复”，仍未做独立新环境安装或其他系统原生运行；当前主回归状态另读实际job终态，不能用这个smoke代替。

完整包最终封口（2026-11-10）：`artifacts/auv-evidence/route_acceptance/route-regression__20261110T131611226114Z__12d0b9eb20c9/acceptance.json` PASS，715/0/0、26模块、pytest1473.035秒，三条实际命令exit=0，audit完整性错误0，18run的2393项保护和122份源码不变。终态/父证据/恢复/覆盖包独立读回 `checks/route-regression-terminal__20261110T134416053274Z__cb87994ecace/` PASS；先核真实进程退出0再停止临时unit，未中止测试。旧SIGTERM记录保留INTERRUPTED且不推算计数。新检查点/独立读回入口见OUTPUT最新节日志索引，不合并重复测试，不升级实物/ROS/macOS/Windows结论。

AE-S5-01本轮日志合同完成软件验证，整个执行书仍未完成。后续优先AE-S3-04只读采集生命周期与离线替身验收，仍须补独立3D参考及科研对照/语义表；真实profile/clock/锚、G003/G002和Jetson HANDOFF持续保留，不因715项通过关闭。field_release_authorized=false，目标active。

## AE-S3-04 补充合同：有界只读进程与原文接收（2026-11-10）

接手快照：`artifacts/auv-evidence/development/tegrastats/preflight__20261110T140158143565Z__57b8162855b5/`。原三根文件、122份源码、Git状态及原Jetson benchmark脚本均冻结；复用现有parser/recording signal context/不可变run/指标/图表链，不执行旧ROS benchmark。此前715项只代表修改前完整基线。

新增专用`capture-tegrastats`入口，保留`collect --live-passive`原拒绝。固定本地生产者只能生成预设SYNTHETIC字节；目标模式先要求Linux/aarch64、实际Jetson model/BSP、绝对tegrastats路径/哈希和显式测点单位绑定，任何不符在Popen前拒绝。只允许前台`tegrastats --interval 毫秒`，不运行全局`--stop`、电源/频率/风扇命令、ROS或网络。目标profile未核，实采NOT_RUN/HANDOFF。

stdout/stderr分别保留二进制原件，每次读取记录字节offset/length/hash、实际host monotonic/UTC；行以最后字节所属read绑定接收时刻，跨read和同read多行不伪造源采样率、序号或同步。无效UTF-8、未知/畸形格式、未终止尾行保留，指标用显式可解析子集且公布全部行分母。native采样clock/sequence与采集前丢失未知；原M02能量在缺源时间时null，M03无同次compute时null，M01仅profile指定CPU标签的可用观察最大值，不外推完整窗口峰值。

以总时长/无stdout时长/原文字节/单行长度/磁盘余量限制生命周期，双管道非阻塞读取；正常EOF、非零退出、信号、中断、TERM不响应及继承管道子进程均记录。仅清理本次新session的PID/进程组，TERM后有限等待、必要KILL再wait，禁止全局杀进程。异常保留部分原件、真实退出和清理结果，不把读取超时当退出成功。复用时只追加派生revision，不重新启动生产者。SIGKILL/硬断电不能承诺Python finally执行，遗留原件须人工观察后恢复。

离线验收须实际创建本地子进程，验证碎片、坏编码/格式、空输出、非零退出、双流洪泛、有界截断、超时、TERM/KILL/信号清理、原件篡改拒绝及真正reuse；记录argv/PID/退出/log/XML和源码保护。目标计数、CPU/功耗及真实额外开销不得由这些SYNTHETIC输入升级。两幅诊断图沿用F01/F02及中文PDF/600dpi PNG；旧default recipe与M01–M03语义不改，registry31/66分母不改。

本合同首轮工作流已封口：`tegrastats_acceptance/tegrastats-workflows__20261110T141534323346Z__435c44489a74/acceptance.json` PASS，116项相关回归、29条实际命令、4个SYNTHETIC run，2,393项旧路线原件保护不变。随后发现原parser对64KB未知长标识符重复匹配超时，原2秒超时/-9回收收据保留；修正温度/功率标签边界并在parser前排除超长/未终止行，同输入复诊0.253秒/exit0。原复诊标签input_bytes多写1字节，实际argv输入为64,008字节，原收据不改写。新增setuid/setgid拒绝和当前只读REAL分类（未生成目标REAL），13项边界定向测试通过。此修正晚于116项，不能用116项冒充最终版本回归。

最终完整回归按 `run_tegrastats_acceptance.py --phase regression --reuse 原工作流目录` 冻结修改后126份源码；先只追加四个旧run的analysis revision，逐值比对原指标并核raw/config/source胶囊未变，再运行整个`tools/auv_evidence/tests`及项目audit。新检查点识别该完整验收分类并绑定原工作流SHA；测试/封口实际终态继续看OUTPUT及原job，不从观察超时推断成功。原715全量、116相关和13定向分别保留，不相加。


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


### AE-S4-03｜导航绘图自身资格与全量复用（2026-11-11）

原工作流已取得真实终态后才修改源码。F01新增独立导航位置绘图资格：nav_valid、有限位置、ENU/原点/BODY_FLU/来源、导航原生clock/boot及整数时刻与评价坐标对应；不依赖参考或导航姿态资格。坏计划点NaN断开，sidecar分列排除原因。旧平面保持原指标和旧schema能力，不从接收身份补造原生身份。空间render拒绝缺原生绑定的旧原型。F02不可评价注释移出数据轴，不改变界、曲线数值或指标。

定向测试和负例复诊后启动全量regression，复用父workflow的14份空间与8份平面原件，仅追加分析，不重新造raw。当前源码冻结到regression真实终态；不能用197相关测试或135定向结果替代完整工具包结果。独立看图和最终人工出版/论文物理页验收分列，真实装置/标定/Jetson/macOS/Windows原生仍HANDOFF。

只读表格盘点另保存在checks/semantic-table-inventory__20261111T070903374427Z__7eca42952842：16张表中4张已有专用dispatch，12张直接导出normalized记录。不能只因生成CSV就认定科研问题已回答；逐表语义补充是后续工作，尚未实施/验收。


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


## AE-S0-02-T01｜协议字段、时钟角色与源码合同语义表（2026-11-11，新阶段）

前序空间阶段检查点checkpoint__20261111T084252534106Z__0fe76753724b的原件和两账已归档；本阶段开始前132项源码与两账逐字一致，Git index空、两个子模块干净，保留其他会话论文/治理/私有改动。本阶段追加使旧检查点成为历史快照，不将其根文档SHA当作新阶段的当前SHA。

复用common/protocol.py原始编解码、PCAP原件/selector/decoded及bag topic/schema表，不另写线协议解析器，不变更固件/控制/许可。新增protocol_table.py只对冻结、已复核SHA的源码做AST字段依赖审计：公共返回字段、实际packet范围/struct类型/转换表达式、header/校验/尾、未解释字节、重叠别名、条件marker及缺少的clock/boot角色。单位按已审源码声明，物理语义/固件匹配单列UNVERIFIED；不按字段名自动猜单位。标记源码改变时拒绝沿用已审单位/时钟语义，保存原件供复核。

T01使用record_kind区分WIRE_FIELD/FRAME_RULE/RAW_ONLY/CONSTANT/EXTERNAL_CLOCK；每行保留方向、源行/表达式/SHA、wire访问、单位声明、条件/别名/适用参数、观察帧分母与缺项。通用fixture的框架source_stamp/source_seq不当成原生线字段。PCAP版使用其raw/protocol_sources原件而非当前工作树，保留现有interface汇总为独立CSV并在T01关联；bag仍按topic/schema/record时间映射，不冒充UDP线字段。

M01–M03及F01、31卡/66资产/既有raw不变。现有run追加新derived/report，保护所有旧文件并逐值核指标。单独形成字段合同/来源JSON与CSV，T01 sidecar记录证据类别、版本与缺少的真实clock/boot/原固件/独立动作反馈。真实来源与时钟身份仍须原件/见证，不因marker存在而签发资格或精确丢包率。

独立测试用手工72/145字节golden校验偏移、BE、参数int32/int16、上下行舵角现有缩放差异、压力/方向及告警字节别名、0值与条件有效性、序号255→0和signed32边界；用真实CLI复用default及PCAP/bag分支，原件与旧M不变，恶意/改变源码拒绝，source/capture/receive时钟不互代。完成定向后同版全量回归，保存真实退出/XML/原件保护、双账与检查点。当前仅IMPLEMENTING，不把上一轮858当新代码验收。

当前错误二进制指南将以原解析器的已核字节/类型/公式重写，删除无来源的“已知固件偏差”断言，明确Python源码合同与设备匹配边界。只给文件/离线命令，不执行在线监听或发包。Jetson G001、G003源时间传播和G002独立动作反馈继续OPEN/HANDOFF，field_release_authorized=false。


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
