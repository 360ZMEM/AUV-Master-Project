# 实物联调 IP 契约（计划配置）

更新日期：2026-11-18。状态：仓库配置已治理，交换机全链路尚未联调。本文件只约束后续同一 `192.168.0.0/24` 交换机网段；它不表示设备已改址或当前在线。机器可读版本为 [`config/real_network_contract.json`](../../config/real_network_contract.json)。

| 角色 | IPv4 | 主要端口/关系 | 状态 |
| --- | --- | --- | --- |
| 上位机 PC，运行 PySide6 | `192.168.0.10` | 本地 `52366/udp`；连 Jetson `.11:52364/udp` 与 `.11:7447/tcp` | 仓库已配置；本机地址状态须用 CLI 核对 |
| Jetson，运行 `brain_linux` 与 fan-out | `192.168.0.11` | 独占 `21/udp` 接 PC104 上行；本机 `127.0.0.1:52364/udp` 和对 PC `.10` 开放 `.11:52364/udp` | 仓库配置已更新，实机待核 |
| SK2301/fangkong ADC | `192.168.0.12` | `1600/tcp` | 配置为 `.12`，设备实际地址待核 |
| STM32/FMCU | `192.168.0.30` | PC104 FMCU 目标 `8089/udp` | 固件/源码地址；全链路待核 |
| PC104/VxWorks | `192.168.0.101` | `21/udp` 业务，`23/tcp` Telnetd | 既往实机确认 |

PC104 `com.c` 的 `UIControllerIP` 固定为 `.11`，因此统一拓扑中必须由 Jetson 占有 `.11`。PySide6 的活动异机配置为 [`console_config.pc104_remote_fanout.yaml`](../../console_soft/auv_console_pyside6/console_config.pc104_remote_fanout.yaml)，启动时必须显式传 `--config console_config.pc104_remote_fanout.yaml`。无参数的 `console_config.yaml` 只用回环地址，不接实物。`console_config.pc104.yaml` 是旧的单机直连配置，使用 `.11`，**不得在 Jetson 已占 `.11` 的交换机拓扑中启动**。旧备份、抓包回放说明、历史实验与旧 C# 直连程序保留原时间语义，不能当作本次地址表。

fan-out 同时监听本机 `127.0.0.1:52364` 与 Jetson `.11:52364`，仅接受来自 PC `.10:52366` 的异机控制台下行源；上行遥测分别送本机 ROS2/PySide6 和 PC `.10:52366`。默认仍只允许零执行器 `$CKTH`。**IP 与源端口匹配不是身份认证**，不能作为真实动力授权。现有 Zenoh router `7447/tcp` 的启动、权限和 PC/Jetson 双端状态需要单独验证；仅有 YAML 配置不证明 Zenoh 已运行。

## 离线命令行核对

在仓库根目录执行：

```bash
python3 scripts/check_real_network_contract.py
```

在 Jetson 已设置 `.11` 后，可额外执行只读本机地址检查：

```bash
python3 scripts/check_real_network_contract.py --check-host-role jetson
```

fan-out 启动脚本会先运行该地址检查；地址不符即退出。此检查不会连接 PC104、ADC 或 STM32。Windows 上可加 `--check-host-role pc`；检查要求 `.10/24` 处于 `Preferred` 状态，并拒绝同机另一接口占有该 `/24` 中的地址。2026-11-18 本机只读观察到 `.10/24` 为 `Tentative`，Wi-Fi 同时为 `.61/24`，故主机检查失败，不能据此宣称网卡已可用于联调。

本机 Windows 的 `python` 命令当前指向空的 Microsoft Store 别名；在本机副本使用已安装的 uv：`uv run --no-project --python 3.14 scripts/check_real_network_contract.py`。加 `--check-host-role pc` 可检查网卡就绪状态。

## 接入交换机前

1. 核对本机 PC 网卡实际地址和状态，使其稳定为 `.10/24` 且通过主机检查；复核旧的 `.101/.30` 持久主机路由与 Wi-Fi 同网段路由。不要把本机和 Jetson 同时接入 `.11`。
2. Jetson 设为 `.11/24`；验证该地址确在预期的有线接口上。PC104 维持 `.101`，STM32 预期 `.30`，ADC `.12` 的设备实际配置还需独立确认。
3. 先只读抓包和 `passive_mode=true`；分别核对 PC104→Jetson、Jetson→PC 的遥测与 Zenoh 状态。再在离线/隔离条件下检验 PC `.10`→Jetson 的零执行器下行、过滤和控制权状态。
4. 不把网络可达或 `$CKTH` 送达视作实际执行器放行。需要分别记录来源、仲裁、PC104 缓存、FMCU 回执和硬件反馈。
