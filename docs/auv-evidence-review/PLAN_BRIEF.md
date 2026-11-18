# S0–S6 精简计划

整理日期：2026-11-12（Asia/Shanghai）；验收快照：2026-11-11。范围：AUV-EVID-S0S6离线软件交付；field_release_authorized=false。

仅保留当前目标、接口、判据和下一步。原始[完整PLAN](../../AUV-EVID-S0S6_PLAN.md)与[完整OUTPUT](../../AUV-EVID-S0S6_OUTPUT.md)逐字保留；探索/中断/重复日志仍在原件，本版不复制。

## 统一执行合同

- 固定31个实验、43个F、16个T、7个实拍P/V，不重命名旧ID。P0/P1/P2为18/12/1。
- 记录顺序：登记 → 原件/来源 → 校验 → 指标 → 图表 → paper/defense → 审计/gap。旧raw不覆盖，重分析追加revision。
- 共用身份：run/session/source/host/boot/clock/record；时刻区分源采样、接收单调、接收UTC与容器记录钟。单位、原文件位置与缺失理由随行。
- 没有独立参考不报绝对误差；没有独立动作反馈不报物理停止；跨session/boot/clock不擅自拼接。阈值默认UNSET。
- 全部失败、缺测、中止和无效尝试保留在相应计划分母；重复导入不增加物理重复。
- 设备/固件、真实profile、时钟/误差、标定、独立反馈及现场权限未核实前只进行离线/只读工作。

## 当前优先对接

| 顺序 | 编号 | 当前还缺什么 |
|---|---|---|
| 1 | AE-S3-02-G003 | 实际源采样/sequence传播、有效部署参数与保护范围的独立评审；不改生产策略 |
| 2 | AE-S3-02-G002 | 同session原生时钟/误差、实际接纳与独立转速/运动反馈 |
| 3 | AE-S3-04-G001 | Jetson型号/BSP/profile、测点、实际生命周期与记录开销 |

现场填写[实物交接单](HARDWARE_HANDOFF.md)，先核既有文件；该单不签发设备动作权限。

## 按实验接手

### S0 原系统盘点与记录基础

#### AE-S0-01 原系统/新增系统与版本快照（P0）

- 当前功能：把原系统、新增软件和未核实责任分开。表格逐项绑定冻结的类、直接成员和源行，并比较分析时源码与采集时源码。
- 输入与单位：feature [text]；attribution [enum]；evidence_path [path]；confirmed [bool]。
- 指标：M01=confirmed count / registered information items; M02=unconfirmed count. No firmware inferred.
- 图/表/实拍：AE-S0-01-T01, AE-S0-01-P01。
- 实物前提：设备铭牌、舱内布局、实际接线与人员确认。；先核设备/固件、原PID与STM32责任归属。confirmed只是输入声明，源码存在不证明部署。
- 实际合同：[合同说明](../../tools/auv_evidence/SEMANTIC_TABLES.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s0-01)。

#### AE-S0-02 协议、时间基与数据质量基线（P0）

- 当前功能：保留好帧、坏帧和完整解析分母；复用原解析器，展开72个公开线字段、字节依赖、转换和时钟角色。PCAP与bag各保留自己的范围。
- 输入与单位：packet_hex [hex_bytes]；direction [enum]；arrival_s [s]。
- 指标：M01=valid packet count / all packets; M02=invalid count; M03=null without verified sender sequence/count. Delta arrival uses local fixture clock only.
- 图/表/实拍：AE-S0-02-F01, AE-S0-02-T01。
- 实物前提：已有协议/源码；只读分流或抓包权限。；抓包时间不是采样时间；解析率不是网络送达率。orientation/pressure等源码别名与固件、标定仍须核实。
- 实际合同：[合同说明](../../tools/auv_evidence/PROTOCOL_TABLE.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s0-02)。

#### AE-S0-03 原艇模式、人工操作与权限基线（P0）

- 当前功能：把原艇模式/来源/转移声明与当前源码责任并排呈现。枚举值、仲裁API与有效部署策略分列，不执行这些应用模块。
- 输入与单位：mode [enum]；source [enum]；transition_allowed [bool]。
- 指标：M01=count of explicitly declared disallowed transitions. Codes are fixture labels, not new production modes.
- 图/表/实拍：AE-S0-03-F01, AE-S0-03-T01。
- 实物前提：原上位机操作说明和现场确认。；转移标志不是已执行策略；先核实际启动参数、模式含义及人工接管权限。
- 实际合同：[合同说明](../../tools/auv_evidence/SEMANTIC_TABLES.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s0-03)。

#### AE-S0-04 记录器完整性与归档恢复（P0）

- 当前功能：对初始采集包实际执行封口、文件可读性、有界临时复制恢复及清理检查；接收覆盖与文件恢复分开报告。
- 输入与单位：stream [text]；sample_received [bool]；queue_dropped [count]；free_bytes [byte]。
- 指标：M01=received scheduled samples / all scheduled samples; M02=maximum cumulative recorder drop count.
- 图/表/实拍：AE-S0-04-F01, AE-S0-04-T01。
- 实物前提：本地存储可先完成；不依赖艇体。；只检查初始root seal覆盖的文件；不证明断电持久性、后补媒体归档或完整迁机。
- 实际合同：[合同说明](../../tools/auv_evidence/SEMANTIC_TABLES.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s0-04)。

### S1 单执行器记录与评价

#### AE-S1-01 单执行器映射与方向（P0）

- 当前功能：按通道保留命令、预期方向和独立反馈，显示正反方向不一致；仅回显时不计算物理映射正确率。
- 输入与单位：channel [text]；expected_actuator [text]；observed_actuator [text]；command [percent]；feedback [rpm]；feedback_kind [enum]。
- 指标：M01=matched observed/expected actuator count; M02=command and independent synthetic RPM sign agree count. Echo-only denominator is 0 and result null.
- 图/表/实拍：AE-S1-01-T01, AE-S1-01-F01, AE-S1-01-V01。
- 实物前提：安全介质、物理隔离、现场急停和批准的动作方案。；先核执行器编号、单位、方向与独立反馈。动作试验由现场另行批准。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s1-01)。

#### AE-S1-02 阶跃、死区与幅值响应（P1）

- 当前功能：按预先声明的阶跃、基线、平台与驻留窗口评价响应；给出10%/90%采样交点区间、死区括界和正反匹配，不挑掉失败尝试。
- 输入与单位：trial_id [text]；repeat_id [text]；channel [text]；command [percent]；feedback [explicit_feedback_unit]；feedback_unit [enum]；feedback_kind [enum]；feedback_independent [bool]；command_source_id [text]；feedback_source_id [text]；command_clock_id [text]；feedback_clock_id [text]；mapping_verified [bool]；mapping_id [text_or_null]；mapping_error_s [s]；calibration_id [text_or_null]；voltage [V]；current [A]；load_medium [enum]。
- 指标：M01=finite recorded command samples/all recorded samples; M02=mean first observed 10% response time after declared step; M03=mean observed 10–90% rise; M04=mean first 2%-or-noise band entry remaining inside through full window with declared dwell. M05/M06=positive/negative sampled onset upper bracket with quiet lower bracket, not exact deadzone. M07=equal-weight signed asymmetry across fully eligible matched +/- amplitudes; M08=stable independent-feedback trials/ALL declared trials. Per-trial threshold brackets, clock bounds, missing/failed trials and baseline/plateau windows retained; current/echo/unknown clock cannot become motion, force or timings.
- 图/表/实拍：AE-S1-02-F01, AE-S1-02-F02。
- 实物前提：安全阶跃幅值由现场/厂家确定；测力装置为条件项。；必须有独立反馈、明确单位及可比时钟；电流/回显不能充当转速、推力或停稳。
- 实际合同：[合同说明](../../tools/auv_evidence/ACTUATOR_STEP.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s1-02)。

#### AE-S1-03 单执行器停止与撤权响应（P0）

- 当前功能：把停止请求、权限撤回、零命令与独立反馈降至零分层记录；每一层保留自己的时间与缺项。
- 输入与单位：stop_requested [bool]；permission [bool]；command [percent]；feedback [rpm]；feedback_kind [enum]。
- 指标：M01=first permission false minus stop request; M02=first zero command minus request; M03=first zero synthetic measured RPM minus request. No measured RPM yields null.
- 图/表/实拍：AE-S1-03-F01, AE-S1-03-T01。
- 实物前提：低风险工况，现场操作，不自动发停止/急停指令。；没有独立运动/转速反馈就不能声称物理停止。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s1-03)。

#### AE-S1-04 单执行器供电与热健康（P1）

- 当前功能：保留原生mV/mA/mC与SI转换、有符号电流、同轨能量和缺口覆盖；温升只对预先声明的未加载基线计算。
- 输入与单位：voltage [V]；current [A]；temperature [degC]；rail [text]；electrical_point [text]；temperature_point [text]；current_sign_convention [enum]；load_active [bool]；voltage_native [explicit_native_numeric_or_null]；voltage_native_unit [enum]；current_native [explicit_native_numeric_or_null]；current_native_unit [enum]；temperature_native [explicit_native_numeric_or_null]；temperature_native_unit [enum]。
- 指标：M01=per-sample mean V; M02=peak abs I with signed samples preserved; M03=signed same-rail trapezoid V*I Wh with explicit direction and maximum-gap exclusion; M04=max observed case temperature; M05=max temperature minus predeclared unloaded baseline mean; M06=valid integration seconds / entire declared window seconds; M07=null without reviewed field thresholds/independent acceptance. Native mV/mA/mC and conversion retained; no waveform ripple/force or winding-temperature inference.
- 图/表/实拍：AE-S1-04-F01, AE-S1-04-F02。
- 实物前提：现有传感器；不默认购买/改装或拆高功率电路。；核测点、方向、带宽、采样窗口和温度传感器；无评审阈值不判设备安全。
- 实际合同：[合同说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s1-04)。

### S2 多通道、供电与资源观测

#### AE-S2-01 推力分配与多通道约束（P0）

- 当前功能：对冻结矩阵、限幅与通道命令作离线一致性评价，显示饱和比例；缺推力标定时物理力指标为空。
- 输入与单位：request [normalized]；expected [normalized]；command [normalized]；saturated [bool]；channel [text]。
- 指标：M01=max absolute observed command minus clipped frozen matrix result; M02=saturated channel-samples / all channel-samples; M03=null without calibrated force.
- 图/表/实拍：AE-S2-01-F01, AE-S2-01-F02。
- 实物前提：原 STM32 配置/协议与低风险多通道试验。；先核实际分配矩阵、单位、限幅来源及独立推力测量。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s2-01)。

#### AE-S2-02 并发负载与电源裕量观测（P0）

- 当前功能：按rail/source/host/boot/clock分组保留V/I/P/T、观测极值和缺口积分；量程、带宽、标定与批准阈值明确未知。
- 输入与单位：rail [text]；voltage [V]；current [A]；power [W]；temperature [degC]。
- 指标：M01=sum((Pi+Pi-1)*dt/2)/3600 Wh, only intervals <= maximum_gap_s; M02=sampled max(V)-min(V); M03=null without temperature sensor. Inclusive rails never summed.
- 图/表/实拍：AE-S2-02-F01, AE-S2-02-T01。
- 实物前提：现场批准负载顺序与供电保护；仪器读数只读。；不要把输入总轨与子轨重复相加，也不要把观测最小/最大值当仪器量程。
- 实际合同：[合同说明](../../tools/auv_evidence/SEMANTIC_TABLES.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s2-02)。

#### AE-S2-03 艇载磁卫生与设备干扰（P1）

- 当前功能：对已知采样率、完整窗口的磁信号计算RMS与单边PSD，记录带宽；变采样率、丢样和饱和不能直接进入频谱比较。
- 输入与单位：magnetic_off [nT]；magnetic_on [nT]；sample_rate [Hz]；saturated [bool]。
- 指标：M01/M02=sqrt(mean(B^2)) for off/on nT; M03/M04=sum(one-sided PSD)*df nT². Frozen boxcar window, 128 samples, fs=128Hz, no overlap, no detrend, observed bandwidth 0–64Hz. Reject gaps, saturation and changing sample rate. Target-band/SNR field analysis still pending.
- 图/表/实拍：AE-S2-03-F01, AE-S2-03-F02。
- 实物前提：TMR/ADC可用、状态可同步；真实电机动作必须人工授权。；真实开关状态、供电/设备组合、几何和频响需补采，不能把解析正弦当艇载磁卫生结果。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s2-03)。

#### AE-S2-04 整机持续运行与资源健康（P0）

- 当前功能：保留接收声明的完整分母、CPU/RAM及drop/restart观测；计数负值、回退和身份缺失可见，不跨重启求总丢失。
- 输入与单位：cpu [percent]；ram [MB]；queue_dropped [count]；stream_received [bool]；restart_count [count]。
- 指标：M01=received scheduled samples / all; M02=max CPU utilization; M03=max cumulative restart count. Duration and load remain fixture-only.
- 图/表/实拍：AE-S2-04-F01, AE-S2-04-T01。
- 实物前提：台架联合运行；温度阈值有来源，禁止自动压力升档。；声明时间窗不是目标uptime；先定义真实工况、目标运行时长与批准阈值。
- 实际合同：[合同说明](../../tools/auv_evidence/SEMANTIC_TABLES.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s2-04)。

### S3 跨层时序与安全证据

#### AE-S3-01 同会话输入—接纳—反馈链路（P0）

- 当前功能：按请求/接纳/反馈ID和原生时钟关联输入，保留未关联、重复、负延迟与映射误差界；不同session不能拼成同次闭环。
- 输入与单位：input_id [text]；start_ns [ns_string]；accepted_ns [ns_string]；start_clock [text]；accepted_clock [text]；map_valid [bool]；map_offset_ns [ns_string]；map_error_ns [ns_string]。
- 指标：M01=clock-valid unique associated requests / all planned inputs; M02=mean((accepted-offset)-start)/1e6 ms over valid requests. Negative results rejected; clock-map error retained.
- 图/表/实拍：AE-S3-01-F01, AE-S3-01-F02。
- 实物前提：同次记录、原协议可读分流、有效关联及同步条件。；先核真实只读分流、命令接纳证据、clock/boot及误差，不能只靠topic名称关联。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s3-01)。

#### AE-S3-02 失鲜、断链与安全撤权（P0）

- 当前功能：已贯通登记、夹具、原始记录、校验、指标、F01/F02、双报告和台账；另以15种条件观察原方法体、纯仲裁与guard的源时间保护范围。
- 输入与单位：sample_age_ms [ms; synthetic exact clock mapping]；receive_age_ms [ms; local monotonic age]；autonomy_allowed [bool; observed pure-core result]；command_percent [percent]；feedback_value [null without independent measurement]；feedback_kind [explicit enum]。
- 指标：M01/M02/M03=first detected / revoked / zero command event minus injected fault start (ms), window ends at fresh-data recovery. M04=null without independently measured feedback. M05=count(permission and synthetic sample age>=200ms)/all samples. M06=count(permission after recovery and before explicit fixture confirmation)/all samples in that window. Fixture thresholds, no field acceptance.
- 图/表/实拍：AE-S3-02-F01, AE-S3-02-F02。
- 实物前提：现场批准的故障场景和独立保护；先在无执行器/仿真验证。；G003仍OPEN：接收新鲜不保证源采样新鲜。G002仍缺同次独立动作反馈；M04不得由零命令或回显补成实测。
- 实际合同：[合同说明](../../tools/auv_evidence/FRESHNESS_CHAIN.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s3-02)。

#### AE-S3-03 控制期限与回退有效性（P0）

- 当前功能：把晚解、超时、空解和漏周期全部放入计划周期分母，显示回退和可用耗时分布，避免只统计成功求解。
- 输入与单位：cycle_id [count]；elapsed_ms [ms]；deadline_ms [ms]；status [enum]；fallback [bool]。
- 指标：M01=late+timeout+empty+not-scheduled cycles / ALL planned cycles; M02=fallback count. Configured 50ms is a fixture deadline, not a hard-real-time certification.
- 图/表/实拍：AE-S3-03-F01, AE-S3-03-F02。
- 实物前提：目标端同会话计时；控制频率和安全期限须从配置核实。；声明期限只是测试输入，不是目标机硬实时保证；真实负载和匹配压力对照待核。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s3-03)。

#### AE-S3-04 Jetson温度—功耗—计算时序关联（P1）

- 当前功能：解析不同tegrastats行；固定本地生产者实际验证stdout/stderr原字节、read接收钟、限时/限量、异常退出与TERM/KILL清理。
- 输入与单位：tegrastats_raw [text]；solver_ms [ms]；same_session_timing [bool]。
- 指标：M01=max CPU-labelled chip temperature in degC; M02=trapezoid integral of VDD_IN W to Wh with coverage and gap limit; M03=max solver ms only with declared same-session fixture timing. Never sum inclusive rails or claim thermal causation; target live monitor NOT_RUN/HANDOFF.
- 图/表/实拍：AE-S3-04-F01, AE-S3-04-F02。
- 实物前提：Jetson实测与载板/BSP识别；只读，不锁频、不改风扇/电源模式。；Jetson profile/测点尚未核实。接收批次时间不是源采样时间，不能由此积分源能量或推断求解热因果。
- 实际合同：[合同说明](../../tools/auv_evidence/TEGRASTATS.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s3-04)。

#### AE-S3-05 记录与可视化的扰动评估（P1）

- 当前功能：对最小记录、持久记录和预览三臂保留配对/计划周期；实际记录本地主机响应、CPU与RSS，缺臂或未知观测资格不作完整对照。
- 输入与单位：pair_id [text]；mode [enum]；cycle_id [count]；status [enum]；scheduled_ns [ns_string]；start_ns [ns_string]；end_ns [ns_string]；period_ns [ns_string]；observer_verified [bool]；profile_fingerprint [text]；workload_sha256 [text]；measurement_kind [enum]；log_present [bool]；arm_cpu_ms [ms]；arm_wall_ms [ms]；arm_rss_start_mb [MiB]；arm_rss_peak_mb [MiB]；arm_write_bytes [byte]。
- 指标：M01/M02=median paired durable/preview minus minimal mean response ms (completion minus planned schedule); M03/M04=paired miss-or-unobserved fraction deltas over ALL declared cycles; M05/M06=paired process CPU ms deltas; M07/M08=paired sampled RSS growth MiB deltas (shared warmed process, not exclusive allocation); M09=lost optional-log records/all expected durable+preview records; M10=eligible paired comparisons/ALL planned comparisons. Startup separated, signed results retained, no target config selected or Jetson timing inference.
- 图/表/实拍：AE-S3-05-F01, AE-S3-05-T01。
- 实物前提：目标机负载与最低独立计时；非侵入式被动采集。；此处唯一REAL run是Linux主机资源测量，不能当Jetson或艇载实测。
- 实际合同：[合同说明](../../tools/auv_evidence/OVERHEAD.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s3-05)。

### S4 受控水域所需的记录与独立参考

#### AE-S4-01 下水条件与静水状态证据（P0）

- 当前功能：形成现场条件、测量装置、人员与未关闭项的表格入口；未确认条件原样保留，不伪造签名或照片。
- 输入与单位：check [text]；confirmed [bool]；human_signoff [text_or_null]；evidence_path [path_or_null]。
- 指标：M01=count(confirmed and human signoff and evidence path); M02 always null: this code cannot issue field release.
- 图/表/实拍：AE-S4-01-T01, AE-S4-01-P01。
- 实物前提：现场负责人确认；回收、隔离、通信和应急方案。；现场条件、实体急停、介质与人员隔离必须由现场核实；表格存在不是下水批准。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s4-01)。

#### AE-S4-02 基础运动响应（P0）

- 当前功能：用记录的航向/深度等输入和独立参考评价基础运动，保留无参考和失效片段，不用内部目标值冒充真值。
- 输入与单位：heading [rad]；target_heading [rad]；velocity [m/s]；depth [m]；target_depth [m]；east [m]；north [m]；frame [enum]；reference_kind [enum]。
- 指标：M01=sqrt(mean(wrap(heading-target)^2)) rad; M02=null for absolute navigation without independent truth. Only explicitly verified ENU accepted.
- 图/表/实拍：AE-S4-02-F01, AE-S4-02-F02。
- 实物前提：安全限幅、现场接管；反馈传感器与坐标系已核对。；未进行真实水域运动；须补真实外部参考、坐标、时间和工况。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s4-02)。

#### AE-S4-03 外部真值与导航评估（P1）

- 当前功能：保留平面评估，新增ENU三维位置、SO(3)姿态、外参/杆臂与分量资格。位置、姿态、航向覆盖和误差分别报告，竖直/无界航向为空。
- 输入与单位：sample_id [text]；nav_east [m]；nav_north [m]；nav_heading [rad]；nav_valid [bool]；nav_source_id [text]；nav_frame [enum]；reference_x [m]；reference_y [m]；reference_heading [rad]；reference_time_s [s]；reference_valid [bool]；reference_kind [enum]；reference_source_id [text]；reference_independent [bool]；reference_used_by_navigation [bool]；reference_frame [enum]；reference_quality [enum]；reference_cov_xx [m2]；reference_cov_xy [m2]；reference_cov_yy [m2]；reference_position_bound_m [m]；reference_heading_bound_rad [rad]；clock_mapping_verified [bool]；clock_mapping_id [text]；clock_mapping_bound_s [s]；reference_mapped_clock_id [text]；navigation_clock_id [text]；reference_native_stamp_ns [ns_string]；navigation_native_stamp_ns [ns_string]；reference_native_clock_id [text]；reference_native_boot_id [text]。
- 指标：M01=eligible independent reference points/ALL frozen planned points; M02=sum adjacent eligible interval seconds within max gap/full evaluation duration; no bridging dropout. M03=horizontal ENU body-origin RMSE; M04=wrapped yaw RMSE; M05=max horizontal error; M06/M07=max declared reference comparison position/yaw bounds including calibration, lever and mapped time under declared speed/yaw-rate bounds. Invalid/missing/algorithm-consumed references, unknown clocks/calibration and evaluated-track fitted alignment yield null error, never absolute field accuracy. Planar only, no interpolation or auto alignment; sensor covariance is distinct from comparison bounds.
- 图/表/实拍：AE-S4-03-F01, AE-S4-03-F02。
- 实物前提：根据场地现有设施确定参考；不强制新增昂贵设备。；禁止用被评导航来校正参考或拟合评价段对齐；真实独立装置、外参、时钟和基准仍待核。
- 实际合同：[合同说明](../../tools/auv_evidence/SPATIAL_REFERENCE.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s4-03)。

#### AE-S4-04 真实接管、减速与回收过程（P0）

- 当前功能：记录接管、权限、减速命令、独立动作与回收事件的分层时间线；没有后层证据时明确空缺。
- 输入与单位：takeover [bool]；command [percent]；velocity [m/s]；east [m]；depth [m]；feedback_kind [enum]。
- 指标：M01=last east-first east after takeover; M02=last depth-first depth after takeover; M03=null for real stop without independent real motion feedback.
- 图/表/实拍：AE-S4-04-F01, AE-S4-04-V01。
- 实物前提：现场核准动作与回收；不在水域自动制造危险失效。；真实接管、停稳与回收均NOT_RUN；软件状态不能代替人员观察或独立测量。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s4-04)。

### S5 路线、任务与系统对照

#### AE-S5-01 自主航点、直线与Zig-zag（P0）

- 当前功能：复用有向折线几何评价任意路线，使用进度窗口、锚和完整计划点。近距分支、重访、丢点、人工干预、中止与回退不被剔除。
- 输入与单位：east [m]；north [m]；segment [count]；target_east [m]；target_north [m]；state [enum]；intervention [bool]；command [percent]；frame [enum]。
- 指标：M01=sqrt(mean((north-target_north)^2)) on ALL declared fixture Track samples including correction, using preassigned route segment; M02=intervention count; M03=null without completion event. Per-sample weighting, not absolute navigation accuracy. Directed-polyline variant: Legacy M01 remains north-axis RMSE for the old declared-segment recipe, and is null for this polyline variant. M02 counts marked intervention samples, not independent events; null on missing planned records. M03 is documented unassisted task outcome only with a verified terminal event, all planned observations and qualified route association/coverage; an explicit abort/failure remains false. M04=planar finite-directed-route distance RMSE over ALL frozen evaluation points including holds/manual/corrections, null if any association is missing; not absolute navigation accuracy. M05=wrapped navigation-to-local-route-heading RMSE on the full planned grid, null at unresolved corners/missing headings. M06=qualified position associations/all planned points. M07=point-occupied route arc cells/all frozen route cells, no interpolation or gap bridging. M08=recorded/all planned points. M09=RMS adjacent wrapped heading-command rate rad/s on the complete planned grid; missing samples withdraw the value. M10=observed verified task termination minus planned start seconds, including abort, not successful completion time. M11=null physical autonomous task success NOT_RUN. M12=qualified heading comparisons/all planned points. M13=global-vs-windowed arc disagreement/all planned points only with complete associations; disagreement is not a physical misclassification rate. Generator progress/segment annotations never enter either runtime projection. Source code, route, initial/reanchor events, clocks and all samples are frozen before analysis; conservative loss needs an explicit predeclared task anchor to resume.
- 图/表/实拍：AE-S5-01-F01, AE-S5-01-F02, AE-S5-01-V01。
- 实物前提：S4基础能力、原控制链和人工接管已核验。；这是路线日志评估，不执行制导或控制；真实导航与计划身份、源钟和锚须补采。
- 实际合同：[合同说明](../../tools/auv_evidence/ROUTE_FOLLOWING.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s5-01)。

#### AE-S5-02 系统能力与安全基线对照（P1）

- 当前功能：把系统能力扩展与算法收益分开。冻结匹配条件，直接执行既有切线/LOS与共同离线模型，保留人工基线、失败和干预。
- 输入与单位：attempt_id [text]；pair_id [text]；arm [enum]；canonical_attempt_id [text]；cycle_id [count]；cycle_elapsed_s [s]；profile_sha256 [sha256]；route_sample_distance_m [m]；heading_command_rad [rad]；solve_start_ns [ns_string]；solve_end_ns [ns_string]；solve_clock_id [text]；solve_clock_verified [bool]；latency_kind [enum]；attempt_outcome [enum]；intervention_count [count]；state_x [m]；state_y [m]；state_heading [rad]；state_speed [m/s]；thrust_command [model_input]。
- 指标：M01=matched safe autonomous pairs/ALL planned pairs; M02/M03=documented unassisted baseline/candidate successes/ALL matched planned attempts including failure/abort/invalid/missing; M04=candidate-baseline documented success fraction. M05/M06/M07=median signed paired candidate-baseline sampled-route RMSE m/heading-command rate RMS rad/s/declared host-kernel ms on each metric's complete unassisted windows; full-window failures included. M08=complete error+control+timing pairs/all matched pairs; M09=observed attempts/all planned attempts. Duplicate canonical copies retained but not independent repeats; mismatched/manual/unsafe comparisons excluded with reasons. T01 is frozen repository source capability/responsibility evidence, not firmware/device verification, algorithm innovation or field mission success.
- 图/表/实拍：AE-S5-02-T01, AE-S5-02-F01。
- 实物前提：基线均安全；高风险消融仅仿真或隔离回放。；模型比较不是实艇性能；原PID/推力分配未定位，不能声称改变了原执行算法。
- 实际合同：[合同说明](../../tools/auv_evidence/BASELINE.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s5-02)。

#### AE-S5-03 任务暂停、恢复与状态切换（P0）

- 当前功能：完整呈现任务暂停/恢复的输入前提和状态，质量变好但仍HOLD的片段保留，不把恢复请求当实际动作恢复。
- 输入与单位：quality [fraction]；state [enum]；permission [bool]；confirmation [bool]；command [percent]。
- 指标：M01=count task-state transitions; M02=count(permission and no explicit confirmation). Fixture policy only.
- 图/表/实拍：AE-S5-03-F01, AE-S5-03-T01。
- 实物前提：经批准的低风险场景；硬件保护独立保留。；核人工确认、任务状态、权限与同次反馈；不能为离线样例改变恢复策略。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s5-03)。

#### AE-S5-04 独立重复与失败运行汇总（P0）

- 当前功能：按canonical试次ID去重，成功、失败、中止和无效尝试均保留在计划分母；重复导入不增加独立重复。
- 输入与单位：attempt_id [text]；outcome [enum]；configuration [text]；interventions [count]；error [m]。
- 指标：M01=success / all unique attempt IDs including failure, abort and invalid; duplicate imports retained but not independent repeats; M02=distinct configuration count.
- 图/表/实拍：AE-S5-04-F01, AE-S5-04-T01。
- 实物前提：预先确定安全的重复方案；3次/5次仅规划建议非认证门槛。；文件run数不是物理试次数；实际独立采集、参数冻结与失败日志仍需现场提供。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s5-04)。

### S6 磁采集、几何、退化与方法归因

#### AE-S6-01 受控磁采集、标定与留出数据（P1）

- 当前功能：复用原ADC/标定与解析磁源，按采集会话分离拟合和留出；原生NPZ以显式尺度/clock/profile只读回放，保留反号等反例。
- 输入与单位：acquisition_id [text]；canonical_acquisition_id [text]；split [enum]；sample_index [count]；sample_time_s [s]；sample_native_ns [ns_string_or_null]；acquisition_clock_id [text_or_null]；sample_time_role [enum]；instrument_profile_id [text]；scale_verified [bool]；reference_kind [enum]；reference_valid [bool]；reference_frame_verified [bool]；magnetic_source_id [text]；reference_source_id [text]；reference_independent [bool]；reference_used_for_fit [bool]；reference_clock_verified [bool]；geometry_verified [bool]；reference_bound_ut [uT]；source_current_a [A]；excitation_hz [Hz]；source_x_m [m]；source_y_m [m]；source_z_m [m]；sensor_x_m [m]；sensor_y_m [m]；sensor_z_m [m]；reference_delay_s [s]；counts_x [count_or_null]；counts_y [count_or_null]；counts_z [count_or_null]；voltage_x [V]；voltage_y [V]；voltage_z [V]；reference_x_ut [uT]；reference_y_ut [uT]；reference_z_ut [uT]。
- 指标：M01=recorded/full declared sample coverage, not unknown hardware loss probability; M02=rail-code fraction among native-count observations or null if counts unavailable; M03=sample-weighted TRAIN norm RMS to independently declared scalar target. M04/M05=equal-session median norm/vector RMSE over complete independent-reference HOLDOUT sessions; M06=eligible holdout reference points/ALL planned holdout points; M07=complete holdout sessions meeting predeclared numeric vector gate/complete holdout sessions, not physical acceptance; M08=null total calibration/model uncertainty NOT_ESTIMATED; M09=complete eligible holdout sessions/ALL planned holdout sessions. Train-only sphere fit uses existing vendor code, rejects canonical/file aliases and point-random split. Unknown scale/version, saturation and reference validity are explicit gates. Norm fit cannot certify sign/orientation/AC response; ADC rounding is only one uncertainty component; profile NOT_SELECTED and field release false.
- 图/表/实拍：AE-S6-01-F01, AE-S6-01-F02, AE-S6-01-P01。
- 实物前提：安全隔离模拟源；不得接触运行高压海缆；几何参考明确。；模长残差低不保证矢量方向正确；没有原计数/源钟不逆造，没有实际频响/尺度不启用设备标定。
- 实际合同：[合同说明](../../tools/auv_evidence/MAGNETIC_CALIBRATION.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s6-01)。

#### AE-S6-02 主动横切与几何分项输出（P1）

- 当前功能：复用已有空间剖面/FWHM API，分开中心、宽度、相对垂距与绝对量资格；单侧、断段、错误模型和无高度分别拒绝。
- 输入与单位：x [m]；envelope [nT]；leg [text]；position_valid [bool]；calibration_id [text]；model [enum]。
- 指标：M01=background-corrected FWHM centre; M02=right crossing-left crossing in spatial m; M03=existing model-qualified shape_factor*W; M04=null without co-located seabed reference. Reject disjoint legs, spatial gaps, stale positions, wrong calibration/model and one-sided profiles.
- 图/表/实拍：AE-S6-02-F01, AE-S6-02-F02。
- 实物前提：可以先台架受控扫描；进入水域需已批准自主运动。；相对几何不是海床绝对埋深；模型、单位、源钟、标定和独立参考均需实际证据。
- 实际合同：[工具总说明](../../tools/auv_evidence/README.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s6-02)。

#### AE-S6-03 同次有限路线自主巡检（P1）

- 当前功能：以八层session、父ID、原生时钟与载荷合同关联同次有限路线；执行已有检测/状态/修正组件，完整TRACK窗口缺测与干预不删。
- 输入与单位：sample_id [text]；magnetic_nt [nT]；observed_offset_m [m]；detected [bool]；detection_score [fraction]；estimated_target_y_m [m]；observation_qualified [bool]；task_phase [enum]；geometry_allowed [bool]；autonomy_allowed [bool]；surge_setpoint_mps [m/s]；lateral_setpoint_mps [m/s]；guidance_origin [enum]；pose_east_m [m]；pose_north_m [m]；motion_kind [enum]；reference_y_m [m]；reference_valid [bool]；reference_independent [bool]；reference_source_id [text]；reference_kind [enum]；frame [enum]；intervention [bool]；mission_result [enum]；chain [eight_explicit_layer_records]。
- 指标：M01 sampled search-to-confirm; M02 ordered confirm-to-track; M03 complete model-record motion onset (not physical latency); M04 complete frozen-core target RMSE; M05 complete chain TRACK samples/ALL planned core samples; M06 sample-occupied within-corridor line cells/ALL declared cells; M07 full numeric trace/model outcome only; M08 eligible associated layers/ALL 8*planned samples; M09 recorded/ALL planned samples; M10 marked intervention samples (not independent events); M11 null physical inspection NOT_RUN. Exact formulas and exclusions: inspection_route.py and INSPECTION_ROUTE.md.
- 图/表/实拍：AE-S6-03-F01, AE-S6-03-F02, AE-S6-03-V01。
- 实物前提：S5能力与目标条件；全部核心流同次采集。；bridge/PC104/STM32/运动为数值适配器，完整感知与真实巡检未执行；不能把八层表格当艇体闭环。
- 实际合同：[合同说明](../../tools/auv_evidence/INSPECTION_ROUTE.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s6-03)。

#### AE-S6-04 无源、低质量、丢失与重捕（P1）

- 当前功能：直接执行完整已有纯v2 API，场景标签不进入算法；固定全窗口分母，保留缓存接受、假峰、多源、低质量、短丢失与重捕反例。
- 输入与单位：sample_id [text]；capture_session_id [text]；window_id [enum]；target_present [bool]；target_trackable [bool]；magnetic_nt [nT]；magnetic_time_s [s]；navigation_sigma_m [m]；detected [bool]；detection_score [fraction]；output_mode [enum]；lateral_valid [bool]；guidance_speed_mps [m/s]；guidance_heading_deg [deg]；safe_lock [bool]；continuity_reason [text]；input_payload [json]；output_payload [json]；guidance_payload [json]；input_sha256 [sha256]；output_sha256 [sha256]；physical_feedback [m/s]。
- 指标：Full original pure v2 step_with_guidance executes scripted navigation/magnetic inputs, never labels. M01=anomaly detections during independently labelled named-target absence (not an onboard identity-classifier false-positive claim); M02=geometric TRACK+lateral_valid while annotated untrackable/all fixed untrackable evaluation points; M03=geometric rejection/all fixed trackable evaluation points. Rates use predeclared baseline/degradation/post-recovery windows, withhold exact ratios on missing/unknown native output, retain full denominators and observed bounds. Unknown or algorithm-derived labels withhold rates. M04=first observed recovered geometry time minus planned restoration start, only after initial Track, observed withdrawal during degradation and complete labelled restoration scan; M05=recovered/one full planned recovery attempt, ineligible remains explicit null with denominator=1. M06=recorded/all382 planned samples; M07=null independent physical recovery; M08=qualified labels/all40 planned evaluation samples; M09=locked zero computed-guidance output/all predeclared invalid-input stimulus samples, not a safety-release rate. T01 retains all five planned windows, missing records, modes/reasons and negative results. Cached geometry is not named-target identity, command application or actual motion; thresholds field UNSET.
- 图/表/实拍：AE-S6-04-F01, AE-S6-04-T01。
- 实物前提：源变化或退化由人工安全方案控制。；缓存几何资格不等于命名目标身份或执行许可；标签未知时撤回错误率，物理恢复始终为空。
- 实际合同：[合同说明](../../tools/auv_evidence/DEGRADATION.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s6-04)。

#### AE-S6-05 声学/海床参考与绝对量许可（P1）

- 当前功能：保留relative_z、海床height、axis_depth与cover的分项条件、拒绝原因和m单位；只补元数据，旧值和空值不改。
- 输入与单位：relative_z [m]；relative_valid [bool]；height [m]；reference_fresh [bool]；same_origin [bool]；radius [m]。
- 指标：M01=valid same-origin fresh-reference axis-depth rows / all rows; axis=z_rel-height. M02=valid cover rows / all, cover=axis-radius; absent radius withdraws cover only. M03=null without independent burial truth.
- 图/表/实拍：AE-S6-05-F01, AE-S6-05-T01。
- 实物前提：实际声学/高度参考按设备核实；未接入时软件准备不受阻。；缺半径只撤回cover；共享测高偏差、总不确定度与独立埋深真值未建立，不声称真实声磁融合。
- 实际合同：[合同说明](../../tools/auv_evidence/SEMANTIC_TABLES.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s6-05)。

#### AE-S6-06 关键方法对照与重复性归因（P2）

- 当前功能：已有常数比例与仿射宽度API共享冻结输入，TRAIN拟合、HOLDOUT决定接受、最终TEST只作独立评价；所有9个计划TEST样例和拒绝都保留。
- 输入与单位：acquisition_id [text]；canonical_acquisition_id [text]；group_id [text]；split [enum]；capture_session_id [text]；input_payload [json]；input_sha256 [sha256]；reference_m [m]；reference_valid [bool]；reference_independent [bool]；reference_usage [enum]；reference_kind [enum]；reference_source_id [text_or_null]；method_results [json]；result_sha256 [sha256]。
- 指标：Existing constant-factor and affine-width calibration APIs share frozen scan inputs, FWHM profile and native release gates. TRAIN fits parameters, HOLDOUT controls acceptance only, final TEST labels never enter either runtime estimator. M01=mean of three group (affine MAE minus constant MAE), each group using all three planned TEST scans; null unless all nine final TEST pairs are recorded, natively valid and independently annotated relative to estimates. No selective survivor aggregate. M02/M03=documented valid constant/affine outputs/ALL nine planned TEST scans, with observed rejection and unrecorded counts separate; this is coverage, not unknown reliability. M04=eligible final TEST pairs/9; M05=fully paired groups/3; M06=recorded acquisitions/33. M07=null independent physical benefit, physical trials=0; M08=null native kernel timing not recorded; M09=qualified final TEST generator annotations/9. T01 keeps all groups, signed effects/withholding, fit acceptance, one vs two parameters, unknown timing and synthetic evidence grade. Canonical/input-content aliases, final-label leakage, unmatched versions/inputs and mixed sessions are rejected. Generator parameters are not physical truth; no device profile is selected or execution permission changed.
- 图/表/实拍：AE-S6-06-F01, AE-S6-06-T01。
- 实物前提：危险消融只离线；当前仅预建对照入口，不扩研究问题。；合成生成参数不是实物真值；原生范围/形状资格不为比较而放宽，真实收益和原生时序未测。
- 实际合同：[合同说明](../../tools/auv_evidence/ATTRIBUTION.md)；样例见[资产汇编](ASSET_REVIEW.md#ae-s6-06)。

