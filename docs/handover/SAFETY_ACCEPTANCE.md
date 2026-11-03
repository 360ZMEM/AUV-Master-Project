# 阶段准入与验收判据

> 默认 `field_release_authorized=false`。本文件描述行政与软件门禁；实际接入必须另行完成实体急停、电气保护、人员隔离和现场负责人签认。本轮未签发实艇许可。

## 记录语义

`scripts/real_deployment/00_static_preflight.sh` 至 `05_full_autonomy.sh` 在 `log/real_deployment/<run_id>/acceptance.json` 写入记录。状态为 `NOT_RUN / RUNNING / COMPLETED_UNVERIFIED / PASSED / FAILED / BLOCKED`。脚本只写 `RUNNING` 与 `COMPLETED_UNVERIFIED`，从不自动写 `PASSED`。旧 `passed.flag`、退出码 0、日志存在或 Mock/离线报告不能单独表示通过。

每项正式 `PASSED` 需人工写入同次 run 的 `test_evidence`（相对路径及 SHA-256）、`operator_review`、`safety_review` 和空 `blocking_failures`；审核者须核实命令、目标、原始日志、指标、配置、设备与固件及独立反馈。`rd_acceptance.py` 校验结构和哈希，**不认证审核者身份**，因此还必须保留独立的现场签字及不可篡改归档。

```json
{
  "run_id": "<generated>",
  "stage_id": "S0_static_preflight",
  "target": "mock",
  "git_commit": "<generated>",
  "submodule_commits": {},
  "config_hash": "<generated SHA-256>",
  "physical_device_id": null,
  "firmware_identity": null,
  "dry_run": false,
  "test_evidence": [{"path": "03_protocol_roundtrip.log", "sha256": "<reviewed SHA-256>"}],
  "operator_review": {"reviewer": "<name>", "reviewed_at": "<ISO-8601>", "decision": "approved"},
  "safety_review": {"reviewer": "<different name>", "reviewed_at": "<ISO-8601>", "decision": "approved"},
  "status": "PASSED",
  "blocking_failures": []
}
```

下一阶段只接受同 `target`、同 Git/子模块/配置哈希、同设备/固件身份、证据文件哈希有效且已双人复核的前序 `PASSED`。`dry_run=true` 或旧 `passed.flag` 一律不能放行。Mock、VxSim、real 不能互相替代。S0 可执行静态检查，但 S1 仍需 S0 的独立验收。

## real 目标

真实阶段还需 `--i-have-physical-auv --authorization-file <JSON>`，并设置 `RD_PHYSICAL_DEVICE_ID`、`RD_FIRMWARE_ID`。授权 JSON 必须匹配 `stage_id=当前阶段`、`target=real`、Git/子模块/配置/设备/固件、`previous_run_id=前序复核 run`、双人复核、未来带时区的 `expires_at`，且由现场批准后将 `field_release_authorized` 明确设为 true。单个 CLI 开关或 Agent 生成的文件不能代表现场授权。`kill_switch.sh` 作为应急请求入口保留，不经行政文件阻挡，但其发送结果仍不能证明停稳。

## 验收缺口

| 阶段 | 最低人工核查 | 缺少时 |
| --- | --- | --- |
| RD-S0 | 构建、协议单测、同版配置和源码状态 | `BLOCKED` |
| RD-S1 | 原始上下行帧、字节序、时间基准、设备身份 | `BLOCKED` |
| RD-S2 | 每路实际反馈、极性、死区、停止与人员隔离 | `PHYSICAL_VALIDATION_REQUIRED` |
| RD-S3 | 被动模式未夺权、同源时钟、独立导航参考 | `PHYSICAL_VALIDATION_REQUIRED` |
| RD-S4 | 接管、撤权、输出变化、物理状态、故障回退 | `PHYSICAL_VALIDATION_REQUIRED` |
| RD-S5 | 全流程同次 bag、现场人工干预和独立复核 | `PHYSICAL_VALIDATION_REQUIRED` |

中断、失鲜、超时、异常退出和网络断开均须按[安全审计](SAFETY_AUDIT.md)的四层链路记录，不能把本机进程停止或 UDP 零帧写成物理停机。
