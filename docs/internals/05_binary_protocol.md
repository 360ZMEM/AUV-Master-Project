# 二进制协议：当前 Python 源码合同

核对日期：2026-11-11。事实源是 [common/protocol.py](../../common/protocol.py) 的常量、`_validate_frame`、两个 `parse_*_packet` 的实际执行表达式，以及 [common/enums.py](../../common/enums.py)。已审协议源码 SHA-256：`6ee3fbdcfec6dd12042902c5d2dc8180bf261faacd016c312368096ba5e8001e`。

本页描述当前 Python 的行为。部署固件、物理单位、坐标正负和标定尚需匹配版本的原件及独立核实；不能据此宣称 VxWorks/STM32 已兼容。旧版指南中的“小端、两字节帧头、12 个浮点参数、校验不含帧头”和“7 处已知固件偏差”均没有对应的现行源码或固件证据，本版移除这些断言。旧文本已保存在本阶段 preflight，不反写历史证据。

## 帧与校验

偏移从 0 起，`[a:b]` 左闭右开。多字节整数使用 **大端序**；转换后的 Python float 不意味着线上存储 IEEE 浮点。

| 项目 | 下行 | 上行 |
| --- | --- | --- |
| 精确长度 | 72 字节 | 145 字节 |
| 5 字节帧头 | `$CKTH`，hex `24434b5448` | `$AUV` 后接 `0x91`，hex `2441555691` |
| 帧号 / 地址 / 模式 | byte 5 / 6 / 7 | byte 5 / 6 / 7 |
| 工作指令 | byte 22 | byte 22 |
| 校验字节 | byte 69 | byte 142 |
| 校验公式 | `sum(packet[0:69]) & 0xff` | `sum(packet[0:142]) & 0xff` |
| 帧尾 | bytes 70:72，`ff ff` | bytes 143:145，`ff ff` |

长度、完整帧头、帧尾或校验不符会抛 `ValueError`；校验包括帧头。解析成功只表示通过该软件检查，不认证发送者、数据来源或网络送达。

## 主要字段与参数槽

完整 72 个公开返回字段（下行 19、上行 53）的源行、依赖字节、转换表达式、别名和条件，由 [AE-S0-02-T01 字段表](../../tools/auv_evidence/PROTOCOL_TABLE.md) 在新 derived revision 中生成。下面是便于定位的摘要；单位均为源码声明，物理含义仍待核。

| 字节范围 | 类型 / 方向 | 当前解析行为 |
| --- | --- | --- |
| 23:25 / 25:27 | int16，下行与上行 | 主 / 侧电机 RPM；下行 nominal thrust_percent 是主 RPM / main_motor_rpm_scale，默认 15，不是实测力 |
| 27:29 / 29:31 / 31:33 / 33:35 | int16，左 / 右 / 上 / 下舵 | 下行乘 0.1；上行转 float，保留整数数值，未乘 0.1；不擅自统一 |
| 35:37 | uint16，两方向 | orientation_deg = raw × 0.1 |
| 35:37 | int16，上行 | internal_pressure_psi = raw × 0.001，与 orientation 重叠，不是独立测量 |
| 37 / 38:40 | int8 / uint16，上行 | 舱温 degC / 深度 raw × 0.1 m |
| 72:78 | 三个 int16，上行 | heading / pitch / roll 各乘 0.1 deg |
| 78:86 | uint16 / uint16 / int16 / uint16，上行 | GPS 航向 / GPS 速度 / DVL 标量速度 / 离底高度，各乘 0.1 |
| 86:102 | 四个 int32，上行 | 推算经纬度 / GPS 经纬度，各乘 1e-6 deg，线上不是 double |
| 102:106 / 106 / 107 | 两个 uint16 / uint8 / uint8，上行 | 电压电流乘 0.1；SOC/SOH 保留原字节，不自行补百分比单位 |
| 114:142 | 七个 uint32，上行 | power、operation、task、sys/dev/BMS abnormal、detail；bit 语义需另核 |
| 127 / 128 / 129 | uint8，上行 | system/depth/bottom_alarm，与 sys_abnorm_info 126:130 重叠 |

两方向各有 12 个整数参数槽：前 4 个 int32，后 8 个 int16。下行起点 37/41/45/49，后续 53 到 67 每隔 2 字节；上行起点 40/44/48/52，后续 56 到 70 每隔 2 字节。

下行 Para1 别名 target_depth_m = raw × 0.1，Para2 别名 mock_amd_timestamp_us；没有线标记证明后者是实际传感器采样钟。上行 Para5–7 是 DVL 体速度 int16 × 0.001 m/s，Para8–10 是角速度 int16 × 0.001 rad/s，Para11 是地形坡度 int16 × 0.0001。上行 8:18、44:48、108:114 没有被当前 parser 读取；必须保留 raw，不能称为零或“固件保留字段”。

`ControlModeByte` 和 `WorkInstruction` 的名称/数值在枚举源码中声明，T01 保留源行；parser 也接受未知 byte。声明 `0xEE/0xEF` 不证明设备许可已开启或命令已执行。

## 原生计数器与时钟边界

| 角色 | 当前源码条件 | 不可据此推断 |
| --- | --- | --- |
| PC104 uptime | Para3 的 int32 ≥ 0，且 Para12 int16 为 `0x5453` | UTC、boot 身份、通用传感器采样时间 |
| DVL BI uptime | PC104 条件成立，Para4 int32 > 0 且 ≤ PC104 uptime | 自动同步、重启识别、signed32 回绕已展开 |
| 下行接收回显 | bytes 18:20 int16 为 `0x4543`、20:22 int16 在 0..255、Para1 接收 uptime ≥ 0 | 命令应用、独立实测 RPM/力/动作 |

回显帧号和接收 uptime 的零值可以有效；标记无效时 parser 对部分回显值返回 0，因此应同时看有效标记。PCAP 捕获时间、host 接收 monotonic/UTC、设备计数器分列，不能相互替代。8 位序号回绕、重复、重启及未知捕获丢包使精确网络丢包率不可评价。

## 离线核对入口

```bash
# 使用已安装依赖的 Python 环境；不会监听或发包
python -m pytest -q tools/auv_evidence/tests/test_protocol_table.py
python tools/auv_evidence/ae.py analyze --run EXISTING_S0_02_RUN_ID
python tools/auv_evidence/ae.py report --run EXISTING_S0_02_RUN_ID --audience both
```

读取捕获文件须先按 [PCAP 合同](../../tools/auv_evidence/PCAP.md) 核对来源/profile；bag 的 T01 仍是 topic/schema/记录时钟合同，不能冒充 UDP 字段表。当前源码变化需重新审查，不把旧 SHA 表当成新协议验收。真实报文发送和现场放行不属于本页验证，`field_release_authorized=false`。
