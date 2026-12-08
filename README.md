# AUV Master Project

自主水下机器人硕士研究仓库，包含原有 PC104/VxWorks 与 STM32 控制链、后续 Jetson/ROS 2 决策与桥接、PVS/HoloOcean 仿真、磁探测子模块、PySide6 上位机，以及论文和实验资料。代码能运行与实艇安全验收是不同结论。

## 必须先满足的平台前提

**本仓库的 ROS 主线以 Ubuntu 22.04 LTS + ROS 2 Humble Hawksbill 为前置条件。** 这两项须由机器提供方预先安装、配置并确认；AI Agent 可以安装项目层依赖和修复代码，但不能替代完成或保证该系统级前置条件。其他系统上的论文或离线分析工具可按当前机器能力使用，不能据此宣称 ROS 主线可运行。

```bash
lsb_release -ds
test -f /opt/ros/humble/setup.bash
source /opt/ros/humble/setup.bash
echo "$ROS_DISTRO"  # 必须是 humble
```

依赖清单、PVS 安装及 MCAP 检查见[安装与环境验证](docs/user-guide/00_install.md)。

## 仓库地图

| 路径 | 作用 |
| --- | --- |
| [brain_linux](brain_linux/README.md) | Jetson/ROS 2 工作区与决策、控制、桥接节点 |
| [sim_holoocean](sim_holoocean/README.md) | PVS/HoloOcean 仿真入口与协议模拟 |
| [AUV-Master-Mag](AUV-Master-Mag/README.md) | 独立磁探测子模块；版本由本仓库 Git pin 固定 |
| [console_soft](console_soft/README.md) | PySide6 上位机与协议工具 |
| [hardware_wrappers/fangkong_adc](hardware_wrappers/fangkong_adc/README.md) | 真实传感器 wrapper 子模块 |
| [thuthesis](thuthesis/README.md) | 论文与中期报告 TeX 正文和构建 |

使用 `git submodule update --init --recursive` 获取子模块；论文所需大文件还需 `git lfs pull`。子模块状态和实验证据必须以当前 checkout 与对应记录为准。

## 最小离线验证

先按[安装说明](docs/user-guide/00_install.md)准备依赖和 `brain_linux` 构建。以下命令只使用 PVS 和本机模拟通信，数据写入本地目录：

```bash
source /opt/ros/humble/setup.bash
export AUV_DATA_ROOT="$PWD/.auv_data"
mkdir -p "$AUV_DATA_ROOT"
AUV_SKIP_BRAIN_BUILD=1 bash scripts/start_experiment.sh \
  --sim-backend pvs --bridge-backend protocol_udp --arbiter-profile \
  --duration 60 --record-bag --bag-profile cable_acceptance \
  --wait-before-record 8 --bag-finalize 15 --auto-activate --skip-layout \
  --brain-arg enable_cable_tracking:=true \
  --brain-arg enable_cable_mission_autostart:=true \
  --brain-arg "cable_tracking_config:=$PWD/brain_linux/config/cable_tracking.yaml"
```

用 `ros2 bag info "$AUV_DATA_ROOT/bags/<本次时间戳>/rosbag"` 检查 bag，并确认 `/auv/sensors/magnetic`、`/auv/cable/tracking`、`/auv/control/setpoint` 均有消息。60 秒运行仅是可运行性 smoke，不构成性能、工业或现场验收。已有运行记录及其环境和限制见[Jetson 部署上下文](docs/JETSON_DEPLOYMENT_CONTEXT.md)和[交接总览](docs/handover/HANDOVER.md)。

## 文档与验收入口

- [docs/user-guide/15_auv_l0_l6_commands.md](docs/user-guide/15_auv_l0_l6_commands.md)：Jetson `auv L0–L6` 统一命令、实物授权门、stop、记录回放与 HTML/PDF 报告。
- [docs/INDEX.md](docs/INDEX.md)：唯一的当前文档入口；按任务进入模块文档。
- [AGENTS.md](AGENTS.md)：全仓协作、Git、证据和硬件边界。
- [docs/handover/HANDOVER.md](docs/handover/HANDOVER.md)：当前事实源、冲突和治理进度。
- [docs/real_deployment/INDEX.md](docs/real_deployment/INDEX.md)：实物阶段说明。`field_release_authorized=false`；任何离线、Mock 或 VxSim 结果均不能自动放行实艇。
- [docs/middle-defense/ACCEPTANCE.md](docs/middle-defense/ACCEPTANCE.md)：中期报告验收；论文权威正文在 `thuthesis/data/`。

真实控制报文、推进器、舵机、PC104/STM32 固件和电源操作必须由现场负责人依照独立的物理安全程序批准。软件权限门和急停请求均不能证明执行机构已停稳。
