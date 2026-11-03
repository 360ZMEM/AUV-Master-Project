# 真实执行路径与安全审计

> 2026-11-03 基于当前源码的静态审计。`field_release_authorized=false`。本轮没有连接或操作真实 AUV。

```text
人/上位机/任务请求 → Jetson ROS 2 决策与仲裁 → auv_bridge/protocol_udp
→ PC104/VxWorks 接收与 fan-out → STM32 推力分配 → 推进器/舵机
        本轮可离线验证的边界 ↑       实际设备、固件与物理反馈需现场验证 ↑
```

| 环节 | 控制、撤权与可确认范围 | 未验证边界 |
| --- | --- | --- |
| 上位机/任务请求 | `console_soft`、`tools/manual_protocol_injector.py` 及 ROS 命令都可能产生非零请求；单机端退出不能证明下游失效 | 操作员身份、命令优先级与现场隔离 |
| Jetson/ROS 2 | `brain_linux/src/auv_bridge` 中仲裁和 guard、`auv_control` 控制器按当前源码运行；可做离线故障夹具 | 失鲜、超时、进程崩溃到实际下行撤权的同次证据 |
| PC104/VxWorks | [2026-08-22 PC104 记录](../real_deployment/15_pc104_fault_injection_and_layered_safety.md)描述零执行器故障注入与跨层同步；仅限该设备和当时配置 | 当前目标固件身份、硬件 watchdog、fan-out 接线与真实输出 |
| STM32/执行机构 | 项目协议和图纸不能证明物理输出变化；需要独立反馈 | 推力/舵面实际响应、停稳、电源保护和水域安全 |

安全动作必须按 `请求撤权 → PC104/STM32 接纳 → 执行输出变化 → 物理状态变化` 分层取证。`kill_switch.sh` 持续发 UDP ESTOP 请求，没有接纳、输出或物理反馈就不能声称急停成功。S4 收尾现用限时调用，仍只证明尝试发送；脚本异常、SIGINT/SIGTERM、网络断开和下游失联需要在现场安全方案中独立处置。

## 代码发现与处置

| 风险 | 代码证据 | 本轮处置 | 保留要求 |
| --- | --- | --- | --- |
| 前序缺失仅软警告 | `scripts/real_deployment/_lib.sh` 旧 `rd_assert_prev_stage_done` | 改为无匹配复核记录即拒绝 | 验收记录为管理门，不是防伪签名 |
| 退出即标记通过 | S0–S5 调用旧 `rd_mark_stage_passed` | 函数现只写 `COMPLETED_UNVERIFIED` | 指标与原始日志须独立审核后才能人工设 `PASSED` |
| `--i-have-physical-auv` 单独可启动 | 旧 `rd_require_real_confirm` | 实物阶段需身份、配置及授权 JSON；急停入口保留可用 | 人员隔离、实体急停、电气保护必须现场确认 |
| S4 收尾急停无限循环 | `04_closed_loop_single.sh` 原传 `--duration 1`，`kill_switch.sh` 不消费该参数 | 外层 `timeout` 限时；不把发送视为停稳 | 真实链路需反馈、故障注入及人工复核 |
| S2/S4/S5 后台或通信异常 | 脚本使用 `sleep`、`timeout` 与日志，并非闭环确认 | 阶段不能自动通过 | 需要负向故障注入、同次时钟和真实反馈 |

## 优先级

- P0：真实设备、固件、实体急停、控制输出与停稳的独立证据缺失；真实部署继续阻断。
- P0：核对 S2/S4/S5 异常退出、后台进程死亡、延迟/重复报文、ROS 崩溃与 PC104 失鲜的实际行为。
- P1：将本轮行政记录与现场签认、原始 bag、指标及设备身份形成同一 Run ID；审查 JSON 可被本地改写的信任边界。
- P2：清理各历史 SOP 中把“急停请求”写成“物理双保险”的措辞，并按实验版本保留旧记录。

Mock/VxSim 负向测试只验证软件拒绝逻辑。对真实安全能力仍标记 `PHYSICAL_VALIDATION_REQUIRED`。
