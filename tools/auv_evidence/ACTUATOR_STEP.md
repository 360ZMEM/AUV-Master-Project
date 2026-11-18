# AE-S1-02：离线阶跃、死区与幅值响应

本模块只分析文件，不发阶跃命令、不改变执行许可。当前实际输入是明确标记 SYNTHETIC 的解析夹具；真实设备、介质、测点、标定和时钟关系仍未验收。

```bash
python tools/auv_evidence/ae.py prepare --id AE-S1-02 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S1-02 --scenario default --seed 42
# 将实际返回的 run_id 填入下一条
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/run_step_acceptance.py
# 复用上一次六场景验收的完整 raw，只追加分析、图和报告版本
python tools/auv_evidence/run_step_acceptance.py --reuse-acceptance /实际路径/step-offline验收目录
```

代码入口：`actuator_step.fixture / feedback_reason / trial_summary / summarize / analyze / render`；共同记录、校验、封口、版本、报告和双台账仍复用 core/metrics/pipeline。未修改控制栈、驱动或现有 polarity recorder。

现有 `tools/actuator_polarity_recorder.py` 的实际 CSV 字段是接收墙钟 t、ctrl_mode、两路回传 RPM 和姿态/深度；没有同步指令、事件窗、canonical session 或独立反馈时钟证据。文件头的极性/死区介绍不能替代实际字段。`auv_controller/mappers.py::thrust_to_rpm` 是配置换算，不是实测推力或转速标定。验收目录 existing_source_audit/ 冻结这两份实际源码与 SHA；本任务没有运行其网络接收/注入流程。

| 原始字段 | 语义 |
|---|---|
| core.COMMON / time_s / t_ns | 共同来源、session、host/boot/clock；ns 为十进制字符串；规范 time_s 坐标不能跨时钟直接相减 |
| trial_id / repeat_id / channel | 预先登记的试次、复本与唯一通道；缺失试次仍保留在计划和分母中 |
| command | percent，当前合同明确为零基线到预先声明幅值的单阶跃；其他波形拒绝，不自行重解释 |
| feedback / feedback_unit / feedback_kind | 有限标量与明确角色；支持 RPM(rpm)、力(N)、位置(m)。A 仅可作为 CURRENT_ONLY 电量输入，不成为动作/推力反馈 |
| feedback_independent / command_source_id / feedback_source_id | 明确独立性与不同来源；回显、命令值和相同来源不成为独立反馈 |
| command_clock_id / feedback_clock_id | 当前响应计算要求相同、已核实的共同采集域；跨时钟须先另做有证据的规范关联，未经处理的跨域输入返回 null |
| mapping_verified / mapping_id / mapping_error_s | 明确核实记录与非负误差界，且不超过冻结分析限；单独给 true 不能放行不同 clock_id |
| calibration_id / load_medium | 可追溯标定标识和负载介质；UNKNOWN/UNVERIFIED 不视为已核实。数值夹具标识不能用于 REAL 校准 |
| voltage / current | V/A 原始电量，可缺失；不从电流生成 rpm、力或力矩 |

字段合同中的 `explicit_feedback_unit` 由每行 feedback_unit 解析为实际单位；共同校验核对实际 units.feedback 和有限值。CSV 显式映射若使用此字段，profile 必须给出常量 feedback_unit 及同一物理目标单位，不允许用电流→力的未知换算。CSV 原件、类型、原生单位、时钟角色和来源限制仍见 [CSV.md](CSV.md)。真实 profile 需要现场已有的标定与来源证明，不能直接把 synthetic 配置改名使用。

冻结参数中 `planned_trials` 包含全部 trial_id、repeat_id、start_s/step_s/end_s、command_percent。每个试次的单通道/介质/标定/来源/时间域保持一致；混合域不合并。未登记试次和重复计划 ID 拒绝。样本按文件顺序处理，不排序掩盖重置；缺口、截断、错误阶跃、混角色和无效时钟使该试次响应指标为空。

| 指标 | 定义与分母 |
|---|---|
| AE-S1-02-M01 | 有限的已记录 command 点 / 全部已记录点；仅说明记录覆盖，不是执行覆盖或通信送达率 |
| M02 | 各有效响应首次达到测得增量 10% 的观测时刻减声明 step_s，再对有效试次求均值；这不是纯执行器死时 |
| M03 | 同一有效试次 90% 与 10% 首次观测时刻之差，再求均值；不在采样间插值制造精度 |
| M04 | 首次进入 `max(noise_floor, settling_fraction*abs(delta))` 带、此后直到声明窗口结束均在带内且满足 dwell 的时刻减 step_s；观察窗不足返回 null |
| M05/M06 | 正向/反向响应起动的采样幅值上界，以及较小无响应幅值的开下界；报告 `lower < onset <= upper`，不是拟合出的精确死区。每一幅值的全部计划复本须有效且分类一致 |
| M07 | 完整匹配的正反幅值组分别求 abs(delta) 均值，计算 `(positive-negative)/((positive+negative)/2)`，再对幅值等权平均；任一计划复本缺失/无效则该幅值对排除并记录，不选择幸存试次改善结果 |
| M08 | 有合格独立反馈、完整基线和稳定平台的试次 / 全部计划试次；安静幅值可有稳定零平台，但不因此有响应时间或安全通过结论 |

baseline 和 plateau 是预先声明的时间窗均值；基线噪声、平台跨度均有明确冻结限。稳态增量 delta=plateau-baseline。低于 noise_floor 的响应不输出 t10/rise/settling；没有稳定平台不能取最后一点当终值。每个阈值交点保留前一采样点到首次越限点的区间、最大采样间隔与时钟误差界。采样抖动、传感器误差和现场标定不能被该数值界替代。

默认数值夹具是两个复本、13个零/正/反幅值，共26个预登记试次；每试次121点、20Hz、声明阶跃前1s及后5s。基线窗相对step为[-0.5,-0.05]s，平台窗[4,5]s，允许采样间隔0.051s、最少基线5点/平台10点、noise_floor=1rpm、平台跨度限max(1rpm,2%增量)、settling带同限、dwell=0.5s、映射界限0.01s。这些是软件算例参数，不是厂家/现场阈值。

已知一阶模型 tau=0.5s、纯延迟0.2s；|command|<=5%无响应，之后正向30rpm/%、反向24rpm/%，|rpm|上限900。+20%试次的真实模型稳态450rpm，观测平台均值略低于450；t10理论0.252680s、t90理论1.351293s，20Hz首次观测为0.30/1.40s，上升时间1.10s，2%带稳定时间首次观测2.20s。低幅值的1rpm噪声带占比更大，其稳定时间不要求等于2.20s。+40%保持900rpm夹具饱和上限，不输出未观测的1050rpm；正反起动网格给出(4%,6%]，不把预设5%冒充测得值。

六场景：default、no_feedback、current_only、no_plateau、clock_unverified、missing_trial。缺失试次保留26分母；无稳定平台时安静零幅值仍保留，非零响应指标不补零。两次完全相同的数值复本仅测试分组/重复处理，不是独立物理重复，不计算置信区间或性能认证。

派生目录另存 trial_results.json/CSV、planned_trials.json、metrics/quality、关联表与源码/环境。F01按冻结 representative_trial_id 只展示一个试次的指令和有效独立反馈，保留选择、规范t_ns时间窗和相对step显示窗、基线/平台窗；原生源/接收时间仍是raw中的不同字段。F02每个试次只画一个合格平台，所有缺失/失败继续在分母与 per-trial 文件中。所有图保留 SYNTHETIC、PNG/SVG、sidecar、数据/参数/生成器哈希及 NEEDS_REVIEW，不生成新实物照片或试次数。

最小现场补采仍为：已批准安全幅值、负载介质/设备通道、同session的真实命令与独立rpm/位置/力、原生采样时间和核实的共同域、标定/量程/带宽、预先声明基线/保持窗及全体尝试；V/I只能作为电量辅助。没有独立传感器时只保留命令记录，不要求拆改高功率线路，不执行干转，不从干态外推水中性能。field_release_authorized=false。
