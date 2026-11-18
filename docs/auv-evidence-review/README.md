# AUV S0–S6 阅读与实物对接入口

整理日期：2026-11-12（Asia/Shanghai）；软件验收快照：2026-11-11。原始 [PLAN](../../AUV-EVID-S0S6_PLAN.md) 与 [OUTPUT](../../AUV-EVID-S0S6_OUTPUT.md) 保持原字节；历史探索、失败和中断未删除。

| 想了解什么 | 阅读入口 |
|---|---|
| 当前计划、接口、判据和补采条件 | [精简计划](PLAN_BRIEF.md) |
| 最终实现与验收结果 | [精简结果日志](OUTPUT_BRIEF.md) |
| 完整功能列表及各项输入/处理/输出/限制 | [功能实施说明](IMPLEMENTATION.md) |
| 先判断已有图表是否可用 | [资产汇编 Markdown](ASSET_REVIEW.md) / [同源 PDF](ASSET_REVIEW.pdf) |
| 查所有run、图表revision及相关产物 | [完整产物索引](inventory/README.md) |
| 实物测试接手、最小字段和缺项 | [实物交接单](HARDWARE_HANDOFF.md) / [待填写会话模板](HARDWARE_SESSION_TEMPLATE.md) |

正文图表是既有原件的字节复制，不重做实验、不改曲线，不把SYNTHETIC或历史SIMULATION改称实物。REAL仅本机资源测量。`field_release_authorized=false`，当前物理试次为0；本目录不签发动作、下水或论文发布许可。

PDF内嵌所选PNG，主要图表覆盖43个F和16个T，并加关键变种/反例。完整历史版本列在索引，不在正文反复排相同图。assets/保留已有SVG/PDF原导出，data/保存CSV、sidecar和指标；原raw/报告/源码仍须从完整仓库对应位置取得，单独PDF不是完整数据包。

`BUILD_MANIFEST.json`记录所选原路径、复制SHA和构建输入；`PDF_BUILD.json`记录PDF构建与核验。本目录生成内容需从生成器重建，勿把精简版当新的原始实验日志。后续运行继续维护原始PLAN/OUTPUT，再更新阅读快照，不能反过来用摘要覆盖原件。

重建方法见[生成工具说明](../../tools/auv_review/README.md)。所有图像仍保留原先的待审状态；本次汇编的可读性检查不替代人工科研/论文页审查。
