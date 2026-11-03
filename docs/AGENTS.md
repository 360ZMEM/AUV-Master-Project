# 文档治理约定

本目录继承[根 AGENTS.md](../AGENTS.md) 的 Git、证据和实物安全边界。处理文档时先读[总入口](INDEX.md)，再读任务相关目录的 README 与验收记录；无需通读历史资料。

- 当前实现以代码为准，已验证范围以同版本测试及原始证据为准。为重要结果写明日期、commit、环境、目标类型和证据路径。
- `docs/thesis/paper/` 是历史写作材料；论文权威 TeX 正文在 `thuthesis/data/`，中期事实见 `docs/middle-defense/`。
- 原始数据、失败案例、论文图源、固件历史及未公开专利资料不得因重复或未跟踪而删除。图片需能追溯图源、脚本、口径和发布变种。
- 改动入口或文件路径时运行 `python3 tools/docs_governance.py --check-entries`，并更新 `docs/INDEX.md`、交接台账及受影响的相对链接。
- 历史材料保留其时间和适用范围；不把旧机器路径、未核实硬件状态或仿真结论写为当前现场事实。
