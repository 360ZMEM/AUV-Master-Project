# 第一次离线运行

先完成[安装与环境验证](00_install.md)。ROS 主线的平台前提是 Ubuntu 22.04 LTS + ROS 2 Humble；本指南只用于 PVS、本机模拟协议和离线数据检查。

从仓库根目录执行[根 README 的最小离线验证](../../README.md#最小离线验证)。`AUV_DATA_ROOT` 应显式指向本地可写目录，运行结束后使用 `ros2 bag info` 检查本次 `rosbag`。若只看见 `/rosout`，先确认 `brain_linux` 构建完成及启动窗口足够，不把启动脚本退出视作业务链路通过。

仿真成功仅表示软件链路在所记录环境下可运行。实物阶段及其独立审批见[实物部署入口](../real_deployment/INDEX.md)。
