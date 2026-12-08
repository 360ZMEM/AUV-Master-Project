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

## 实机测量事实（2026-11-21 交换机联调补充，U3 落档）

以下为 2026-11-19/21 实机测得，非计划值；与上文"待核"条目冲突时以本节为准。

### 帧与端口实测

| 链路段 | 帧 | 长度/结构 | 实测端口 |
| --- | --- | --- | --- |
| PC/Jetson→PC104 | `$CKTH` | 72B 大端，头 `24 43 4B 54 48`，尾 `FFFF`，校验=sum[0..68]&0xFF@69 | 经 fan-out 至 `.101:21` |
| PC104→STM32 | `$MCUFD` | **75B** ASCII 逗号分隔，尾 `*RN`，无校验和 | `.101`→`.30:8089`（仅收 `.101` 源；STM32 只接受 `.101`，历史上曾误记 `.10` 源） |
| STM32→PC104 | `$MCUFU` | **112B**；PC104 侧接收截断 86B（未闭缺口） | `.30`→`.101` |
| PC104→Jetson | `$AUV` | 145B，校验=sum[0..141] | `.101`→`.11:21`（实测 ~10Hz） |

历史发送缺陷记录：早期 PC104 网络任务曾出现 200B 越界发送与 60B 截断帧（G 门系列修复前产物），联调抓包若见非 145B"上行"应视为异常帧而非协议变体。

### 端口语义（fan-out 中心拓扑，实测）

- `.11:21`＝fan-out 独占上行绑定（收 PC104 `$AUV`/printf 之外的 UDP 上行）。
- `127.0.0.1:52364`＝fan-out 本地下行入口（ROS2 bridge/本机工具）；`.11:52364`＝远端下行入口（**仅接受 `.10:52366` 源**，`--remote-console-host`）。
- `52365`＝fan-out→ROS2 本地分发口 / mock 上行注入口，**不是真机上行口**。
- `.10:52366`＝PC PySide6/工具控制口（发送源=接收口，二者互斥绑定）。
- `.11:52367`＝PC104 UdpLogger printf 回流（`UdpLogger.h:30–33`）。

### 新鲜度/仲裁门矩阵（固件侧，2026-11-21 状态）

| 门 | 位置 | 语义 | 状态 |
| --- | --- | --- | --- |
| bridge cmd_timeout | `bridge_backends.py` 0.5s+zero-on-idle | 无新命令即发零帧 | 在位 |
| arbiter PC 心跳 | 1.5s 硬 ESTOP | PC 失联即急停 | 在位 |
| PC104 G5c | 1s 命令看门狗（UI 通道 latch 复位） | 停发即清目标 | 已应用+验证 |
| PC104 G5/G5b v2 | 缓冲清零/通道门 | 0B 空闲帧不再发 | 已应用+验证 |
| STM32 G3/G3.5/G4 | 解析加固+500ms 新鲜度门 | 陈旧帧拒收 | 已烧录（G3.5 retained） |
| fan-out 零仲裁 | `should_forward_downlink` | 默认拒非零执行器 | 在位（L1 实测 blocked=0/10 转发全零） |
| G6 授权门 | com.c:439 区 | PC104 侧下行授权 | **diff 已交付未应用**（D5 押后；下水前须 v2） |

### C16 深度标度失配（2026-11-21 证据闭合）

`0xEE` 自主深度指令：上位机/bridge 侧 `common/protocol.py:1282` Para1=目标深度 m×10，PC104 仓库版解析 ÷1000 → **缩小 100 倍**（2m 指令=0.02m）。**定案（2026-11-21 C16）**：×10 为权威，PC104 侧 ÷1000→÷10（0xEE 两处）+ Seafloor ×1000→×10，补丁=freeze_05（与固化集 01–04 同批应用，**当前 PC104 镜像未含**）；01–05 应用并重编验证前，**0xEE 深度闭环保持禁用**；`0x01` 遥控路径与深度保护 u16 对（字节8/10/12/14）不经过该路径。M2 手柄式深度分量与 L5 深度闭环以此为门禁。

### Zenoh 与运行环境（2026-11-21 实测）

- Jetson 已安装 `zenohd v1.9.0`（`~/zenoh-1.9.0/`，官方 GitHub release，sha256 `34e24153…341e7` 与 release digest 一致；经 PC 下载→scp 同子网传输→双端校验）。router 配置只监听 `127.0.0.1:7447` 与 `.11:7447`，multicast/gossip 扫描关闭；启动 `~/zenoh-1.9.0/zenohd -c ~/zenoh-1.9.0/router.json5 &`。并发栈 ROS2 bridge side channel 连接验证 PASS。
- 联调期 Jetson WiFi 必须断开（同子网路由歧义使契约预检 FAIL），恢复命令见操作规程 §2.5。Mihomo TUN 保持现状；任何设备流量不得走代理路径。
- PC 侧契约端口 52364–52367 已加 Windows 持久行政 UDP 排除（K40 修复，跨开机有效），Hyper-V/WinNAT 无法再动态占用。
- 10054 现象（K41）：离线探测时心跳发往空端口触发 ICMP 不可达刷屏，属客户端噪声非链路故障；控制台 udp_comm 已加 SIO_UDP_CONNRESET 关闭位（2026-11-21 U3）。
