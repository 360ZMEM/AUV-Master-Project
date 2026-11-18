# AE-S5-02：系统能力与安全基线对照

实现baseline.py，既有core/stages/pipeline负责原始封口、质量、版本、图/报告/台账。它不改生产算法或安全配置；所有现场许可false。能力归属和方法性能是分开的证据，不把自动化能力提升写成控制算法创新。

```bash
python tools/auv_evidence/ae.py fixture --id AE-S5-02 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
# 仅当前主机的既有切线/LOS及运动学模型；无MPC求解、ROS或网络
python tools/auv_evidence/ae.py benchmark-guidance-pairs
python tools/auv_evidence/ae.py run --run MODEL_RUN_ID
python tools/auv_evidence/run_baseline_acceptance.py
# 仅复用原始包更新图/报告和模型来源说明，不再次运行模型
python tools/auv_evidence/refresh_baseline_figures.py --acceptance ACCEPTANCE_DIRECTORY
```

先读的现有源码：common/enums.py、桥接arbiter.py/autonomy_guard.py、cable_mission_autostart_node.py，以及tools/mpc_xy_yaw_extreme_benchmark.py。旧基准允许MPC调速而固定速度基线没有相同速度权限；不同变种还可使用不同yaw_rate_gain，失败时延曾填0。它们不是本工具自动认可的单一方法公平对照；不导入旧0值当实测时延，不依据旧百分比做现场结论。

T01是原系统/新增软件能力与责任对照：原设备/固件能力仍UNVERIFIED；新软件的协议枚举、命令仲裁、guard、任务发布源码按AST/文件实际存在记录SOURCE_PRESENT_NOT_DEPLOYMENT_PROOF。任务autostart只发布任务，不拥有任务状态。底层PID/分配位置没有本次已核固件证据，保持未知，不推断“不存在”。每行保留责任、精确路径/冻结原件/SHA、证据种类与NOT_RUN边界；raw/capability_inventory.json和capability_sources/是输入。该表不是逐周期通用表，不是设备能力证书或算法创新证明；主记录SYN/SIM来源与从属REPOSITORY_SOURCE_AUDIT证据分列。

对照原始FIELDS：attempt_id/pair_id/arm/canonical_attempt_id、cycle_id/cycle_elapsed_s、profile_sha256、route_sample_distance_m、heading_command_rad、solve_start_ns/end_ns/clock_id/verified、latency_kind、attempt_outcome/intervention_count、state_x/y/heading/speed、thrust_command及共同来源/记录字段。模型thrust_command单位为model_input，不能套用物理推力/百分比标定。循环局部时间不等于文件记录t_ns坐标。原生纳秒为十进制字符串，先整数相减再换ms，不从浮点epoch计算时延。

config先冻结所有planned_pairs及两侧attempt_profiles。每个尝试有唯一canonical_attempt_id、method_id及方法参数；方法差异是明确的处理变量。锁定条件为low_level_kind/SHA、plant_parameters、route/environment/initial_state/input_realization SHA、目标速度与速度权限、period/cycles/全评估窗、safety_profile SHA与enabled/verified、outcome_scope、测量主机、error_definition及latency_scope。条件摘要不以运行结果拟合，不用“最近似”的不同场地/速度/参数拼配。已观察行的profile SHA须与原计划完全一致。

M01的“匹配”指预登记条件设计匹配；缺失运行没有因此被证明实际执行了该配置。观察到的profile必须一致，缺失尝试继续在分母。手动/自主混合、安全profile关闭/未核、低层身份未知或任何锁定条件不同，都列出排除原因，不算算法性能差异。离线safe profile只证明本工具无实物执行且模型有界，不是现场安全审批。REAL文件不能拿numeric/kinematic低层身份代替固件；需要另行核验真实来源、固件/参数、配置和安全基线。

同一canonical循环的完全相同副本保留在raw并标duplicate_import_copy，不能增加独立尝试/配对数；冲突副本、未登记点/尝试、计划别名、错误profile、混来源或单尝试混clock/host/boot拒绝。每尝试按原计划检查全部cycles/本地时间，缺点不插值。不拿最后一个样本补完整窗口，不根据成功结果选择配对。

| 指标 | 定义与分母 |
|---|---|
| AE-S5-02-M01 | 声明匹配且安全自主的配对数/全部预登记配对 |
| M02/M03 | 基线/候选已记录、完整、无人工干预的success数/全部声明匹配计划尝试，失败/中止/invalid/未记录不从分母删掉 |
| M04 | 上述candidate−baseline已记录成功比例差；不是未知真实成功率或因果效应估计 |
| M05 | 每个合格配对的候选−基线 sampled-route距离RMSE，再取配对间中位数，单位m |
| M06 | wrap相邻heading_command差/声明period的RMS，候选−基线配对差之中位数，rad/s；不是角度方差 |
| M07 | 本地已核同域start/end得到的声明kernel平均ms，候选−基线配对差之中位数；非目标调度/实时保证 |
| M08 | 误差+控制+时延全部合格的配对数/全部声明匹配配对 |
| M09 | 有原始记录的尝试数/全部预登记尝试 |

M05/M06/M07分别使用各自完整、无干预且量值/时钟合格的配对分母；时延未知不能撤回仍有效的误差/控制数据。失败/中止若完整记录了原声明窗口，仍参与相应性能量计算；invalid、干预、缺点窗口不参与，但排除/全计划分母始终保留。只有部分幸存完整窗口时，数值仅代表该条件子集，不能宣称整体算法改善。符号保留，不取abs、不删反向收益，不把缺失点填0。缺失结果是not_recorded，不悄悄当作观测到的失败；M02–M04只是文档成功比例，两个方法都未记录而M04=0不能证明效果相同。

夹具三配对×两方法×四周期：基线误差恒1m，前两候选.5m，第三候选2m且结局failure；全部完整。默认M01=1、M02=1、M03=2/3、M04=−1/3、M05=−.5m、M06=−.05rad/s、M07=1ms、M08=M09=1。第三对性能变差仍保留。删掉第三候选整条记录后M03仍2/3，M08=2/3、M09=5/6；不能变成2/2。参数不匹配或干预排除第二对后，余下误差差中位数变成+.25m，不掩盖负结果。duplicate_copy增加4个副本记录，但仍6个计划尝试。conflicting_duplicate应quality FAIL、metrics空、T01不生成、plot拒绝，负报告仍保留。

有界真实离线执行复用旧benchmark的nearest_index/sample_by_s/initial_state/plant_step及既有切线/LOS命令逻辑，不实例化MPC优化器。默认4对×2方法×120周期、dt=.1s，每臂12s模型推进、120次转换，评估转换前0..11.9s的120个样本；terminal_states另存12s模型状态。不是墙钟等待12s，也不是完整航线/艇任务成功。四个预定初始偏置/稳态流场，共用同对输入/模型/速度/8.0yaw gain，固定thrust输入12*1.35²、速度策略相同；两种执行先后各两次。最大4对/120周期，实际捕获循环墙钟最多60s，超限ABORTED保留部分事实，不重试设备动作。

实际模型原始来源为SIMULATION；状态/路径不是物理传感器，source_stamp_ns=null，receive字段是本机观察点；latency_kind=REAL_HOST_COUNTERS_ON_SIMULATION表示同进程monotonic命令kernel计时。kernel不包含plant_step、记录器flush/fsync、导入/首启或ROS调度；共同记录开销仍可能影响主机抖动，不能把本机数值外推Jetson。已有脚本mean_solve_ms=0占位没有用作测量。轨迹误差是前向索引窗口中的离散计划路点距离，非任意折线精确横偏或独立定位精度。原路径实际canonical JSON字节SHA、输入/初始条件、复用源码、执行顺序、原生counter、每臂terminal/events都冻结。

AE-S5-02-F01显示全部计划对的有符号误差/控制/时延差及条件匹配，底部为预先声明代表对的原始误差/控制时序；代表对不按效果挑选，缺点断线，拒绝条件对不画性能时序。comparison_summary.json、attempt_results.csv、pair_results.json保留每对/每尝试、全计划/每指标分母、重复及理由；sidecar保留列、单位、文件时间与局部时间区别、来源及renderer/环境/输入SHA。所有图NEEDS_REVIEW、不自动进入论文/PPT。

图上直接保留匹配组已记录完成分母、全部计划未记录数和已观察非成功数；删去失败记录后“已观察failure”变为“未记录”，分母不能变小。sidecar同时保存每尝试outcome/intervention/实际及计划cycles。实际SIM模型的analysis/图/报告/台账明确为“既有代码与模型执行”，与手算SYN夹具分开；坐标仅SCRIPT_LOCAL_XY，不自动声称ENU/NED；source_kind仍SIMULATION，本地主机counter是从属字段，不提升为REAL实艇数据。

模型的M06使用声明的模型周期，M07使用真实主机counter，两者的时间角色不同。相邻命令速率只覆盖已记录的N−1个区间，不虚构窗前命令或最后12s终态处的额外指标；target_speed是相同模型纵向速度目标/权限，不等于有流条件下两条轨迹的地速必须相同。窗口与公式在看结果前固定，不能选窗口制造优势。

实物前提仍为同一已核底层固件/参数、安全配置、同路线/输入/场地/速度权限和同步/记录体系、全部预登记尝试/失败/干预原件；未知项明确保留。高风险消融只可隔离回放或仿真，本工具不关闭实艇保护。系统自动化能力与算法效果仍分开，不能把新增任务发布/仲裁节点写成底层控制创新。Jetson HANDOFF不变。

当前正式验收为内建SYN夹具和既有软件SIM模型。外部CSV/历史控制文件的S5-02专用profile尚未验收；缺raw/capability_inventory.json的输入明确quality FAIL，不自动把当前源码补作历史系统证据。其他stage既有CSV能力不因此变成此实验的完整适配。补采时需冻结比较时的软件/固件/参数及能力来源，不能只给两条输出曲线。
