# 文档与实物安全治理实绩

> 2026-11-03，本轮基线：`governance/knowledge-safety-20261103` 从 `db8cce2` 建立，原 main 相对本地 origin/main ahead 2 / behind 0（未 fetch）；子模块 pin 为 `AUV-Master-Mag@c71ca94`、`hardware_wrappers/fangkong_adc@4439784`。工作区已有论文/图像修改、`docs_new/` 38 个删除标记和本地未跟踪材料，均非本轮清理对象。

## 对照计划的实际工作

| ID | 实际变更 | 结果与边界 |
| --- | --- | --- |
| GOV-01 | 重写根 README 的平台前提、仓库地图与本地 PVS smoke；新增 `docs/user-guide/00_install.md` | 明确 Ubuntu 22.04 + ROS 2 Humble 是机器前提，项目层依赖可安装；旧 Jetson 绝对路径不再是当前命令 |
| GOV-02 | 将 `docs_old/01_getting_started/02_quick_install.md` 中有效依赖信息筛入安装页；逐份对比 32 个 `docs_new`/`docs_old` Markdown | 19 份字节一致、13 份仅换行不同；未直接采用全局 pip、Foxglove stub、旧路径或未经复核的 PVS pin。其余内容尚未与当前 `docs/` 完成语义合并 |
| GOV-03 | 重写 `docs/INDEX.md`、快速开始和修正 `docs/user-guide/INDEX.md` 的编号链接 | 现行入口统一在 `docs/`；旧 `prompt.md` 链接删除 |
| GOV-04 | 根 AGENTS 增加全仓代码/实物边界，`docs/AGENTS.md` 改为文档治理职责 | 阅读路径与责任分明 |
| GOV-05 | `tools/rd_acceptance.py`、`_lib.sh` 与 S0–S5：结构化记录、双人复核字段、证据哈希、前序匹配、实物授权文件及 `previous_run_id` 绑定 | 旧 `passed.flag`、退出码、dry-run 均无法自动晋级；JSON 管理门不能认证审核者或证明物理安全 |
| GOV-06 | S4 急停收尾调用改为外层 1 秒 `timeout`；S2 real dry-run 不再等 ENTER | 只修正本机脚本流程；真实接纳、输出变化和停稳仍未验证 |
| GOV-07 | 新增 `STAGE_MAPPING.md`，分别定义 RD 与 AE 编号 | AE 本地未跟踪资料仅作编号参考，未提交或改写 |
| GOV-08 | 新增 `CLEANUP_MANIFEST.md`，保留 `docs_old/` 与并行 `docs_new/` 删除 | 本轮实际删除 0 个文件、0 段辅助代码；未证明无价值前不破坏 |
| GOV-09 | 更新实物 INDEX、S1–S5 前序条件、急停说明、安全审计/验收页及配置速查；将实物专题中 52 处旧机器 `file://` 引用改为可解析的仓库相对路径或明确缺失 | 移除“软警告即可继续”和“发送=物理停稳”的当前说法；旧实验日志保留日期语境 |
| GOV-10 | 新增 `tools/docs_governance.py` 与资产/引用 JSON | 机器索引包含路径、标题、owner、commit、验证时间、引用、分类、动作与理由；历史断链单列 |

## 测试与验证

- 本机 `lsb_release -ds` 为 Ubuntu 22.04.5 LTS；`ros2 pkg prefix rosbag2_storage_mcap` 为 `/opt/ros/humble`。这是当前机器状态，不是跨平台保证。
- 初次直接运行桥接测试因未 source ROS 安装空间而在收集阶段出现 4 个 `ModuleNotFoundError: auv_bridge`，未计通过。随后 `source /opt/ros/humble/setup.bash; source brain_linux/install/setup.bash`，运行 `python3 -m pytest -q tests/test_rd_acceptance.py tests/test_protocol_contract.py tests/test_protocol_debug.py brain_linux/src/auv_bridge/test/test_autonomy_guard.py brain_linux/src/auv_bridge/test/test_estop_safety_lock.py brain_linux/src/auv_bridge/test/test_arbiter.py brain_linux/src/auv_bridge/test/test_passive_mode.py`：**44 passed**。新增负向用例覆盖伪造旧 flag、目标混用、旧 Git/配置/固件、dry-run、缺复核、缺证据、篡改证据、过期授权、同一人双重审核与前序 run 绑定。
- `bash -n scripts/real_deployment/*.sh` 与 Python `py_compile`：通过。
- S0–S5 `--target mock --dry-run`：脚本命令路径通过，均记录为 `COMPLETED_UNVERIFIED` 且 `dry_run=true`，不发真实网络报文；急停脚本的 Mock dry-run 也通过，但不生成阶段验收记录。
- `01_link_audit.sh --target real --i-have-physical-auv --dry-run`：因缺现场授权文件按预期拒绝；`01_link_audit.sh --target mock --duration 1`：因无独立复核 S0 记录按预期拒绝。
- `python3 tools/docs_governance.py --write --check-active` 与 `--check-entries`：508 份 Markdown 入索引；活动文档内部断链 0，历史/待核断链 45；历史 `file://` 本地路径 1078 处单列，外部链接 534 处未联网核验。32 份 `docs_new`/`docs_old` Markdown 比较结果保存 `DOCS_OLD_COMPARISON.json`。
- `python3 tools/check_thesis_paths.py`：权威章节/附录 7 个 TeX 文件、49 个图像引用均存在；88 个引用键在共享 Bib 中存在。未替代 TeX 构建、PDF 视觉检查和人工文献核查。
- 首次按 README 草案做 20 秒 PVS/MCAP smoke：进程退出 0、bag 有效 19.31 秒/1655 条，但 tracking 与 setpoint 为 0；判为业务 smoke **失败**，原始包位于 `.auv_data/bags/20261103_224149/rosbag`。
- 将观察窗口改为 60 秒、录制前等待 8 秒、收尾宽限 15 秒后复测：PVS 源码 `695c673ea6aed3d3e3e09889a02241dc54043abd`，bag 有效 59.45 秒/21249 条，`/auv/sensors/magnetic` 2442、`/auv/cable/tracking` 408、`/auv/control/setpoint` 821，业务 smoke **通过**；原始包 `.auv_data/bags/20261103_224423/rosbag`。ROS 节点收尾仍出现 context invalid 日志，未宣称关闭流程完全干净。

## 仍需复核

- P0：没有真实执行器、实体急停、电气隔离及水域验证；`field_release_authorized=false`。
- P0：实物控制路径的异常退出、ROS 崩溃、网络中断、PC104 失鲜和输出反馈尚未形成当前同次证据。涉及执行行为的补丁仅在治理分支离线验证，不能作为生产安全版本发布。
- P1：历史 `docs_old/` 其余 31 份文件当时尚未核查；已由下方 2026-11-03 后续核查及[逐文件记录](DOCS_OLD_REVIEW.md)关闭。历史设计想法若重新采用，仍须按同版代码和证据复核。
- P1：`docs_new/` 的删除是本轮开始前已存在的并行工作区变更，未纳入本轮提交；Git HEAD 仍含该旧入口。`docs/INDEX.md` 已明确当前权威，但旧树的最终归档/删除需由其修改方核对后单独提交。
- P1：全仓历史文档的 45 处断链及 1078 处本地 `file://` 路径在资产索引中分列；当前入口与活动文档保持无断链，历史来源按原版本核实后逐批修复。
- P2：PVS 上游精确版本及各可选视频/论文工具需按实际实验 run 固定，而非以旧指南推断。

从[交接总览](HANDOVER.md)和[计划编号](GOVERNANCE_PLAN.md)继续；每项完成后在本页写实际命令、退出状态、证据和剩余限制。

## 2026-11-03 `docs_old/` 后续核查

用户要求检查后直接清理被忽略的旧镜像。已核查 32 份 Markdown 与现行主题入口，并记录每份用途和限制于 [DOCS_OLD_REVIEW.md](DOCS_OLD_REVIEW.md)。旧 Para11 占用表与 `common/protocol.py` 不符，旧极性表和 PID 指南的 pitch 定义互相冲突；不把这些历史说法迁成当前事实。已删除本地 `docs_old/` 的 38 个文件，保留 Git 旧版本和比较快照。`docs_new/` 原有 38 个删除标记未纳入本次清理。重建索引后共有 477 份 Markdown、5 处历史或待核断链、0 处活动文档断链；历史设计想法在具体采用前仍需同版验证。

## Git 交付状态

本轮 45 个治理文件已选择性暂存并提交为本地分支 `governance/knowledge-safety-20261103` 的 `0db6d0c`；`docs_new` 删除、论文/LFS 图像与其他未跟踪材料均未纳入。`git fetch --no-tags origin` 成功，提交前相对 `origin/main` 为 ahead 2 / behind 0。推送该分支失败：SSH 推送端 `ssh.github.com:443` 返回 `Connection refused`；尝试无交互 HTTPS 时缺少 GitHub 用户凭据，报 `could not read Username`。因此治理提交目前仅在本地；不得宣称远端已有该分支。此段为推送失败记录的后续本地补充提交，最终 HEAD 以 `git log -1` 为准。

> 2026-11-18 后续状态：旧 `docs_new/` 跟踪删除在本次分支收敛中提交，理由和恢复入口见 [清理清单](CLEANUP_MANIFEST.md)。上段描述的是 11 月 3 日治理提交时的状态；当前分支、远端和合并结果以本次 Git 实际记录为准。
