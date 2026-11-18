# 产物索引说明

- figures_all_revisions.csv：全部已有PNG及sidecar版本；摘要取自原revision seal，未封口项明确标记。
- tables_all_revisions.csv：全部已有T表revision；不把旧表当当前指标版本。
- products_latest.csv：每个run的全部raw文件、config顶层文件及最新完成分析/双报告路径；config/source和派生源码快照不逐份重复展开。
- runs.csv：来源、session、适配器、完整场景、采集/分析状态。
- BUILD_MANIFEST.json位于上级：记录选中资产的原路径、复制路径、SHA、绑定指标、源状态与未决人工意见。

索引path相对于仓库根，不相对于本目录。原件依赖完整本地仓库；portable评审内容在上级assets/data中。原数据/旧revision不删除；数量不等于独立物理试次。
