# 实物部署 — 五阶段路线图（详尽 SOP 体系）

> 本目录是实物部署的设计路线与历史 SOP。当前 `field_release_authorized=false`；软件脚本、Mock/VxSim 与历史记录均不构成现场放行。实际接入必须先由现场负责人核实[安全验收与阻塞条件](../handover/SAFETY_ACCEPTANCE.md)。

---

## 文档结构

| # | 文件 | 你在做什么时读它 |
|---|------|------------------|
| 0 | [00_principles.md](00_principles.md) | 上电之前 — 理解三大战术 + 三大架构智慧 + 本仓库的三条铁律 |
| 1 | [01_stage1_link_audit.md](01_stage1_link_audit.md) | **S1 通信审计**（不插电机电缆） |
| 2 | [02_stage2_static_actuator.md](02_stage2_static_actuator.md) | **S2 静态执行器自检**（上架不入水） |
| 3 | [03_stage3_shadow_navigation.md](03_stage3_shadow_navigation.md) | **S3 影子导航**（入水但 Jetson 不接管） |
| 4 | [04_stage4_closed_loop_single.md](04_stage4_closed_loop_single.md) | **S4 单回路闭环**（恒定 setpoint 验证） |
| 5 | [05_stage5_full_autonomy.md](05_stage5_full_autonomy.md) | **S5 全自主巡检**（行为树 + ros2 bag） |
| 6 | [06_kill_switch.md](06_kill_switch.md) | 任何时候 — 急停操作与"双保险"分工 |
| 7 | [07_param_diff_sim_vs_real.md](07_param_diff_sim_vs_real.md) | 阶段切换 — 参数差异速查（仿真 vs 真机） |
| 8 | [08_cable_inspection_io_contract.md](08_cable_inspection_io_contract.md) | 电缆巡检部署时的输入/输出契约与磁外参要求 |
| 9 | [09_dlt1278_digital_twin_outputs.md](09_dlt1278_digital_twin_outputs.md) | DLT1278 风格数字孪生产物、评分字段和导出物 |
| 10 | [10_sim_vs_real_link_and_wrapper_map.md](10_sim_vs_real_link_and_wrapper_map.md) | 仿真 / 真机链路区别、配置分层、fan-out 用法与 wrapper 接入建议 |
| 11 | [11_sensor_wrapper_ip_coordination.md](11_sensor_wrapper_ip_coordination.md) | Jetson 侧多个真实传感器 wrapper 的 IP/网段规划、主仓 override 规则与故障定位顺序 |
| 12 | [12_pc104_timing_port_forward_and_fanout.md](12_pc104_timing_port_forward_and_fanout.md) | PC104/AMD 物理 UDP timing 的宿主机端口转发与 fan-out 取舍 |
| 13 | [13_physical_handoff_next_plan.md](13_physical_handoff_next_plan.md) | 实物 handoff 下一步优先级、01-05 阶段映射与论文未验证边界 |
| 14 | [14_pc104_firmware_echo_timing.md](14_pc104_firmware_echo_timing.md) | PC104 固件时间戳回显、300 s 双脑 UDP 实测、ES-EKF 时间信息价值与实验边界 |
| 15 | [15_pc104_fault_injection_and_layered_safety.md](15_pc104_fault_injection_and_layered_safety.md) | PC104 telnetd 故障注入、Bit5/13/14 跨层同步、30 min 零执行器稳态与边界 |

---

## 五阶段串图

```
S0 静态自检 (00_static_preflight.sh)
       │  colcon build + pytest + 协议自检（无网络无硬件）
       ▼
S1 通信审计 (01_link_audit.sh)
       │  $AUV 上行字节序/scale/p95；$CKTH 下行 0xEF 握手
       ▼
S2 静态执行器自检 (02_static_actuator.sh)        ── 上架不入水
       │  5 路通道极性 + 死区；填回 physics_config.yaml
       ▼
S3 影子导航 (03_shadow_navigation.sh)             ── 入水
       │  passive_mode:=true；人驾，Jetson 算但不发；RMSE 阈值
       ▼
S4 单回路闭环 (04_closed_loop_single.sh)          ── Jetson 接管
       │  Setpoint 恒值；超调/稳态误差/响应时间
       ▼
S5 全自主巡检 (05_full_autonomy.sh)               ── 行为树释放
          ros2 bag record -a；DLT+1278 巡检剖面对接
```

阶段脚本现在写入 `log/real_deployment/{ts}_{stage}_{target}/acceptance.json`，执行结束仅为 `COMPLETED_UNVERIFIED`。旧 `passed.flag` 不再参与准入；下阶段需要同目标、同 Git/子模块/配置/设备/固件身份的 `PASSED` 记录、原始证据哈希与双人复核。详见[安全验收](../handover/SAFETY_ACCEPTANCE.md)。

---

## 三种 target

| target | 用途 | 所需硬件 | 额外开关 |
|--------|------|----------|----------|
| `mock` | 默认；本机回环 + sim_holoocean 假 AMD | 无 | — |
| `vxsim` | VxWorks 仿真器（本机另一进程） | 无 | 仿真器未随当前仓库提供，需另行核实来源和版本 |
| `real` | 真实 AUV PC104 | 有 | `--i-have-physical-auv`、现场授权记录及独立物理准入 |

通用参数：`--target {mock,vxsim,real}` `--duration N` `--dry-run`。实物阶段还要求 `--i-have-physical-auv --authorization-file <JSON>` 及匹配的设备/固件环境身份；单个命令行开关不能代替现场批准。

---

## 最小启动命令（mock，零硬件）

```bash
cd /path/to/AUV-Master-Project

# 0. 静态自检
bash scripts/real_deployment/00_static_preflight.sh

# 后续阶段仅做无网络 dry-run；真实运行必须先取得上一阶段独立验收
for stage in 01_link_audit 02_static_actuator 03_shadow_navigation 04_closed_loop_single 05_full_autonomy; do
  bash "scripts/real_deployment/${stage}.sh" --target mock --dry-run --duration 30
done
```

`--dry-run` 只检查命令路径，不产生通过记录。真实设备操作不能由此命令序列推导。

---

## 与既有文档的关系

- **明线速记**: [user-guide/08_real_hardware_sop.md](../user-guide/08_real_hardware_sop.md) — 6 步表格，5 分钟读完
- **本目录（详尽路线图）**: 分阶段 SOP 与专项拓扑决策文档，逐项照单执行
- **过程日志**: [docs/experiment/real_deployment/](../experiment/real_deployment/) — 每次跑出来的命令实录与发现
- **配置参数地图**: [user-guide/09_config_reference.md](../user-guide/09_config_reference.md)

---

## 三条铁律（本会话固化）

1. **完全向后兼容**：所有新 shell/工具/文档都不动主线 launch/yaml/start_*.sh，仅新增正交。
2. **静态验证优先**：每个 shell 都支持 `--dry-run`；提交前先全 mock dry-run 一遍。
3. **mock AMD 默认**：`--target` 默认 `mock`；`real` 需要匹配的现场授权记录，且仍须实体安全措施。

---

## 标准依据

- [自主式水下航行器设计方案 2021.5.28](../../标准文档/自主式水下航行器设计方案2021.5.28.md) — AUV 物理 spec
- [软件通信协议](../../标准文档/软件通信协议.md) — `$CKTH` 72B 下行 / `$AUV` 145B 上行
- [VxWorks 最新协议](../../标准文档/VxWorks最新协议.md) — PC104 端解析约束
- DLT+1278—2025 海底电力电缆运行规程 — 在 `标准文档/` PDF（巡检任务工程依据）
