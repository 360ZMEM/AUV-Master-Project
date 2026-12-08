# 明线 — 使用者指南索引

本文档面向**实验操作者和系统使用者**。如果你需要快速启动仿真、执行实验、操作上位机或分析数据，这里是你的起点。

阅读本指南后你将能够：

- 在满足平台前提和依赖后完成首次离线仿真实验
- 掌握完整的实验录制与参数配置流程
- 使用上位机进行遥控操作和自主任务授权
- 利用工具链回放和分析实验数据
- 了解从仿真到真机迁移的完整步骤

---

## 文档目录

| 编号 | 文档 | 一句话说明 |
|------|------|-----------|
| 00 | [安装与环境验证](00_install.md) | Ubuntu 22.04 + ROS 2 Humble 前提、项目依赖与 MCAP 检查 |
| 01 | [01_quick_start.md](01_quick_start.md) | 第一次离线仿真 |
| 02 | [02_experiment_runner.md](02_experiment_runner.md) | start_experiment.sh 实验录制与参数 |
| 03 | [03_console.md](03_console.md) | 上位机（PySide6）使用说明 |
| 04 | [04_rosbag_analysis.md](04_rosbag_analysis.md) | MCAP 数据回放与离线分析 |
| 05 | [05_benchmarks.md](05_benchmarks.md) | PID/MPC、BT/FSM、EKF 基准测试 |
| 06 | [06_foxglove.md](06_foxglove.md) | Foxglove 布局生成与导入 |
| 07 | [07_experiments_catalog.md](07_experiments_catalog.md) | 仿真实验目录 |
| 08 | [08_real_hardware_sop.md](08_real_hardware_sop.md) | 历史真机迁移速记；以安全验收页为准 |
| 09 | [09_config_reference.md](09_config_reference.md) | 配置文件速查，须对照当前源码 |
| 10 | [terrain.md](10_terrain.md) | 地形跟随基准：恒深 vs 自适应离底高度对比 |
| 11 | [control_aggregate.md](11_control_aggregate.md) | 控制侧指标聚合：lateral RMSE、solve time、fallback、安全违规率 |
| 12 | [real_deployment/INDEX.md](../real_deployment/INDEX.md) | **多 Level 实物部署路径**：08 是速记表，本入口给出 S1–S5 完整 SOP 体系 |
| 14 | [real_magnetic_wrapper_sop.md](14_real_magnetic_wrapper_sop.md) | FK2301/TMR8637 真实磁 wrapper：从 probe 到 headless、ROS smoke、全栈 smoke 的操作顺序 |
| 15 | [auv_l0_l6_commands.md](15_auv_l0_l6_commands.md) | Jetson `auv L0–L6` 统一命令、实物授权门、stop、证据回放与报告 |

---

## 建议阅读顺序

1. 从 [安装说明](00_install.md) 开始，确认平台前提与依赖可用
2. 阅读 **experiment_runner** 了解实验脚本的完整能力
3. 根据需要查阅 **console**（交互操作）或 **rosbag_analysis**（离线分析）
4. 进阶用户可参考 **benchmarks** 和 **experiments_catalog** 设计自己的对比实验
5. 准备真机部署时查阅 **real_hardware_sop**

如需了解系统内部实现原理，请转至 [暗线 — 开发者内幕](../internals/INDEX.md)。
