# AE-S6-06：已有宽度标定方法的配对归因入口

实现 `attribution.py`，接入既有登记/封口/质量/指标/F01/T01/报告/永久台账。只复用既有 `shape_calibration.py` 中的常数比例和仿射宽度标定，不提出新控制器、不改变生产参数或执行许可。所有输入 SYNTHETIC，物理试次 0，现场许可 false；不能把本合同解释成受控测量、实时闭环或现场方法收益。

## 方法和共同条件

- constant：原 `calibrate_shape_factor`，原 `estimate_with_calibrated_models` 的单模型发布路径。
- affine：原 `calibrate_affine_width`，原 `estimate_with_affine_calibration`。
- 同一组两方法消费完全相同的扫描/标签分配、FWHM配置、baseline/noise和空间坐标；方法来源、输入SHA、profile SHA与实际原生输出逐项绑定。
- 实际执行并冻结 config/types/fwhm/shape_calibration 四份供应源码；私有namespace跳过无关包初始化，实际执行依赖清单必须与冻结四份完全一致。子模块不改，算法不复制重写。
- `FwhmConfig(altitude_m=0, smoothing_window=3, minimum_prominence_nt=.1)`，其余原默认值；完整原dataclass进profile。原形状、模型竞争和发布检查分支保留。仿射原有训练宽度范围门仍生效，常数方法没有自动获得同样的范围门；资格差异是结果的一部分，不擅自补门使对照更好看。
- native接受参数为最少TRAIN 5、HOLDOUT 3、有效比例 .9、MAE .2m、P95 .5m；只是冻结的合成工程选择，现场阈值仍 UNSET。原标定 source=`simulation`，运行时显式 `allow_simulation_calibration=True` 仅供隔离离线API；不改称 controlled_measurement，不选设备标定。

## 预声明输入、标签与拆分

三组 g0/g1/g2，合成宽度偏移分别 0、+.35、−.25m。每组 TRAIN分离参数(2,3,4,5,6)m，接受HOLDOUT(2.5,4.5,5.5)m，最终TEST(2.25,3.75,5.75)m。每扫描301点、x∈[−30,30]m，baseline=2nT，声明noise=.02nT，幅度 `18+2*组序号+.2*组内序号` nT。默认包络是既有单元用的洛伦兹型数值轮廓 `2+A/(1+(x/(参数+偏移))²)`，不视为真实海缆或频响证据。

共33个预登记采集单元，15 TRAIN、9 HOLDOUT、9 TEST。它们是程序数值条件，不是33次独立物理采集或三个独立水试run。seed兼容元数据不改变这一确定性输入；不得用改seed或改文件名增加独立试次。

TRAIN才拟合参数；HOLDOUT只用于native接受检查及其原有不确定度下限，不能再称最终独立测试；最终TEST的参考不传入任何运行时估计API。HOLDOUT的原统计不当最终收益。分别记录实际train_ids/acceptance_ids及输入/参考摘要，TEST混入拟合即quality FAIL。

reference_m是生成器声明的分离参数，`reference_independent`只指没有从估计输出推导，不是独立物理仪器；kind固定 `SYNTHETIC_GENERATOR_PARAMETER_NOT_PHYSICAL_TRUTH`。输入生成依赖参数本身不等于实测真值。未知参考允许保留算法输出，但撤回误差/收益。埋深/海床、控制平滑和实际闭环不在这个静态宽度方法对照的可评价量内。

## 字段和原始记录

共同run/session/source/host/boot/clock/record与来源字段沿用core，均明确SYNTHETIC。`time_s`为0..32的记录组装序号坐标，t_ns为该坐标×10^9的精确十进制字符串，**不是扫描持续时间、采样时钟或kernel时延**。空间数组x才是每次扫描的米坐标。

| 字段 | 单位/语义 |
|---|---|
| acquisition_id / canonical_acquisition_id | 完整计划ID/原采集身份；别名和重复拒绝 |
| group_id / split | g0–g2；TRAIN/HOLDOUT/TEST，完整分配不能按输出改窗 |
| capture_session_id | 与common session绑定，混会话拒绝 |
| input_payload | 原x_m(m)、envelope_nt/baseline_nt/noise_nt(nT)数组/数值，301点，有限/有序 |
| input_sha256 | 上述完整规范payload摘要；跨采集同内容副本不能冒充独立留出 |
| reference_m / valid / independent / source_id / kind | 声明分离参数(m)及单独资格/来源；未知不填0 |
| reference_usage | FIT_TARGET / ACCEPTANCE_ONLY / FINAL_TEST_ONLY |
| method_results | TEST两方法各自原生完整FwhmResult、输入SHA和profile SHA；TRAIN/HOLDOUT为空，拟合结果另存 |
| result_sha256 | 完整原生结果摘要，拒绝丢失/伪造输出资格 |

完整计划、共同profile、实际executed_calibrations在config_snapshot/config.json中明确分栏冻结；后者是已执行算法输出而不是生产配置。raw/attribution_source_contract.json另存拟合输出和实际执行源码；raw/reused_sources保存原件。原生非有限数采用显式repr而非0。无计时counter，不用0填耗时。

在任何指标前核全33计划、3组×5/3/3拆分、canonical与输入内容去重、完整实际拟合输入及参考摘要、原生source/model、共同profile、逐行组装坐标/顺序、session/source、计划字段/输入和结果摘要。quality FAIL时metrics为空、无T01、拒绝F01，FAIL报告和原件仍保留。

## 指标、全计划分母与图表

| 编号 | 定义和评价边界 |
|---|---|
| M01 | 每组全部3个TEST的`mean(abs(affine−reference)−abs(constant−reference))`，再三组等权平均，m。只有全部9个TEST配对均合资格才给主数值；任意缺失/拒绝/未知参考则null，分母仍3组，不用幸存组替代全体效果。 |
| M02 / M03 | 已记录原生valid constant/affine输出数 / 全部9计划TEST。是已文档化输出覆盖，不是未知真实可靠性；observed_rejections与unrecorded分列，缺失不假装已观察失败。 |
| M04 | 双方法及参考合资格TEST配对 / 全部9计划TEST。 |
| M05 | 全部3点均合资格组 / 全部3计划组。 |
| M06 | 记录采集单元 / 全部33计划采集单元。 |
| M07 | null，独立物理方法收益 NOT_RUN，physical trials=0。 |
| M08 | null，原生kernel counter未录，不能根据参数个数猜时延。 |
| M09 | 合资格生成器TEST标注 / 全部9计划TEST。 |

所有现场门槛UNSET。完整组仍显示有符号条件差，失效组列出原因；主M01不能由条件子集的好结果升级。既有一个系数与仿射两个参数是复杂度事实，不是时间/资源/功耗或科学创新证明。不报告这个固定程序上的显著性或物理重复性区间。

F01三面板依次为全部计划TEST的已合资格绝对误差、原生valid/缺失、三组有符号MAE差；未知/拒绝不补0，无合资格误差隐藏虚构Y刻度。图注明SYNTHETIC/DIRECT、原方法、拆分、物理试次0和未测时序。T01为全部三组的收益/资格、native接受状态、参数数目、未知时延和证据等级；不是通用逐样本表。`attribution_summary.json`、`test_results.csv`、`planned_acquisitions.json`、`executed_calibrations.json`保留全分母与所有排除。图仍NEEDS_REVIEW，人工发布审核另行完成。

## 命令与反例

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-06 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-06 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-06-F01
python tools/auv_evidence/ae.py report --run RUN_ID --audience both
python tools/auv_evidence/ae.py audit --id AE-S6-06
python tools/auv_evidence/run_attribution_acceptance.py
```

上面的验收命令默认新建十三场景并跑完整回归。已有数据时分开执行，回归不会重建正式raw：

```bash
python tools/auv_evidence/run_attribution_acceptance.py --phase workflows
python tools/auv_evidence/run_attribution_acceptance.py --phase regression --reuse COMPLETED_WORKFLOW_DIRECTORY
# 仅在前次实际进程已终止、原封口可验证时恢复部分工作流
python tools/auv_evidence/run_attribution_acceptance.py --phase workflows --resume-partial TERMINAL_PARTIAL_DIRECTORY
```

部分恢复复用已完成raw；存在分析时只追加图/报告，保留原指标。原件ABORTED/损坏或同场景身份冲突时拒绝自动重采；不以一次观测超时当作进程结束。每次验收采用独立目录，真实子进程PID/argv/退出码和stdout/stderr直接落盘，启动与终态分文件，失败/中断不覆写。workflow-only阶段的pytest是NOT_RUN，不能解释成0项测试通过。

十三场景default、out_of_range、wrong_shape、partial_native_failure、missing_test_record、unknown_reference、leaked_test_label、split_alias、duplicate_content、wrong_version、mismatched_input、mixed_session、missing_failed_test。六个质量拒绝分别验证真实离线TEST泄漏、canonical别名、内容别名、版本不匹配、不同输入和混会话；其他反例保留native拒绝/未知/缺记录。删去三个已执行但未录的失败TEST仍6/9已记录有效覆盖，不能变6/6；主M01继续撤回。原始输入与失败不因显示或验收恢复被重建。

## 后续补采和允许结论

AE-S6-06-G001继续标原始真实数据、共同参数/模型域/独立标定/采集身份未核；本软件入口不自动关闭该实物缺口。实际比较须同原始输入/配置、已核安全基线、独立采集/clock/标定/参考和误差界、提前冻结的全计划、独立最终TEST，以及全部拒绝/失败/干预原件。有真实counter再单列同域kernel范围和实际记录开销。未知真实文件只可另建已核profile，当前适配严格SYNTHETIC，不随意改source_kind接入REAL。

可以引用C01/F01/T01/M01–M09描述已有方法配对、拆分、拒绝与完整分母的软件实现；当前数值只证明这组明确数值轮廓上原代码的输出差异，不证明通用算法因果改进、真实标定精度、受控水域重复性、物理闭环或实艇安全。危险消融不进入设备。AE-S3-02-G003源采样传播、G002独立动作/时钟及AE-S3-04-G001 Jetson HANDOFF继续保留。
