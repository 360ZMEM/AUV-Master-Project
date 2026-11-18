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
