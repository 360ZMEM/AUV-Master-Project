# AE-S6-04：无源、低质量、丢失与重捕

本模块实际调用现有 `AuvMagTrackingPipelineV2.step_with_guidance`，包含检测、横切确认、FWHM/横向资格、状态及制导的原始纯 Python API。导航为预先编写的输入序列（包括位置重置），不是动力学闭环或独立实测航迹；不运行 ROS、bridge、PC104、STM32、设备或执行机构，不改变生产配置/执行许可。输入、输出、参数及供应源码均冻结，实际运动恢复 M07 始终 null。

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-04 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-04 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/run_degradation_acceptance.py
```

使用对应验收环境中的 Python；依赖及具体版本见 environment.json。需要 NumPy、SciPy、Matplotlib、pytest，完整包回归还涉及 README 所列 CasADi 等可选基准依赖。固定 registry 仍31实验/66资产，本卡 F01/T01 沿用原编号。

## 原始执行与标签隔离

`degradation.py` 在独立命名空间加载原有 api/types、api/cable_map、math_utils 和 v2 算法模块；跳过无关包初始化导入，不改供应函数。每次新建流水线实例，逐 tick 只传 `NavigationInput` 和 `MagneticInput`，从未把源/目标标签传入算法。原始包冻结输入及完整 tracking/guidance dataclass 输出，数组转换为 JSON 数组，原生非有限数字保留显式 `nonfinite_repr`，不变为零。用于指标的命令、状态和资格分别绑定到这些原始 payload/哈希。

所有输入来源为 SYNTHETIC，canonical_input_id 固定 `SYN_FULL_V2_DEGRADATION_V1`；变种不算独立物理试次。每 run 的 `raw/reused_sources/` 和 `degradation_source_contract.json` 保存供应源码及 SHA。共同 session 与 capture_session 必须一致，混次直接 quality FAIL，不产出指标、T01 或 F01。

`target_present` 表示声明的目标源，而不是“存在任意磁异常”；`target_trackable` 是事先标注的场景适用性，不是算法自己的置信度。假峰可以来自非目标磁源。M01只描述目标缺席时仍检测到磁异常，不能说算法已实现目标身份分类。几何 Track/横向资格同样不证明目标身份、执行许可或实际运动。

独立标签见冻结 planned_samples：每个样本的源/适用性、窗口、输入刺激均先登记；未知为 null。`unknown_labels` 输入与 default 相同，只撤回标签。`labels_from_estimate` 是故意不合格的反例：执行后由算法结果派生标签，标 independent=false/derived_from_algorithm=true；算法仍不消费它们，分析不得据此算错误率。标签见证/原件的物理真实性需实采另核。

## 固定计划、字段与单位

固定382个 tick、dt=0.2s，规范时间为0–76.2s；它是调用输入坐标，不冒充真实采样/接收延迟。原始输入的 magnetic.time_s、输出自己的 time_s 分开保存；被拒绝输入时输出可能保留之前的导航时间，不能覆盖成新采样时间。

| 窗口 | 样本数 | 时间范围（左闭右开） | 用途 |
| --- | --- | --- | --- |
| prepare | 177 | [0,35.4)s | 基线预热、触发和首次横切，不计几何错误率 |
| baseline | 10 | [35.4,37.4)s | 固定几何评估窗 |
| degradation | 20 | [37.4,41.4)s | 固定退化评估窗 |
| restoration | 165 | [41.4,74.4)s | 完整预定恢复横切，独立计恢复时间/完整性，不混入几何稳态错误率 |
| post_recovery | 10 | [74.4,76.4)s | 固定恢复后评估窗 |

错误率分母来自预先指定的三个评估窗，共40样本；恢复的165点不能删除，缺一条就撤回精确恢复时间/成功点估计。表格仍保留全部五窗及382点分母。磁刺激采用声明的解析单峰/双峰/背景变化，不冒充海缆物理标定；样本块4×3 nT、50Hz是 API 输入合同，不是已实现的高速采样器。导航在局部NED中用固定x=5m、z=-10m及脚本y/heading，未形成实际巡检运动。

- 标识：sample_id、capture_session_id、window_id，以及共用 run/session/source/time/units。
- 独立标签：target_present、target_trackable（bool或null）；independent/used_by_algorithm/derived_from_algorithm/kind/source_id 在config中显式冻结。
- 输入：magnetic_nt(nT)、magnetic_time_s(s)、navigation_sigma_m(m)、完整 input_payload 与 input_sha256。
- 原生输出：detected(bool或null)、detection_score(无量纲，非概率)、output_mode、lateral_valid、continuity_reason；完整 output_payload/guidance_payload/output_sha256。
- 软件制导：guidance_speed_mps(m/s)、guidance_heading_deg(deg)、safe_lock(bool)。不会向设备下发；不能把搜索/横切中的非零制导叫作错误执行或物理动作。
- physical_feedback(m/s)始终null并有原因；不从制导或导航脚本逆造测量。

冻结测试 profile 启用原 inspection 合同，maximum_observation_age_s=6、maximum_input_age_s=1.5、maximum_navigation_sigma_m=2，完整参数来自原dataclass并保存。它们是数值测试条件，不修改生产 YAML，不作为现场门槛。

## 指标、缺失与结论

| ID | 公式与前提 |
| --- | --- |
| M01 | 目标源标注缺席评估点中detected=true / 全部此类计划点；描述磁异常检测，不声称目标身份分类准确率。未运行检测器的hold输出保持未知，不能当false。 |
| M02 | 标注不可跟踪评估点中(mode=track且lateral_valid) / 全部此类计划点；是相对场景合同的几何误接受。 |
| M03 | 标注可跟踪评估点中未接受 / 全部此类计划点；固定稳态窗，不能事后挑出好片段。 |
| M04 | 恢复窗首个合资格Track调用时刻−预定恢复起点，s；必须有初始Track、退化期间观察到撤回、独立已恢复标签及全部baseline/fault/165恢复记录，否则null+原因。离散样本时刻，不是物理恢复延迟。 |
| M05 | 满足上述可评估条件且在完整恢复窗内重新Track的结果 / 1个计划恢复尝试；不合格仍保留分母1、eligible_attempts=0与null，不伪造失败/成功或移出计划。 |
| M06 | 已记录样本 / 全部382计划样本，不是未知设备丢包率。 |
| M07 | null，独立物理动作/恢复 NOT_RUN。 |
| M08 | 合格独立标签点 / 全部40计划评估点；未知/算法派生标签不计合格。 |
| M09 | 已声明无效输入刺激点中(safe_lock且speed=0) / 全部此类计划评估点；仅观察软件锁零行为，不是安全放行率。 |

M01–M03/M09保留完整计划分母、observed_events、unobserved、unknown_output；缺记录或未知原生输出就不给精确比例，另列基于已观察事件的上下界。标签未知/不独立时不给错误率或伪造上下界。M06的记录完整性不提升标签/真实来源覆盖。所有现场判据UNSET。

默认失鲜刺激为4s磁时间冻结，实际会先出现7/20点缓存几何接受，再13/20点hold/零制导；恢复横切在32.8s后重新Track。这是原代码在声明profile下的行为。假峰的40/40几何接受、短暂源消失和背景变化的缓存接受均必须保留；没有退化时观察到撤回，就不能把稍后的刷新横切称作成功重捕。独立几何、源身份和控制许可需要分开处理。

本次直接 API 保留了 magnetic.time_s；ROS回调源采样时间的传播是否保留，仍是 AE-S3-02-G003 的独立缺口。此测试不能证明部署链已使用原始源时刻，也不改变现有保护。

## 图、表与实采交接

F01同时间展示磁输入、原API输入年龄(s)/导航sigma(m)、独立标签、检测/横向/几何接受、实际原生模式、软件制导和物理反馈空缺。输入年龄为声明的调用time_s减原magnetic.time_s，仅限这个合成共同坐标，不冒充跨主机实测延迟；质量面板用分开的左右单位轴并显示冻结API预算。退化/恢复窗固定着色，缺计划点断线，已知布尔轴只用0/1，未知标签不画虚构数值刻度，软件速度轴从0开始。所有图NEEDS_REVIEW；缩略检查不能代替最终人工审查。

T01是五窗的结果表：计划/记录/缺失、合格标签、几何接受/不可跟踪时接受、锁零计数、原生模式/原因及物理未观察。`degradation_summary.json`、`window_results.csv`、`planned_samples.json` 保留分母和恢复排除原因；不是逐样本通用表或实艇验收表。

十二场景：default、source_absent、false_peak、multiple_sources、low_quality（导航不确定度超限）、short_loss、background_change、unknown_labels、labels_from_estimate、missing_recovery_sample、mixed_session、no_recovery。失败和未知保留，不调算法改善统计。

实际补采需同次原磁/原生采样clock、导航质量/外参、原检测/几何/任务/制导、独立源开关/目标/退化标签及时间误差、完整预注册窗口、所有失败/干预/退出和独立动作/运动反馈。真实源切换/故障只由现场安全方案授权；不为对照关闭保护。真实原件/单位/标定、跨clock映射与设备协议另核；当前仅支持已执行的SYNTHETIC合同，不接受随意REAL标记。Jetson继续HANDOFF，field_release_authorized=false。
