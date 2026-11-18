# S0–S6 精简结果日志

整理日期：2026-11-12（Asia/Shanghai）；验收快照：2026-11-11。范围：AUV-EVID-S0S6离线软件交付；field_release_authorized=false。

这是一份最终状态摘要，不复制探索过程。保留当前有效负结果与未测项；历史FAIL/INTERRUPTED及其原始收据在[完整OUTPUT](../../AUV-EVID-S0S6_OUTPUT.md)中原样保留。

## 已执行的验收

| 范围 | 实际结果 | 解释 |
|---|---|---|
| 同版完整工具测试 | 932 passed / 0 failed / 0 skipped | 30个模块；45项新科研表测试已包含在内 |
| 科研表相关组 | 81 passed；34条CLI命令 | 11份既有SYNTHETIC输入复用，旧M不改 |
| 独立本地checkout | 45 passed；14条命令 | 同HEAD/子模块pin、已有Linux环境；实际归档恢复及完整CLI |
| 原件/台账保护 | 8,371份既有文件未改；测试前后双账SHA一致 | 不是8,371次试验；重复测试不累加 |
| 图像与表 | 43个逻辑F、16个T有最小样例 | 人工发布/论文页审查仍单列，7个实拍P/V缺数据 |

932项是已封口的软件验收结果，本次文档整理没有重跑该全量测试。当前运行源码SHA须与其冻结清单一致；汇编生成器另以实际构建验证。

[完整验收/命令/日志入口](../../artifacts/auv-evidence/semantic_table_acceptance/semantic-table-regression__20261111T142126464507Z__e791ba72a3f0/acceptance.json)；[最终软件交付检查点](../../artifacts/auv-evidence/checkpoints/offline-software-delivery__20261111T150831805352Z__37cf0676575a/checkpoint.json)。

## 当前证据范围

已登记185个文件run：{'REAL': 1, 'SIMULATION': 5, 'SYNTHETIC': 179}。其中REAL仅AE-S3-05本地主机计时/资源测量，非主机REAL数据和真实水下结论均未完成；run数不是物理试次。

G003仍OPEN，旧链重打时间戳的源采样问题不能用接收新鲜掩盖；G002缺独立动作反馈，物理停止为null；Jetson G001及macOS/Windows原生、ROS目标集成、真实标定/水域与实拍仍NOT_RUN/HANDOFF。

## 最终功能结果（按阶段）

### S0 原系统盘点与记录基础

| 编号 | 记录范围与当前结果 | 样例/源文件 |
|---|---|---|
| AE-S0-01 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/derived/r005/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/manifest.initial.yaml) |
| AE-S0-02 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261024T073307494804Z__8c74a03f3d02/derived/r004/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261024T073307494804Z__8c74a03f3d02/manifest.initial.yaml) |
| AE-S0-03 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/derived/r005/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/manifest.initial.yaml) |
| AE-S0-04 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/derived/r005/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/manifest.initial.yaml) |

### S1 单执行器记录与评价

| 编号 | 记录范围与当前结果 | 样例/源文件 |
|---|---|---|
| AE-S1-01 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/derived/r004/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/manifest.initial.yaml) |
| AE-S1-02 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/derived/r005/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/manifest.initial.yaml) |
| AE-S1-03 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/derived/r003/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/manifest.initial.yaml) |
| AE-S1-04 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122738156256Z__0f06a90c5c33/derived/r001/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122738156256Z__0f06a90c5c33/manifest.initial.yaml) |

### S2 多通道、供电与资源观测

| 编号 | 记录范围与当前结果 | 样例/源文件 |
|---|---|---|
| AE-S2-01 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/manifest.initial.yaml) |
| AE-S2-02 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/derived/r003/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/manifest.initial.yaml) |
| AE-S2-03 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/derived/r001/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/manifest.initial.yaml) |
| AE-S2-04 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/derived/r003/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/manifest.initial.yaml) |

### S3 跨层时序与安全证据

| 编号 | 记录范围与当前结果 | 样例/源文件 |
|---|---|---|
| AE-S3-01 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/manifest.initial.yaml) |
| AE-S3-02 | SYNTHETIC / stale_then_recover；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae/derived/r004/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae/manifest.initial.yaml) |
| AE-S3-03 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/manifest.initial.yaml) |
| AE-S3-04 | SYNTHETIC / normal；分析 PARTIAL，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141559279849Z__4a76c6411426/derived/r005/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141559279849Z__4a76c6411426/manifest.initial.yaml) |
| AE-S3-05 | REAL / host_measured；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/manifest.initial.yaml) |

### S4 受控水域所需的记录与独立参考

| 编号 | 记录范围与当前结果 | 样例/源文件 |
|---|---|---|
| AE-S4-01 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7/derived/r003/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7/manifest.initial.yaml) |
| AE-S4-02 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/manifest.initial.yaml) |
| AE-S4-03 | SYNTHETIC / spatial_default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/derived/r003/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/manifest.initial.yaml) |
| AE-S4-04 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0/manifest.initial.yaml) |

### S5 路线、任务与系统对照

| 编号 | 记录范围与当前结果 | 样例/源文件 |
|---|---|---|
| AE-S5-01 | SYNTHETIC / polyline_near_parallel；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T140136667016Z__35ff5c1088de/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T140136667016Z__35ff5c1088de/manifest.initial.yaml) |
| AE-S5-02 | SIMULATION / existing_tangent_vs_los；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/manifest.initial.yaml) |
| AE-S5-03 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/derived/r003/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/manifest.initial.yaml) |
| AE-S5-04 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/derived/r003/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/manifest.initial.yaml) |

### S6 磁采集、几何、退化与方法归因

| 编号 | 记录范围与当前结果 | 样例/源文件 |
|---|---|---|
| AE-S6-01 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309/derived/r001/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309/manifest.initial.yaml) |
| AE-S6-02 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/derived/r002/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/manifest.initial.yaml) |
| AE-S6-03 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/derived/r001/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/manifest.initial.yaml) |
| AE-S6-04 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/derived/r001/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/manifest.initial.yaml) |
| AE-S6-05 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/derived/r003/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/manifest.initial.yaml) |
| AE-S6-06 | SYNTHETIC / default；分析 PASS，仅限该记录范围 | [全部指标/分母](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/derived/r001/metrics.json) · [run身份](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/manifest.initial.yaml) |

## 可直接引用的编号与下一操作

- AE-S3-02-F01：分层时间线；G003源采样传播与G002独立动作反馈分别跟进。
- AE-S3-04-G001：Jetson只读profile、测点、采集生命周期与开销。
- AE-S0-04-T01：有界初始采集包恢复；不含断电持久性或全新平台验收。
- 现场先填写[实物交接单](HARDWARE_HANDOFF.md)，再按已核实的来源/profile导入已有文件；不能由编号自动授权设备动作。

全部图/表revision及最新raw/分析/报告路径见[产物索引](inventory/README.md)。[资产PDF](ASSET_REVIEW.pdf)用于初筛，空白评审意见不表示已通过。
