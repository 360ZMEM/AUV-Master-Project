# 冲突台账

| ID | 相关文件 / 两种说法 | 事实源与处理 | 剩余不确定性 |
| --- | --- | --- | --- |
| C-01 | 旧安装页称可用 FishROS 脚本安装 ROS；用户明确 Ubuntu 22.04 + ROS 2 Humble 是机器前提 | [根 README](../../README.md)、[安装页](../user-guide/00_install.md)明确前置；项目层依赖可安装 | 其他机器是否满足前提须本机复核 |
| C-02 | `docs_old`/`docs_new` 快速安装仍有有效依赖，但全局 pip、Foxglove stub、旧路径会误导 | 来源 SHA 一致；筛选迁移到[安装页](../user-guide/00_install.md) | PVS 上游精确版本需逐次实验固定 |
| C-03 | 旧 `docs/user-guide/01_quick_start.md` 推荐 Conda、缺省数据在仓库 `data/bags` | `common/env_utils.py` 缺省为 `/tmp/auv_data`；使用系统 Python；快速开始已更正 | 机器上的环境覆盖仍须检查 |
| C-04 | 旧 README/Jetson 上下文称 CasADi、MCAP 等缺失且嵌入旧绝对路径 | 2026-11-03 本机 MCAP 插件在 `/opt/ros/humble`；Jetson 长文明确标为历史快照 | 其他机器与旧实验状态不随本机变化 |
| C-05 | 旧部署 INDEX 及阶段文档称 `passed.flag` 存在或软警告即可继续 | `_lib.sh` 现要求匹配的复核 `acceptance.json`；旧 flag 无准入效力 | 现场独立审查机制仍需真实流程验证 |
| C-06 | S4/急停文案将发送 ESTOP 或本机进程停止描述为停机保证 | [安全审计](SAFETY_AUDIT.md)按请求/接纳/输出/物理分层 | 实际执行器反馈、实体急停及水域状态 UNVERIFIED |
| C-07 | RD-S0–S5 与 AE-S0–S6 都使用 S 编号，但研究范围不同 | [阶段映射](STAGE_MAPPING.md)明确名称空间及非一对一关系 | AE 本地未跟踪文档尚未跨机交付 |
| C-08 | `docs/INDEX.md` 和 README 曾指不存在的无编号文档、`prompt.md` | 当前入口已改用实际编号文件与 HANDOVER | 全仓历史链接见 `DOC_LINK_REPORT.json` |
| C-09 | 旧配置速查中“真机已调优”及可增大安全超时缺同设备证据 | 以源码/配置为实现，以特定设备原始记录为验证；旧值只作历史参考 | 目标固件、阈值、执行器映射需现场独立核实 |
