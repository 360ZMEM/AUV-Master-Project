# 急停请求脚本与证据边界

> 当前 `field_release_authorized=false`。本页记录软件脚本行为，不构成现场急停规程。现场负责人应先准备独立于 Jetson/网络的实体急停、电气保护及人员隔离。

`scripts/real_deployment/kill_switch.sh` 对 `mock`、`vxsim` 或经显式确认的 `real` 目标持续发送 `ctrl_mode=0x01`、`work_instruction=0x02`、五路零执行请求。脚本每约 50 ms 尝试发送一帧，直到 Ctrl+C。日志记录本机发送尝试，不能证明 PC104 收到、STM32 执行或艇体停稳。

## 证据层级

| 层级 | 需要的独立证据 |
| --- | --- |
| 请求撤权 | 本机命令、发送日志、目标地址与时间 |
| 指令接纳 | PC104/STM32 同次回执或可核原始上行帧 |
| 输出变化 | 实际执行器反馈、电流/转速/舵位等测量 |
| 物理状态 | 独立运动/姿态/速度观测及现场确认 |

任何上一层通过都不能自动推定下一层。网络断开时 UDP 请求可能无法送达，Jetson 进程中断也只影响本机发送；真实设备的失联保护需按固件身份与现场原始证据单独核实。

## 离线检查

无硬件 dry-run：

```bash
bash scripts/real_deployment/kill_switch.sh --target mock --dry-run
```

现场急停时，行政授权文件不能阻塞应急脚本入口；`real` 仍需显式 `--i-have-physical-auv`。这一开关只防止误选目标，不是安全许可。真实运行命令、地址和物理处置必须由现场负责人提供并复核，本页不把软件请求当成独立救援手段。

异常、反馈缺失或时间不同步时标记 `BLOCKED`，保留原始日志与人工干预。阶段准入见[安全验收](../handover/SAFETY_ACCEPTANCE.md)，跨层发现见[安全审计](../handover/SAFETY_AUDIT.md)，协议字段见[二进制协议](../internals/05_binary_protocol.md)。
