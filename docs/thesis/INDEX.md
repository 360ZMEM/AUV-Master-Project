# 论文与实验文档索引

> 2026-11-03：论文权威正文是 `thuthesis/data/auv-chap01.tex` 至 `auv-chap06.tex` 及同目录附录，共同书目为 `thuthesis/ref/auv-references.bib`。[`docs/thesis/paper/`](paper/INDEX.md) 是历史写作材料，不得反向覆盖 TeX。工程证据、仿真及历史实验以各自原始 run 为准。

| 主题 | 入口 | 证据边界 |
| --- | --- | --- |
| 写作与图像制作 | [可复用规则](WRITING_AND_FIGURE_RULES.md) | 正文、公式、图源与论文结果放行均核对当前证据 |
| 论文构建 | [ThuThesis README](../../thuthesis/README.md)、[构建迁移](AUV_THESIS_BUILD_RELOCATION_20261017.md) | 以当前 TeX/PDF 和构建日志核验 |
| 书目真实性 | [书目审计](bibliography/README.md) | 人工待核与机器审计分开 |
| 磁探测与电缆巡检 | [全流程](12_cable_mag_dlt1278_fullflow.md)、[多 run](14_cable_acceptance_multirun.md)、[评分与运维产物](16_cable_dlt1278_scoring_and_operator_products.md) | 数字孪生 `ready/pass` 不等于真实海缆验收 |
| 控制与定位 | [ES-EKF 验证](02_es_ekf_validation.md)、[MPC 消融](04_mpc_robustness_ablation.md)、[地形跟随状态](08_terrain_following_pid_mpc_status.md) | 版本、输入数据及阈值随原实验记录 |
| 过渡实验与问题 | [F1/F2/F3](11_transition_experiments_F1_F2_F3.md)、[偏差与已知问题](07_drift_log_and_known_issues.md) | 失败和未关闭项不得从结论中剔除 |
| 论文图源 | [图像目录](figures/)、[图像治理](figure-polish/README.md) | 引用路径、生成脚本和数据口径需可追溯 |

历史 `docs/thesis/00_overview.md` 至各专题页保留原实验及写作背景，其中的旧机器绝对链接和 `/auv_data` 命令属于原时间快照。现行安装和本地数据目录见[安装说明](../user-guide/00_install.md)，当前文档体系从[总入口](../INDEX.md)进入。
