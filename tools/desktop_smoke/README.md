# 桌面辅助工具 smoke 依赖

这三份带 SHA-256 的清单供 **CPython 3.10** 的 Windows x64、macOS 12 Intel 和 macOS 12 Apple Silicon 使用，覆盖 PySide6 控制台、ADC 离线窗口、协议测试与部分离线分析依赖。不要用它们替换 ROS 系统 Python 的环境；不包含 HoloOcean 引擎、C#、TeX Live、MoviePy 或真实设备驱动。

2026-11-03 在 Linux 上逐包验证了目标 wheel 下载与哈希，并按目标系统的 environment markers、版本约束和 wheel tags 复核依赖闭包：Windows 45 包，两种 macOS 各 44 包。**这不是目标系统安装或原生运行验收。** 清单沿用 2026-10-30 的解析版本，本次没有追逐依赖升级。

在目标机器的仓库根目录创建并激活独立 Python 3.10 虚拟环境后运行：

```bash
python -m pip install --only-binary=:all: --require-hashes -r tools/desktop_smoke/requirements-win_amd64-py310.txt
python tools/smoke_auxiliary_desktop.py --desktop
```

macOS 将清单名替换为 `requirements-macosx_12_0_x86_64-py310.txt` 或 `requirements-macosx_12_0_arm64-py310.txt`。Apple Silicon 使用原生 arm64 Python，不混用 Rosetta 的 x86-64 环境。Windows 可用 `py -3.10 -m venv .venv` 创建环境；macOS 可用 `python3.10 -m venv .venv`。

脚本每次创建新的 `.auv_data/desktop-smoke-<UTC时间>/`，包含命令日志、JUnit XML、截图和 `result.json`。不带 `--desktop` 使用离屏 Qt；带该参数使用当前系统的 Qt 平台插件。使用合成显示数据、进程内 PCAP 回放和 `127.0.0.1:55364/55365` UDP，不连接 ADC 或 AUV，不启动采集。测试期间避免其他本机程序占用这两个 UDP 端口。

脚本通过后仍需人工检查原生界面字体、不同 DPI、窗口交互、串口枚举和本机网络权限；不代表这些项目已验收。详见[本次验证记录](../../docs/experiment/auxiliary_cross_platform_20261103.md)。
