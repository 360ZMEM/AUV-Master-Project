# Jetson `auv L0–L6` 命令手册

本文档对应当前 Jetson 仓库根目录的 `./auv` 入口。命令负责阶段路由、授权门、证据落盘和回放，不代替现场负责人对推进器、舵机、电源与人员隔离的批准。

## 1. 前置条件

```bash
cd /path/to/AUV-Master-Project
test -f /opt/ros/humble/setup.bash
./auv help
./auv doctor
./auv status
```

- ROS 主线要求 Ubuntu 22.04 + ROS 2 Humble。
- `field_release_authorized=false` 时，任何 mock、simulate 或 dry-run 结果都不能放行实物。
- `real` 阶段必须由现场负责人准备有效 `--authorization-file`，并满足上一阶段同目标、同设备/固件/配置的 `PASSED` 双复核记录。

## 2. 命令映射

| 用户命令 | simulate / mock | live / real | 对应验收阶段 |
| --- | --- | --- | --- |
| `auv L0` | 静态构建、pytest、协议往返与参考帧 | 不涉及执行器 | S0 静态预检 |
| `auv L1` | mock 回环链路审计 | fan-out 链路审计，要求前级 S0 | S1 通信审计 |
| `auv L2` | 探针模拟 | 静态执行器自检 | S2 静态执行器 |
| `auv L3` | 探针模拟 | live 暂无独立实物验收脚本，明确拒绝 | 无 |
| `auv L4` | 探针模拟 | 被动影子导航 | S3 影子导航 |
| `auv L5` | 探针模拟 | 单回路闭环 | S4 单回路闭环 |
| `auv L6` | 探针模拟 | 全自主阶段及前置硬门 | S5 全自主 |

L0–L6 的用户语义与 S0–S5 的实物脚本映射以本页为准；不要把旧 `auv run Lx` 与新 `auv Lx` 混用。

## 3. 无硬件验证

```bash
./auv L0 --target mock
./auv L1 --target mock

./auv L2 --mode simulate --channel main --value 0 --duration 0.1 --hz 5 --cycles 1
./auv L3 --mode simulate --channel main --value 0 --duration 0.1 --hz 5 --cycles 1
./auv L4 --mode simulate --channel main --value 0 --duration 0.1 --hz 5 --cycles 1
./auv L5 --mode simulate --channel heading --value 0 --duration 1 --hz 5 --cycles 1 --skip-depth
./auv L6 --mode simulate --channel main --value 0 --duration 1 --hz 5 --cycles 1
```

模拟结果使用 `PASS_SIM` 等状态并明确标记 `delivery=simulated`，不能作为执行器反馈或现场验收。

## 4. 实物阶段

以下示例只说明命令格式，不构成执行授权。执行前设置与授权文件一致的设备/固件身份：

```bash
export RD_PHYSICAL_DEVICE_ID="<现场设备身份>"
export RD_FIRMWARE_ID="<PC104/设备固件身份>"
```

授权 JSON 必须匹配 `target=real`、当前 stage、Git/子模块/配置、设备/固件身份、`previous_run_id`、双复核和未来带时区的 `expires_at`，并由现场负责人将 `field_release_authorized` 设为 true。

```bash
./auv L1 --target real \
  --i-have-physical-auv \
  --authorization-file /absolute/path/authorization.json

./auv L2 --mode live --allow-live \
  --i-have-physical-auv \
  --authorization-file /absolute/path/authorization.json \
  --duration 30

./auv L4 --mode live --allow-live \
  --i-have-physical-auv \
  --authorization-file /absolute/path/authorization.json \
  --duration 60

./auv L5 --mode live --allow-live \
  --i-have-physical-auv \
  --authorization-file /absolute/path/authorization.json \
  --duration 60

./auv L6 --mode live --allow-live \
  --i-have-physical-auv \
  --authorization-file /absolute/path/authorization.json \
  --duration 60
```

L2、L4–L6 live 会登记阶段进程组；安全 stop 可终止整组、停止 fan-out/bridge，再发送独立 UDP ESTOP。L3 live 会拒绝，避免人工直驱缺少独立验收。

## 5. 安全 stop

```bash
./auv stop
./auv stop --once
```

- 默认命令持续发送零值 ESTOP，直到 Ctrl+C。
- `--once` 只发送一帧，无接收确认，也不证明执行器停稳。
- 软件 stop 不是实体急停；实体急停和人员隔离始终优先。

## 6. 记录、回放和报告

阶段脚本证据位于 `log/real_deployment/<时间_阶段_target>/`；L2–L6 probe 位于 `.runtime/auv/runs/LxJ-<日期>-<序号>/`。

```bash
./auv review list
./auv review show <runID>
./auv review plot <runID>
./auv review report <runID>
./auv review report <runID> --format both
./auv review push-run <runID> <user@host:destination/>
```

- `plot` 支持旧遥测 JSONL、probe JSONL、S2 polarity CSV 与 S0/S1 日志。
- 无可绘制数据时明确失败，不生成零帧空图。
- `report --format both` 生成 HTML 和 PDF；PDF 需要 `wkhtmltopdf`。
- 历史导入记录标记 `IMPORTED_LEGACY_SNAPSHOT`，其 gates 只是采集当时快照。

## 7. 验收边界

- 阶段脚本结束通常只产生 `COMPLETED_UNVERIFIED`。
- 下一阶段准入要求匹配身份的 `PASSED` 记录、证据 SHA256 和两个不同复核人。
- 当前代码与文档不证明 L5 指标、STM32 ID2/3/4、实体停稳或全自主现场放行。
- 任何异常先执行 `./auv stop`；涉及实体安全时直接使用实体急停。
