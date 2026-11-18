# AUV-EVID-S0S6 离线证据入口

精简记录、完整功能列表与图表汇编见[阅读入口](../../docs/auv-evidence-review/README.md)；实物数据接入先用[交接单与会话模板](../../docs/auv-evidence-review/HARDWARE_HANDOFF.md)。这是2026-11-12整理的11-11验收快照，原始PLAN/OUTPUT保留；汇编重建见[独立文档工具](../auv_review/README.md)。

五张科研表的源码责任、初始采集包恢复、测量/稳定性声明汇总与S6-05单位角色见 [SEMANTIC_TABLES.md](SEMANTIC_TABLES.md)。保留全观察与旧M，未知设备范围/阈值/有效部署不补结论；验收进度见OUTPUT。

AE-S0-02-T01 的已审源码字段/类型/转换、别名与时钟角色见 [PROTOCOL_TABLE.md](PROTOCOL_TABLE.md)。通用 packet 保持原下行解析范围，PCAP 使用冻结源码/全部记录，bag 保持 topic/schema/记录钟；声明单位与实际固件/标定分列，后者仍 UNVERIFIED。验收进度以 OUTPUT 为准。

空间独立参考扩展：见 [SPATIAL_REFERENCE.md](SPATIAL_REFERENCE.md)。`spatial_*`显式输入三维位置/姿态与外参，复用原杆臂函数，位置/姿态/航向分别保留分母，竖直或无界航向保持null；当前验收进度见OUTPUT，不构成真实参考或实物精度。

有界只读进程采集：见 [TEGRASTATS.md](TEGRASTATS.md)。`capture-tegrastats --fixture normal` 实际启动固定本地SYNTHETIC生产者，保存独立stdout/stderr原字节、read接收钟及退出清理；目标profile须绑定实际Jetson型号/BSP/工具/标签，本机拒绝目标启动。原live-passive拒绝不变，原生源时间/能量与同次求解保持未知，目标实采仍HANDOFF。

有向折线路线日志评估：见 [ROUTE_FOLLOWING.md](ROUTE_FOLLOWING.md)。AE-S5-01 的 `polyline_*` 场景复用既有几何，保留全部计划点、源钟/锚、歧义、人工与中止；不执行制导或证明实物任务。旧default/M01保留，新变种用M04–M13及PDF/600dpi PNG。

源采样与接收失鲜补充审计：见 [FRESHNESS_CHAIN.md](FRESHNESS_CHAIN.md)。`audit_freshness_chain.py --scenario all` 执行选定原方法体与纯仲裁/guard，消息、父类、时钟和连线为显式内存替身；正向 PID 为声明输入。15 条件不增加实验/预登记资产；G003 保持 OPEN，不改变生产保护或有效部署参数。`--reuse SCOPE` 只追加图/报告。

原生PCAP/PCAPNG文件适配：见 [PCAP.md](PCAP.md)。`inspect-pcap`只登记UNVERIFIED；显式来源/profile导入仅S0-02/S3-02，保留原字节/坏帧/未知钟。S3 F02缺故障/clock映射BLOCKED_DATA，按文档分别analyze/F01/report。验收入口run_pcap_acceptance.py，不启动在线抓包或网络回放。

已有方法配对与独立最终TEST：见 [ATTRIBUTION.md](ATTRIBUTION.md)。AE-S6-06直接执行既有常数比例/仿射宽度API，冻结共同输入与TRAIN/HOLDOUT/TEST分配，保留原生范围/形状拒绝、缺失和未知参考。入口 `run_attribution_acceptance.py`；可先 `--phase workflows`，再 `--phase regression --reuse 验收目录`，回归阶段不重建raw。

无源/退化/重捕已接入完整既有纯 v2 API：见 [DEGRADATION.md](DEGRADATION.md)。AE-S6-04 固定标签与全窗口分母，保留缓存接受/假峰负结果；未知或算法派生标签不算错误率，物理恢复始终null。验收入口 `run_degradation_acceptance.py`，不会启动ROS或实际执行链。

同次有限路线的记录关联：见 [INSPECTION_ROUTE.md](INSPECTION_ROUTE.md)，包含AE-S6-03八层session/原生时钟/父ID/载荷约束、完整核心Track分母和反例。实际执行既有检测/状态/修正组件，PC104/STM32/运动仍为数值适配器，完整感知/真实巡检NOT_RUN。验收入口 `run_inspection_acceptance.py`。

独立外部参考平面评估：见 [EXTERNAL_REFERENCE.md](EXTERNAL_REFERENCE.md)，包含不泄漏的坐标/杆臂标定、时钟与参考界、完整覆盖分母及AE-S4-03-F01/F02。

系统能力与安全基线对照：见 [BASELINE.md](BASELINE.md)，包含原始源码责任表、完整计划/失败分母和既有切线/LOS的有界离线模型执行；不把能力扩展或速度权限差异当作控制算法创新。

受控磁采集/标定与按会话留出：见 [MAGNETIC_CALIBRATION.md](MAGNETIC_CALIBRATION.md)。复用原ADC/球面拟合与解析磁源，保留反号反例、完整计划分母和未知总不确定度；不激活标定。离线验收入口 `run_magnetic_acceptance.py`。

原生Recorder/Storage/扩展数组NPZ的显式profile与来源回放见 [INSTRUMENT_NPZ.md](INSTRUMENT_NPZ.md)。入口 `inspect-npz`、`fixture-npz`、`import --format instrument-npz`，验收 `run_npz_acceptance.py`；没有原始计数或采样时钟就保留null，不逆造或自动采用灵敏度。

在仓库根目录执行，Python 3.10；现有 NumPy、SciPy、Matplotlib、pytest 即可运行当前离线核心，无需 ROS。实际依赖版本逐次保存到 environment.json，不升级全局环境。

完整 `tools/auv_evidence/tests` 还会导入既有模型基准及可选读包代码；本次隔离环境使用 CasADi 3.7.2、py_trees 2.4.0 和下述 bag-reader 依赖。CasADi 缺失会使基线模型测试失败，不能将该环境失败忽略后宣称全量通过。各次完整/分组测试范围及失败记录见根 OUTPUT，具体环境以对应验收的 environment.json 为准。

```bash
python tools/auv_evidence/ae.py init
python tools/auv_evidence/ae.py doctor --offline
python tools/auv_evidence/ae.py prepare --id AE-S3-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S3-02 --scenario stale_then_recover --seed 42
# 将上一步返回的实际 run_id 填入下一条
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/ae.py audit --id AUV-EVID-S0S6
```

`run` 执行 analyze → 该实验全部 F 图 → paper/defense 报告 → 双 Markdown 更新。单独 `plot --run RUN_ID --figure AE-S3-02-F01` 只追加新的图 revision；raw 不重写。`report --audience both` 两种说明均保留来源、分母和限制。

默认产物在 `artifacts/auv-evidence/`（已窄范围忽略）；临时本地目录可用 `AUV_EVIDENCE_ROOT=/本地目录`。run/session 使用 UTC 微秒与 UUID；run 与派生文件使用 exclusive-create。原始封口、各 revision 的 checksums.sha256 校验已冻结文件；新源码/配置在 config_snapshot/source 和新版 derived/figures/source_snapshot 保留。不要删除失败或 ABORTED run 来改善统计。

```bash
# 真实执行全部当前实现的离线链与 pytest，并保存命令、退出码、stdout/stderr/XML
python tools/auv_evidence/run_acceptance.py --all-stages
# 复用原始包，追加派生版本
python tools/auv_evidence/run_acceptance.py --all-stages --reuse
# 仅重绘和更新报告，仍做 pytest/audit
python tools/auv_evidence/run_acceptance.py --all-stages --reuse --plots-only
```

规范 JSONL 导入验证源 manifest/hash，保留 session 和原 source_kind，标记 REPLAY。MCAP/SQLite3 bag 已增加直接只读适配，见下节；CSV 显式列／单位／原生时钟映射见 [CSV.md](CSV.md)，当前实际验收 profile 为 AE-S1-04 synthetic 示例。NPZ显式采集合同见上文；PCAP有界子集见[PCAP.md](PCAP.md)，真实原件来源/固件/标定、跨时钟参考校正和超出当前有界格式的输入仍有缺口。已有媒体可用 `index-media --run RUN_ID --manifest MEDIA.json` 建立只读索引与有界同步，字段及原件/帧时间/误差合同见 [MEDIA.md](MEDIA.md)。索引不提升实物覆盖或试次数。

```bash
python tools/auv_evidence/ae.py import --id AE-S3-02 --source 源run/raw/safety.jsonl --mode offline
python tools/auv_evidence/ae.py resume --id AE-S3-02 --dry-run
python tools/auv_evidence/ae.py extend --id AE-S3-02 --aspect '源采样与接收年龄对照' --recipe safety_age --dry-run
```

`extend --apply` 只追加注册资产，旧 registry 字节版本保存在 configs/auv_evidence/history；未知 aspect 仅 PLANNED，不自动借用旧图冒充。当前正式 registry 仍保留原始 31 实验、66 资产；F03/F04 的追加与历史保留在独立临时 registry 测试中验证。

当前包含 SYNTHETIC 夹具及历史 SIMULATION/REPLAY 导入 run，逐 run 保留来源，不升级为 REAL。图显式标注来源；`NEEDS_REVIEW` 包括可视布局和语义审查。contact sheet 是缩略预览，不能代替实际 PNG 的细节核对。本工具不改论文/PPT，不生成实拍照片。

应用层离线钩子禁止 socket connect/bind/sendto 和 shell/bridge 子进程；不把它称为操作系统网络隔离认证。`collect --live-passive` 当前因目标 profile 未核实拒绝启动。Jetson、PC104、BMS、执行器与水域的未测项见 [HANDOFF.md](HANDOFF.md)；所有现场许可保持 false。

## MCAP / SQLite3 直接离线读取

```bash
python tools/auv_evidence/ae.py inspect-bag --source BAG_DIRECTORY
python tools/auv_evidence/ae.py import --id AE-S3-02 --format rosbag --source BAG_DIRECTORY --provenance PROVENANCE.json --mode offline
# 使用返回的run_id；与fixture相同的analyze/plot/report/run接口
python tools/auv_evidence/ae.py run --run RUN_ID
```

`inspect-bag` 不推断原始来源，输出 source_kind=UNVERIFIED。正式导入需显式 provenance：source_kind、原始 run_id、canonical session_id、精确片段路径→SHA-256、可核的原始来源文件及哈希。历史仿真保持 SIMULATION/REPLAY；不同存储副本复用原始 session，不能增加独立试次分母。

适配器保留全部通道计数、QoS、schema 字节、所选 topic 的原始编码 payload/base64/hash、解码错误和缺 topic。JSON 为空、损坏、非有限值和未知类型均不悄悄丢弃。log_time、publish_time、header stamp 分列，纳秒用十进制字符串；未记录的接收单调/UTC时间为 null，`source_record_index` 不冒充字节偏移。

MCAP 使用嵌入的 schema；SQLite 使用只读 immutable 连接，不创建 journal/shm，存在 WAL 时拒绝导入。Humble 自定义消息仅采用 profile 中锁定 SHA 的版本，原 SQLite 不含 schema 时不能自动拿当前安装工作区的任意版本替代。当前映射仅支持 AE-S0-02 的记录间隔/类型/时钟能力和 AE-S3-02 的状态观察；无标注触发/同步/独立反馈，响应指标均不可评价。

可选依赖见 [requirements-bag-reader.txt](requirements-bag-reader.txt)。既有环境仅缺 lz4，已补 lz4==4.3.3；下载日志在 `artifacts/auv-evidence/development/bag-reader/pip-lz4.log`。复核仓库内历史 SQLite、转换 MCAP 及另一 MCAP，并保存逐条内容一致性、测试和审计：

```bash
python tools/auv_evidence/run_bag_acceptance.py
```

该脚本只读取 `.auv_data` 中已存在的文件；缺源会登记 BLOCKED_DATA，不启动 ROS、不执行 bag play，不连接艇网。新的报告/图写入追加 run/revision，源文件哈希在导入前后和后续审计重核。

本地视频原生PTS：`python tools/auv_evidence/ae.py probe-video --source /绝对路径/clip.mp4`。限定ffprobe本地只读参数，保留工具输出/错误、版本、源哈希和精确有理数PTS换算；将video_probe引用交给index-media。字段、舍入误差、缺失/失败行为见 [MEDIA.md](MEDIA.md)。可运行 `run_video_acceptance.py` 验证CFR/VFR含B帧的实际解码和索引，测试视频明确SYNTHETIC。

P1单执行器健康已增加 `AE-S1-04`，实际六个离线场景入口为 `python tools/auv_evidence/run_health_acceptance.py`。保留原始mV/mA/mC与SI换算、测点/方向、带缺口覆盖的有符号能量、温度及预先声明基线；无温度/基线/方向则对应指标null，不判安全放行。现场接口仍UNVERIFIED。

P1阶跃/死区/幅值响应 `AE-S1-02` 已增加六场景离线链，入口 `python tools/auv_evidence/run_step_acceptance.py`；可用 `--reuse-acceptance DIR` 复用原raw。独立反馈/单位/标定/时钟、完整计划分母、采样交点区间、稳定平台和正反匹配均有明确门槛，电流/回显不冒充动作或推力。字段、M01–M08、F01/F02和现场前置见 [ACTUATOR_STEP.md](ACTUATOR_STEP.md)。

P1记录开销 `AE-S3-05` 增加人工夹具与实际本机有界比较：`python tools/auv_evidence/ae.py benchmark-recorder`，再按返回run_id执行run。三配置为RAM最低观察、现有同步fsync记录、记录+预热Agg离屏预览；REAL主机计时与SYNTHETIC输入分列，不外推Qt/ROS/Jetson。完整字段、M01–M10、F01/T01和启动/配对/资源限制见 [OVERHEAD.md](OVERHEAD.md)，整体验收入口run_overhead_acceptance.py。
