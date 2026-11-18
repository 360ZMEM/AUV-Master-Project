# AE-S5-01：有向折线与完整任务观察

本变种是日志分析器：复用既有 Mag `math_utils.py` 的折线缓存、全局/窗口投影和标量线段投影；不运行制导、控制器、ROS、传输或实物任务，不改生产参数。输入导航是记录值，不是独立定位真值。SYNTHETIC 轨迹是脚本输入，不能称作控制器成功执行路线。`field_release_authorized=false`。

## 入口

```bash
python -X utf8 tools/auv_evidence/ae.py fixture --id AE-S5-01 --scenario polyline_turns --seed 42
python -X utf8 tools/auv_evidence/ae.py run --run RUN_ID
# 使用原run只追加图/报告；不重新fixture
python -X utf8 tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S5-01-F01
python -X utf8 tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S5-01-F02
python -X utf8 tools/auv_evidence/ae.py report --run RUN_ID --audience both
```

`default` 仍是旧水平线段夹具；旧 M01 的北向误差公式和旧封口记录保留。`polyline_*` 使用独立 adapter、字段和新增 M04–M13；此变种 M01 为 null，不把二维距离悄悄改成旧指标。31 实验、66 预登记资产不变，F01/F02/V01 编号保留。

## 冻结输入与关联

每 run 冻结路线顶点、路线 SHA、任务/路线 ID、完整 sample_id/t_ns 网格、评价窗、预定起点/重锚事件、时钟映射声明、关联门槛和原函数源码版本。路线为米制有向 ENU 折线，允许非相邻重合/自交，拒绝非有限/零长相邻段；有向弧长不从 x 坐标推算。没有插值、平滑或自动坐标拟合。

原字段 `FIELDS` 包括导航位置/航向及有效性、映射后的源时刻/映射 ID/误差、任务状态、自主许可、人工标记、航向/速度设定值、预定锚事件和已核任务终止事件，另保留共同来源/时钟字段。`fixture_declared_progress_m/segment` 是生成器审计标注，从不传入投影或用于判定资格；不是独立实物真值。

文件观察须有非空的 session/host/boot/clock/source 身份；空值、空白和 UNKNOWN/UNVERIFIED/NONE 均拒绝，不能把全部未知身份视作同一已知时钟域。直接供单元测试使用的裸数值 API 不伪装成文件来源；正式文件仍先过共同字段校验。已声明的身份和映射字段不自动认证真实设备或同步真实性。

窗口只由已确认的前次进度、实际相邻脚本时间和冻结的速度/前后余量构造。原窗口函数在无交集时会退回全局投影，因此调用前显式检查有界有效窗口，并核实返回进度没有越界。对非相邻分支再用原标量线段投影检查距离近似和弧长分离；可疑歧义保留，不依赖数组中先出现的段作为真实身份。

进度比较仅对浮点舍入留 `max(1e-9 m, 8 ULP)` 的数值余量，ULP 按返回进度及窗界的浮点尺度计算；非有限值和实质越界仍拒绝，不夹平原返回值。冻结的大坐标反例已复现固定绝对余量造成的假越界；该修正不是物理位置、采样时钟或模型不确定度界，速度/走廊/歧义等分析参数不变。

缺测、无效导航、源时间/映射未知、走廊外或分支歧义都会使关联失效。后续有数据不自动恢复，须原计划内明确的任务锚事件，且保留此前缺口。锚不是从生成器真值或最近点反推；重锚样本及来源也入 raw。允许有界倒退并保存有符号变化，不用单调最大值伪造完成进度。接收时刻不冒充真实采样时刻。

## 指标

全部量均为描述性软件观察，现场阈值 UNSET。完整评价分母事前冻结，保持、人工纠正、中止和未记录样本不删除。

| ID | 定义与缺失处理 |
|---|---|
| M01 | 此变种 null；旧轴向指标不适用 |
| M02 | 标记人工干预的样本数；不是独立事件，缺点时 null |
| M03 | 已核终止事件的文档自主结果；COMPLETED 须在评价末点、全计划观测/关联有效、无干预且许可完整、全部路线单元被合格点占用并达到终点容差。已观察 ABORTED/FAILURE 为 false，缺依据为 null；不是实物任务认证 |
| M04 | 全计划点到有限有向路线的距离 RMSE/m；含端部纵向距离，不能泛称纯横偏或绝对定位误差；缺任一点关联则 null |
| M05 | 全计划导航航向与局部切向的 wrap RMSE/rad；顶点切向不唯一/缺航向则 null |
| M06 | 合格位置关联数 / 全计划点 |
| M07 | 走廊内合格采样点占用的弧长单元数 / 全部路线单元；不跨点连线推断连续覆盖 |
| M08 | 实际记录点 / 全计划点 |
| M09 | 完整相邻计划点的 wrap 航向设定值变化率 RMS/rad·s⁻¹；缺点则 null |
| M10 | 已核终止事件相对计划开始的 s，包含中止；不是成功完成时间 |
| M11 | null，独立实物自主任务 NOT_RUN |
| M12 | 合格航向比较点 / 全计划点 |
| M13 | 全局与窗口弧长投影分离的点数 / 全计划点，仅完整关联时输出；是算法分歧，不是物理分支误判率 |

18 个场景包括转弯、自交、重走、近距平行、缺点/长缺口/重锚、未知锚、宽窗歧义、无效导航、人工接管、中止、跳位、倒退、未知钟及坏单位/几何/源码版本。近距平行和宽窗歧义是必须保留的负结果，不调参数把它们变成成功。真实任务日志、有效任务配置与前置 S4/接管证据、源/接收时钟映射、独立导航/动作参考和实拍仍缺。

## 产物和验证

规范 run 保存 `raw/route_source_contract.json`、`raw/route_sources/`、原 JSONL、config/registry/source 快照、质量、完整 normalized 网格、metrics 和 `route_summary.json`。缺点只在派生层加入明确的 planned-not-observed 行，不补造原 raw。共同校验失败保留 FAIL、空 metrics 和拒绝出图记录，报告继续说明缺项。

F01 为完整计划折线、记录导航和全局/窗口进度；F02 为距离、航向差、设定值和任务/许可/干预状态。缺失显示断线，轴保留完整评价窗；统一中文样式，PDF 与 600 dpi PNG 导出，sidecar 绑定 raw/derived/metric、脚本、样式和原几何源码。自动画布检查不替代看图或论文终审。V01 仍 BLOCKED_DATA。

当距离、进度或航向面板没有相应合格值时，明确标注不可评价并撤去虚构的数值刻度；存在全局几何诊断时与受限关联分别说明。排版修复追加图/报告 revision，保留原 raw、配置和指标字节。

```bash
python -X utf8 tools/auv_evidence/run_route_acceptance.py --phase workflows
python -X utf8 tools/auv_evidence/run_route_acceptance.py --phase regression --reuse /绝对路径/已封口workflows目录
```

测试入口为 `python -X utf8 -m pytest -q tools/auv_evidence/tests/test_route_following.py`。正式工作流、全包回归、原数据复用、来源审计和实际导出复核路径以根 OUTPUT 最新同名段为准；不同阶段的重复测试不相加。依赖复用当前 NumPy/SciPy/Matplotlib 环境，无需安装或启动 ROS。
