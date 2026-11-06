# AUV 文档总入口

当前文档以本目录为唯一入口。接手顺序：[根 AGENTS](../AGENTS.md) → [根 README](../README.md) → 本页 → 当前模块文档 → 目标代码与测试。`.trae/documents/` 是历史资料；本地 `docs_old/` 镜像已在[逐文件核查](handover/DOCS_OLD_REVIEW.md)后删除，`docs_new/` 已从工作区移出，二者都不是当前事实源。有效安装知识已迁入[安装说明](user-guide/00_install.md)。

| 任务 | 入口 | 事实边界 |
| --- | --- | --- |
| 论文写作与图像制作 | [可复用规则](thesis/WRITING_AND_FIGURE_RULES.md) | 正文、公式、图源与论文结果放行均核对当前证据 |
| 环境、依赖与首次运行 | [安装说明](user-guide/00_install.md)、[首次运行](user-guide/01_quick_start.md) | Ubuntu 22.04 + ROS 2 Humble 是 ROS 主线前提 |
| 使用脚本、上位机和 bag | [使用者指南](user-guide/INDEX.md) | 命令须按当前代码复核 |
| ROS 与系统架构 | [内部文档](internals/INDEX.md)、[brain_linux](../brain_linux/README.md) | 当前实现以代码和同版测试为准 |
| 仿真与磁探测 | [sim_holoocean](../sim_holoocean/README.md)、[AUV-Master-Mag](../AUV-Master-Mag/README.md) | 仿真结果不能替代实艇证据 |
| 实物阶段与安全 | [实物部署](real_deployment/INDEX.md)、[安全验收](handover/SAFETY_ACCEPTANCE.md) | `field_release_authorized=false` |
| 单次实验记录 | [实验目录](experiment/real_deployment/INDEX.md)、[Jetson 历史上下文](JETSON_DEPLOYMENT_CONTEXT.md) | 保留日期、版本与目标类型 |
| 论文、中期与 PPT | [论文索引](thesis/INDEX.md)、[中期验收](middle-defense/ACCEPTANCE.md)、[PPT](../PPT制作/README.md) | 论文正文以 `thuthesis/data/` 为准 |
| 交接与治理 | [交接总览](handover/HANDOVER.md)、[计划](handover/GOVERNANCE_PLAN.md)、[实绩](handover/GOVERNANCE_OUTPUT.md) | 冲突与阻塞项单独列账 |

状态词统一为 `PLANNED / IMPLEMENTED / OFFLINE_TESTED / MOCK_VALIDATED / HIL_VALIDATED / FIELD_VALIDATED / BLOCKED / DEPRECATED`。数字孪生 `ready/pass`、软件 smoke 与真实设备验收必须分别表述。

文献真实性核对仍以[书目审计入口](thesis/bibliography/README.md)为准；机器审计和 PDF 构建不替代人工查核。中期报告以[验收记录](middle-defense/ACCEPTANCE.md)为准。

文档资产索引与内部链接检查由 `python3 tools/docs_governance.py` 生成；已知冲突见[冲突台账](handover/CONFLICT_LEDGER.md)。

桌面辅助工具的依赖锁、原生复跑入口、TeX/Beamer 构建及本次证据边界见[跨平台辅助验证](experiment/auxiliary_cross_platform_20261103.md)。
