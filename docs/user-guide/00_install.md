# 安装与环境验证

> 2026-11-03 整理自本地历史资料 `docs_old/01_getting_started/02_quick_install.md`（其内容与 HEAD 中已删除的 `docs_new/01_getting_started/02_quick_install.md` 哈希一致）。原文中的全局 pip、FishROS 一键安装、Foxglove stub、旧绝对路径和 `ros2 --version` 检查不作为现行安装要求。

## 前置条件

机器提供方必须先准备 **Ubuntu 22.04 LTS、ROS 2 Humble 和 Python 3.10 系统解释器**。这是本仓库 ROS 主线的仓库前提，AI Agent 无法代替完成或保证系统级平台安装。依赖包可以在满足此前提后安装。检查：

```bash
lsb_release -ds
test -f /opt/ros/humble/setup.bash
source /opt/ros/humble/setup.bash
test "$ROS_DISTRO" = humble
/usr/bin/python3 -c 'import sys; assert sys.version_info[:2] == (3, 10)'
```

使用与 ROS 2 节点相同的系统 Python；避免在 Conda 中混用 ROS 的 Python 二进制包。先安装 Git 子模块：

```bash
git submodule update --init --recursive
git submodule status
```

## 项目层依赖

MCAP 录制需要 ROS 存储插件；Foxglove bridge 只影响实时可视化。按需安装：

```bash
sudo apt-get install ros-humble-rosbag2-storage-mcap ros-humble-foxglove-bridge
source /opt/ros/humble/setup.bash
ros2 pkg prefix rosbag2_storage_mcap
```

Python 包在用户环境安装，避免覆盖 apt 管理的 ROS 包。最小 PVS/ROS 主线、上位机和离线分析的依赖分开装；具体版本由各模块清单和当前环境测试确定：

```bash
/usr/bin/python3 -m pip install --user 'numpy<2' PyYAML py_trees eclipse-zenoh matplotlib mcap mcap-ros2-support
/usr/bin/python3 -m pip install --user -r console_soft/auv_console_pyside6/requirements.txt
/usr/bin/python3 -m pip install --user --no-deps -e AUV-Master-Mag
```

本机本轮 smoke 使用的是 PythonVehicleSimulator 源码 `695c673ea6aed3d3e3e09889a02241dc54043abd`。如果尚无 PVS，可在仓库外获取并固定该版本，再安装到同一 Python 用户环境：

```bash
git clone https://github.com/cybergalactic/PythonVehicleSimulator.git ../PythonVehicleSimulator
git -C ../PythonVehicleSimulator checkout 695c673ea6aed3d3e3e09889a02241dc54043abd
/usr/bin/python3 -m pip install --user --no-deps -e ../PythonVehicleSimulator
/usr/bin/python3 -c 'from python_vehicle_simulator.vehicles.remus100 import remus100; print("PVS ready")'
```

这个 commit 是本次本机复现版本，不代表所有历史实验均使用它。HoloOcean 是独立可选后端，按其官方环境要求准备，不属于 PVS smoke 前提。

可选工具：`ffmpeg` 用于视频，`pandoc`/`wkhtmltopdf` 用于文档导出，`screen`/`minicom` 用于授权的串口调试；`casadi` 用于 MPC，`pandas`/`seaborn`/`rosbags`/`openpyxl` 用于离线分析。TeX Live 由论文构建环境另行管理。

## 构建与检查

```bash
source /opt/ros/humble/setup.bash
cd brain_linux
colcon build --merge-install
cd ..
source brain_linux/install/setup.bash
/usr/bin/python3 -c 'import zenoh, py_trees, mcap, PySide6, python_vehicle_simulator; print("imports ready")'
ros2 pkg prefix auv_bridge
ros2 pkg prefix rosbag2_storage_mcap
```

`eclipse-zenoh` 的导入名是 `zenoh`。`mcap` Python 包用于离线读写，`ros-humble-rosbag2-storage-mcap` 是 rosbag2 录制插件，二者不能互相替代。若需要 Foxglove，检查 `ros2 pkg prefix foxglove_bridge`；没有必要建立假的 `local_setup.bash` 来掩盖缺失工作区。

## 本地数据目录

默认数据根目录由 `common/env_utils.py` 决定，缺省回退 `/tmp/auv_data`；因此每次实验都建议显式指定：

```bash
export AUV_DATA_ROOT="$PWD/.auv_data"
mkdir -p "$AUV_DATA_ROOT"
```

随后按根 [README](../../README.md) 执行离线 smoke。运行完成后从本次目录读取 `rosbag/metadata.yaml`，并用 `ros2 bag info` 确认实际消息。不要把旧机器 `/auv_data` 或 `/home/auv_dev/...` 路径作为当前环境事实。
