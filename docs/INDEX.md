# AUV 文档总入口

当前文档以本目录为唯一入口。接手顺序：[根 AGENTS](../AGENTS.md) → [根 README](../README.md) → 本页 → 当前模块文档 → 目标代码与测试。`.trae/documents/` 是历史资料；本地 `docs_old/` 镜像已在[逐文件核查](handover/DOCS_OLD_REVIEW.md)后删除，`docs_new/` 已从工作区移出，二者都不是当前事实源。有效安装知识已迁入[安装说明](user-guide/00_install.md)。

| 任务 | 入口 | 事实边界 |
| --- | --- | --- |
| 论文写作与图像制作 | [可复用规则](thesis/WRITING_AND_FIGURE_RULES.md) | 正文、公式、图源与论文结果放行均核对当前证据 |
| 环境、依赖与首次运行 | [安装说明](user-guide/00_install.md)、[首次运行](user-guide/01_quick_start.md) | Ubuntu 22.04 + ROS 2 Humble 是 ROS 主线前提 |
| 使用脚本、上位机和 bag | [使用者指南](user-guide/INDEX.md)、[Jetson auv L0–L6 命令](user-guide/15_auv_l0_l6_commands.md) | 命令须按当前代码复核 |
| ROS 与系统架构 | [内部文档](internals/INDEX.md)、[brain_linux](../brain_linux/README.md) | 当前实现以代码和同版测试为准 |
| 仿真与磁探测 | [sim_holoocean](../sim_holoocean/README.md)、[AUV-Master-Mag](../AUV-Master-Mag/README.md) | 仿真结果不能替代实艇证据 |
| S0–S6 软件证据与离线对照 | [永久入口](../AUV-EVID-S0S6.md)、[工具说明](../tools/auv_evidence/README.md)、[PCAP文件观察](../tools/auv_evidence/PCAP.md)、[退化与重捕](../tools/auv_evidence/DEGRADATION.md)、[已有方法配对](../tools/auv_evidence/ATTRIBUTION.md) | 以永久 PLAN/OUTPUT、同版测试和封口 run 为准；来源不明抓包仅UNVERIFIED，SYNTHETIC回放不构成现场验收 |
| S0–S6 精简记录、功能与资产评审 | [阅读入口](auv-evidence-review/README.md)、[实施说明](auv-evidence-review/IMPLEMENTATION.md)、[资产PDF](auv-evidence-review/ASSET_REVIEW.pdf)、[实物交接](auv-evidence-review/HARDWARE_HANDOFF.md) | 2026-11-12整理、11-11验收快照；原始双账保留，资产待审与实物缺项不变 |
| 实物阶段与安全 | [实物部署](real_deployment/INDEX.md)、[安全验收](handover/SAFETY_ACCEPTANCE.md) | `field_release_authorized=false` |
| 实物交换机地址 | [IP 契约](network/IP_CONTRACT_REAL.md) | PC `.10`、Jetson `.11`、ADC `.12`；仓库配置不等于设备已改址 |
| 单次实验记录 | [实验目录](experiment/real_deployment/INDEX.md)、[Jetson 历史上下文](JETSON_DEPLOYMENT_CONTEXT.md) | 保留日期、版本与目标类型 |
| 论文、中期与 PPT | [论文索引](thesis/INDEX.md)、[中期验收](middle-defense/ACCEPTANCE.md)、[PPT](../PPT制作/README.md) | 论文正文以 `thuthesis/data/` 为准 |
| 交接与治理 | [交接总览](handover/HANDOVER.md)、[计划](handover/GOVERNANCE_PLAN.md)、[实绩](handover/GOVERNANCE_OUTPUT.md) | 冲突与阻塞项单独列账 |

状态词统一为 `PLANNED / IMPLEMENTED / OFFLINE_TESTED / MOCK_VALIDATED / HIL_VALIDATED / FIELD_VALIDATED / BLOCKED / DEPRECATED`。数字孪生 `ready/pass`、软件 smoke 与真实设备验收必须分别表述。

文献真实性核对仍以[书目审计入口](thesis/bibliography/README.md)为准；机器审计和 PDF 构建不替代人工查核。中期报告以[验收记录](middle-defense/ACCEPTANCE.md)为准。

文档资产索引与内部链接检查由 `python3 tools/docs_governance.py` 生成；已知冲突见[冲突台账](handover/CONFLICT_LEDGER.md)。

桌面辅助工具的依赖锁、原生复跑入口、TeX/Beamer 构建及本次证据边界见[跨平台辅助验证](experiment/auxiliary_cross_platform_20261103.md)。

AE-S3-02-G003 的源采样/接收失鲜补充审计见[原方法体观察](../tools/auv_evidence/FRESHNESS_CHAIN.md)：仅离线选定方法和纯核心，15 条件不构成 ROS/实物验收，真实源时刻与有效部署参数仍待核。

AE-S5-01 的任意有向折线、进度约束与完整任务分母见[路线日志评估](../tools/auv_evidence/ROUTE_FOLLOWING.md)：复用原纯几何，缺测/歧义/中止不剔除，不作为自主控制或实物验收。

AE-S3-04 的有界只读前台进程、原文字节/read接收钟与退出清理见[采集生命周期](../tools/auv_evidence/TEGRASTATS.md)：仅本机固定SYNTHETIC生产者可验证；实际Jetson、源采样钟、同次计算关联和macOS/Windows原生进程仍HANDOFF，原live-passive入口继续拒绝。

AE-S4-03 的三维位置/完整姿态与分量资格合同见[空间独立参考](../tools/auv_evidence/SPATIAL_REFERENCE.md)：显式SO(3)/原点/杆臂、原生钟和独立来源，位置/姿态/航向分母分列；真实装置与标定仍HANDOFF，验收进度以永久OUTPUT为准。

该参考入口的F01另按导航自身位置、ENU/原点/来源和原生时间资格保留或断开曲线；参考缺失不隐藏合格导航位置。平面旧schema与空间显式原生身份的边界分别保留，绘图排除原因可由sidecar逐点核查。

AE-S0-02-T01 的[协议字段与时钟角色](../tools/auv_evidence/PROTOCOL_TABLE.md)从已审 Python 源码生成完整字段依赖，PCAP 复用冻结源、bag 保持记录钟范围；[二进制指南](internals/05_binary_protocol.md)已按实际 BE/5 字节帧头/校验重核。源码合同不证明部署固件、校准或实物动作，验收状态见永久 OUTPUT。

S0-01/03/04、S2-02/04的[科研表内容与范围](../tools/auv_evidence/SEMANTIC_TABLES.md)分别保留源码责任、声明转移、初始采集包恢复、未知测量范围/阈值与稳定性分母；S6-05补派生单位而不改值。文件/源码检查不认证设备，实际验收结果见永久OUTPUT。
