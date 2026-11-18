# 项目交接总览

> 2026-11-03 治理分支 `governance/knowledge-safety-20261103`，基线 HEAD `db8cce2`。本页是交接入口，单次实验数据和硬件状态须回到各自原始记录核对。

## 五分钟阅读路径

[根 AGENTS](../../AGENTS.md) → [根 README](../../README.md) → [docs/INDEX](../INDEX.md) → 当前模块 README/验收 → 目标代码与测试。安装从[当前安装说明](../user-guide/00_install.md)开始；本地 `docs_old` 镜像已按[核查记录](DOCS_OLD_REVIEW.md)删除，旧 `docs_new` 跟踪树已按[清理记录](CLEANUP_MANIFEST.md)从当前分支移出，均不作为当前入口。

## 当前可确认的事实

- ROS 主线要求 Ubuntu 22.04 LTS + ROS 2 Humble。本机在 2026-11-03 检查为 Ubuntu 22.04.5、`/opt/ros/humble` 可用、`rosbag2_storage_mcap` 已安装；仅代表这台机器。
- `scripts/start_experiment.sh` 默认录 MCAP，`AUV_DATA_ROOT` 可显式指定本地目录，未设置时 `common/env_utils.py` 最终回退 `/tmp/auv_data`。
- 本轮 PVS/protocol_udp/ROS 60 秒 smoke 的 MCAP 为 59.45 秒、21249 条消息，magnetic/tracking/setpoint 均非零；原始包在本机 `.auv_data/bags/20261103_224423/rosbag`，见[治理实绩](GOVERNANCE_OUTPUT.md)。更早运行见 [Jetson 历史上下文](../JETSON_DEPLOYMENT_CONTEXT.md)，旧路径和数值仅属于原实验环境。
- `scripts/real_deployment/` 的阶段脚本已改为记录 `COMPLETED_UNVERIFIED`，前序只接受匹配的复核 `PASSED` 记录。`field_release_authorized=false`；无现场放行。
- 真实 PC104 上曾有零执行器通信与故障注入记录，见[原实验说明](../real_deployment/15_pc104_fault_injection_and_layered_safety.md)，不能推定实际推进器或水域安全已验证。
- 论文权威 TeX 在 `thuthesis/data/`；中期报告以[验收页](../middle-defense/ACCEPTANCE.md)为准。根目录 `AUV-EVID-S0S6*.md` 当前未跟踪，不能当跨机器已交付文件。

## 继续工作

先看[治理计划](GOVERNANCE_PLAN.md)的编号和[实绩](GOVERNANCE_OUTPUT.md)，再查[冲突](CONFLICT_LEDGER.md)、[安全审计](SAFETY_AUDIT.md)与[安全验收](SAFETY_ACCEPTANCE.md)。资产与引用索引由 `python3 tools/docs_governance.py --write` 生成。不得把计划项视为已执行。

2026-11-03 的[辅助工具与跨平台验证](../experiment/auxiliary_cross_platform_20261103.md)补充了 82 项本机测试、三类目标依赖锁及可移植 smoke 入口，并修复答辩 Beamer 的 PGF nullfont 告警。Windows/macOS 原生 GUI、DPI、串口与权限仍为 NOT_RUN；本机 TeX 成功不提升这些项目状态。
