# 文档与实物安全治理计划

> 事实源顺序：当前代码 → 同版测试/原始数据 → 特定设备记录 → 设计意图 → 历史资料。状态词见 [docs/INDEX](../INDEX.md)。

| ID | 原始问题 / 事实源 | 决定与目标 | 风险、验收及下一入口 |
| --- | --- | --- | --- |
| GOV-01 | 根 README 含旧机器路径、缺失依赖旧结论；`common/env_utils.py`、本机检查 | 改为平台前提和离线 quickstart；`README.md`、`user-guide/00_install.md` | 检查平台命令及 smoke 参数；跨机不可沿用本机依赖状态 |
| GOV-02 | `docs_new` 在本轮前已被标记删除，`docs_old/01_getting_started/02_quick_install.md` 有安装线索 | 有效内容筛入 `docs/user-guide/00_install.md`；2026-11-03 逐文件核查后删除本地旧镜像 | 32 份旧 Markdown 与 HEAD 的差异见 `DOCS_OLD_COMPARISON.json`；现行用途、风险和 Git 恢复方法见 [DOCS_OLD_REVIEW](DOCS_OLD_REVIEW.md) |
| GOV-03 | `docs/INDEX.md`、`docs/user-guide/INDEX.md` 曾指不存在的无编号路径；README 指缺失 `prompt.md` | 唯一入口 `docs/INDEX.md`，修正当前入口链接 | `tools/docs_governance.py --check-entries`；全仓遗留链接继续逐项修复 |
| GOV-04 | 根与 docs AGENTS 重复主线命令且旧绝对路径 | 根管 Git/证据/硬件，docs 管文档与图源 | 对照两个文件、当前模块文档；避免改变论文事实源 |
| GOV-05 | `passed.flag` 与退出码可能被误作正式通过；`_lib.sh` 和 S0-S5 | 结构化记录、匹配前序证据、真实授权门；`tools/rd_acceptance.py` | 离线负向测试 + mock dry-run；实际控制行为变更仍需独立现场复核 |
| GOV-06 | S4 急停调用旧 `--duration` 实际未限时；`kill_switch.sh` 为持续发送 | 外层 `timeout` 限定收尾请求时间，保留原应急入口 | 离线语法/回环测试；真实接纳、输出变化和停稳仍未验证 |
| GOV-07 | RD S0–S5 与 AE S0–S6 名称重叠 | 建立 `STAGE_MAPPING.md`，不重命名生产脚本 | 核查 AE 本地未跟踪计划/产出，不能宣称同步完成 |
| GOV-08 | 原始/历史文档与图像可能被误删 | 先机器索引，再逐项分类；`CLEANUP_MANIFEST.md` | 只有引用、差分及恢复办法齐全才删除；本轮保留并行修改 |
| GOV-09 | 旧部署 SOP 中的软警告、双保险、物理停止说法越界 | 注记历史状态并更新准入判据；`SAFETY_AUDIT.md` | P0：真实执行路径需要现场验证；不能以软件门禁代替实体保护 |
| GOV-10 | 全仓文档/脚本引用多、可能含断链 | 生成 `ASSET_INDEX.json` 和 `DOC_LINK_REPORT.json`，逐项消除活动入口断链 | `--check-entries` 为当前门；`--check-all` 的历史资料存量分批治理 |

下一轮先从 GOV-09 的真实反馈缺口与 GOV-10 的断链报告开始；任何真实目标执行都必须先满足[安全验收](SAFETY_ACCEPTANCE.md)，并由现场负责人另行批准。
