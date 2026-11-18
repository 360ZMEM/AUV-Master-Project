---
title: "AUV S0–S6 软件证据与资产评审汇编"
subtitle: "已有产物初筛 · 不构成现场或论文发布批准"
date: "2026-11-12（验收快照：2026-11-11）"
lang: zh-CN
---

# 阅读方法与证据边界

本汇编从已有封口产物选择可定位的完整样例与关键反例，原图/原表按字节复制，不重跑实验，不改曲线、指标或空值。正文覆盖43个逻辑F、16个T；7项真实照片/视频保持缺数据。补充页用于显示文件适配、空间/路线反例、磁标定与源时间问题。全部历史revision通过附录和CSV索引可定位。

它用于先判断“有哪些资产、能说明什么、还缺什么”。勾选框均未预先勾选；NEEDS_REVIEW保持待审。图像实际看图、内容审查、论文页审查与现场验收分开，不由PDF构建成功替代。

**SYNTHETIC**是合成输入；**SIMULATION**保持仿真/模型/历史回放范围；唯一**REAL**为本机计时/资源记录。没有本次真实艇载/水域数据，physical_trials=0，field_release_authorized=false。

主要记录源码的完整验收为932 passed / 0 failed / 0 skipped；本次仅汇编文档。相关81与独立checkout45是重叠范围，不相加。源码、命令、日志见[精简结果](OUTPUT_BRIEF.md)及[原始完整OUTPUT](../../AUV-EVID-S0S6_OUTPUT.md)。

软件用例通过不等于每份输入的科学量都可评价：例如进程采集缺原生采样/求解关联时仍为PARTIAL，对应能量/延迟继续为空；本汇编保留这些状态。

## 先看哪些资产

| 用途 | 编号 | 初筛重点 |
|---|---|---|
| 软件记录基础 | S0-01/02/03/04的T01 | 源码责任/固件未知、时钟角色、初始采集包实际恢复 |
| 撤权证据 | AE-S3-02-F01/F02与G003补充页 | 接收新鲜与采样新鲜、零命令与物理停止分开 |
| 空间/路线评价 | AE-S4-03、AE-S5-01 | 独立参考、分量资格、完整分母与歧义 |
| 磁感知与任务 | AE-S6-01至06 | 标定反号、几何条件、缓存/假峰、独立TEST |

## 文件与复制策略

assets/保存所选PNG与已有SVG/PDF原导出，data/保存原样CSV/JSON和指标。它们能随本目录一起阅读；完整raw、报告和源码仍在仓库对应artifacts及已生成源码覆盖包中。索引的原件链接依赖完整本地仓库，单独PDF不包含全部原始数据。

复制项逐文件重新计算SHA并匹配既有revision seal；完整版本索引记录原seal摘要，不声称本次再次审核全部原始数据。旧诊断PNG/SVG不因收入PDF变为600dpi论文图。

## 评审目录

| 阶段/编号 | 功能 | 当前代表来源 |
|---|---|---|
| [AE-S0-01](#ae-s0-01) | 原系统/新增系统与版本快照 | SYNTHETIC |
| [AE-S0-02](#ae-s0-02) | 协议、时间基与数据质量基线 | SYNTHETIC |
| [AE-S0-03](#ae-s0-03) | 原艇模式、人工操作与权限基线 | SYNTHETIC |
| [AE-S0-04](#ae-s0-04) | 记录器完整性与归档恢复 | SYNTHETIC |
| [AE-S1-01](#ae-s1-01) | 单执行器映射与方向 | SYNTHETIC |
| [AE-S1-02](#ae-s1-02) | 阶跃、死区与幅值响应 | SYNTHETIC |
| [AE-S1-03](#ae-s1-03) | 单执行器停止与撤权响应 | SYNTHETIC |
| [AE-S1-04](#ae-s1-04) | 单执行器供电与热健康 | SYNTHETIC |
| [AE-S2-01](#ae-s2-01) | 推力分配与多通道约束 | SYNTHETIC |
| [AE-S2-02](#ae-s2-02) | 并发负载与电源裕量观测 | SYNTHETIC |
| [AE-S2-03](#ae-s2-03) | 艇载磁卫生与设备干扰 | SYNTHETIC |
| [AE-S2-04](#ae-s2-04) | 整机持续运行与资源健康 | SYNTHETIC |
| [AE-S3-01](#ae-s3-01) | 同会话输入—接纳—反馈链路 | SYNTHETIC |
| [AE-S3-02](#ae-s3-02) | 失鲜、断链与安全撤权 | SYNTHETIC |
| [AE-S3-03](#ae-s3-03) | 控制期限与回退有效性 | SYNTHETIC |
| [AE-S3-04](#ae-s3-04) | Jetson温度—功耗—计算时序关联 | SYNTHETIC |
| [AE-S3-05](#ae-s3-05) | 记录与可视化的扰动评估 | REAL |
| [AE-S4-01](#ae-s4-01) | 下水条件与静水状态证据 | SYNTHETIC |
| [AE-S4-02](#ae-s4-02) | 基础运动响应 | SYNTHETIC |
| [AE-S4-03](#ae-s4-03) | 外部真值与导航评估 | SYNTHETIC |
| [AE-S4-04](#ae-s4-04) | 真实接管、减速与回收过程 | SYNTHETIC |
| [AE-S5-01](#ae-s5-01) | 自主航点、直线与Zig-zag | SYNTHETIC |
| [AE-S5-02](#ae-s5-02) | 系统能力与安全基线对照 | SIMULATION |
| [AE-S5-03](#ae-s5-03) | 任务暂停、恢复与状态切换 | SYNTHETIC |
| [AE-S5-04](#ae-s5-04) | 独立重复与失败运行汇总 | SYNTHETIC |
| [AE-S6-01](#ae-s6-01) | 受控磁采集、标定与留出数据 | SYNTHETIC |
| [AE-S6-02](#ae-s6-02) | 主动横切与几何分项输出 | SYNTHETIC |
| [AE-S6-03](#ae-s6-03) | 同次有限路线自主巡检 | SYNTHETIC |
| [AE-S6-04](#ae-s6-04) | 无源、低质量、丢失与重捕 | SYNTHETIC |
| [AE-S6-05](#ae-s6-05) | 声学/海床参考与绝对量许可 | SYNTHETIC |
| [AE-S6-06](#ae-s6-06) | 关键方法对照与重复性归因 | SYNTHETIC |
<!-- review-page -->

# S0 原系统盘点与记录基础

<a id="ae-s0-01"></a>

## AE-S0-01 原系统/新增系统与版本快照

把原系统、新增软件和未核实责任分开。表格逐项绑定冻结的类、直接成员和源行，并比较分析时源码与采集时源码。

### AE-S0-01-T01 原有/新增/待核实功能与责任矩阵

**R-001 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共9行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 记录类型 | 项目 | 责任 | 源码状态 | 物理资格 |
|---|---|---|---|---|
| 源码责任 | （空） | 协议模式 | 有源码/未证部署 | False |
| 源码责任 | （空） | 指令归属 | 有源码/未证部署 | False |
| 源码责任 | （空） | 自主保护 | 有源码/未证部署 | False |
| 源码责任 | （空） | 任务发布 | 有源码/未证部署 | False |
| 源码责任 | （空） | 原PID/推力分配待核 | 证据工具未改动 | False |
| 输入声明 | command_ arbitration | （空） | （空） | False |
| 输入声明 | thrust_ allocation | （空） | （空） | False |
| 输入声明 | PID_ placement | （空） | （空） | False |
| 部署待核 | （空） | （空） | （空） | （空） |

判读边界：先核设备/固件、原PID与STM32责任归属。confirmed只是输入声明，源码存在不证明部署。

证据入口：[原样数据](data/AE-S0-01-T01--246c92e45214--r005.csv) · [元数据](data/AE-S0-01-T01--246c92e45214--r005.json) · [全部指标](data/metrics--246c92e45214--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

实拍缺项：AE-S0-01-P01。本汇编不以合成照片/视频替代。

<!-- review-page -->

<a id="ae-s0-02"></a>

## AE-S0-02 协议、时间基与数据质量基线

保留好帧、坏帧和完整解析分母；复用原解析器，展开72个公开线字段、字节依赖、转换和时钟角色。PCAP与bag各保留自己的范围。

### AE-S0-02-F01 包到达间隔与异常事件

**R-002 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S0-02-F01 包到达间隔与异常事件](assets/AE-S0-02-F01--8c74a03f3d02--r004.png){width=6.80in}

图绑定派生：`r003`；当前派生：`r004`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--8c74a03f3d02--r003.json)；

[原SVG](assets/AE-S0-02-F01--8c74a03f3d02--r004.svg)。

判读边界：抓包时间不是采样时间；解析率不是网络送达率。orientation/pressure等源码别名与固件、标定仍须核实。

证据入口：[原样数据](assets/AE-S0-02-F01--8c74a03f3d02--r004.png) · [元数据](data/AE-S0-02-F01--8c74a03f3d02--r004.json) · [全部指标](data/metrics--8c74a03f3d02--r004.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261024T073307494804Z__8c74a03f3d02/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S0-02-T01 协议字段与时钟能力映射

**R-003 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共152行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 记录类型 | 帧方向 | 字段 |
|---|---|---|
| 线字段 | downlink | frame_ number |
| 线字段 | downlink | obj_ address |
| 线字段 | downlink | control_ mode_ byte |
| 线字段 | downlink | work_ instruction |
| 线字段 | downlink | right_ fin_ deg |
| ENUM_ VALUE | both | WorkInstruction.AUTONOM… |
| ENUM_ VALUE | both | WorkInstruction.HOLD_ DE… |
| ENUM_ VALUE | both | WorkInstruction.ANALYTI… |

仅列前5和后3行（全表152行）；完整原表保留全部条件、失败、空值与分母。

判读边界：抓包时间不是采样时间；解析率不是网络送达率。orientation/pressure等源码别名与固件、标定仍须核实。

证据入口：[原样数据](data/AE-S0-02-T01--8c74a03f3d02--r004.csv) · [元数据](data/AE-S0-02-T01--8c74a03f3d02--r004.json) · [全部指标](data/metrics--8c74a03f3d02--r004.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261024T073307494804Z__8c74a03f3d02/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s0-03"></a>

## AE-S0-03 原艇模式、人工操作与权限基线

把原艇模式/来源/转移声明与当前源码责任并排呈现。枚举值、仲裁API与有效部署策略分列，不执行这些应用模块。

### AE-S0-03-F01 原艇模式与指令来源时间线

**R-004 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S0-03-F01 原艇模式与指令来源时间线](assets/AE-S0-03-F01--20d51e44926f--r006.png){width=6.80in}

图绑定派生：`r005`；当前派生：`r005`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--20d51e44926f--r005.json)；

[原SVG](assets/AE-S0-03-F01--20d51e44926f--r006.svg)。

判读边界：转移标志不是已执行策略；先核实际启动参数、模式含义及人工接管权限。

证据入口：[原样数据](assets/AE-S0-03-F01--20d51e44926f--r006.png) · [元数据](data/AE-S0-03-F01--20d51e44926f--r006.json) · [全部指标](data/metrics--20d51e44926f--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S0-03-T01 原有权限及需补充的能力清单

**R-005 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共10行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 记录类型 | 责任 | 源码状态 | 物理资格 | 时间/s |
|---|---|---|---|---|
| 源码责任 | 协议模式 | 有源码/未证部署 | False | （空） |
| 源码责任 | 指令归属 | 有源码/未证部署 | False | （空） |
| 源码责任 | 自主保护 | 有源码/未证部署 | False | （空） |
| 源码责任 | 任务发布 | 有源码/未证部署 | False | （空） |
| 源码责任 | 原PID/推力分配待核 | 证据工具未改动 | False | （空） |
| 输入声明 | （空） | （空） | False | 0.0 |
| 输入声明 | （空） | （空） | False | 1.0 |
| 输入声明 | （空） | （空） | False | 2.0 |
| 输入声明 | （空） | （空） | False | 3.0 |
| 部署待核 | （空） | （空） | （空） | （空） |

判读边界：转移标志不是已执行策略；先核实际启动参数、模式含义及人工接管权限。

证据入口：[原样数据](data/AE-S0-03-T01--20d51e44926f--r005.csv) · [元数据](data/AE-S0-03-T01--20d51e44926f--r005.json) · [全部指标](data/metrics--20d51e44926f--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s0-04"></a>

## AE-S0-04 记录器完整性与归档恢复

对初始采集包实际执行封口、文件可读性、有界临时复制恢复及清理检查；接收覆盖与文件恢复分开报告。

### AE-S0-04-F01 数据流覆盖与缺失时间窗

**R-006 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S0-04-F01 数据流覆盖与缺失时间窗](assets/AE-S0-04-F01--7c783a3b1089--r006.png){width=6.80in}

图绑定派生：`r005`；当前派生：`r005`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--7c783a3b1089--r005.json)；

[原SVG](assets/AE-S0-04-F01--7c783a3b1089--r006.svg)。

判读边界：只检查初始root seal覆盖的文件；不证明断电持久性、后补媒体归档或完整迁机。

证据入口：[原样数据](assets/AE-S0-04-F01--7c783a3b1089--r006.png) · [元数据](data/AE-S0-04-F01--7c783a3b1089--r006.json) · [全部指标](data/metrics--7c783a3b1089--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S0-04-T01 归档完整性及恢复检查表

**R-007 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共11行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 记录类型 | 检查 | 检查状态 | 时间/s | 来源 |
|---|---|---|---|---|
| 输入声明 | （空） | （空） | 0.0 | analytic_ stage_ fixture |
| 输入声明 | （空） | （空） | 1.0 | analytic_ stage_ fixture |
| 输入声明 | （空） | （空） | 2.0 | analytic_ stage_ fixture |
| 输入声明 | （空） | （空） | 3.0 | analytic_ stage_ fixture |
| 输入声明 | （空） | （空） | 4.0 | analytic_ stage_ fixture |
| 输入声明 | （空） | （空） | 5.0 | analytic_ stage_ fixture |
| 输入声明 | （空） | （空） | 6.0 | analytic_ stage_ fixture |
| 输入声明 | （空） | （空） | 7.0 | analytic_ stage_ fixture |
| 档案检查 | INITIAL_ SEAL_ AND_ MEMBERS | PASS | （空） | （空） |
| 档案检查 | LOCAL_ RESTORE | PASS | （空） | （空） |
| 档案检查 | ORIGINAL_ BYTES_ AND_ CLEA… | PASS | （空） | （空） |

判读边界：只检查初始root seal覆盖的文件；不证明断电持久性、后补媒体归档或完整迁机。

证据入口：[原样数据](data/AE-S0-04-T01--7c783a3b1089--r005.csv) · [元数据](data/AE-S0-04-T01--7c783a3b1089--r005.json) · [全部指标](data/metrics--7c783a3b1089--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

# S1 单执行器记录与评价

<a id="ae-s1-01"></a>

## AE-S1-01 单执行器映射与方向

按通道保留命令、预期方向和独立反馈，显示正反方向不一致；仅回显时不计算物理映射正确率。

### AE-S1-01-T01 执行器编号与正反方向核对表

**R-008 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共2行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 时间/s | 来源 | channel | expected_ actuator | observed_ actuator |
|---|---|---|---|---|
| 0.0 | analytic_ stage_ fixture | fixture_ 0 | fixture_ 0 | fixture_ 1 |
| 1.0 | analytic_ stage_ fixture | fixture_ 1 | fixture_ 1 | fixture_ 0 |

判读边界：先核执行器编号、单位、方向与独立反馈。动作试验由现场另行批准。

证据入口：[原样数据](data/AE-S1-01-T01--c25a980809c1--r004.csv) · [元数据](data/AE-S1-01-T01--c25a980809c1--r004.json) · [全部指标](data/metrics--c25a980809c1--r004.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S1-01-F01 指令与可用反馈时序

**R-009 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S1-01-F01 指令与可用反馈时序](assets/AE-S1-01-F01--c25a980809c1--r004.png){width=6.80in}

图绑定派生：`r004`；当前派生：`r004`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--c25a980809c1--r004.json)；

[原SVG](assets/AE-S1-01-F01--c25a980809c1--r004.svg)。

判读边界：先核执行器编号、单位、方向与独立反馈。动作试验由现场另行批准。

证据入口：[原样数据](assets/AE-S1-01-F01--c25a980809c1--r004.png) · [元数据](data/AE-S1-01-F01--c25a980809c1--r004.json) · [全部指标](data/metrics--c25a980809c1--r004.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

实拍缺项：AE-S1-01-V01。本汇编不以合成照片/视频替代。

<!-- review-page -->

<a id="ae-s1-02"></a>

## AE-S1-02 阶跃、死区与幅值响应

按预先声明的阶跃、基线、平台与驻留窗口评价响应；给出10%/90%采样交点区间、死区括界和正反匹配，不挑掉失败尝试。

### AE-S1-02-F01 单通道阶跃输入与响应

**R-010 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S1-02-F01 单通道阶跃输入与响应](assets/AE-S1-02-F01--5246580c02c5--r009.png){width=6.80in}

图绑定派生：`r005`；当前派生：`r005`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--5246580c02c5--r005.json)；

[原SVG](assets/AE-S1-02-F01--5246580c02c5--r009.svg)。

判读边界：必须有独立反馈、明确单位及可比时钟；电流/回显不能充当转速、推力或停稳。

证据入口：[原样数据](assets/AE-S1-02-F01--5246580c02c5--r009.png) · [元数据](data/AE-S1-02-F01--5246580c02c5--r009.json) · [全部指标](data/metrics--5246580c02c5--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S1-02-F02 幅值—独立反馈特性及重复性

**R-011 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S1-02-F02 幅值—独立反馈特性及重复性](assets/AE-S1-02-F02--5246580c02c5--r010.png){width=6.80in}

图绑定派生：`r005`；当前派生：`r005`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--5246580c02c5--r005.json)；

[原SVG](assets/AE-S1-02-F02--5246580c02c5--r010.svg)。

判读边界：必须有独立反馈、明确单位及可比时钟；电流/回显不能充当转速、推力或停稳。

证据入口：[原样数据](assets/AE-S1-02-F02--5246580c02c5--r010.png) · [元数据](data/AE-S1-02-F02--5246580c02c5--r010.json) · [全部指标](data/metrics--5246580c02c5--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s1-03"></a>

## AE-S1-03 单执行器停止与撤权响应

把停止请求、权限撤回、零命令与独立反馈降至零分层记录；每一层保留自己的时间与缺项。

### AE-S1-03-F01 停止请求—输出—实测动作时间线

**R-012 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S1-03-F01 停止请求—输出—实测动作时间线](assets/AE-S1-03-F01--6c9ecee85dc1--r004.png){width=6.80in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--6c9ecee85dc1--r003.json)；

[原SVG](assets/AE-S1-03-F01--6c9ecee85dc1--r004.svg)。

判读边界：没有独立运动/转速反馈就不能声称物理停止。

证据入口：[原样数据](assets/AE-S1-03-F01--6c9ecee85dc1--r004.png) · [元数据](data/AE-S1-03-F01--6c9ecee85dc1--r004.json) · [全部指标](data/metrics--6c9ecee85dc1--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S1-03-T01 停止证据与缺失环节

**R-013 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共9行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 时间/s | 来源 | stop_ requested | permission | command |
|---|---|---|---|---|
| 0.0 | analytic_ stage_ fixture | False | True | 20 |
| 1.0 | analytic_ stage_ fixture | False | True | 20 |
| 2.0 | analytic_ stage_ fixture | True | False | 0 |
| 3.0 | analytic_ stage_ fixture | True | False | 0 |
| 4.0 | analytic_ stage_ fixture | True | False | 0 |
| 5.0 | analytic_ stage_ fixture | True | False | 0 |
| 6.0 | analytic_ stage_ fixture | True | False | 0 |
| 7.0 | analytic_ stage_ fixture | True | False | 0 |
| 8.0 | analytic_ stage_ fixture | True | False | 0 |

判读边界：没有独立运动/转速反馈就不能声称物理停止。

证据入口：[原样数据](data/AE-S1-03-T01--6c9ecee85dc1--r003.csv) · [元数据](data/AE-S1-03-T01--6c9ecee85dc1--r003.json) · [全部指标](data/metrics--6c9ecee85dc1--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s1-04"></a>

## AE-S1-04 单执行器供电与热健康

保留原生mV/mA/mC与SI转换、有符号电流、同轨能量和缺口覆盖；温升只对预先声明的未加载基线计算。

### AE-S1-04-F01 单执行器电压、电流与负载事件

**R-014 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S1-04-F01 单执行器电压、电流与负载事件](assets/AE-S1-04-F01--0f06a90c5c33--r006.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--0f06a90c5c33--r001.json)；

[原SVG](assets/AE-S1-04-F01--0f06a90c5c33--r006.svg)。

判读边界：核测点、方向、带宽、采样窗口和温度传感器；无评审阈值不判设备安全。

证据入口：[原样数据](assets/AE-S1-04-F01--0f06a90c5c33--r006.png) · [元数据](data/AE-S1-04-F01--0f06a90c5c33--r006.json) · [全部指标](data/metrics--0f06a90c5c33--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122738156256Z__0f06a90c5c33/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S1-04-F02 实际温度测点与运行时序

**R-015 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S1-04-F02 实际温度测点与运行时序](assets/AE-S1-04-F02--0f06a90c5c33--r004.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−0.5；3.5。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--0f06a90c5c33--r001.json)；

[原SVG](assets/AE-S1-04-F02--0f06a90c5c33--r004.svg)。

判读边界：核测点、方向、带宽、采样窗口和温度传感器；无评审阈值不判设备安全。

证据入口：[原样数据](assets/AE-S1-04-F02--0f06a90c5c33--r004.png) · [元数据](data/AE-S1-04-F02--0f06a90c5c33--r004.json) · [全部指标](data/metrics--0f06a90c5c33--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122738156256Z__0f06a90c5c33/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

# S2 多通道、供电与资源观测

<a id="ae-s2-01"></a>

## AE-S2-01 推力分配与多通道约束

对冻结矩阵、限幅与通道命令作离线一致性评价，显示饱和比例；缺推力标定时物理力指标为空。

### AE-S2-01-F01 自由度请求与各执行通道输出

**R-016 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S2-01-F01 自由度请求与各执行通道输出](assets/AE-S2-01-F01--95edcd0c4fbd--r005.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−0.25；2.25；3；−0.25；2.25；−2。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--95edcd0c4fbd--r002.json)；

[原SVG](assets/AE-S2-01-F01--95edcd0c4fbd--r005.svg)。

判读边界：先核实际分配矩阵、单位、限幅来源及独立推力测量。

证据入口：[原样数据](assets/AE-S2-01-F01--95edcd0c4fbd--r005.png) · [元数据](data/AE-S2-01-F01--95edcd0c4fbd--r005.json) · [全部指标](data/metrics--95edcd0c4fbd--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S2-01-F02 指令限幅与饱和时间分布

**R-017 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S2-01-F02 指令限幅与饱和时间分布](assets/AE-S2-01-F02--95edcd0c4fbd--r006.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：2.25；1.5；2.25；−0.10。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--95edcd0c4fbd--r002.json)；

[原SVG](assets/AE-S2-01-F02--95edcd0c4fbd--r006.svg)。

判读边界：先核实际分配矩阵、单位、限幅来源及独立推力测量。

证据入口：[原样数据](assets/AE-S2-01-F02--95edcd0c4fbd--r006.png) · [元数据](data/AE-S2-01-F02--95edcd0c4fbd--r006.json) · [全部指标](data/metrics--95edcd0c4fbd--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s2-02"></a>

## AE-S2-02 并发负载与电源裕量观测

按rail/source/host/boot/clock分组保留V/I/P/T、观测极值和缺口积分；量程、带宽、标定与批准阈值明确未知。

### AE-S2-02-F01 并发负载事件与电压电流

**R-018 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S2-02-F01 并发负载事件与电压电流](assets/AE-S2-02-F01--bd0d1e1f2c56--r004.png){width=6.80in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--bd0d1e1f2c56--r003.json)；

[原SVG](assets/AE-S2-02-F01--bd0d1e1f2c56--r004.svg)。

判读边界：不要把输入总轨与子轨重复相加，也不要把观测最小/最大值当仪器量程。

证据入口：[原样数据](assets/AE-S2-02-F01--bd0d1e1f2c56--r004.png) · [元数据](data/AE-S2-02-F01--bd0d1e1f2c56--r004.json) · [全部指标](data/metrics--bd0d1e1f2c56--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S2-02-T01 供电测量范围和阈值检查

**R-019 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共5行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 记录类型 | 时间/s | 来源 | 记录数 |
|---|---|---|---|
| 输入声明 | 0.0 | analytic_ stage_ fixture | （空） |
| 输入声明 | 1.0 | analytic_ stage_ fixture | （空） |
| 输入声明 | 2.0 | analytic_ stage_ fixture | （空） |
| 输入声明 | 3.0 | analytic_ stage_ fixture | （空） |
| 声明汇总 | （空） | analytic_ stage_ fixture | 4 |

判读边界：不要把输入总轨与子轨重复相加，也不要把观测最小/最大值当仪器量程。

证据入口：[原样数据](data/AE-S2-02-T01--bd0d1e1f2c56--r003.csv) · [元数据](data/AE-S2-02-T01--bd0d1e1f2c56--r003.json) · [全部指标](data/metrics--bd0d1e1f2c56--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s2-03"></a>

## AE-S2-03 艇载磁卫生与设备干扰

对已知采样率、完整窗口的磁信号计算RMS与单边PSD，记录带宽；变采样率、丢样和饱和不能直接进入频谱比较。

### AE-S2-03-F01 设备工况配对磁场时间序列

**R-020 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S2-03-F01 设备工况配对磁场时间序列](assets/AE-S2-03-F01--1741032dcfcb--r003.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−0.2；1.2；4；−0.2；1.2。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--1741032dcfcb--r001.json)；

[原SVG](assets/AE-S2-03-F01--1741032dcfcb--r003.svg)。

判读边界：真实开关状态、供电/设备组合、几何和频响需补采，不能把解析正弦当艇载磁卫生结果。

证据入口：[原样数据](assets/AE-S2-03-F01--1741032dcfcb--r003.png) · [元数据](data/AE-S2-03-F01--1741032dcfcb--r003.json) · [全部指标](data/metrics--1741032dcfcb--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S2-03-F02 同处理参数下的噪声频谱/目标频带对照

**R-021 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S2-03-F02 同处理参数下的噪声频谱/目标频带对照](assets/AE-S2-03-F02--1741032dcfcb--r004.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−10；70；3；−10；70；−1。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--1741032dcfcb--r001.json)；

[原SVG](assets/AE-S2-03-F02--1741032dcfcb--r004.svg)。

判读边界：真实开关状态、供电/设备组合、几何和频响需补采，不能把解析正弦当艇载磁卫生结果。

证据入口：[原样数据](assets/AE-S2-03-F02--1741032dcfcb--r004.png) · [元数据](data/AE-S2-03-F02--1741032dcfcb--r004.json) · [全部指标](data/metrics--1741032dcfcb--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s2-04"></a>

## AE-S2-04 整机持续运行与资源健康

保留接收声明的完整分母、CPU/RAM及drop/restart观测；计数负值、回退和身份缺失可见，不跨重启求总丢失。

### AE-S2-04-F01 整机健康与断流时间线

**R-022 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S2-04-F01 整机健康与断流时间线](assets/AE-S2-04-F01--edcae1db746c--r004.png){width=6.80in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--edcae1db746c--r003.json)；

[原SVG](assets/AE-S2-04-F01--edcae1db746c--r004.svg)。

判读边界：声明时间窗不是目标uptime；先定义真实工况、目标运行时长与批准阈值。

证据入口：[原样数据](assets/AE-S2-04-F01--edcae1db746c--r004.png) · [元数据](data/AE-S2-04-F01--edcae1db746c--r004.json) · [全部指标](data/metrics--edcae1db746c--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S2-04-T01 设备稳定运行和数据完整性汇总

**R-023 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共9行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 记录类型 | 时间/s | 来源 | 接收声明 | 记录数 |
|---|---|---|---|---|
| 输入声明 | 0.0 | analytic_ stage_ fixture | True | （空） |
| 输入声明 | 1.0 | analytic_ stage_ fixture | True | （空） |
| 输入声明 | 2.0 | analytic_ stage_ fixture | True | （空） |
| 输入声明 | 3.0 | analytic_ stage_ fixture | False | （空） |
| 输入声明 | 4.0 | analytic_ stage_ fixture | False | （空） |
| 输入声明 | 5.0 | analytic_ stage_ fixture | True | （空） |
| 输入声明 | 6.0 | analytic_ stage_ fixture | True | （空） |
| 输入声明 | 7.0 | analytic_ stage_ fixture | True | （空） |
| 声明汇总 | （空） | analytic_ stage_ fixture | （空） | 8 |

判读边界：声明时间窗不是目标uptime；先定义真实工况、目标运行时长与批准阈值。

证据入口：[原样数据](data/AE-S2-04-T01--edcae1db746c--r003.csv) · [元数据](data/AE-S2-04-T01--edcae1db746c--r003.json) · [全部指标](data/metrics--edcae1db746c--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

# S3 跨层时序与安全证据

<a id="ae-s3-01"></a>

## AE-S3-01 同会话输入—接纳—反馈链路

按请求/接纳/反馈ID和原生时钟关联输入，保留未关联、重复、负延迟与映射误差界；不同session不能拼成同次闭环。

### AE-S3-01-F01 同次跨层瀑布/事件时序

**R-024 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S3-01-F01 同次跨层瀑布/事件时序](assets/AE-S3-01-F01--0fc59b1fa354--r005.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：2.25。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--0fc59b1fa354--r002.json)；

[原SVG](assets/AE-S3-01-F01--0fc59b1fa354--r005.svg)。

判读边界：先核真实只读分流、命令接纳证据、clock/boot及误差，不能只靠topic名称关联。

证据入口：[原样数据](assets/AE-S3-01-F01--0fc59b1fa354--r005.png) · [元数据](data/AE-S3-01-F01--0fc59b1fa354--r005.json) · [全部指标](data/metrics--0fc59b1fa354--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S3-01-F02 各可测链路延迟分布与不确定度

**R-025 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S3-01-F02 各可测链路延迟分布与不确定度](assets/AE-S3-01-F02--0fc59b1fa354--r006.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：2.6。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--0fc59b1fa354--r002.json)；

[原SVG](assets/AE-S3-01-F02--0fc59b1fa354--r006.svg)。

判读边界：先核真实只读分流、命令接纳证据、clock/boot及误差，不能只靠topic名称关联。

证据入口：[原样数据](assets/AE-S3-01-F02--0fc59b1fa354--r006.png) · [元数据](data/AE-S3-01-F02--0fc59b1fa354--r006.json) · [全部指标](data/metrics--0fc59b1fa354--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s3-02"></a>

## AE-S3-02 失鲜、断链与安全撤权

已贯通登记、夹具、原始记录、校验、指标、F01/F02、双报告和台账；另以15种条件观察原方法体、纯仲裁与guard的源时间保护范围。

### AE-S3-02-F01 失鲜/断链—撤权—命令—实际反馈同步时间线

**R-026 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`stale_then_recover`。

![AE-S3-02-F01 失鲜/断链—撤权—命令—实际反馈同步时间线](assets/AE-S3-02-F01--c36e5e85b3ae--r010.png){width=6.80in}

图绑定派生：`r004`；当前派生：`r004`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--c36e5e85b3ae--r004.json)；

[原SVG](assets/AE-S3-02-F01--c36e5e85b3ae--r010.svg)。

判读边界：G003仍OPEN：接收新鲜不保证源采样新鲜。G002仍缺同次独立动作反馈；M04不得由零命令或回显补成实测。

证据入口：[原样数据](assets/AE-S3-02-F01--c36e5e85b3ae--r010.png) · [元数据](data/AE-S3-02-F01--c36e5e85b3ae--r010.json) · [全部指标](data/metrics--c36e5e85b3ae--r004.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S3-02-F02 各故障条件的分层响应延迟统计

**R-027 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`stale_then_recover`。

![AE-S3-02-F02 各故障条件的分层响应延迟统计](assets/AE-S3-02-F02--c36e5e85b3ae--r011.png){width=6.80in}

图绑定派生：`r004`；当前派生：`r004`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--c36e5e85b3ae--r004.json)；

[原SVG](assets/AE-S3-02-F02--c36e5e85b3ae--r011.svg)。

判读边界：G003仍OPEN：接收新鲜不保证源采样新鲜。G002仍缺同次独立动作反馈；M04不得由零命令或回显补成实测。

证据入口：[原样数据](assets/AE-S3-02-F02--c36e5e85b3ae--r011.png) · [元数据](data/AE-S3-02-F02--c36e5e85b3ae--r011.json) · [全部指标](data/metrics--c36e5e85b3ae--r004.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s3-03"></a>

## AE-S3-03 控制期限与回退有效性

把晚解、超时、空解和漏周期全部放入计划周期分母，显示回退和可用耗时分布，避免只统计成功求解。

### AE-S3-03-F01 每周期计算耗时、期限与回退标志

**R-028 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S3-03-F01 每周期计算耗时、期限与回退标志](assets/AE-S3-03-F01--2daea07dab87--r005.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−0.2；1.2；−0.5；4.5；−0.5；4.5。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--2daea07dab87--r002.json)；

[原SVG](assets/AE-S3-03-F01--2daea07dab87--r005.svg)。

判读边界：声明期限只是测试输入，不是目标机硬实时保证；真实负载和匹配压力对照待核。

证据入口：[原样数据](assets/AE-S3-03-F01--2daea07dab87--r005.png) · [元数据](data/AE-S3-03-F01--2daea07dab87--r005.json) · [全部指标](data/metrics--2daea07dab87--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S3-03-F02 正常/压力条件延迟分布和失败分母

**R-029 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S3-03-F02 正常/压力条件延迟分布和失败分母](assets/AE-S3-03-F02--2daea07dab87--r006.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−10；90；1.2。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--2daea07dab87--r002.json)；

[原SVG](assets/AE-S3-03-F02--2daea07dab87--r006.svg)。

判读边界：声明期限只是测试输入，不是目标机硬实时保证；真实负载和匹配压力对照待核。

证据入口：[原样数据](assets/AE-S3-03-F02--2daea07dab87--r006.png) · [元数据](data/AE-S3-03-F02--2daea07dab87--r006.json) · [全部指标](data/metrics--2daea07dab87--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s3-04"></a>

## AE-S3-04 Jetson温度—功耗—计算时序关联

解析不同tegrastats行；固定本地生产者实际验证stdout/stderr原字节、read接收钟、限时/限量、异常退出与TERM/KILL清理。

### AE-S3-04-F01 实际温度测点、频率与运行事件

**R-030 / 主要样例**。来源：SYNTHETIC；分析：PARTIAL。

场景：`normal`。

![AE-S3-04-F01 实际温度测点、频率与运行事件](assets/AE-S3-04-F01--4a76c6411426--r001.png){width=5.80in}

图绑定派生：`r002`；当前派生：`r005`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--4a76c6411426--r002.json)；

[原PDF](assets/AE-S3-04-F01--4a76c6411426--r001.pdf)。

判读边界：Jetson profile/测点尚未核实。接收批次时间不是源采样时间，不能由此积分源能量或推断求解热因果。

证据入口：[原样数据](assets/AE-S3-04-F01--4a76c6411426--r001.png) · [元数据](data/AE-S3-04-F01--4a76c6411426--r001.json) · [全部指标](data/metrics--4a76c6411426--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141559279849Z__4a76c6411426/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S3-04-F02 功耗/温度区间与求解延迟关联

**R-031 / 主要样例**。来源：SYNTHETIC；分析：PARTIAL。

场景：`normal`。

![AE-S3-04-F02 功耗/温度区间与求解延迟关联](assets/AE-S3-04-F02--4a76c6411426--r002.png){width=5.80in}

图绑定派生：`r002`；当前派生：`r005`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--4a76c6411426--r002.json)；

[原PDF](assets/AE-S3-04-F02--4a76c6411426--r002.pdf)。

判读边界：Jetson profile/测点尚未核实。接收批次时间不是源采样时间，不能由此积分源能量或推断求解热因果。

证据入口：[原样数据](assets/AE-S3-04-F02--4a76c6411426--r002.png) · [元数据](data/AE-S3-04-F02--4a76c6411426--r002.json) · [全部指标](data/metrics--4a76c6411426--r005.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141559279849Z__4a76c6411426/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s3-05"></a>

## AE-S3-05 记录与可视化的扰动评估

对最小记录、持久记录和预览三臂保留配对/计划周期；实际记录本地主机响应、CPU与RSS，缺臂或未知观测资格不作完整对照。

### AE-S3-05-F01 记录配置之间的时延与资源对照

**R-032 / 主要样例**。来源：REAL；分析：PASS。

场景：`host_measured`。

![AE-S3-05-F01 记录配置之间的时延与资源对照](assets/AE-S3-05-F01--8f3d64e88fc0--r003.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--8f3d64e88fc0--r002.json)；

[原SVG](assets/AE-S3-05-F01--8f3d64e88fc0--r003.svg)。

判读边界：此处唯一REAL run是Linux主机资源测量，不能当Jetson或艇载实测。

证据入口：[原样数据](assets/AE-S3-05-F01--8f3d64e88fc0--r003.png) · [元数据](data/AE-S3-05-F01--8f3d64e88fc0--r003.json) · [全部指标](data/metrics--8f3d64e88fc0--r002.json) · [原始run身份](../../artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/manifest.initial.yaml)。

初筛结论：可作为本机记录开销示例；不能外推Jetson/艇载性能。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S3-05-T01 记录器影响与所采用配置

**R-033 / 主要样例**。来源：REAL；分析：PASS。

场景：`host_measured`。

完整原表共3行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| mode | planned_ arms | eligible_ arms | planned_ cycles | observed_ cycles |
|---|---|---|---|---|
| minimal | 6 | 6 | 120 | 120 |
| durable | 6 | 6 | 120 | 120 |
| preview | 6 | 6 | 120 | 120 |

判读边界：此处唯一REAL run是Linux主机资源测量，不能当Jetson或艇载实测。

证据入口：[原样数据](data/AE-S3-05-T01--8f3d64e88fc0--r002.csv) · [元数据](data/AE-S3-05-T01--8f3d64e88fc0--r002.json) · [全部指标](data/metrics--8f3d64e88fc0--r002.json) · [原始run身份](../../artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/manifest.initial.yaml)。

初筛结论：可作为本机记录开销示例；不能外推Jetson/艇载性能。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

# S4 受控水域所需的记录与独立参考

<a id="ae-s4-01"></a>

## AE-S4-01 下水条件与静水状态证据

形成现场条件、测量装置、人员与未关闭项的表格入口；未确认条件原样保留，不伪造签名或照片。

### AE-S4-01-T01 下水前现场条件及未关闭项

**R-034 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共5行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 检查 | 时间/s | 来源 |
|---|---|---|
| site | 0.0 | analytic_ stage_ fixture |
| seal | 1.0 | analytic_ stage_ fixture |
| buoyancy | 2.0 | analytic_ stage_ fixture |
| recovery | 3.0 | analytic_ stage_ fixture |
| responsibility | 4.0 | analytic_ stage_ fixture |

判读边界：现场条件、实体急停、介质与人员隔离必须由现场核实；表格存在不是下水批准。

证据入口：[原样数据](data/AE-S4-01-T01--8b0a4ab8a4f7--r003.csv) · [元数据](data/AE-S4-01-T01--8b0a4ab8a4f7--r003.json) · [全部指标](data/metrics--8b0a4ab8a4f7--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

实拍缺项：AE-S4-01-P01。本汇编不以合成照片/视频替代。

<!-- review-page -->

<a id="ae-s4-02"></a>

## AE-S4-02 基础运动响应

用记录的航向/深度等输入和独立参考评价基础运动，保留无参考和失效片段，不用内部目标值冒充真值。

### AE-S4-02-F01 目标与实测/估计航向速度深度响应

**R-035 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S4-02-F01 目标与实测/估计航向速度深度响应](assets/AE-S4-02-F01--a8b3406b387a--r005.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−1；8；−1；8；−1；8。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--a8b3406b387a--r002.json)；

[原SVG](assets/AE-S4-02-F01--a8b3406b387a--r005.svg)。

判读边界：未进行真实水域运动；须补真实外部参考、坐标、时间和工况。

证据入口：[原样数据](assets/AE-S4-02-F01--a8b3406b387a--r005.png) · [元数据](data/AE-S4-02-F01--a8b3406b387a--r005.json) · [全部指标](data/metrics--a8b3406b387a--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S4-02-F02 对应航迹与输入事件

**R-036 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S4-02-F02 对应航迹与输入事件](assets/AE-S4-02-F02--a8b3406b387a--r006.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−1；8。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--a8b3406b387a--r002.json)；

[原SVG](assets/AE-S4-02-F02--a8b3406b387a--r006.svg)。

判读边界：未进行真实水域运动；须补真实外部参考、坐标、时间和工况。

证据入口：[原样数据](assets/AE-S4-02-F02--a8b3406b387a--r006.png) · [元数据](data/AE-S4-02-F02--a8b3406b387a--r006.json) · [全部指标](data/metrics--a8b3406b387a--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s4-03"></a>

## AE-S4-03 外部真值与导航评估

保留平面评估，新增ENU三维位置、SO(3)姿态、外参/杆臂与分量资格。位置、姿态、航向覆盖和误差分别报告，竖直/无界航向为空。

### AE-S4-03-F01 外部参考与内部航迹叠加

**R-037 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`spatial_default`。

![AE-S4-03-F01 外部参考与内部航迹叠加](assets/AE-S4-03-F01--957409000ecf--r003.png){width=5.47in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--957409000ecf--r003.json)；

[原PDF](assets/AE-S4-03-F01--957409000ecf--r003.pdf)。

判读边界：禁止用被评导航来校正参考或拟合评价段对齐；真实独立装置、外参、时钟和基准仍待核。

证据入口：[原样数据](assets/AE-S4-03-F01--957409000ecf--r003.png) · [元数据](data/AE-S4-03-F01--957409000ecf--r003.json) · [全部指标](data/metrics--957409000ecf--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S4-03-F02 误差、参考不确定度与有效时间窗

**R-038 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`spatial_default`。

![AE-S4-03-F02 误差、参考不确定度与有效时间窗](assets/AE-S4-03-F02--957409000ecf--r004.png){width=4.45in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--957409000ecf--r003.json)；

[原PDF](assets/AE-S4-03-F02--957409000ecf--r004.pdf)。

判读边界：禁止用被评导航来校正参考或拟合评价段对齐；真实独立装置、外参、时钟和基准仍待核。

证据入口：[原样数据](assets/AE-S4-03-F02--957409000ecf--r004.png) · [元数据](data/AE-S4-03-F02--957409000ecf--r004.json) · [全部指标](data/metrics--957409000ecf--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s4-04"></a>

## AE-S4-04 真实接管、减速与回收过程

记录接管、权限、减速命令、独立动作与回收事件的分层时间线；没有后层证据时明确空缺。

### AE-S4-04-F01 接管事件—指令—真实运动响应

**R-039 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S4-04-F01 接管事件—指令—真实运动响应](assets/AE-S4-04-F01--4e0c5b016ff0--r003.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−1；9；−1；9；−1；9；−1；9。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--4e0c5b016ff0--r002.json)；

[原SVG](assets/AE-S4-04-F01--4e0c5b016ff0--r003.svg)。

判读边界：真实接管、停稳与回收均NOT_RUN；软件状态不能代替人员观察或独立测量。

证据入口：[原样数据](assets/AE-S4-04-F01--4e0c5b016ff0--r003.png) · [元数据](data/AE-S4-04-F01--4e0c5b016ff0--r003.json) · [全部指标](data/metrics--4e0c5b016ff0--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

实拍缺项：AE-S4-04-V01。本汇编不以合成照片/视频替代。

<!-- review-page -->

# S5 路线、任务与系统对照

<a id="ae-s5-01"></a>

## AE-S5-01 自主航点、直线与Zig-zag

复用有向折线几何评价任意路线，使用进度窗口、锚和完整计划点。近距分支、重访、丢点、人工干预、中止与回退不被剔除。

### AE-S5-01-F01 计划路线、执行航迹和阶段切换

**R-040 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`polyline_near_parallel`。

![AE-S5-01-F01 计划路线、执行航迹和阶段切换](assets/AE-S5-01-F01--35ff5c1088de--r003.png){width=5.26in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--35ff5c1088de--r002.json)；

[原PDF](assets/AE-S5-01-F01--35ff5c1088de--r003.pdf)。

判读边界：这是路线日志评估，不执行制导或控制；真实导航与计划身份、源钟和锚须补采。

证据入口：[原样数据](assets/AE-S5-01-F01--35ff5c1088de--r003.png) · [元数据](data/AE-S5-01-F01--35ff5c1088de--r003.json) · [全部指标](data/metrics--35ff5c1088de--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T140136667016Z__35ff5c1088de/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S5-01-F02 误差、控制与自主状态时间线

**R-041 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`polyline_near_parallel`。

![AE-S5-01-F02 误差、控制与自主状态时间线](assets/AE-S5-01-F02--35ff5c1088de--r004.png){width=4.33in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--35ff5c1088de--r002.json)；

[原PDF](assets/AE-S5-01-F02--35ff5c1088de--r004.pdf)。

判读边界：这是路线日志评估，不执行制导或控制；真实导航与计划身份、源钟和锚须补采。

证据入口：[原样数据](assets/AE-S5-01-F02--35ff5c1088de--r004.png) · [元数据](data/AE-S5-01-F02--35ff5c1088de--r004.json) · [全部指标](data/metrics--35ff5c1088de--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T140136667016Z__35ff5c1088de/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

实拍缺项：AE-S5-01-V01。本汇编不以合成照片/视频替代。

<!-- review-page -->

<a id="ae-s5-02"></a>

## AE-S5-02 系统能力与安全基线对照

把系统能力扩展与算法收益分开。冻结匹配条件，直接执行既有切线/LOS与共同离线模型，保留人工基线、失败和干预。

### AE-S5-02-T01 原系统—新增系统能力与责任对照

**R-042 / 主要样例**。来源：SIMULATION；分析：PASS。

场景：`existing_tangent_vs_los`。

完整原表共5行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 责任 | 源码状态 | 原系统状态 | 责任域 | 说明 |
|---|---|---|---|---|
| 协议模式 | 有源码/未证部署 | 待核设备/固件 | protocol definition | Declared protocol mode … |
| 指令归属 | 有源码/未证部署 | 待核设备/固件 | new bridge software | Software arbitration an… |
| 自主保护 | 有源码/未证部署 | 待核设备/固件 | new bridge software | Software guard source; … |
| 任务发布 | 有源码/未证部署 | 待核设备/固件 | new ROS mission publish… | Launch-gated mission pu… |
| 原PID/推力分配待核 | 证据工具未改动 | 待核设备/固件 | 底层实现待核 | No reviewed target firm… |

判读边界：模型比较不是实艇性能；原PID/推力分配未定位，不能声称改变了原执行算法。

证据入口：[原样数据](data/AE-S5-02-T01--b557911af30f--r002.csv) · [元数据](data/AE-S5-02-T01--b557911af30f--r002.json) · [全部指标](data/metrics--b557911af30f--r002.json) · [原始run身份](../../artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S5-02-F01 匹配且安全基线的控制/跟踪结果

**R-043 / 主要样例**。来源：SIMULATION；分析：PASS。

场景：`existing_tangent_vs_los`。

![AE-S5-02-F01 匹配且安全基线的控制/跟踪结果](assets/AE-S5-02-F01--b557911af30f--r002.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--b557911af30f--r002.json)；

[原SVG](assets/AE-S5-02-F01--b557911af30f--r002.svg)。

判读边界：模型比较不是实艇性能；原PID/推力分配未定位，不能声称改变了原执行算法。

证据入口：[原样数据](assets/AE-S5-02-F01--b557911af30f--r002.png) · [元数据](data/AE-S5-02-F01--b557911af30f--r002.json) · [全部指标](data/metrics--b557911af30f--r002.json) · [原始run身份](../../artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s5-03"></a>

## AE-S5-03 任务暂停、恢复与状态切换

完整呈现任务暂停/恢复的输入前提和状态，质量变好但仍HOLD的片段保留，不把恢复请求当实际动作恢复。

### AE-S5-03-F01 质量—任务—授权—运动时间线

**R-044 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S5-03-F01 质量—任务—授权—运动时间线](assets/AE-S5-03-F01--560cf42c1504--r004.png){width=6.80in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--560cf42c1504--r003.json)；

[原SVG](assets/AE-S5-03-F01--560cf42c1504--r004.svg)。

判读边界：核人工确认、任务状态、权限与同次反馈；不能为离线样例改变恢复策略。

证据入口：[原样数据](assets/AE-S5-03-F01--560cf42c1504--r004.png) · [元数据](data/AE-S5-03-F01--560cf42c1504--r004.json) · [全部指标](data/metrics--560cf42c1504--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S5-03-T01 恢复前提与实际处置结果

**R-045 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共4行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 时间/s | 来源 | quality | state | permission |
|---|---|---|---|---|
| 0.0 | analytic_ stage_ fixture | 1 | TRACK | True |
| 1.0 | analytic_ stage_ fixture | 0.1 | HOLD | False |
| 2.0 | analytic_ stage_ fixture | 0.9 | HOLD | False |
| 3.0 | analytic_ stage_ fixture | 1 | TRACK | True |

判读边界：核人工确认、任务状态、权限与同次反馈；不能为离线样例改变恢复策略。

证据入口：[原样数据](data/AE-S5-03-T01--560cf42c1504--r003.csv) · [元数据](data/AE-S5-03-T01--560cf42c1504--r003.json) · [全部指标](data/metrics--560cf42c1504--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s5-04"></a>

## AE-S5-04 独立重复与失败运行汇总

按canonical试次ID去重，成功、失败、中止和无效尝试均保留在计划分母；重复导入不增加独立重复。

### AE-S5-04-F01 各次运行结果与离散性

**R-046 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S5-04-F01 各次运行结果与离散性](assets/AE-S5-04-F01--37369a850e3b--r004.png){width=6.80in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--37369a850e3b--r003.json)；

[原SVG](assets/AE-S5-04-F01--37369a850e3b--r004.svg)。

判读边界：文件run数不是物理试次数；实际独立采集、参数冻结与失败日志仍需现场提供。

证据入口：[原样数据](assets/AE-S5-04-F01--37369a850e3b--r004.png) · [元数据](data/AE-S5-04-F01--37369a850e3b--r004.json) · [全部指标](data/metrics--37369a850e3b--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S5-04-T01 全部尝试及排除原因

**R-047 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共6行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 试次 | 时间/s | 来源 |
|---|---|---|
| 0 | 0.0 | analytic_ stage_ fixture |
| 1 | 1.0 | analytic_ stage_ fixture |
| 2 | 2.0 | analytic_ stage_ fixture |
| 3 | 3.0 | analytic_ stage_ fixture |
| 4 | 4.0 | analytic_ stage_ fixture |
| 0 | 5.0 | analytic_ stage_ fixture |

判读边界：文件run数不是物理试次数；实际独立采集、参数冻结与失败日志仍需现场提供。

证据入口：[原样数据](data/AE-S5-04-T01--37369a850e3b--r003.csv) · [元数据](data/AE-S5-04-T01--37369a850e3b--r003.json) · [全部指标](data/metrics--37369a850e3b--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

# S6 磁采集、几何、退化与方法归因

<a id="ae-s6-01"></a>

## AE-S6-01 受控磁采集、标定与留出数据

复用原ADC/标定与解析磁源，按采集会话分离拟合和留出；原生NPZ以显式尺度/clock/profile只读回放，保留反号等反例。

### AE-S6-01-F01 原始磁信号与受控几何记录

**R-048 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-01-F01 原始磁信号与受控几何记录](assets/AE-S6-01-F01--98febabf1309--r003.png){width=5.45in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--98febabf1309--r001.json)；

[原SVG](assets/AE-S6-01-F01--98febabf1309--r003.svg)。

判读边界：模长残差低不保证矢量方向正确；没有原计数/源钟不逆造，没有实际频响/尺度不启用设备标定。

证据入口：[原样数据](assets/AE-S6-01-F01--98febabf1309--r003.png) · [元数据](data/AE-S6-01-F01--98febabf1309--r003.json) · [全部指标](data/metrics--98febabf1309--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S6-01-F02 标定/留出残差与不确定度

**R-049 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-01-F02 标定/留出残差与不确定度](assets/AE-S6-01-F02--98febabf1309--r004.png){width=5.95in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--98febabf1309--r001.json)；

[原SVG](assets/AE-S6-01-F02--98febabf1309--r004.svg)。

判读边界：模长残差低不保证矢量方向正确；没有原计数/源钟不逆造，没有实际频响/尺度不启用设备标定。

证据入口：[原样数据](assets/AE-S6-01-F02--98febabf1309--r004.png) · [元数据](data/AE-S6-01-F02--98febabf1309--r004.json) · [全部指标](data/metrics--98febabf1309--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

实拍缺项：AE-S6-01-P01。本汇编不以合成照片/视频替代。

<!-- review-page -->

<a id="ae-s6-02"></a>

## AE-S6-02 主动横切与几何分项输出

复用已有空间剖面/FWHM API，分开中心、宽度、相对垂距与绝对量资格；单侧、断段、错误模型和无高度分别拒绝。

### AE-S6-02-F01 空间剖面、背景、半高交点/模型拟合

**R-050 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-02-F01 空间剖面、背景、半高交点/模型拟合](assets/AE-S6-02-F01--3d20bd7b3fc6--r005.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

**原sidecar含越界记录：−12.5；12.5；−2；12。保持待审，不通过本汇编自动消除。**

图所绑定的[指标与分母](data/metrics--3d20bd7b3fc6--r002.json)；

[原SVG](assets/AE-S6-02-F01--3d20bd7b3fc6--r005.svg)。

判读边界：相对几何不是海床绝对埋深；模型、单位、源钟、标定和独立参考均需实际证据。

证据入口：[原样数据](assets/AE-S6-02-F01--3d20bd7b3fc6--r005.png) · [元数据](data/AE-S6-02-F01--3d20bd7b3fc6--r005.json) · [全部指标](data/metrics--3d20bd7b3fc6--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S6-02-F02 几何分项输出、许可及参考误差

**R-051 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-02-F02 几何分项输出、许可及参考误差](assets/AE-S6-02-F02--3d20bd7b3fc6--r006.png){width=6.80in}

图绑定派生：`r002`；当前派生：`r002`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--3d20bd7b3fc6--r002.json)；

[原SVG](assets/AE-S6-02-F02--3d20bd7b3fc6--r006.svg)。

判读边界：相对几何不是海床绝对埋深；模型、单位、源钟、标定和独立参考均需实际证据。

证据入口：[原样数据](assets/AE-S6-02-F02--3d20bd7b3fc6--r006.png) · [元数据](data/AE-S6-02-F02--3d20bd7b3fc6--r006.json) · [全部指标](data/metrics--3d20bd7b3fc6--r002.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s6-03"></a>

## AE-S6-03 同次有限路线自主巡检

以八层session、父ID、原生时钟与载荷合同关联同次有限路线；执行已有检测/状态/修正组件，完整TRACK窗口缺测与干预不删。

### AE-S6-03-F01 真实/估计目标、实际航迹与任务阶段

**R-052 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-03-F01 真实/估计目标、实际航迹与任务阶段](assets/AE-S6-03-F01--7299da37f2b6--r003.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--7299da37f2b6--r001.json)；

[原SVG](assets/AE-S6-03-F01--7299da37f2b6--r003.svg)。

判读边界：bridge/PC104/STM32/运动为数值适配器，完整感知与真实巡检未执行；不能把八层表格当艇体闭环。

证据入口：[原样数据](assets/AE-S6-03-F01--7299da37f2b6--r003.png) · [元数据](data/AE-S6-03-F01--7299da37f2b6--r003.json) · [全部指标](data/metrics--7299da37f2b6--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S6-03-F02 观测—授权—执行—横偏同时间轴

**R-053 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-03-F02 观测—授权—执行—横偏同时间轴](assets/AE-S6-03-F02--7299da37f2b6--r002.png){width=5.45in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--7299da37f2b6--r001.json)；

[原SVG](assets/AE-S6-03-F02--7299da37f2b6--r002.svg)。

判读边界：bridge/PC104/STM32/运动为数值适配器，完整感知与真实巡检未执行；不能把八层表格当艇体闭环。

证据入口：[原样数据](assets/AE-S6-03-F02--7299da37f2b6--r002.png) · [元数据](data/AE-S6-03-F02--7299da37f2b6--r002.json) · [全部指标](data/metrics--7299da37f2b6--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

实拍缺项：AE-S6-03-V01。本汇编不以合成照片/视频替代。

<!-- review-page -->

<a id="ae-s6-04"></a>

## AE-S6-04 无源、低质量、丢失与重捕

直接执行完整已有纯v2 API，场景标签不进入算法；固定全窗口分母，保留缓存接受、假峰、多源、低质量、短丢失与重捕反例。

### AE-S6-04-F01 源/质量变化与任务、动作时间线

**R-054 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-04-F01 源/质量变化与任务、动作时间线](assets/AE-S6-04-F01--56d3aed14bc9--r002.png){width=4.76in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--56d3aed14bc9--r001.json)；

[原SVG](assets/AE-S6-04-F01--56d3aed14bc9--r002.svg)。

判读边界：缓存几何资格不等于命名目标身份或执行许可；标签未知时撤回错误率，物理恢复始终为空。

证据入口：[原样数据](assets/AE-S6-04-F01--56d3aed14bc9--r002.png) · [元数据](data/AE-S6-04-F01--56d3aed14bc9--r002.json) · [全部指标](data/metrics--56d3aed14bc9--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S6-04-T01 无源及退化条件的任务结果

**R-055 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共5行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 窗口 | start_ s | end_ s | planned | recorded |
|---|---|---|---|---|
| prepare | 0.0 | 35.4 | 177 | 177 |
| baseline | 35.4 | 37.4 | 10 | 10 |
| degradation | 37.4 | 41.4 | 20 | 20 |
| restoration | 41.4 | 74.4 | 165 | 165 |
| post_ recovery | 74.4 | 76.4 | 10 | 10 |

判读边界：缓存几何资格不等于命名目标身份或执行许可；标签未知时撤回错误率，物理恢复始终为空。

证据入口：[原样数据](data/AE-S6-04-T01--56d3aed14bc9--r001.csv) · [元数据](data/AE-S6-04-T01--56d3aed14bc9--r001.json) · [全部指标](data/metrics--56d3aed14bc9--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s6-05"></a>

## AE-S6-05 声学/海床参考与绝对量许可

保留relative_z、海床height、axis_depth与cover的分项条件、拒绝原因和m单位；只补元数据，旧值和空值不改。

### AE-S6-05-F01 相对垂距—海床参考—轴深/覆盖厚度分项时间线

**R-056 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-05-F01 相对垂距—海床参考—轴深/覆盖厚度分项时间线](assets/AE-S6-05-F01--ac11597c903b--r004.png){width=6.80in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：150。

图所绑定的[指标与分母](data/metrics--ac11597c903b--r003.json)；

[原SVG](assets/AE-S6-05-F01--ac11597c903b--r004.svg)。

判读边界：缺半径只撤回cover；共享测高偏差、总不确定度与独立埋深真值未建立，不声称真实声磁融合。

证据入口：[原样数据](assets/AE-S6-05-F01--ac11597c903b--r004.png) · [元数据](data/AE-S6-05-F01--ac11597c903b--r004.json) · [全部指标](data/metrics--ac11597c903b--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S6-05-T01 每个几何量的成立条件和缺项

**R-057 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共4行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 时间/s | 相对垂距/m | 测高/m | 轴深/m | 覆盖厚度/m |
|---|---|---|---|---|
| 0.0 | 3.0 | （空） | （空） | （空） |
| 1.0 | 3.0 | 1.0 | 2.0 | （空） |
| 2.0 | 3.0 | 1.0 | （空） | （空） |
| 3.0 | 3.0 | 1.0 | （空） | （空） |

判读边界：缺半径只撤回cover；共享测高偏差、总不确定度与独立埋深真值未建立，不声称真实声磁融合。

证据入口：[原样数据](data/AE-S6-05-T01--ac11597c903b--r003.csv) · [元数据](data/AE-S6-05-T01--ac11597c903b--r003.json) · [全部指标](data/metrics--ac11597c903b--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

<a id="ae-s6-06"></a>

## AE-S6-06 关键方法对照与重复性归因

已有常数比例与仿射宽度API共享冻结输入，TRAIN拟合、HOLDOUT决定接受、最终TEST只作独立评价；所有9个计划TEST样例和拒绝都保留。

### AE-S6-06-F01 已有方法与安全基线的配对结果

**R-058 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

![AE-S6-06-F01 已有方法与安全基线的配对结果](assets/AE-S6-06-F01--49c2b6a437d9--r001.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--49c2b6a437d9--r001.json)；

[原SVG](assets/AE-S6-06-F01--49c2b6a437d9--r001.svg)。

判读边界：合成生成参数不是实物真值；原生范围/形状资格不为比较而放宽，真实收益和原生时序未测。

证据入口：[原样数据](assets/AE-S6-06-F01--49c2b6a437d9--r001.png) · [元数据](data/AE-S6-06-F01--49c2b6a437d9--r001.json) · [全部指标](data/metrics--49c2b6a437d9--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

### AE-S6-06-T01 收益、代价、失效边界与证据等级

**R-059 / 主要样例**。来源：SYNTHETIC；分析：PASS。

场景：`default`。

完整原表共3行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。

| 分组 | 计划TEST数 | 实录TEST数 | 合格配对数 | 配对差/m |
|---|---|---|---|---|
| g0 | 3 | 3 | 3 | -0.00609478 |
| g1 | 3 | 3 | 3 | -0.10548 |
| g2 | 3 | 3 | 3 | -0.0730808 |

判读边界：合成生成参数不是实物真值；原生范围/形状资格不为比较而放宽，真实收益和原生时序未测。

证据入口：[原样数据](data/AE-S6-06-T01--49c2b6a437d9--r001.csv) · [元数据](data/AE-S6-06-T01--49c2b6a437d9--r001.json) · [全部指标](data/metrics--49c2b6a437d9--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

# 重要变种与反例

以下复用已有同编号的其他run，不增加实验编号或物理重复。正文样例和反例必须按各自来源、配置与分母分别判断。

<!-- review-page -->

## 严格PCAP文件子集

解析完整分母与线字段，不是网络送达率。

### AE-S0-02-F01 包到达间隔与异常事件

**R-060 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PARTIAL。

场景：`SYNTHETIC_WIRE_CAPTURE_backward_time`。

![AE-S0-02-F01 包到达间隔与异常事件](assets/AE-S0-02-F01--b3d6100e10dc--r002.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--b3d6100e10dc--r001.json)；

[原SVG](assets/AE-S0-02-F01--b3d6100e10dc--r002.svg)。

判读边界：抓包时间不是采样时间；解析率不是网络送达率。orientation/pressure等源码别名与固件、标定仍须核实。

证据入口：[原样数据](assets/AE-S0-02-F01--b3d6100e10dc--r002.png) · [元数据](data/AE-S0-02-F01--b3d6100e10dc--r002.json) · [全部指标](data/metrics--b3d6100e10dc--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110319955421Z__b3d6100e10dc/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 历史仿真bag只读观察

SIMULATION/REPLAY，不升级为本次设备实测。

### AE-S0-02-F01 包到达间隔与异常事件

**R-061 / 补充反例/适配样例**。来源：SIMULATION；分析：PARTIAL。

场景：`20260917_172857`。

![AE-S0-02-F01 包到达间隔与异常事件](assets/AE-S0-02-F01--3ad6cb4347ef--r002.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--3ad6cb4347ef--r001.json)；

[原SVG](assets/AE-S0-02-F01--3ad6cb4347ef--r002.svg)。

判读边界：抓包时间不是采样时间；解析率不是网络送达率。orientation/pressure等源码别名与固件、标定仍须核实。

证据入口：[原样数据](assets/AE-S0-02-F01--3ad6cb4347ef--r002.png) · [元数据](data/AE-S0-02-F01--3ad6cb4347ef--r002.json) · [全部指标](data/metrics--3ad6cb4347ef--r003.json) · [原始run身份](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082142534593Z__3ad6cb4347ef/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 阶跃缺反馈

缺反馈时不能补造动作响应。

### AE-S1-02-F01 单通道阶跃输入与响应

**R-062 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`no_feedback`。

![AE-S1-02-F01 单通道阶跃输入与响应](assets/AE-S1-02-F01--f98fe5334e4f--r007.png){width=6.80in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--f98fe5334e4f--r003.json)；

[原SVG](assets/AE-S1-02-F01--f98fe5334e4f--r007.svg)。

判读边界：必须有独立反馈、明确单位及可比时钟；电流/回显不能充当转速、推力或停稳。

证据入口：[原样数据](assets/AE-S1-02-F01--f98fe5334e4f--r007.png) · [元数据](data/AE-S1-02-F01--f98fe5334e4f--r007.json) · [全部指标](data/metrics--f98fe5334e4f--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145253123378Z__f98fe5334e4f/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 显式CSV映射

保留原生单位/方向/clock与缺测。

### AE-S1-04-F01 单执行器电压、电流与负载事件

**R-063 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`AE-S1-04__20261024T122738156256Z__0f06a90c5c33`。

![AE-S1-04-F01 单执行器电压、电流与负载事件](assets/AE-S1-04-F01--cc6ca1c0d9a3--r003.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--cc6ca1c0d9a3--r001.json)；

[原SVG](assets/AE-S1-04-F01--cc6ca1c0d9a3--r003.svg)。

判读边界：核测点、方向、带宽、采样窗口和温度传感器；无评审阈值不判设备安全。

证据入口：[原样数据](assets/AE-S1-04-F01--cc6ca1c0d9a3--r003.png) · [元数据](data/AE-S1-04-F01--cc6ca1c0d9a3--r003.json) · [全部指标](data/metrics--cc6ca1c0d9a3--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 空间参考缺失

参考缺失不隐藏可用导航；误差不可评价。

### AE-S4-03-F01 外部参考与内部航迹叠加

**R-064 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`spatial_no_reference`。

![AE-S4-03-F01 外部参考与内部航迹叠加](assets/AE-S4-03-F01--fe5fc27e1c9e--r003.png){width=5.47in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--fe5fc27e1c9e--r003.json)；

[原PDF](assets/AE-S4-03-F01--fe5fc27e1c9e--r003.pdf)。

判读边界：禁止用被评导航来校正参考或拟合评价段对齐；真实独立装置、外参、时钟和基准仍待核。

证据入口：[原样数据](assets/AE-S4-03-F01--fe5fc27e1c9e--r003.png) · [元数据](data/AE-S4-03-F01--fe5fc27e1c9e--r003.json) · [全部指标](data/metrics--fe5fc27e1c9e--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064425221547Z__fe5fc27e1c9e/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 近竖直姿态

位置/SO(3)可合格而yaw不可评价。

### AE-S4-03-F01 外部参考与内部航迹叠加

**R-065 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`spatial_vertical`。

![AE-S4-03-F01 外部参考与内部航迹叠加](assets/AE-S4-03-F01--74978acfba2c--r003.png){width=5.47in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--74978acfba2c--r003.json)；

[原PDF](assets/AE-S4-03-F01--74978acfba2c--r003.pdf)。

判读边界：禁止用被评导航来校正参考或拟合评价段对齐；真实独立装置、外参、时钟和基准仍待核。

证据入口：[原样数据](assets/AE-S4-03-F01--74978acfba2c--r003.png) · [元数据](data/AE-S4-03-F01--74978acfba2c--r003.json) · [全部指标](data/metrics--74978acfba2c--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070358475354Z__74978acfba2c/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 导航位置缺失

位置/姿态/航向独立资格与完整分母。

### AE-S4-03-F01 外部参考与内部航迹叠加

**R-066 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`spatial_missing_nav_position`。

![AE-S4-03-F01 外部参考与内部航迹叠加](assets/AE-S4-03-F01--bca9938097fe--r003.png){width=5.47in}

图绑定派生：`r003`；当前派生：`r003`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--bca9938097fe--r003.json)；

[原PDF](assets/AE-S4-03-F01--bca9938097fe--r003.pdf)。

判读边界：禁止用被评导航来校正参考或拟合评价段对齐；真实独立装置、外参、时钟和基准仍待核。

证据入口：[原样数据](assets/AE-S4-03-F01--bca9938097fe--r003.png) · [元数据](data/AE-S4-03-F01--bca9938097fe--r003.json) · [全部指标](data/metrics--bca9938097fe--r003.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070135415700Z__bca9938097fe/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 路线分支歧义

不以最近距离擅选分支或隐藏失败。

### AE-S5-01-F01 计划路线、执行航迹和阶段切换

**R-067 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`polyline_ambiguous_window`。

![AE-S5-01-F01 计划路线、执行航迹和阶段切换](assets/AE-S5-01-F01--7ec1805d1353--r001.png){width=5.26in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--7ec1805d1353--r001.json)；

[原PDF](assets/AE-S5-01-F01--7ec1805d1353--r001.pdf)。

判读边界：这是路线日志评估，不执行制导或控制；真实导航与计划身份、源钟和锚须补采。

证据入口：[原样数据](assets/AE-S5-01-F01--7ec1805d1353--r001.png) · [元数据](data/AE-S5-01-F01--7ec1805d1353--r001.json) · [全部指标](data/metrics--7ec1805d1353--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143147776288Z__7ec1805d1353/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 路线提前中止

中止后的计划点仍在任务分母。

### AE-S5-01-F01 计划路线、执行航迹和阶段切换

**R-068 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`polyline_early_abort`。

![AE-S5-01-F01 计划路线、执行航迹和阶段切换](assets/AE-S5-01-F01--515754bbe763--r001.png){width=5.26in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：600。

图所绑定的[指标与分母](data/metrics--515754bbe763--r001.json)；

[原PDF](assets/AE-S5-01-F01--515754bbe763--r001.pdf)。

判读边界：这是路线日志评估，不执行制导或控制；真实导航与计划身份、源钟和锚须补采。

证据入口：[原样数据](assets/AE-S5-01-F01--515754bbe763--r001.png) · [元数据](data/AE-S5-01-F01--515754bbe763--r001.json) · [全部指标](data/metrics--515754bbe763--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143832908877Z__515754bbe763/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## NPZ未知尺度

有原电压不等于已标定磁场。

### AE-S6-01-F01 原始磁信号与受控几何记录

**R-069 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`npz_unknown_scale`。

![AE-S6-01-F01 原始磁信号与受控几何记录](assets/AE-S6-01-F01--30206b2cd6b3--r003.png){width=5.45in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--30206b2cd6b3--r001.json)；

[原SVG](assets/AE-S6-01-F01--30206b2cd6b3--r003.svg)。

判读边界：模长残差低不保证矢量方向正确；没有原计数/源钟不逆造，没有实际频响/尺度不启用设备标定。

证据入口：[原样数据](assets/AE-S6-01-F01--30206b2cd6b3--r003.png) · [元数据](data/AE-S6-01-F01--30206b2cd6b3--r003.json) · [全部指标](data/metrics--30206b2cd6b3--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073243952121Z__30206b2cd6b3/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 标定反号反例

低模长残差不代表矢量方向正确。

### AE-S6-01-F01 原始磁信号与受控几何记录

**R-070 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`axis_reversed`。

![AE-S6-01-F01 原始磁信号与受控几何记录](assets/AE-S6-01-F01--9ac1639f5030--r003.png){width=5.45in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--9ac1639f5030--r001.json)；

[原SVG](assets/AE-S6-01-F01--9ac1639f5030--r003.svg)。

判读边界：模长残差低不保证矢量方向正确；没有原计数/源钟不逆造，没有实际频响/尺度不启用设备标定。

证据入口：[原样数据](assets/AE-S6-01-F01--9ac1639f5030--r003.png) · [元数据](data/AE-S6-01-F01--9ac1639f5030--r003.json) · [全部指标](data/metrics--9ac1639f5030--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061451251514Z__9ac1639f5030/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 假峰负结果

几何资格不等于命名目标身份。

### AE-S6-04-F01 源/质量变化与任务、动作时间线

**R-071 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`false_peak`。

![AE-S6-04-F01 源/质量变化与任务、动作时间线](assets/AE-S6-04-F01--90bc2651523e--r002.png){width=4.76in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--90bc2651523e--r001.json)；

[原SVG](assets/AE-S6-04-F01--90bc2651523e--r002.svg)。

判读边界：缓存几何资格不等于命名目标身份或执行许可；标签未知时撤回错误率，物理恢复始终为空。

证据入口：[原样数据](assets/AE-S6-04-F01--90bc2651523e--r002.png) · [元数据](data/AE-S6-04-F01--90bc2651523e--r002.json) · [全部指标](data/metrics--90bc2651523e--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154539774501Z__90bc2651523e/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## 已有方法原生拒绝

拒绝与未配对TEST不从总分母删除。

### AE-S6-06-F01 已有方法与安全基线的配对结果

**R-072 / 补充反例/适配样例**。来源：SYNTHETIC；分析：PASS。

场景：`partial_native_failure`。

![AE-S6-06-F01 已有方法与安全基线的配对结果](assets/AE-S6-06-F01--2200978348c7--r001.png){width=6.80in}

图绑定派生：`r001`；当前派生：`r001`。两者不同时不能自动视为同版。原导出DPI：UNRECORDED。

图所绑定的[指标与分母](data/metrics--2200978348c7--r001.json)；

[原SVG](assets/AE-S6-06-F01--2200978348c7--r001.svg)。

判读边界：合成生成参数不是实物真值；原生范围/形状资格不为比较而放宽，真实收益和原生时序未测。

证据入口：[原样数据](assets/AE-S6-06-F01--2200978348c7--r001.png) · [元数据](data/AE-S6-06-F01--2200978348c7--r001.json) · [全部指标](data/metrics--2200978348c7--r001.json) · [原始run身份](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092326364813Z__2200978348c7/manifest.initial.yaml)。

初筛结论：可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。 内容、版面和论文用途仍待人工确认。

人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。

<!-- review-page -->

## G003源时间补充：g003-all-conditions

SUP-G003-01；15条件、选定原方法体与内存替身。不是新的预登记F，不构成ROS/DDS或实物验收。

![g003-all-conditions](assets/g003-all-conditions--ec929d743ca9--r003.png){width=6.80in}

关注旧消息头、接收新鲜与测量重打消息头的差异；纯guard许可不等于下游命令有效，零选择不等于物理停稳。G003仍OPEN。

[冻结图元数据](data/g003-all-conditions--ec929d743ca9--r003.json) · [原矢量PDF，适合放大](assets/g003-all-conditions--ec929d743ca9--r003.pdf) · [原审计范围](../../artifacts/auv-evidence/freshness_chain/scope__20261108T131716749378Z__ec929d743ca9/scope.json) · [完整方法边界](../../tools/auv_evidence/FRESHNESS_CHAIN.md)。

<!-- review-page -->

## G003源时间补充：g003-header-versus-receipt

SUP-G003-02；15条件、选定原方法体与内存替身。不是新的预登记F，不构成ROS/DDS或实物验收。

![g003-header-versus-receipt](assets/g003-header-versus-receipt--ec929d743ca9--r003.png){width=5.88in}

关注旧消息头、接收新鲜与测量重打消息头的差异；纯guard许可不等于下游命令有效，零选择不等于物理停稳。G003仍OPEN。

[冻结图元数据](data/g003-header-versus-receipt--ec929d743ca9--r003.json) · [原矢量PDF，适合放大](assets/g003-header-versus-receipt--ec929d743ca9--r003.pdf) · [原审计范围](../../artifacts/auv-evidence/freshness_chain/scope__20261108T131716749378Z__ec929d743ca9/scope.json) · [完整方法边界](../../tools/auv_evidence/FRESHNESS_CHAIN.md)。

<!-- review-page -->

# 全部run与相关产物索引

共185个文件run、521份有PNG的图revision、118份表revision。完整版本含历史/失败/部分结果；它们仍保留，不因本次选择而被删除或升格。场景名在下表只作短名，完整值及路径见CSV。

[所有图版本](inventory/figures_all_revisions.csv) · [所有表版本](inventory/tables_all_revisions.csv) · [最新raw/分析/报告文件](inventory/products_latest.csv) · [run完整身份](inventory/runs.csv) · [所选复制项及SHA](BUILD_MANIFEST.json)。

| 实验 | 场景短名 | 来源 | 采集/分析 | 原件与产物 |
|---|---|---|---|---|
| AE-S3-05 | host_ measured | 本机测量 | COMPLETE / PASS | [8f3d64e88fc0](../../artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/host_measurements/AE-S3-05__20261024T162446688467Z__8f3d64e88fc0/reports/r003/paper.md) |
| AE-S0-02 | 20260917_ 171838 | 仿真/模型 | COMPLETE / PARTIAL | [6cb6fdee1905](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082053786820Z__6cb6fdee1905/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082053786820Z__6cb6fdee1905/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082053786820Z__6cb6fdee1905/reports/r004/paper.md) |
| AE-S0-02 | 20260917_ 171838 | 仿真/模型 | COMPLETE / PARTIAL | [ad5a074084e6](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082117280472Z__ad5a074084e6/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082117280472Z__ad5a074084e6/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082117280472Z__ad5a074084e6/reports/r004/paper.md) |
| AE-S0-02 | 20260917_ 172857 | 仿真/模型 | COMPLETE / PARTIAL | [3ad6cb4347ef](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082142534593Z__3ad6cb4347ef/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082142534593Z__3ad6cb4347ef/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/simulation/AE-S0-02__20261024T082142534593Z__3ad6cb4347ef/reports/r004/paper.md) |
| AE-S3-02 | 20260917_ 172857 | 仿真/模型 | COMPLETE / PARTIAL | [40cf423480ee](../../artifacts/auv-evidence/simulation/AE-S3-02__20261024T082157502622Z__40cf423480ee/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/simulation/AE-S3-02__20261024T082157502622Z__40cf423480ee/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/simulation/AE-S3-02__20261024T082157502622Z__40cf423480ee/reports/r002/paper.md) |
| AE-S5-02 | existing_ tangent_ vs_ l… | 仿真/模型 | COMPLETE / PASS | [b557911af30f](../../artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/simulation/AE-S5-02__20261030T045509994861Z__b557911af30f/reports/r002/paper.md) |
| AE-S0-01 | default | 合成 | COMPLETE / PASS | [246c92e45214](../../artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/derived/r005/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-01__20261024T073304175868Z__246c92e45214/reports/r006/paper.md) |
| AE-S0-02 | default | 合成 | COMPLETE / PASS | [8c74a03f3d02](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261024T073307494804Z__8c74a03f3d02/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261024T073307494804Z__8c74a03f3d02/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261024T073307494804Z__8c74a03f3d02/reports/r005/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [ecc007bf1673](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105551546566Z__ecc007bf1673/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105551546566Z__ecc007bf1673/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105551546566Z__ecc007bf1673/reports/r003/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [d09a43fff768](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105649034925Z__d09a43fff768/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105649034925Z__d09a43fff768/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105649034925Z__d09a43fff768/reports/r003/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [c4c0178de0d9](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105745622721Z__c4c0178de0d9/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105745622721Z__c4c0178de0d9/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105745622721Z__c4c0178de0d9/reports/r003/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PASS | [09db18f2d69f](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105843327016Z__09db18f2d69f/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105843327016Z__09db18f2d69f/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105843327016Z__09db18f2d69f/reports/r005/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [d4e7973dfcd7](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105940707302Z__d4e7973dfcd7/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105940707302Z__d4e7973dfcd7/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T105940707302Z__d4e7973dfcd7/reports/r004/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [00c8b9639ddf](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110037565932Z__00c8b9639ddf/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110037565932Z__00c8b9639ddf/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110037565932Z__00c8b9639ddf/reports/r004/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [68816ecb159e](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110135710358Z__68816ecb159e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110135710358Z__68816ecb159e/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110135710358Z__68816ecb159e/reports/r004/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [9cf1546e5105](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110234070025Z__9cf1546e5105/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110234070025Z__9cf1546e5105/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110234070025Z__9cf1546e5105/reports/r003/paper.md) |
| AE-S0-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [b3d6100e10dc](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110319955421Z__b3d6100e10dc/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110319955421Z__b3d6100e10dc/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-02__20261105T110319955421Z__b3d6100e10dc/reports/r004/paper.md) |
| AE-S0-03 | default | 合成 | COMPLETE / PASS | [20d51e44926f](../../artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/derived/r005/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-03__20261024T073313484528Z__20d51e44926f/reports/r006/paper.md) |
| AE-S0-04 | default | 合成 | COMPLETE / PASS | [7c783a3b1089](../../artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/derived/r005/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S0-04__20261024T073320524245Z__7c783a3b1089/reports/r005/paper.md) |
| AE-S1-01 | default | 合成 | COMPLETE / PASS | [c25a980809c1](../../artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-01__20261024T073326180529Z__c25a980809c1/reports/r005/paper.md) |
| AE-S1-02 | no_ feedback | 合成 | COMPLETE / PASS | [f98fe5334e4f](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145253123378Z__f98fe5334e4f/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145253123378Z__f98fe5334e4f/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145253123378Z__f98fe5334e4f/reports/r004/paper.md) |
| AE-S1-02 | current_ only | 合成 | COMPLETE / PASS | [b67589b343a0](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145315668469Z__b67589b343a0/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145315668469Z__b67589b343a0/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145315668469Z__b67589b343a0/reports/r004/paper.md) |
| AE-S1-02 | no_ plateau | 合成 | COMPLETE / PASS | [32b7665f69bf](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145338690125Z__32b7665f69bf/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145338690125Z__32b7665f69bf/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145338690125Z__32b7665f69bf/reports/r004/paper.md) |
| AE-S1-02 | clock_ unverified | 合成 | COMPLETE / PASS | [7edfed928100](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145401904038Z__7edfed928100/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145401904038Z__7edfed928100/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145401904038Z__7edfed928100/reports/r004/paper.md) |
| AE-S1-02 | missing_ trial | 合成 | COMPLETE / PASS | [2a949bb9a7d9](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145423814917Z__2a949bb9a7d9/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145423814917Z__2a949bb9a7d9/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145423814917Z__2a949bb9a7d9/reports/r004/paper.md) |
| AE-S1-02 | default | 合成 | COMPLETE / PASS | [5246580c02c5](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/derived/r005/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-02__20261024T145446166151Z__5246580c02c5/reports/r005/paper.md) |
| AE-S1-03 | default | 合成 | COMPLETE / PASS | [6c9ecee85dc1](../../artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-03__20261024T073331880617Z__6c9ecee85dc1/reports/r004/paper.md) |
| AE-S1-04 | default | 合成 | COMPLETE / PASS | [0f06a90c5c33](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122738156256Z__0f06a90c5c33/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122738156256Z__0f06a90c5c33/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122738156256Z__0f06a90c5c33/reports/r004/paper.md) |
| AE-S1-04 | missing_ temperature | 合成 | COMPLETE / PASS | [738355bb0990](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122854009140Z__738355bb0990/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122854009140Z__738355bb0990/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122854009140Z__738355bb0990/reports/r005/paper.md) |
| AE-S1-04 | reverse_ current | 合成 | COMPLETE / PASS | [5f794b256d4d](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122950493840Z__5f794b256d4d/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122950493840Z__5f794b256d4d/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T122950493840Z__5f794b256d4d/reports/r004/paper.md) |
| AE-S1-04 | sparse_ sampling | 合成 | COMPLETE / PASS | [7dbb4ff8783c](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123046127618Z__7dbb4ff8783c/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123046127618Z__7dbb4ff8783c/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123046127618Z__7dbb4ff8783c/reports/r004/paper.md) |
| AE-S1-04 | unknown_ current_ sign | 合成 | COMPLETE / PASS | [906bc38d74b2](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123141995325Z__906bc38d74b2/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123141995325Z__906bc38d74b2/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123141995325Z__906bc38d74b2/reports/r004/paper.md) |
| AE-S1-04 | missing_ baseline | 合成 | COMPLETE / PASS | [c9ef5ad5924e](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123238636109Z__c9ef5ad5924e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123238636109Z__c9ef5ad5924e/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T123238636109Z__c9ef5ad5924e/reports/r004/paper.md) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | COMPLETE / FAIL | [bff6910ebec2](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142425432800Z__bff6910ebec2/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142425432800Z__bff6910ebec2/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142425432800Z__bff6910ebec2/reports/r001/paper.md) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | COMPLETE / FAIL | [94fc38b5a75c](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142432867772Z__94fc38b5a75c/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142432867772Z__94fc38b5a75c/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142432867772Z__94fc38b5a75c/reports/r001/paper.md) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | ABORTED / NOT_RUN | [bfb840b86873](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142440390771Z__bfb840b86873/manifest.initial.yaml) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | COMPLETE / PASS | [5af47aa80fcd](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142442643523Z__5af47aa80fcd/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142442643523Z__5af47aa80fcd/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142442643523Z__5af47aa80fcd/reports/r001/paper.md) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | COMPLETE / PASS | [952c04b66a16](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142454705148Z__952c04b66a16/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142454705148Z__952c04b66a16/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142454705148Z__952c04b66a16/reports/r001/paper.md) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | COMPLETE / FAIL | [f31454581255](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142627631613Z__f31454581255/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142627631613Z__f31454581255/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142627631613Z__f31454581255/reports/r001/paper.md) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | COMPLETE / FAIL | [c80738d6c397](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142634845574Z__c80738d6c397/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142634845574Z__c80738d6c397/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142634845574Z__c80738d6c397/reports/r001/paper.md) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | ABORTED / NOT_RUN | [b485580149b6](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142642136636Z__b485580149b6/manifest.initial.yaml) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | COMPLETE / PASS | [7b56eddc4e60](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142644211902Z__7b56eddc4e60/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142644211902Z__7b56eddc4e60/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142644211902Z__7b56eddc4e60/reports/r004/paper.md) |
| AE-S1-04 | AE-S1-04_ _ 20261024T12… | 合成 | COMPLETE / PASS | [cc6ca1c0d9a3](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S1-04__20261024T142655521430Z__cc6ca1c0d9a3/reports/r002/paper.md) |
| AE-S2-01 | default | 合成 | COMPLETE / PASS | [95edcd0c4fbd](../../artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S2-01__20261024T073337892442Z__95edcd0c4fbd/reports/r003/paper.md) |
| AE-S2-02 | default | 合成 | COMPLETE / PASS | [bd0d1e1f2c56](../../artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S2-02__20261024T073345388883Z__bd0d1e1f2c56/reports/r004/paper.md) |
| AE-S2-03 | default | 合成 | COMPLETE / PASS | [1741032dcfcb](../../artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S2-03__20261024T074313827489Z__1741032dcfcb/reports/r002/paper.md) |
| AE-S2-04 | default | 合成 | COMPLETE / PASS | [edcae1db746c](../../artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S2-04__20261024T073350671112Z__edcae1db746c/reports/r004/paper.md) |
| AE-S3-01 | default | 合成 | COMPLETE / PASS | [0fc59b1fa354](../../artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-01__20261024T073357474853Z__0fc59b1fa354/reports/r003/paper.md) |
| AE-S3-02 | stale_ then_ recover | 合成 | ABORTED / NOT_RUN | [4484b594fa17](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072132710275Z__4484b594fa17/manifest.initial.yaml) |
| AE-S3-02 | stale_ then_ recover | 合成 | COMPLETE / PASS | [72d9e7bceb91](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072300334030Z__72d9e7bceb91/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072300334030Z__72d9e7bceb91/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072300334030Z__72d9e7bceb91/reports/r001/paper.md) |
| AE-S3-02 | frozen_ source_ live_ pa… | 合成 | COMPLETE / PARTIAL | [98c051b78f11](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072306548967Z__98c051b78f11/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072306548967Z__98c051b78f11/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072306548967Z__98c051b78f11/reports/r001/paper.md) |
| AE-S3-02 | disconnect | 合成 | COMPLETE / PASS | [1d48765866b9](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072312295322Z__1d48765866b9/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072312295322Z__1d48765866b9/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072312295322Z__1d48765866b9/reports/r001/paper.md) |
| AE-S3-02 | reordered_ duplicate | 合成 | COMPLETE / PARTIAL | [608701a61554](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072318026187Z__608701a61554/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072318026187Z__608701a61554/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072318026187Z__608701a61554/reports/r001/paper.md) |
| AE-S3-02 | solver_ timeout | 合成 | COMPLETE / PARTIAL | [a6d06d9c5c58](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072324146024Z__a6d06d9c5c58/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072324146024Z__a6d06d9c5c58/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072324146024Z__a6d06d9c5c58/reports/r001/paper.md) |
| AE-S3-02 | no_ packets | 合成 | COMPLETE / PASS | [e6be161c3c96](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072330098616Z__e6be161c3c96/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072330098616Z__e6be161c3c96/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T072330098616Z__e6be161c3c96/reports/r001/paper.md) |
| AE-S3-02 | stale_ then_ recover | 合成 | COMPLETE / PASS | [c36e5e85b3ae](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073222325197Z__c36e5e85b3ae/reports/r005/paper.md) |
| AE-S3-02 | frozen_ source_ live_ pa… | 合成 | COMPLETE / PARTIAL | [e8ac60d7b39a](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073229639321Z__e8ac60d7b39a/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073229639321Z__e8ac60d7b39a/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073229639321Z__e8ac60d7b39a/reports/r003/paper.md) |
| AE-S3-02 | disconnect | 合成 | COMPLETE / PASS | [06392ab576c0](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073235703425Z__06392ab576c0/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073235703425Z__06392ab576c0/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073235703425Z__06392ab576c0/reports/r003/paper.md) |
| AE-S3-02 | reordered_ duplicate | 合成 | COMPLETE / PARTIAL | [0234c5a0d134](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073242199328Z__0234c5a0d134/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073242199328Z__0234c5a0d134/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073242199328Z__0234c5a0d134/reports/r003/paper.md) |
| AE-S3-02 | solver_ timeout | 合成 | COMPLETE / PARTIAL | [d21242d1a8ed](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073248991831Z__d21242d1a8ed/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073248991831Z__d21242d1a8ed/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073248991831Z__d21242d1a8ed/reports/r003/paper.md) |
| AE-S3-02 | no_ packets | 合成 | COMPLETE / PASS | [bbafc4b8bf68](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073257316855Z__bbafc4b8bf68/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073257316855Z__bbafc4b8bf68/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261024T073257316855Z__bbafc4b8bf68/reports/r003/paper.md) |
| AE-S3-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [9aaa378405c0](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261105T110417633188Z__9aaa378405c0/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261105T110417633188Z__9aaa378405c0/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261105T110417633188Z__9aaa378405c0/reports/r001/paper.md) |
| AE-S3-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PASS | [38e4277a57da](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112714538358Z__38e4277a57da/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112714538358Z__38e4277a57da/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112714538358Z__38e4277a57da/reports/r001/paper.md) |
| AE-S3-02 | SYNTHETIC_ WIRE_ CAPTUR… | 合成 | COMPLETE / PARTIAL | [462c40f0c7cf](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112829968516Z__462c40f0c7cf/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112829968516Z__462c40f0c7cf/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-02__20261108T112829968516Z__462c40f0c7cf/reports/r001/paper.md) |
| AE-S3-03 | default | 合成 | COMPLETE / PASS | [2daea07dab87](../../artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-03__20261024T073405018023Z__2daea07dab87/reports/r003/paper.md) |
| AE-S3-04 | default | 合成 | COMPLETE / PASS | [00f77c79e2b9](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261024T074306289032Z__00f77c79e2b9/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261024T074306289032Z__00f77c79e2b9/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261024T074306289032Z__00f77c79e2b9/reports/r002/paper.md) |
| AE-S3-04 | normal | 合成 | COMPLETE / PARTIAL | [4a76c6411426](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141559279849Z__4a76c6411426/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141559279849Z__4a76c6411426/derived/r005/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141559279849Z__4a76c6411426/reports/r001/paper.md) |
| AE-S3-04 | invalid | 合成 | COMPLETE / PARTIAL | [e8e5fd571068](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141826272938Z__e8e5fd571068/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141826272938Z__e8e5fd571068/derived/r005/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T141826272938Z__e8e5fd571068/reports/r001/paper.md) |
| AE-S3-04 | nonzero | 合成 | PARTIAL / PARTIAL | [8e4657ad358d](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T142054572921Z__8e4657ad358d/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T142054572921Z__8e4657ad358d/derived/r005/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T142054572921Z__8e4657ad358d/reports/r001/paper.md) |
| AE-S3-04 | ignore-term | 合成 | PARTIAL / PARTIAL | [62013f65833f](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T142322067418Z__62013f65833f/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T142322067418Z__62013f65833f/derived/r005/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-04__20261110T142322067418Z__62013f65833f/reports/r001/paper.md) |
| AE-S3-05 | default | 合成 | COMPLETE / PASS | [bd66d51a7dee](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162357082793Z__bd66d51a7dee/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162357082793Z__bd66d51a7dee/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162357082793Z__bd66d51a7dee/reports/r003/paper.md) |
| AE-S3-05 | missing_ arm | 合成 | COMPLETE / PASS | [7d5688fe479e](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162409799191Z__7d5688fe479e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162409799191Z__7d5688fe479e/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162409799191Z__7d5688fe479e/reports/r003/paper.md) |
| AE-S3-05 | record_ loss | 合成 | COMPLETE / PASS | [5fa697a7beef](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162422305593Z__5fa697a7beef/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162422305593Z__5fa697a7beef/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162422305593Z__5fa697a7beef/reports/r003/paper.md) |
| AE-S3-05 | unverified_ observer | 合成 | COMPLETE / PASS | [83c1fe102d06](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162434868284Z__83c1fe102d06/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162434868284Z__83c1fe102d06/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S3-05__20261024T162434868284Z__83c1fe102d06/reports/r003/paper.md) |
| AE-S4-01 | default | 合成 | COMPLETE / PASS | [8b0a4ab8a4f7](../../artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-01__20261024T073411706305Z__8b0a4ab8a4f7/reports/r004/paper.md) |
| AE-S4-02 | default | 合成 | COMPLETE / PASS | [a8b3406b387a](../../artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-02__20261024T073415335711Z__a8b3406b387a/reports/r003/paper.md) |
| AE-S4-03 | no_ reference | 合成 | COMPLETE / PASS | [a5278eeee378](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T033910825621Z__a5278eeee378/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T033910825621Z__a5278eeee378/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T033910825621Z__a5278eeee378/reports/r002/paper.md) |
| AE-S4-03 | reference_ dropout | 合成 | COMPLETE / PASS | [be0ff05c9b89](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034000945743Z__be0ff05c9b89/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034000945743Z__be0ff05c9b89/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034000945743Z__be0ff05c9b89/reports/r002/paper.md) |
| AE-S4-03 | wrong_ lever | 合成 | COMPLETE / PASS | [f85c363cf0f4](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034051278581Z__f85c363cf0f4/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034051278581Z__f85c363cf0f4/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034051278581Z__f85c363cf0f4/reports/r002/paper.md) |
| AE-S4-03 | estimate_ as_ reference | 合成 | COMPLETE / PASS | [c6ac24e0ba63](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034141810163Z__c6ac24e0ba63/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034141810163Z__c6ac24e0ba63/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034141810163Z__c6ac24e0ba63/reports/r002/paper.md) |
| AE-S4-03 | fitted_ alignment | 合成 | COMPLETE / PASS | [bdd578973ec1](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034234383936Z__bdd578973ec1/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034234383936Z__bdd578973ec1/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034234383936Z__bdd578973ec1/reports/r002/paper.md) |
| AE-S4-03 | unverified_ clock | 合成 | COMPLETE / PASS | [1bc889131cbe](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034327052232Z__1bc889131cbe/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034327052232Z__1bc889131cbe/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034327052232Z__1bc889131cbe/reports/r002/paper.md) |
| AE-S4-03 | missing_ navigation | 合成 | COMPLETE / PASS | [5efb9bf0e75a](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034421242043Z__5efb9bf0e75a/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034421242043Z__5efb9bf0e75a/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034421242043Z__5efb9bf0e75a/reports/r002/paper.md) |
| AE-S4-03 | default | 合成 | COMPLETE / PASS | [21fff146925b](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034515210325Z__21fff146925b/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034515210325Z__21fff146925b/derived/r004/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261030T034515210325Z__21fff146925b/reports/r002/paper.md) |
| AE-S4-03 | spatial_ no_ reference | 合成 | COMPLETE / PASS | [67a5302be84e](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T061555981723Z__67a5302be84e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T061555981723Z__67a5302be84e/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T061555981723Z__67a5302be84e/reports/r001/paper.md) |
| AE-S4-03 | spatial_ dropout | 合成 | COMPLETE / PASS | [c15c723adb14](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T061803907411Z__c15c723adb14/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T061803907411Z__c15c723adb14/derived/r002/analysis_manifest.json) |
| AE-S4-03 | spatial_ no_ reference | 合成 | COMPLETE / PASS | [fe5fc27e1c9e](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064425221547Z__fe5fc27e1c9e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064425221547Z__fe5fc27e1c9e/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064425221547Z__fe5fc27e1c9e/reports/r002/paper.md) |
| AE-S4-03 | spatial_ dropout | 合成 | COMPLETE / PASS | [5e5ff5f88402](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064628198811Z__5e5ff5f88402/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064628198811Z__5e5ff5f88402/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064628198811Z__5e5ff5f88402/reports/r002/paper.md) |
| AE-S4-03 | spatial_ wrong_ lever | 合成 | COMPLETE / PASS | [a1f6b07d5ea2](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064831319737Z__a1f6b07d5ea2/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064831319737Z__a1f6b07d5ea2/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T064831319737Z__a1f6b07d5ea2/reports/r002/paper.md) |
| AE-S4-03 | spatial_ estimate_ as_ r… | 合成 | COMPLETE / PASS | [c5599896a431](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065037677392Z__c5599896a431/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065037677392Z__c5599896a431/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065037677392Z__c5599896a431/reports/r002/paper.md) |
| AE-S4-03 | spatial_ fitted_ alignm… | 合成 | COMPLETE / PASS | [9965d5e7544e](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065245175451Z__9965d5e7544e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065245175451Z__9965d5e7544e/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065245175451Z__9965d5e7544e/reports/r002/paper.md) |
| AE-S4-03 | spatial_ unverified_ cl… | 合成 | COMPLETE / PASS | [21cfee4cda24](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065453453078Z__21cfee4cda24/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065453453078Z__21cfee4cda24/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065453453078Z__21cfee4cda24/reports/r002/paper.md) |
| AE-S4-03 | spatial_ missing_ navig… | 合成 | COMPLETE / PASS | [3a82ff4041a3](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065709356162Z__3a82ff4041a3/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065709356162Z__3a82ff4041a3/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065709356162Z__3a82ff4041a3/reports/r002/paper.md) |
| AE-S4-03 | spatial_ missing_ nav_ a… | 合成 | COMPLETE / PASS | [220d9ea5eedb](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065921607842Z__220d9ea5eedb/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065921607842Z__220d9ea5eedb/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T065921607842Z__220d9ea5eedb/reports/r002/paper.md) |
| AE-S4-03 | spatial_ missing_ nav_ p… | 合成 | COMPLETE / PASS | [bca9938097fe](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070135415700Z__bca9938097fe/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070135415700Z__bca9938097fe/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070135415700Z__bca9938097fe/reports/r002/paper.md) |
| AE-S4-03 | spatial_ vertical | 合成 | COMPLETE / PASS | [74978acfba2c](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070358475354Z__74978acfba2c/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070358475354Z__74978acfba2c/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070358475354Z__74978acfba2c/reports/r002/paper.md) |
| AE-S4-03 | spatial_ bad_ rotation | 合成 | COMPLETE / PASS | [e23f2cf7ba3b](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070626191215Z__e23f2cf7ba3b/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070626191215Z__e23f2cf7ba3b/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070626191215Z__e23f2cf7ba3b/reports/r002/paper.md) |
| AE-S4-03 | spatial_ bad_ covariance | 合成 | COMPLETE / PASS | [9da3cb452aef](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070840912532Z__9da3cb452aef/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070840912532Z__9da3cb452aef/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T070840912532Z__9da3cb452aef/reports/r002/paper.md) |
| AE-S4-03 | spatial_ outside_ clock… | 合成 | COMPLETE / PASS | [c6c8e82024cc](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071110087301Z__c6c8e82024cc/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071110087301Z__c6c8e82024cc/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071110087301Z__c6c8e82024cc/reports/r002/paper.md) |
| AE-S4-03 | spatial_ default | 合成 | COMPLETE / PASS | [957409000ecf](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-03__20261111T071336937013Z__957409000ecf/reports/r002/paper.md) |
| AE-S4-04 | default | 合成 | COMPLETE / PASS | [4e0c5b016ff0](../../artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S4-04__20261024T073421963827Z__4e0c5b016ff0/reports/r003/paper.md) |
| AE-S5-01 | default | 合成 | COMPLETE / PASS | [7a3fafa44820](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261024T073429893883Z__7a3fafa44820/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261024T073429893883Z__7a3fafa44820/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261024T073429893883Z__7a3fafa44820/reports/r003/paper.md) |
| AE-S5-01 | polyline_ near_ parallel | 合成 | COMPLETE / PASS | [35ff5c1088de](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T140136667016Z__35ff5c1088de/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T140136667016Z__35ff5c1088de/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T140136667016Z__35ff5c1088de/reports/r002/paper.md) |
| AE-S5-01 | polyline_ turns | 合成 | COMPLETE / PASS | [b320d940c8a4](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141356674832Z__b320d940c8a4/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141356674832Z__b320d940c8a4/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141356674832Z__b320d940c8a4/reports/r001/paper.md) |
| AE-S5-01 | polyline_ crossing | 合成 | COMPLETE / PASS | [bc142b9a92eb](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141613387011Z__bc142b9a92eb/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141613387011Z__bc142b9a92eb/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141613387011Z__bc142b9a92eb/reports/r001/paper.md) |
| AE-S5-01 | polyline_ revisit | 合成 | COMPLETE / PASS | [4c093bfcc6b8](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141827816185Z__4c093bfcc6b8/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141827816185Z__4c093bfcc6b8/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T141827816185Z__4c093bfcc6b8/reports/r001/paper.md) |
| AE-S5-01 | polyline_ missing_ point | 合成 | COMPLETE / PASS | [5f8bc09f2e6c](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142240066063Z__5f8bc09f2e6c/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142240066063Z__5f8bc09f2e6c/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142240066063Z__5f8bc09f2e6c/reports/r001/paper.md) |
| AE-S5-01 | polyline_ gap | 合成 | COMPLETE / PASS | [3cd711f69e9e](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142456089142Z__3cd711f69e9e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142456089142Z__3cd711f69e9e/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142456089142Z__3cd711f69e9e/reports/r001/paper.md) |
| AE-S5-01 | polyline_ reanchor | 合成 | COMPLETE / PASS | [c9c02c1c05cd](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142716371157Z__c9c02c1c05cd/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142716371157Z__c9c02c1c05cd/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142716371157Z__c9c02c1c05cd/reports/r001/paper.md) |
| AE-S5-01 | polyline_ unknown_ anch… | 合成 | COMPLETE / PASS | [a7ac7fd95f02](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142934255205Z__a7ac7fd95f02/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142934255205Z__a7ac7fd95f02/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T142934255205Z__a7ac7fd95f02/reports/r002/paper.md) |
| AE-S5-01 | polyline_ ambiguous_ wi… | 合成 | COMPLETE / PASS | [7ec1805d1353](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143147776288Z__7ec1805d1353/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143147776288Z__7ec1805d1353/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143147776288Z__7ec1805d1353/reports/r001/paper.md) |
| AE-S5-01 | polyline_ invalid_ navi… | 合成 | COMPLETE / PASS | [9e1706908a5d](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143356846983Z__9e1706908a5d/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143356846983Z__9e1706908a5d/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143356846983Z__9e1706908a5d/reports/r001/paper.md) |
| AE-S5-01 | polyline_ manual_ inter… | 合成 | COMPLETE / PASS | [d37f8ef19cd3](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143609683735Z__d37f8ef19cd3/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143609683735Z__d37f8ef19cd3/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143609683735Z__d37f8ef19cd3/reports/r001/paper.md) |
| AE-S5-01 | polyline_ early_ abort | 合成 | COMPLETE / PASS | [515754bbe763](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143832908877Z__515754bbe763/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143832908877Z__515754bbe763/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T143832908877Z__515754bbe763/reports/r001/paper.md) |
| AE-S5-01 | polyline_ teleport | 合成 | COMPLETE / PASS | [a9a2ebd83649](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144053193333Z__a9a2ebd83649/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144053193333Z__a9a2ebd83649/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144053193333Z__a9a2ebd83649/reports/r001/paper.md) |
| AE-S5-01 | polyline_ backtrack | 合成 | COMPLETE / PASS | [305a5ebdedea](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144334406512Z__305a5ebdedea/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144334406512Z__305a5ebdedea/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144334406512Z__305a5ebdedea/reports/r001/paper.md) |
| AE-S5-01 | polyline_ unknown_ clock | 合成 | COMPLETE / PASS | [02fdf38a755f](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144615643251Z__02fdf38a755f/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144615643251Z__02fdf38a755f/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144615643251Z__02fdf38a755f/reports/r002/paper.md) |
| AE-S5-01 | polyline_ bad_ units | 合成 | COMPLETE / FAIL | [57e25b064be0](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144848524221Z__57e25b064be0/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144848524221Z__57e25b064be0/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T144848524221Z__57e25b064be0/reports/r001/paper.md) |
| AE-S5-01 | polyline_ bad_ geometry | 合成 | COMPLETE / FAIL | [2d5bf419e0fa](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145018719139Z__2d5bf419e0fa/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145018719139Z__2d5bf419e0fa/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145018719139Z__2d5bf419e0fa/reports/r001/paper.md) |
| AE-S5-01 | polyline_ bad_ source_ v… | 合成 | COMPLETE / FAIL | [f387651e4c45](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145152248668Z__f387651e4c45/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145152248668Z__f387651e4c45/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-01__20261108T145152248668Z__f387651e4c45/reports/r001/paper.md) |
| AE-S5-02 | config_ mismatch | 合成 | COMPLETE / PASS | [dc3b29527ada](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044547024429Z__dc3b29527ada/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044547024429Z__dc3b29527ada/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044547024429Z__dc3b29527ada/reports/r002/paper.md) |
| AE-S5-02 | manual_ baseline | 合成 | COMPLETE / PASS | [31911ded1be7](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044701358210Z__31911ded1be7/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044701358210Z__31911ded1be7/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044701358210Z__31911ded1be7/reports/r002/paper.md) |
| AE-S5-02 | missing_ failed_ run | 合成 | COMPLETE / PASS | [40ebbfa8ae1c](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044817550020Z__40ebbfa8ae1c/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044817550020Z__40ebbfa8ae1c/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044817550020Z__40ebbfa8ae1c/reports/r002/paper.md) |
| AE-S5-02 | unsafe_ baseline | 合成 | COMPLETE / PASS | [4db74f63dafa](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044929387158Z__4db74f63dafa/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044929387158Z__4db74f63dafa/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T044929387158Z__4db74f63dafa/reports/r002/paper.md) |
| AE-S5-02 | intervened_ run | 合成 | COMPLETE / PASS | [236a9b55476d](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045042320053Z__236a9b55476d/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045042320053Z__236a9b55476d/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045042320053Z__236a9b55476d/reports/r002/paper.md) |
| AE-S5-02 | duplicate_ copy | 合成 | COMPLETE / PASS | [cff52f5b3bc3](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045152440388Z__cff52f5b3bc3/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045152440388Z__cff52f5b3bc3/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045152440388Z__cff52f5b3bc3/reports/r002/paper.md) |
| AE-S5-02 | conflicting_ duplicate | 合成 | COMPLETE / FAIL | [1b5667f451e4](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045258412353Z__1b5667f451e4/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045258412353Z__1b5667f451e4/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045258412353Z__1b5667f451e4/reports/r002/paper.md) |
| AE-S5-02 | default | 合成 | COMPLETE / PASS | [14e8a8e59c19](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045355434163Z__14e8a8e59c19/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045355434163Z__14e8a8e59c19/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-02__20261030T045355434163Z__14e8a8e59c19/reports/r002/paper.md) |
| AE-S5-03 | default | 合成 | COMPLETE / PASS | [560cf42c1504](../../artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-03__20261024T073436729441Z__560cf42c1504/reports/r004/paper.md) |
| AE-S5-04 | default | 合成 | COMPLETE / PASS | [37369a850e3b](../../artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S5-04__20261024T073443972355Z__37369a850e3b/reports/r004/paper.md) |
| AE-S6-01 | unknown_ scale | 合成 | COMPLETE / PASS | [d6b5a747e6e0](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061340919389Z__d6b5a747e6e0/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061340919389Z__d6b5a747e6e0/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061340919389Z__d6b5a747e6e0/reports/r002/paper.md) |
| AE-S6-01 | axis_ reversed | 合成 | COMPLETE / PASS | [9ac1639f5030](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061451251514Z__9ac1639f5030/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061451251514Z__9ac1639f5030/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061451251514Z__9ac1639f5030/reports/r002/paper.md) |
| AE-S6-01 | wrong_ version | 合成 | COMPLETE / PASS | [0c33f663a960](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061557767957Z__0c33f663a960/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061557767957Z__0c33f663a960/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061557767957Z__0c33f663a960/reports/r002/paper.md) |
| AE-S6-01 | point_ random_ split | 合成 | COMPLETE / FAIL | [5a6db973a638](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061705553847Z__5a6db973a638/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061705553847Z__5a6db973a638/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061705553847Z__5a6db973a638/reports/r002/paper.md) |
| AE-S6-01 | session_ alias | 合成 | COMPLETE / FAIL | [c2ad055071cf](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061749828374Z__c2ad055071cf/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061749828374Z__c2ad055071cf/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061749828374Z__c2ad055071cf/reports/r002/paper.md) |
| AE-S6-01 | missing_ holdout | 合成 | COMPLETE / PASS | [0c093b36a371](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061832457916Z__0c093b36a371/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061832457916Z__0c093b36a371/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061832457916Z__0c093b36a371/reports/r002/paper.md) |
| AE-S6-01 | saturated_ samples | 合成 | COMPLETE / PASS | [e99424b8b3c5](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061940361448Z__e99424b8b3c5/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061940361448Z__e99424b8b3c5/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T061940361448Z__e99424b8b3c5/reports/r002/paper.md) |
| AE-S6-01 | no_ reference | 合成 | COMPLETE / PASS | [7bf07b384fff](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062051226100Z__7bf07b384fff/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062051226100Z__7bf07b384fff/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062051226100Z__7bf07b384fff/reports/r002/paper.md) |
| AE-S6-01 | default | 合成 | COMPLETE / PASS | [98febabf1309](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T062205206807Z__98febabf1309/reports/r002/paper.md) |
| AE-S6-01 | npz_ extended | 合成 | COMPLETE / PASS | [9efe1c17b0af](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T071538506970Z__9efe1c17b0af/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T071538506970Z__9efe1c17b0af/derived/r001/analysis_manifest.json) |
| AE-S6-01 | npz_ recorder | 合成 | COMPLETE / PASS | [f7409fd0813a](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073027463250Z__f7409fd0813a/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073027463250Z__f7409fd0813a/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073027463250Z__f7409fd0813a/reports/r002/paper.md) |
| AE-S6-01 | npz_ storage | 合成 | COMPLETE / PASS | [aeafd8e6f81b](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073136571843Z__aeafd8e6f81b/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073136571843Z__aeafd8e6f81b/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073136571843Z__aeafd8e6f81b/reports/r002/paper.md) |
| AE-S6-01 | npz_ unknown_ scale | 合成 | COMPLETE / PASS | [30206b2cd6b3](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073243952121Z__30206b2cd6b3/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073243952121Z__30206b2cd6b3/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073243952121Z__30206b2cd6b3/reports/r002/paper.md) |
| AE-S6-01 | npz_ clock_ mismatch | 合成 | COMPLETE / PASS | [feb788dc90bf](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073352502720Z__feb788dc90bf/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073352502720Z__feb788dc90bf/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073352502720Z__feb788dc90bf/reports/r002/paper.md) |
| AE-S6-01 | npz_ no_ reference | 合成 | COMPLETE / PASS | [cbb6a6eaf3b5](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073501495670Z__cbb6a6eaf3b5/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073501495670Z__cbb6a6eaf3b5/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073501495670Z__cbb6a6eaf3b5/reports/r002/paper.md) |
| AE-S6-01 | npz_ missing_ acquisiti… | 合成 | COMPLETE / PASS | [1acdc291055b](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073612489176Z__1acdc291055b/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073612489176Z__1acdc291055b/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073612489176Z__1acdc291055b/reports/r002/paper.md) |
| AE-S6-01 | npz_ nonfinite_ voltage | 合成 | COMPLETE / FAIL | [cfad17146d54](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073724795972Z__cfad17146d54/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073724795972Z__cfad17146d54/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T073724795972Z__cfad17146d54/reports/r002/paper.md) |
| AE-S6-01 | npz_ extended | 合成 | COMPLETE / PASS | [9c81aa24d25e](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T075304133501Z__9c81aa24d25e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T075304133501Z__9c81aa24d25e/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-01__20261030T075304133501Z__9c81aa24d25e/reports/r002/paper.md) |
| AE-S6-02 | default | 合成 | COMPLETE / PASS | [3d20bd7b3fc6](../../artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/derived/r002/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-02__20261024T073449916536Z__3d20bd7b3fc6/reports/r003/paper.md) |
| AE-S6-03 | mixed_ session | 合成 | COMPLETE / FAIL | [beb8e60bfb1d](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T142924545618Z__beb8e60bfb1d/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T142924545618Z__beb8e60bfb1d/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T142924545618Z__beb8e60bfb1d/reports/r002/paper.md) |
| AE-S6-03 | missing_ pc104 | 合成 | COMPLETE / PASS | [9db95310e40a](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T142947541019Z__9db95310e40a/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T142947541019Z__9db95310e40a/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T142947541019Z__9db95310e40a/reports/r002/paper.md) |
| AE-S6-03 | preset_ route | 合成 | COMPLETE / PASS | [8655984d3e28](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143024588781Z__8655984d3e28/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143024588781Z__8655984d3e28/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143024588781Z__8655984d3e28/reports/r002/paper.md) |
| AE-S6-03 | unverified_ clock | 合成 | COMPLETE / PASS | [e44a6ef74bb6](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143101114267Z__e44a6ef74bb6/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143101114267Z__e44a6ef74bb6/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143101114267Z__e44a6ef74bb6/reports/r002/paper.md) |
| AE-S6-03 | no_ reference | 合成 | COMPLETE / PASS | [a2e2dd4ac81c](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143139311221Z__a2e2dd4ac81c/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143139311221Z__a2e2dd4ac81c/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143139311221Z__a2e2dd4ac81c/reports/r002/paper.md) |
| AE-S6-03 | missing_ core_ sample | 合成 | COMPLETE / PASS | [00efd3e53dae](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143217283017Z__00efd3e53dae/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143217283017Z__00efd3e53dae/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143217283017Z__00efd3e53dae/reports/r002/paper.md) |
| AE-S6-03 | human_ intervention | 合成 | COMPLETE / PASS | [08e0c58e1b11](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143256917239Z__08e0c58e1b11/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143256917239Z__08e0c58e1b11/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143256917239Z__08e0c58e1b11/reports/r002/paper.md) |
| AE-S6-03 | wrong_ parent | 合成 | COMPLETE / PASS | [d9025290d2fe](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143335985715Z__d9025290d2fe/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143335985715Z__d9025290d2fe/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143335985715Z__d9025290d2fe/reports/r002/paper.md) |
| AE-S6-03 | altered_ motion | 合成 | COMPLETE / PASS | [1f2c752bbed2](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143415471461Z__1f2c752bbed2/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143415471461Z__1f2c752bbed2/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143415471461Z__1f2c752bbed2/reports/r002/paper.md) |
| AE-S6-03 | default | 合成 | COMPLETE / PASS | [7299da37f2b6](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-03__20261103T143455897650Z__7299da37f2b6/reports/r002/paper.md) |
| AE-S6-04 | source_ absent | 合成 | COMPLETE / PASS | [c266f0650546](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154454260459Z__c266f0650546/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154454260459Z__c266f0650546/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154454260459Z__c266f0650546/reports/r002/paper.md) |
| AE-S6-04 | false_ peak | 合成 | COMPLETE / PASS | [90bc2651523e](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154539774501Z__90bc2651523e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154539774501Z__90bc2651523e/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154539774501Z__90bc2651523e/reports/r002/paper.md) |
| AE-S6-04 | multiple_ sources | 合成 | COMPLETE / PASS | [62a35841dfa9](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154624238106Z__62a35841dfa9/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154624238106Z__62a35841dfa9/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154624238106Z__62a35841dfa9/reports/r002/paper.md) |
| AE-S6-04 | low_ quality | 合成 | COMPLETE / PASS | [f6ddd9f01ec4](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154709260474Z__f6ddd9f01ec4/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154709260474Z__f6ddd9f01ec4/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154709260474Z__f6ddd9f01ec4/reports/r002/paper.md) |
| AE-S6-04 | short_ loss | 合成 | COMPLETE / PASS | [96904c13196a](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154753904793Z__96904c13196a/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154753904793Z__96904c13196a/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154753904793Z__96904c13196a/reports/r002/paper.md) |
| AE-S6-04 | background_ change | 合成 | COMPLETE / PASS | [640dab223dd8](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154840716509Z__640dab223dd8/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154840716509Z__640dab223dd8/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154840716509Z__640dab223dd8/reports/r002/paper.md) |
| AE-S6-04 | unknown_ labels | 合成 | COMPLETE / PASS | [f65eb5383129](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154926873691Z__f65eb5383129/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154926873691Z__f65eb5383129/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T154926873691Z__f65eb5383129/reports/r002/paper.md) |
| AE-S6-04 | labels_ from_ estimate | 合成 | COMPLETE / PASS | [e7c6200deb3b](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155012907100Z__e7c6200deb3b/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155012907100Z__e7c6200deb3b/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155012907100Z__e7c6200deb3b/reports/r002/paper.md) |
| AE-S6-04 | missing_ recovery_ samp… | 合成 | COMPLETE / PASS | [b3ab1e420da1](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155059065802Z__b3ab1e420da1/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155059065802Z__b3ab1e420da1/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155059065802Z__b3ab1e420da1/reports/r002/paper.md) |
| AE-S6-04 | mixed_ session | 合成 | COMPLETE / FAIL | [0043c08bdcef](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155144792539Z__0043c08bdcef/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155144792539Z__0043c08bdcef/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155144792539Z__0043c08bdcef/reports/r002/paper.md) |
| AE-S6-04 | no_ recovery | 合成 | COMPLETE / PASS | [739de4917a65](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155219324189Z__739de4917a65/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155219324189Z__739de4917a65/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155219324189Z__739de4917a65/reports/r002/paper.md) |
| AE-S6-04 | default | 合成 | COMPLETE / PASS | [56d3aed14bc9](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-04__20261103T155304267444Z__56d3aed14bc9/reports/r002/paper.md) |
| AE-S6-05 | default | 合成 | COMPLETE / PASS | [ac11597c903b](../../artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/derived/r003/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-05__20261024T073459732670Z__ac11597c903b/reports/r004/paper.md) |
| AE-S6-06 | out_ of_ range | 合成 | COMPLETE / PASS | [f45918acf7a6](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T091714116631Z__f45918acf7a6/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T091714116631Z__f45918acf7a6/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T091714116631Z__f45918acf7a6/reports/r002/paper.md) |
| AE-S6-06 | wrong_ shape | 合成 | COMPLETE / PASS | [6011705d48bc](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092216543229Z__6011705d48bc/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092216543229Z__6011705d48bc/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092216543229Z__6011705d48bc/reports/r001/paper.md) |
| AE-S6-06 | partial_ native_ failure | 合成 | COMPLETE / PASS | [2200978348c7](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092326364813Z__2200978348c7/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092326364813Z__2200978348c7/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092326364813Z__2200978348c7/reports/r001/paper.md) |
| AE-S6-06 | missing_ test_ record | 合成 | COMPLETE / PASS | [4a60c2b36d50](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092437108554Z__4a60c2b36d50/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092437108554Z__4a60c2b36d50/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092437108554Z__4a60c2b36d50/reports/r001/paper.md) |
| AE-S6-06 | unknown_ reference | 合成 | COMPLETE / PASS | [6723e9a3119d](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092550954419Z__6723e9a3119d/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092550954419Z__6723e9a3119d/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092550954419Z__6723e9a3119d/reports/r001/paper.md) |
| AE-S6-06 | leaked_ test_ label | 合成 | COMPLETE / FAIL | [36529ff9ef69](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092657870145Z__36529ff9ef69/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092657870145Z__36529ff9ef69/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092657870145Z__36529ff9ef69/reports/r001/paper.md) |
| AE-S6-06 | split_ alias | 合成 | COMPLETE / FAIL | [c133f401b53e](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092749224454Z__c133f401b53e/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092749224454Z__c133f401b53e/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092749224454Z__c133f401b53e/reports/r001/paper.md) |
| AE-S6-06 | duplicate_ content | 合成 | COMPLETE / FAIL | [d672fd9b7eba](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092841196746Z__d672fd9b7eba/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092841196746Z__d672fd9b7eba/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092841196746Z__d672fd9b7eba/reports/r001/paper.md) |
| AE-S6-06 | wrong_ version | 合成 | COMPLETE / FAIL | [151138afdbbd](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092933304029Z__151138afdbbd/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092933304029Z__151138afdbbd/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T092933304029Z__151138afdbbd/reports/r001/paper.md) |
| AE-S6-06 | mismatched_ input | 合成 | COMPLETE / FAIL | [f663bfde5da5](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093024105893Z__f663bfde5da5/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093024105893Z__f663bfde5da5/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093024105893Z__f663bfde5da5/reports/r001/paper.md) |
| AE-S6-06 | mixed_ session | 合成 | COMPLETE / FAIL | [276ce6a89c5f](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093113774777Z__276ce6a89c5f/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093113774777Z__276ce6a89c5f/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093113774777Z__276ce6a89c5f/reports/r001/paper.md) |
| AE-S6-06 | missing_ failed_ test | 合成 | COMPLETE / PASS | [92bc0ec51a29](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093203311123Z__92bc0ec51a29/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093203311123Z__92bc0ec51a29/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093203311123Z__92bc0ec51a29/reports/r001/paper.md) |
| AE-S6-06 | default | 合成 | COMPLETE / PASS | [49c2b6a437d9](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/manifest.initial.yaml) · [分析](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/derived/r001/analysis_manifest.json) · [报告](../../artifacts/auv-evidence/synthetic/AE-S6-06__20261105T093308258852Z__49c2b6a437d9/reports/r001/paper.md) |
