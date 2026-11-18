# AE-S4-03：独立参考与导航评估（离线平面链）

实现external_reference.py，复用metrics.independent_rmse的保守来源门槛、wrapped_error_rad、既有封口/派生/图/报告/台账。先审计tools/offline_ekf_benchmark.py和common/sensor_extrinsics.py：前者现有truth topic是仿真/声明来源，不证明外部装置独立；后者有坐标/杆臂数学，但不能替代本任务的真实标定证据。没有调用其bag读取或生产控制流程。

```bash
python tools/auv_evidence/ae.py fixture --id AE-S4-03 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/run_reference_acceptance.py
```

仅比较水平ENU的艇体原点位置与ENU yaw（弧度，绕+up逆时针、从east起算）。不实现深度、3D姿态、速度精度或任意坐标/四元数解析。原生NED/经纬度/光学坐标须由独立有来源的适配完成；不能只改frame标签。当前真实外部装置、测量型号/固件/校准、时间同步和原件均NOT_RUN；软件夹具中的外部参考始终SYNTHETIC_EXTERNAL_REFERENCE。

输入合同见FIELDS及registry：sample_id、time_s/t_ns、nav_east/north/heading/valid/source_id/frame；reference_x/y/heading/time_s、valid/kind/source_id/independent/used_by_navigation/frame/quality；平面传感器位置协方差xx/xy/yy（m²）、reference_position_bound_m/heading_bound_rad；clock_mapping_verified/id/bound_s、reference_mapped_clock_id/navigation_clock_id，以及共同source/session/host/boot/clock。raw保留所有值、未核声明与缺测，不从曲线相似性推断来源独立或时间同步。

config冻结evaluation_window_s、全部planned_samples、最大邻接间隔/关联时间/时钟界/参考界，以及speed_bound_mps/yaw_rate_bound_radps。transform冻结from/to、绕up旋转yaw、平移、艇体系从body原点到参考sensor的lever_body_m、sensor_yaw_in_body_rad、独立position/heading标定界、id/provenance_id/verified、fit_scope=SEPARATE_CALIBRATION和不接触评估窗口的calibration_window_s。当前不自动拟合任何旋转、平移、比例、时间偏移或杆臂。不能把待评轨迹拟合后的残差当绝对精度；分离窗口/verified声明只是可核前提，并不证明真实标定本身正确。

双方native_stamp_ns为十进制字符串，参考另存native_clock_id/native_boot_id。冻结reference_clock_map与navigation_origin_ns，复用clocks.apply_map只在观测标定区间、同clock/boot内映射；先做整数epoch相减才转换相对秒。映射后的reference_time_s和原生navigation时间须与显示坐标一致；不接受浮点epoch、映射外推或低报误差界（apply_map的0.5ns舍入界也保留）。夹具采用1800000000000000001→1700000000000000001ns精确平移、单独1ns映射声明界，因此default总位置/航向比较界为0.1350000025m/0.0150000005rad，前述约0.135m/0.015rad为简写。真实时钟校准来源仍需原始配对与审核，不由verified布尔值证明。

变换为 heading_body = wrap(heading_sensor + frame_yaw − sensor_yaw_in_body)，p_body_ENU = R(frame_yaw)p_sensor_local + translation − R(heading_body)lever_body。杆臂旋转使用独立参考航向，不能使用待评估导航航向消除其误差。位置协方差须有限、对称2×2半正定；仅旋转传感器位置协方差，并明确它不是加入杆臂/姿态后完整body协方差，不画成估计器置信区间。

transform.position_bound_m的合同是：覆盖整个评估几何范围内传感器位置刚体变换的总误差（包括原点、旋转及标定），尚不包括另算的杆臂项；不能拿仅平移误差冒充总界。若提供的yaw/原点标定不能证明该位置界在全部评估范围内成立，verified应保持false。navigation_clock_id/reference_mapped_clock_id指规范评估域；原生导航戳经navigation_origin_ns定义的平移转成相对坐标，原生参考戳先映射到该导航戳坐标。共同receive字段是另行冻结的记录角色，不参与本次误差/时钟界计算。真实采集还须提供两方原生时钟/boot及映射来源，不能从fixture的公共元数据推断。

不插值、不外推、不选择最接近或误差最小的参考。输入必须显式关联到冻结的sample_id/time_s；同一预登记点重复即拒绝。关联时间差绝对值超过门限、时钟映射未知/超界、参考过旧或质量非VALID、参考参与导航或同源、标定/杆臂未核、评估段拟合对齐、无协方差/误差界均令该点eligible=false，位置/航向误差及变换参考输出null；不补0。混来源/session/host/boot/clock/map、未登记点或网格时间改变拒绝聚合。合成标定/参考不能升级成REAL。

比较界（不是估计器CI）：d = |t_ref_mapped − t_nav| + clock_mapping_bound_s；h_bound = reference_heading_bound_rad + calibration_heading_bound_rad + yaw_rate_bound_radps*d；p_bound = reference_position_bound_m + calibration_position_bound_m + |lever|*h_bound + speed_bound_mps*d。该界有条件依赖声明的速度/角速率及装置/标定界成立；不从协方差的1σ直接推导保证界，也不宣称覆盖概率。航向误差保留wrap后的符号。

| 指标 | 定义 |
|---|---|
| AE-S4-03-M01 | eligible点/全部预登记点，缺整条navigation记录仍在分母 |
| M02 | 相邻计划点均有效且间隔未超限的秒数/完整声明窗口秒数；不跨失联桥接 |
| M03 | 有效窗口点上水平sqrt(mean(de²+dn²))，逐点等权，非时间加权 |
| M04 | 有效点上sqrt(mean(wrap(heading_nav-heading_ref)²)) rad |
| M05 | 有效点最大水平误差m |
| M06/M07 | 有效点最大的声明参考比较位置m/航向rad界 |

没有有效参考时M01/M02=0，M03–M07=null+reason。派生planned_samples.json、reference_summary.json保留全部分母、邻接有效区间、排除计数、标定与界。缺navigation的计划占位是PLANNED_GRID_NOT_OBSERVATION、无原始来源指针；不是新造测量，raw保持缺失。quality只核raw结构，不把参考无效误写成捕获失败；报告另外列eligible数量和科学结论上限。

AE-S4-03-F01画内部估计和有效独立参考的body原点航迹，标ENU/m并保持等比例；缺失点断线。F02画水平误差、wrapped航向误差、各自声明参考比较界与全部计划点有效性，不画完整协方差CI。原生时间、规范显示时间窗、源输入哈希、renderer代码/环境/命令与PNG/SVG/sidecar封口；全部NEEDS_REVIEW，不自动进入论文/答辩。

F02区分有效点和有效相邻区间，不用阶梯图把半个失联区间画成有效。三个面板共享声明的完整时间窗，即使误差全null仍保留0–6s等声明范围；未评价说明放在数据区外。sidecar列出每条曲线真实x/y字段及派生单位，F01参考曲线使用reference_body_east，不误写成估计轨迹的nav_east。长间隔插入绘图断点，不用连线跨越缺口。

八场景：default、no_reference、reference_dropout、wrong_lever（已知标定未核）、estimate_as_reference、fitted_alignment、unverified_clock、missing_navigation。default七点位置偏置(.3,.4)m、航向偏置.02rad，正确参考变换后水平RMSE=.5m、航向RMSE=.02rad、比较界.135m/.015rad；这是手算夹具结果，不是装置精度。reference_dropout中2/3/4号点缺，点覆盖4/7、时长2/6；缺3号navigation时点覆盖6/7、时长4/6。已知错杆臂/泄漏/未知时钟均撤回误差；一个错误却被人工声称正确的标定仍会产生有偏结果，程序不会神奇发现或拟合修正，真实标定审核仍不可省略。

补采最小前提：复用场地已有独立参考，不强制购置装置；提供完整原件、装置/校准/质量/协方差/界的定义与来源，证明参考未参与被评算法，给出同session两流的时钟映射、ENU原点/轴、安装杆臂/航向和与评估分离的标定记录。按真实字段另建profile和来源见证。任何真实水域操作与现场许可仍NOT_RUN/false；Jetson HANDOFF不变。

显式空间变种另见[SPATIAL_REFERENCE.md](SPATIAL_REFERENCE.md)；本页旧平面default、八场景和M01–M07口径保留，不能通过向旧profile添加z字段宣称3D。

F01导航位置按自身nav_valid、ENU/source、有限东/北坐标和原生整数时刻与评价坐标的对应检查；无效点断开，缺参考或航向不会自行删掉仍有效的位置。sidecar记录逐点排除原因。旧schema没有显式导航原生clock/boot，保留该历史能力边界，不从接收身份补造字段，也不要求旧raw具备空间schema的新身份。旧误差和覆盖指标定义不变。
