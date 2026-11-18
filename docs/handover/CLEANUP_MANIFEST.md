# 清理与保留清单

本轮开始时 `docs_new/` 的 38 个跟踪条目已在工作区标记删除，属于并行修改；本治理任务没有执行这些删除、没有暂存或提交它们。`docs_old/` 被 `.gitignore` 排除，保留为本地历史。`docs_old/01_getting_started/02_quick_install.md` 与 HEAD 中已删除的 `docs_new/01_getting_started/02_quick_install.md` 的 SHA-256 同为 `8edc102e4bfec91404876bd3ea6ad92e8ba6234d2f296a3c20e25cbd129ab77a`。

逐文件比对见 [DOCS_OLD_COMPARISON.json](DOCS_OLD_COMPARISON.json)：32 份 Markdown 均与 `docs_new` 的 HEAD 版本内容一致，其中 19 份字节一致、13 份只差换行编码；另外 6 个跟踪条目是 `.gitkeep`。这只证明两套旧文件之间的内容关系，不能证明其余 31 份内容已迁入 `docs/`，因此仍保留待核任务。

| 路径 | 动作与原因 | 替代 / 引用检查 / 恢复 |
| --- | --- | --- |
| `README.md` | 重写入口，移除旧路径与失效 `prompt.md` 导航 | 当前 [README](../../README.md)；旧版 `git show db8cce2:README.md` |
| `docs/INDEX.md`、`docs/user-guide/01_quick_start.md` | 替换失效导航与旧运行前提 | 当前[总入口](../INDEX.md)；旧版可从基线 commit 恢复 |
| `docs_old/01_getting_started/02_quick_install.md` | 保留本地历史；提取有效依赖知识 | [安装页](../user-guide/00_install.md)；不删除原件 |
| `docs_new/` | 本轮无删除动作；逐文件差分及引用检查尚未完成 | 保留其他会话工作区变更；可由 Git `db8cce2` 恢复，但本轮不得擅自执行 |
| 原始实验数据、图源、论文 PDF、专利草稿 | 本轮不清理 | 由各自事实源及 Git/LFS 记录维护 |

本轮没有证明可安全删除的辅助代码，因此实际删除数为 0。对 `docs_new` 或 `docs_old` 的其余内容继续按 [GOV-02](GOVERNANCE_PLAN.md) 比较；未证明冗余的文件保持历史或待核。

## 2026-11-03 后续清理

根据用户明确要求，已对 `docs_old/` 的 32 份 Markdown 逐文件核查现行用途，结果见 [DOCS_OLD_REVIEW.md](DOCS_OLD_REVIEW.md)。其中可直接采用的安装知识此前已进入现行安装页；其余旧操作命令、硬件参数和安全结论未经同版证据确认，部分与当前代码或旧文档自身矛盾。32 份正文均可从 Git 中的 `docs_new/` 旧版本恢复，6 个 `.gitkeep` 无独立内容。因此本次仅删除被忽略的本地 `docs_old/` 目录（38 个文件，其中 6 个为 `.gitkeep`；不含任何 Git 跟踪删除）。需要恢复单份时：`git show 929c68a:docs_new/01_getting_started/02_quick_install.md`；其他文件按相同相对路径替换。原先 `docs_new/` 的 38 个工作区删除标记仍由其修改方处理。

## 2026-11-18 分支收敛

用户要求识别并提交当前分支的功能改动，再合并到 `main`。`docs_new/` 的 38 个跟踪条目是此前重命名、核查后留下的旧树删除标记，32 份 Markdown 与已删除的本地 `docs_old/` 镜像无正文差异；其现行用途已在 [DOCS_OLD_REVIEW.md](DOCS_OLD_REVIEW.md) 逐文件记录。本次把这 38 个删除标记纳入提交，旧内容仍可从 `929c68a:docs_new/` 按路径恢复。未触碰论文图源、实验原始数据及其他会话的未提交正文。
