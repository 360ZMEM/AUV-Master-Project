# 科研表内容、范围与缺项

本模块补充五张表的内容和 S6-05 的派生量单位，复用原 `ae.py analyze/report/run`。不增加实验、M/F/T 编号或更改旧指标。实际验证状态、源版本和产物目录以根 OUTPUT 为准。

| 表 | 新增内容 | 保持的边界 |
| --- | --- | --- |
| AE-S0-01-T01 | 复用 baseline 的 AST 源码责任审查；声明记录、源 API/行、冻结源、原采集源 SHA 比较 | confirmed 是输入声明；源码存在不等于目标部署，原 PID/STM32 仍未知 |
| AE-S0-03-T01 | 四条声明转移与源码权限责任分列；保留枚举值和缺少的有效部署证据 | 枚举不是 parser 允许列表；未执行实际策略，不发控制命令 |
| AE-S0-04-T01 | 初始采集包的封口、原字节、可读性和有界本地恢复结果 | 不把接收覆盖率当文件完整性，不验证断电持久性或整包迁机 |
| AE-S2-02-T01 | 逐声明 rail/source/host/boot/clock 的观测极值、记录数和未知量程/带宽/标定/阈值 | 观测最小/最大值不是仪器量程；不能将子轨再加到包含它的输入轨 |
| AE-S2-04-T01 | 记录分母、接收声明、drop/restart 最大观测与负值/回退、未知目标时长 | 不把计数最大值当跨复位总丢失，不把分析窗口当设备 uptime |
| AE-S6-05-T01 | 原行不变，补 relative_z/height/radius/axis_depth/cover 的 m 单位、角色和误差假设 | 缺半径独立撤回 cover；共同测高偏差、协方差和独立埋深真值仍未知 |

S1-01、S1-03、S4-01、S5-03、S5-04 的现有表已保留其有界夹具条件与完整分母，继续沿用。内容审查记录见 OUTPUT；不因它们导出 normalized 行就认定失败，也不升级为实物结果。

## 文件与来源

新表用 `record_kind` 区分 DECLARED_OBSERVATION、SOURCE_CAPABILITY、EFFECTIVE_DEPLOYMENT_UNKNOWN、ARCHIVE_CHECK、DECLARED_GROUP_SUMMARY。全部原观察仍在新 CSV 与 normalized JSONL；源声明/文件检查不计作采样点或独立物理重复。

表 sidecar 保存 `contract=scientific_table_content_v1`、列、原件哈希、计数、单位、实际范围和未知项。S0-01/S0-03 的 `capability_audit/raw/` 是新 derived 内的审查视图，调用原 baseline.freeze_capabilities/capability_table，不修改真实 raw；再单列直接类成员的源码行与缺项，嵌套类的方法不能充当外层 API。class/API/模式枚举只做 AST/常量审查，不导入或执行冻结的应用模块。当前分析源码与原采集源码分列，不能用当前源码解释为当时的有效设备策略。声明 evidence_path 只与固定审查清单比较，不能选择任意文件读取。

S6-05 仍是原逐点表；`semantic_metadata_contract` 与 `derived_column_units` 等字段只补元数据。axis=z_rel-height、cover=axis-radius 的值、null、原因和旧 M 不变；负差值也不擅自截断或变作真实埋深误差。

## 初始采集包恢复

恢复范围是 run 根 `checksums.sha256` 在原捕获结束时封口的 raw、config_snapshot（含原源代码）、初始/结束 manifest 和 events，加上该根封口文件。新表不复制正在写的 derived，也不复制后补媒体、图或报告。根封口若含此范围之外的产品，会明确 PARTIAL，需另审适用的归档格式；不能静默包含后再宣称排除了它们。

路径必须规范、在原 run 内且为普通文件，不允许越界、驱动器、符号链接和重复项。支持本机原生路径记法；跨系统历史包的路径语法及原生运行未在此自动认证。检查上限为封口 1 MiB、4096 文件、64 MiB 内容；临时恢复前检查自身需要的可用空间，不制造磁盘满载。只在本任务临时目录独占创建副本，逐文件校验 SHA、复用 core.verify、实际读取恢复的 JSONL，并检查清理及原字节未变。

- 完整恢复和原字节检查通过：表检查 PASS。
- 缺根封口、超出有界恢复能力或临时空间不足：明确 BLOCKED/NOT_RUN，分析为 PARTIAL。
- 封口/哈希/路径不合法、复制或恢复验证失败：表检查 FAIL，分析为 FAIL，报告不支持本次结论。

旧 M01/M02 仍是声明接收覆盖率和累计 drop 最大值，保留原数值；即使有值，也不证明归档恢复通过。`initial_capsule_checks.json` 与 T01 列出实际结果。文件哈希绑定字节，不认证采集来源、实际流完整性或固件。

## 声明分组与未知量

S2 表只在给定 source/host/boot/clock 身份组内汇总；缺失、非文本或空白身份时分开保留每行，不推断可比时钟。同 rail 与时钟但不同 source 的测点也分开。时间窗是 `time_s` 声明的分析坐标，原生 source/receive stamp 保留原记录角色。

所有记录仍在分母。接收 bool 有缺失/无效时，汇总比例为 null，并给出未知/不合格行数；不悄悄缩小分母。原生计数器复位/负值保持可见，不用计数最大值推算总丢包。观测零值与负电流/功率保留，不自行确定电流方向、量程、采样带宽、阈值来源或热/稳定性合格。

## 复跑

在仓库根、已有依赖的 Python 3.10 环境中：

```bash
python -m pytest -q tools/auv_evidence/tests/test_semantic_tables.py
python tools/auv_evidence/ae.py analyze --run EXISTING_RUN_ID
python tools/auv_evidence/ae.py report --run EXISTING_RUN_ID --audience both
python tools/auv_evidence/run_semantic_table_acceptance.py --phase workflows
python tools/auv_evidence/run_semantic_table_acceptance.py --phase regression --reuse WORKFLOW_DIRECTORY
```

验收复用六类新表/元数据与五类兼容表的既有原件，保护全部旧文件并逐值核旧 M；适用F均用当前生成器追加版本，避免报告选择早期带越界告警的旧图，旧图不改。不新增物理重复。测试包括源码缺成员、非执行审查、任意路径拒绝、恢复/损坏/缺文件/边界/清理、时钟组/未知计数、几何单位及旧值保持。完整 pytest 前后还核对两份真实永久记录未被单元测试写入，独立 test_ledger 仍验证临时文档的真实更新。

当前两处报告测试已隔离 sync_ledgers 副作用；实际同版验收结果见 OUTPUT，旧 887 项基线不能证明新代码。接口保持离线、硬件只读，不启动 ROS/抓包/回放/执行器；G003、G002、Jetson G001、原生 macOS/Windows 和独立真实来源/时钟/标定/反馈继续按 HANDOFF 核实。field_release_authorized=false。
