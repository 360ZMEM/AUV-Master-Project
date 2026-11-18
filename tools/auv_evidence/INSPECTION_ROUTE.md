# AE-S6-03：同次有限路线的离线证据链

本模块只读取/生成文件，不运行ROS节点、bridge、设备或水下任务。`inspection_route.py` 实际执行既有v2 `MagneticDetector`、`V2StateMachine` 和 `compute_tracking_correction`；几何确认是已声明合成偏移输入，bridge/PC104/STM32为数值适配器，运动是离散运动学模型。没有执行完整 `AuvMagTrackingPipelineV2` 或验证真实磁反演、链路、运动、目标线。所有夹具保持SYNTHETIC，物理结果M11始终null。

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-03 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-03 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/run_inspection_acceptance.py
```

在实际可用的Python环境运行。当前机器共享挂载根目录发生readdir EPROTO，专用测试venv与导入兼容文件见本轮OUTPUT；它们是环境恢复措施，不是通用运行前提。单图重绘使用已有 `plot --run RUN_ID --figure AE-S6-03-F01/F02`，追加revision，不重新生成原始数据。

## 复用、原件与执行范围

每run `raw/reused_sources/AUV-Master-Mag/src/auv_mag_tracking/v2/` 保存 types/config/detection/state_machine/tracking 五份实际源码及SHA。`raw/inspection_source_contract.json` 明确未实现的感知、设备和运动边界。如使用本机导入兼容帮助文件，它的原字节、SHA和作用范围另存 `raw/execution_helpers/`，不替换供应源码。

每个场景使用同一 `canonical_input_id=SYN_FINITE_ROUTE_SEED42` 的确定性数值条件，变种不是独立实物重复。新run/session仍唯一。源码/配置/原始JSONL不可被重新出图覆盖；config_snapshot和每版derived/figures/reports有独立源码快照与校验和。实际视频 `AE-S6-03-V01` 不生成假文件，保持BLOCKED_DATA。

## 冻结计划与时间

- 120个完整计划样本，dt=0.2s、样本末时刻0.2–24s；核心Track窗口预先固定为[3,22]s，共96点。缺记录不缩小分母，也不重新选“最好”的跟踪窗。
- 有限直线：FIXTURE_XY中x∈[0,10]m、y=0，20个0.5m格；corridor半宽0.5m。没有ENU/NED、任意折线或真实位置标定推断。
- 初始模型位置(0,0.8)m。磁包络是声明的检测器测试斜坡，偏移观测是数值输入，不是已实现的磁反演。既有修正输出m，经冻结的1s模型响应时间适配为m/s并限幅；不当作推力分配或执行器标定。
- 每行time_s/t_ns为样本末规范坐标。各层另存原生整数十进制ns、clock_id；第一原始观测为1800000000000000001。观测至STM32位于tick起点，模型motion在tick末。没有接收/执行实测延迟声明。
- 当前只接受同名、明确声明的原生采集域，次序非递减且在冻结tick跨度内；跨主机/跨clock映射及不确定度传播需另做，不能只改clock名称冒充已同步。

## 行字段与八层关联

共用字段仍是core.COMMON、units、time_s、t_ns；原始数据`raw/records.jsonl`，事件列表单独保留。以下字段在registry和stages.CONTRACTS逐项登记：

| 字段 | 单位/语义 |
|---|---|
| sample_id | 与ALL planned_samples一一对应的字符串，未计划/重复/逆序拒绝 |
| magnetic_nt / observed_offset_m / detection_score / detected | nT、m、无量纲检测分数、布尔；分数不等于概率或几何许可 |
| estimated_target_y_m / observation_qualified | m及明确资格；合成确认不是FWHM验收 |
| task_phase / geometry_allowed / autonomy_allowed | SEARCH/CONFIRM/TRACK/REACQUIRE和两种不同布尔许可，均非现场放行 |
| surge_setpoint_mps / lateral_setpoint_mps / guidance_origin | m/s及观测驱动/预设路线归属；相同航迹不能证明源参与闭环 |
| pose_east_m / pose_north_m / motion_kind / frame | m，当前FIXTURE_XY数值模型状态；不是独立实测运动或ENU |
| reference_y_m / reference_valid / reference_independent / reference_source_id / reference_kind | 声明模型目标及来源资格；当前仅SYNTHETIC_MODEL_TARGET，不支持实际外部参考误差结论 |
| intervention / mission_result | 明确标记的干预样本、IN_PROGRESS/MODEL_COMPLETED；数值完成不等于实艇巡检成功 |
| chain | observation→estimate→mission→setpoint→bridge→pc104→stm32→motion，八个键全部保留，未记录层为null |

每层记录包含 `record_id,parent_id,session_id,clock_id,stamp_ns,source_kind,record_kind,recorded,payload`。ID需非空且整run唯一，parent指向上一个层的实际记录ID；不以最近时间或相似曲线猜关联。session/source_kind必须与行一致，混次或混来源使quality FAIL、无指标/图。缺层、坏父ID、未知时钟、时间越界、非原生ns、载荷不符撤回该层及下游资格，保留原值和原因。

payload将原磁/偏移、估计/资格、任务/许可、逐层设定值、运动位置分别绑定到行字段；同名ID不代表值相同。模型运动另核对本tick位移=命令速度×dt，缺前点不跨缺口验证。未获自主许可的非零设定值撤回完整数值trace资格，包括核心窗外。来源声明、哈希和数值方程一致性都不是独立因果/物理反馈证明。

## 指标

| ID | 公式、分母和条件 |
|---|---|
| M01 | 首个关联CONFIRM样本时刻−计划首样本时刻，s；缺关联返回null |
| M02 | 首个关联TRACK−CONFIRM，s；要求确认在前，缺项/逆序null |
| M03 | 首个完整且有运动设定值的TRACK样本−首TRACK，s；仅模型离散tick起点，不能称物理响应时间 |
| M04 | 固定核心96点的sqrt(mean((pose_y−reference_y)²))，m；任一计划核心运动/目标参考缺失则null，绝不只算好点 |
| M05 | 完整八层关联、观测驱动、模型方程/许可一致且为TRACK的核心点 / ALL 96计划核心点 |
| M06 | 在corridor内、合资格motion/模型目标且处于TRACK的已采样占格数 / ALL 20目标格；无参考null，不插值证明连续覆盖 |
| M07 | 完整数值trace合同与MODEL_COMPLETED结果的布尔值：完整计划、完整核心、全格占用、正序阶段、无标记干预、无未授权命令；不是因果或实艇认证 |
| M08 | 各层合资格记录数之和 / ALL 8×120计划层记录，逐层分母各120 |
| M09 | 已记录样本 / ALL 120计划样本 |
| M10 | 标记intervention=true的样本数；不是去重干预事件数或独立试次 |
| M11 | null；真实同次巡检、独立动作/运动反馈NOT_RUN |

所有现场门槛UNSET。数值参数只核对离线数据合同，不签发真实安全或科研指标通过。当前参考只支持声明的合成目标，真实参考适配/标定/界定义继续缺项。

## 图、报告、反例及补采

F01显示声明模型目标、合成观测目标估计、数值运动与任务阶段；F02用同一规范时间显示磁观测、许可/完整trace、设定值、条件横偏及八层记录覆盖。图保留来源、模型/设备NOT_RUN和缺项；遗漏计划点使曲线断开，不画假连续轨迹。sidecar记录实际字段/单位、全时间窗、脚本/原始/指标SHA、参数、排除条件、源码环境，全部NEEDS_REVIEW。

`inspection_summary.json`和`chain_association.csv`保留逐层分母/拒绝原因，`planned_samples.json`保留原计划。报告中的C01仅支持离线记录/分析流程。十场景覆盖default、mixed_session、missing_pc104、preset_route、unverified_clock、no_reference、missing_core_sample、human_intervention、wrong_parent、altered_motion；混session预期拒绝出图，其他负场景仍显示缺口，不悄悄删除。

实采前需要同一canonical session的原磁、估计/资格、任务/许可、路径/设定值、可验证请求/接纳/应用关联、实际PC104/STM32来源与协议版本、独立运动/导航和目标线、原生clock/boot及同步映射/误差、所有干预/退出/结果和同次原视频。当前真实接口中缺失的ID/独立反馈须先审计登记，不把数值键当作已有设备能力。完整v2感知与ROS全链、实际外部参考、真实运动及同次有限水域任务仍NOT_RUN；Jetson继续[HANDOFF](HANDOFF.md)，field_release_authorized=false。

## 已核源码到实际采集的交接表

依据当前 `brain_linux/src/auv_control/auv_decision_ros/cable_tracking_node.py`、`brain_linux/src/auv_interfaces/msg/Setpoint.msg` 与 `docs/real_deployment/08_cable_inspection_io_contract.md` 的只读检查；仅确认源码接口，不证明当前部署/QoS/固件或真实采样已核。

| 层/实际入口 | 已核事实与待补项 |
|---|---|
| `/auv/sensors/magnetic`，sensor_msgs/MagneticField | `_on_magnetic`读取三轴Tesla×1e9为nT；该回调保存接收monotonic时间，没有在此保留原header采样stamp。源失鲜与接收失鲜必须另记，不能把当前接收时间当源采样时间。 |
| `/auv/state/filtered`，nav_msgs/Odometry | 是节点导航输入；不能自动用作独立导航真值或独立目标线，frame/原生时钟/外参和原件另核。 |
| `/auv/mission_command`、`/auv/cable/mission_command`，std_msgs/String | 任务输入，不是动作完成或实际目标确认；保留原JSON/错误和同次来源。 |
| `/auv/cable/tracking`、`/auv/cable/diagnostics`，std_msgs/String | 跟踪/诊断JSON输出；派生Float32/Bool话题不替代原JSON、原磁和分项资格。 |
| `/auv/arbiter/status`，ArbiterStatus | 仲裁状态输入，不能单独证明PC104接纳、STM32应用或独立运动。 |
| `/auv/control/setpoint`，auv_interfaces/Setpoint | 当前消息有header、mode、目标depth/heading/speed和target_x/y等，没有原生request_id或lateral velocity字段；本夹具的父ID/横向m/s不可直接冒充实际wire字段。 |
| PC104接纳、STM32应用、独立运动反馈 | 实际可关联ID/ACK/计数、物理反馈和clock接口UNVERIFIED。先在源码/台架只读采样中核实可用性，不能只给fixture键改名。 |

该映射尚不是已验收的rosbag→AE-S6-03适配器。真实数据导入需另做严格profile和语义/clock/参考验证；源时间缺口、反馈缺口继续对应AE-S3-02-G003/G002。
