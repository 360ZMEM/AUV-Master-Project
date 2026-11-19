# AUV 硕士研究项目协作约定

本仓库共享于 Linux、macOS 和 Windows；按当前机器实际具备的能力开展论文、文献、仿真、ROS2、上位机与答辩工作，不再按操作系统划分职责。先确认环境和任务所涉目录，再读该目录中的 `AGENTS.md`、README 和现行验收记录。历史平台指南已归档在 Git 历史中，不作为当前状态。

最短接手路径是 `AGENTS.md → README.md → docs/INDEX.md → 当前模块文档 → 代码/测试`。ROS 主线的机器前提为 Ubuntu 22.04 LTS + ROS 2 Humble；项目依赖可以另行安装，不能把操作系统或 ROS 的存在当作 Agent 可自行保证的结果。

## 论文与证据

- 每次撰写或修改论文、中期报告、附录，补充实验图片，或将常规实验结果纳入论文结论前，先读[论文写作与图像制作规则](docs/thesis/WRITING_AND_FIGURE_RULES.md)的相应部分；用户后续给出的写作或图像修改原则随同任务补入该文件。该规则与当前 TeX、原始证据和现行验收记录一起使用。

- 主论文权威正文是 `thuthesis/data/auv-chap01.tex` 至 `auv-chap06.tex` 及同目录附录；`docs/thesis/paper/` 是历史写作材料，不可反向覆盖 TeX。共同书目是 `thuthesis/ref/auv-references.bib`。当前构建入口与产物见根 `Makefile`、`thuthesis/Makefile` 和 `docs/thesis/AUV_THESIS_BUILD_RELOCATION_20261017.md`。
- 中期报告以 `thuthesis/middle/`、`docs/middle-defense/ACCEPTANCE.md`、`CONTEXT.md`、`OUTLINE.md` 为准；PPT 版本和图像来源见 `PPT制作/README.md`。图源、生成脚本、数据口径、PDF/PNG 发布变种应互相可追溯；论文引用的图像使用相对路径。
- 区分离线模型、仿真、ROS2 联调、目标平台与真实水下任务的证据等级。不得把仿真成功写成实艇验收，或把未验证的指标写成已达到。现场放行保持 `field_release_authorized=false`，直到有相应真实证据和独立验收。运行边界先读 `docs/JETSON_DEPLOYMENT_CONTEXT.md` 和相关实验验收文档。
- 文献记录必须区分可核来源、人工待核和历史缓存。修改 Bib/正文后检查引用键、构建结果及实际 PDF；不能以机器审计代替最终人工核对。

## 代码与实物边界

S0–S6 的精简记录、实施说明和资产 PDF 见[阅读入口](docs/auv-evidence-review/README.md)，实物续接使用[交接单与会话模板](docs/auv-evidence-review/HARDWARE_HANDOFF.md)。沿用原实验编号和原始 PLAN/OUTPUT；当前仍为 `field_release_authorized=false`。

- 修改运行命令、依赖或阶段判据时同步更新 `docs/INDEX.md`、相应模块文档和验收记录；离线单元测试和 Mock smoke 是最低验证，不得代替 HIL 或现场验收。
- 未经现场授权，不向真实 AUV 发送控制报文，不启动执行机构，不烧写或重启 PC104/STM32，不修改电池、电源或继电器，也不通过 Telnet 操作真实设备。
- `scripts/real_deployment/` 的脚本完成、进程退出和 `passed.flag` 均不自动构成验收通过。真实阶段需要匹配设备、固件、配置、前序证据及独立人工复核；软件门禁不能替代实体急停和人员隔离。

## 每项任务的 Git 分流与收尾

1. 开始前检查根仓库和相关子模块的 `git status`、未跟踪文件、远端差异；尊重其他会话的并行修改。按“源码与正式交付”“可再生成证据/缓存”“本地私有材料”分类，不凭未跟踪状态直接删除或提交。
2. 只暂存本任务确认的路径，审查 `git diff --cached --stat` 和文件清单。正式论文/中期报告 PDF、被引用的图像和大二进制交付走 Git LFS；日志、渲染缓存和旧版导出优先用窄范围 `.gitignore` 排除。专利目录及其草稿只留本地，不提交；含专利内部内容的未审 PPT 亦不提交。不要使用无范围的 `git add -A`。
3. 对可再生成物清理或忽略，对不可恢复的证据保留本地并记录位置。不得重置、覆盖或删除其他会话的实质更改。验证改动所需的构建、测试与 LFS 指针，再提交、推送；如果推送受阻，明确记录本地提交与阻塞原因。
4. 任务结束保持根仓库及相关子模块工作区干净。唯一常设例外：根目录临时 `.txt`、`.md` 可以保留未跟踪，不自动忽略也不提交，包括本地保留的《中期报告codex指引.md》《开发进展roadmap.md》。若用户明确要求保留其他未提交工作，单独说明。

跨平台执行只使用当前环境可验证的工具；不沿用旧机器的路径、软件版本和成功记录。科研图像先检查可读性、标注、数据口径和源文件；网页/文献检索核对原始来源。提交前确保所有关键文件可由另一台机器取得或按文档再生成。

## Jetson Orin NX 实物部署补充

本节仅适用于实际承担 Jetson/PC104 实物部署的机器与任务。仓库通用的论文、证据和 Git 规则仍适用；本节的机器状态须以 `docs/JETSON_DEPLOYMENT_CONTEXT.md` 和现场复核为准。不得把 PVS 数字孪生结果写成真机验收。

### 接手顺序与环境

1. 先读 `docs/JETSON_DEPLOYMENT_CONTEXT.md`、`README.md`、`docs/INDEX.md`。
2. 实物阶段读 `docs/real_deployment/INDEX.md` 和 `00_principles.md`；电缆巡检读 `08_cable_inspection_io_contract.md`；PC104 端口与时序读 `12_pc104_timing_port_forward_and_fanout.md`；handoff 读 `13_physical_handoff_next_plan.md`。
3. 核实本机的 Jetson 型号、功耗模式、ROS 2 环境和依赖后再运行。历史复核条件为 Orin NX、Linux/aarch64、ROS 2 Humble、25 W/8 核；历史 PVS + `protocol_udp` + ROS2 brain + cable tracking + rosbag 链路不等于当前机器已通过。历史记录称本机未安装 HoloOcean，运行前重新检查。
4. ROS2 Python/节点测试前，在确认路径存在后加载 `/opt/ros/humble/setup.bash` 与 `brain_linux/install/setup.bash`。依赖、ABI、MPC 基准和 smoke 结果以部署上下文及实际命令复核。

### 实物阶段、安全与数据边界

按 `S0 → S1 → S2 → S3 → S4 → S5` 顺序推进，不跳级：S0 静态构建、协议 roundtrip 与 dry-run；S1 电机断电的 UDP/协议审计；S2 上架逐路执行器与急停验证；S3 入水人驾及 Jetson 影子计算；S4 受控单回路闭环；S5 条件满足后的受限全自主。每阶段保存对应原始证据；软件测试不得代替现场放行。

- 默认使用 `--target mock`。只有现场人员、设备、前序阶段和独立急停均已就绪并获得授权时，才使用 `--target real --i-have-physical-auv`；实物阶段先 dry-run。非零执行器测试必须有人在场。
- 异常时先独立急停再诊断。历史方案的 `kill_switch.sh` 以 20 Hz 发送零推力 ESTOP，PC104 失联保护为第二道保险；运行前核实脚本、频率和固件行为。
- 实物专属参数放在 `brain_linux/config/params.protocol_udp_arbiter.real.yaml` 或明确的现场 override，随 run 保存快照；不为实机修改 PVS 默认配置。
- 真实电缆巡检在线输入限于真实先验、`/auv/state/filtered`、`/auv/sensors/magnetic`、可用的真实声呐和经标定的估计外参。不得消费 `ground_truth.*`、`evaluation_*`、`sensor_extrinsics_truth.*`，或用真值外参代替标定。
- 保留 `/auv/control/setpoint`、`/auv/cable/tracking`、`/auv/cable/diagnostics` 和 `/auv/sensors/magnetic_extrinsics_status` 的 bag 证据。闭环前将真实标定写入新配置，用 `tools/verify_mag_extrinsics_bag_proof.py` 核查估计外参与真值隔离。
- `config/bridge_params.protocol_udp.pvs.yaml` 仅用于 PVS；`brain_linux/config/params.protocol_udp_arbiter.real.yaml` 决定真机 PC104 目标与限幅；`brain_linux/config/cable_tracking.yaml` 管理电缆先验；`console_soft/.../console_config*.yaml` 管理 GUI 端口与订阅。fan-out 场景下 GUI 不直接占用低端口。
- `MANUAL_OVERRIDE` 锁存后，ROS2 `AutonomyGuard` 仅由 `CLEAR_FAULT (0x91)` 清除。该指令影响 VxWorks 故障状态，现场须记录 GUI 的持续发送行为。

### PC104 时序和证据口径

- `10021:21/udp` 容器映射不会自动接住固定发往宿主机 `21/udp` 的上行；须有宿主机 relay 或明确修改固件目标端口。
- 最小干扰时序基线为 host full-duplex relay 加容器 timing probe；ROS2/GUI 并发或下行门控才启用 fan-out。fan-out 的测量不能当作物理时延基线。
- 无 firmware echo 或可验证共享时钟时，只报告到达间隔、frame gap、丢包估计、PC104 uptime 单调性及 relay/Docker 拓扑；不报告 Jetson–PC104 单程物理时延、RTT 或闭环总时延。历史 30 s host-relay 记录为 450 帧、到达间隔 p95 85.710 ms，仅证明上行进入容器，使用前核查原始证据。
- 需要单程 latency 时新增 firmware echo 或误差可验证的共享时钟，并保存 relay/tcpdump 原始记录。

每个实物 handoff run 保存机器可读 bundle：`command.txt`、`environment.txt`、`network_snapshot.txt`、`git_snapshot.txt`、`config_snapshot/`、`logs/`、`rosbag/`、`raw/`、`metrics.csv`、`failure_events.csv`、`status.json`、`report.md`。`status.json` 至少记录 `contract_complete`、`valid_run_count`、`blocking_failures`、`safe_shutdown_confirmed` 及单程/往返时延声明；无证据时相应声明为 `false`，不可观测值写 `not_observed`。进程退出码、非空 MCAP 和截图均不能独自证明验收。

论文与交接中区分 PVS/protocol_udp 数字孪生链路、已观测的 PC104 host-relay 上行、以及尚未证明的真实海缆精度和全自主海试。DL/T 风格评分不等于工业验收；S4 不等于 S5。

### 本机提交与同步 `origin/main`

`origin` 的 `main` 是共享主线。Jetson 对本文件的长期补充只提交在本机分支 `jetson/local-agents`，不要推送该分支到共享 `origin/main`。`AGENTS_old.md` 是本机历史备份，使用 `.git/info/exclude` 忽略；不要用无范围的 `git add -A`。

同步前先检查 `git status --short --branch`、相关子模块、`git remote -v`，并执行 `git fetch --prune origin`。确认本机工作区干净且 `main` 可快进后：

```bash
git switch main
git merge --ff-only origin/main
git switch jetson/local-agents
git rebase main
LFS_SKIP_SMUDGE=1 git submodule update --init --checkout -- AUV-Master-Mag
git status --short --branch
```

如共享主线也改动 `AGENTS.md`，在 rebase 冲突处人工合并通用规则与本节，再 `git add AGENTS.md && git rebase --continue`；不要整份选取某一侧。同步前审计本机实物配置、证据和他人工作区改动，必要时具名备份。若本机当前分支已有后续提交，先记录完整哈希并检查其范围；重写已共享的历史须另行协调。Git 历史同步后单独核查子模块；需要实体图像时运行 `git -C AUV-Master-Mag lfs pull`，若网络失败则记录缺失资产后重试。

修改主线命令、阶段判据或结论边界时，更新 `docs/JETSON_DEPLOYMENT_CONTEXT.md`、相关 `docs/real_deployment/` 文档和索引；单次实验写入 `docs/experiment/` 或 run bundle。提交前检查暂存文件、相关 dry-run 与静态检查。
