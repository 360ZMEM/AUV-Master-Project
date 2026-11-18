# AUV-EVID-S0S6 目标端接手

本轮在 x86_64 Linux 离线主机执行。Jetson、PC104、STM32、BMS 和水域测试均 NOT_RUN。
`field_release_authorized=false`，本工具不签发安全许可。编号不构成动作授权。

## HANDOFF / AE-S3-04-G001：Jetson 尚未收口

1. 在目标 Jetson 上只读识别设备型号、载板、内核与 BSP；运行 `python tools/auv_evidence/ae.py doctor --offline`，保存返回的 capabilities 路径。
2. 对照实际 thermal type、hwmon name/label 核实单位与测点。当前工具动态读取标签，保留原始单位；不把某个固定 thermal_zone 当 CPU。
3. [TEGRASTATS.md](TEGRASTATS.md)已补有界前台采集器、分流原文字节、read接收钟和TERM/KILL/wait清理；实际本机替身验证范围读OUTPUT/acceptance。Jetson实际生命周期/速率、标签、采集额外开销及目标退出仍NOT_RUN；源采样clock/sequence未知，不能用read批量到达时间积分成源能量。目标profile未经核实不启动，本机替身不等于目标验收。
4. nvpmodel/jetson_clocks 查询权限和目标只读 profile 尚未核实。不要运行裸 jetson_clocks、模式切换、锁频、风扇调节或写 sysfs。本轮没有实施这些设置。
5. 温度、功率、计算延迟需要同会话、时钟域和误差界。模块输入功率不等于整艇功耗；芯片温度不等于舱内温度。

## AE-S3-02-G002：物理响应不可观察

最小补采字段：同 session 的故障触发、最后有效包、源采样与接收时间、软件状态/权限、所选命令、PC104 接纳/回显、独立转速或运动反馈。回显不充当转速；无反馈时 M04 继续为 null。

历史 bag 的实际复核显示 shadow_cmd/shadow_telemetry 没有记录。源码 `bridge_node.py::_publish_command/_publish_arbiter_decision` 在 passive_mode 分支发布 shadow 快照，正常发送分支直接使用 transport。因此只把 shadow topic 加入录制清单并不能保证拿到正常执行时的命令。不要为补证据切换 passive_mode 或改变执行链；先核实既有只读 fan-out/镜像原始包或独立日志，再登记 profile、权限、原帧、时钟和接纳/独立反馈。当前工具未作这类在线操作。

先核实只读文件或分流路径、消息定义/协议版本、生产端口占用和人员授权。`collect --live-passive` 当前明确拒绝启动；不会抢绑端口。

## AE-S3-02-G003：源采样失鲜与接收失鲜的差异

`frozen_source_live_packets` 夹具显示：当旧采样持续以新接收时刻进入 guard，接收年龄一直为 0，纯 guard 不会仅凭此识别源采样失鲜。夹具暴露问题，不改生产许可策略。
后续先追踪 source stamp/sequence 到实际 bridge 的传递和现有 packet-time gate，离线核实不同传感器的保护范围，再形成独立评审的修复方案。不得凭这一夹具直接改变执行许可或现场故障注入。

补充审计 [FRESHNESS_CHAIN.md](FRESHNESS_CHAIN.md) 已将旧磁回调、监督器、控制器、bridge 选定原方法体和纯仲裁/guard 接成 15 条件内存观察；原生 ROS 消息对象的原方法测试另记，未构造节点/上下文。原监督器能拒绝旧消息头，而重打新消息头/采样未知仍不可辨；纯 guard 许可与下游命令资格分别观察。正向 PID、父类发送、消息/clock/连接是声明替身，不能替代实际执行器、DDS、有效配置或真实采样时钟核验。G003 继续 OPEN。

## 文件导入和复核

当前导入器支持本工具封口的规范 JSONL run，以及直接只读 MCAP/SQLite3 bag；保留来源/session并标记 REPLAY。bag须提供锁定源哈希和来源证据的 provenance；不从文件名/topic 推断 REAL，不把记录时间当采样/接收单调时间。已实际对历史仿真包验证，不能升级为本次 Jetson/PC104 实测。显式 CSV、有界 ADC Recorder/Storage NPZ 与 PCAP 文件适配分别见 CSV.md、INSTRUMENT_NPZ.md、PCAP.md；真实原件来源/固件、profile/标定、跨时钟映射仍缺。
后续用 `python tools/auv_evidence/ae.py resume --id AE-S3-02 --dry-run` 恢复索引。

## AE-C09 媒体接手

`index-media` 已实现原件/编辑版哈希、P/V/run/session/来源校验、未知拍摄时间、显式逐帧PTS与至少两组人工标记的区间内仿射映射。`probe-video`已实际验证本地ffprobe原生PTS读取、精确整数ns换算及冻结报告接入。参见 [MEDIA.md](MEDIA.md)。无实际媒体不造实拍；无标记不推断同步；无探测证据时视频仍仅签名校验。实际原件、标记识别误差、时钟依据和内容人工审查仍缺。媒体索引不替代独立导航/动作真值；AE-S4-03 已有水平链和显式空间ENU/SO(3)离线合同，真实外部参考、标定、三维装置及垂向基准仍缺，见末尾空间参考前提。

AE-S1-04已完成离线供电/热健康分析合同。现场仍须核实已有V/I/温度接口、测点、单位、方向、标定、实际带宽与负载事件；不拆装/改高功率回路，不自动跑负载。无温度、预载基线、电流方向或已审阈值时相应结论继续不可评价。病例中的case温度不外推绕组，低速样本不验证纹波，指标不签发许可。

## AE-S6-03：同次巡检链的采集前缺项

当前 [INSPECTION_ROUTE.md](INSPECTION_ROUTE.md) 已将原磁→估计→任务→设定值→bridge→PC104→STM32→运动的八层来源、父ID、时钟和完整计划分母做成离线合同；数值适配器不是实际设备能力。该文末尾的源码交接表与 `checks/inspection-interface-audit__20261103T144317239938Z__7afc29536c97/` 保存了已核接口及原字节。

- `cable_tracking_node.py::_on_magnetic` 的当前回调保留接收 monotonic，没有在此保留原 header 采样时间；先核实完整传播链，不能用接收时刻替代源时刻。这是 G003 的具体源码依据之一，不在本任务修改生产保护。
- 当前 `auv_interfaces/Setpoint.msg` 没有 request_id 或 lateral velocity 字段。fixture 的 parent_id、横向 m/s 不能直接当成实际线协议；先核实可用请求/接纳/应用关联、计数器和原始帧，再制定实际 profile。
- `/auv/state/filtered` 是内部导航输入，仲裁状态与 setpoint 不是独立运动反馈；PC104/STM32 ACK、独立转速/运动、目标线、原生 clock/boot 与同步误差仍 UNVERIFIED。分别登记到 G002，不因 topic 有消息关闭缺口。
- 补采须保留同一 canonical session、全部计划核心窗口、干预/中止/失败和原视频。没有同次真实链就让 M11 保持 null；不把历史仿真与当前子链拼接为完整巡检。

本页仍是 HANDOFF，不构成现场动作或采集授权。

## AE-S5-01：有向路线日志的目标端接手

[ROUTE_FOLLOWING.md](ROUTE_FOLLOWING.md) 的 `polyline_*` 变种只执行原几何函数；真实任务仍 NOT_RUN。先冻结有效路线/版本/frame、任务ID、全部评价点、预定锚事件和源钟映射，再对照实际日志，不能用生成器进度标注给运行算法提示正确分支。

源码接口核实保存在 `artifacts/auv-evidence/checks/route-interface-audit__20261108T141646271594Z__a725528cf9c7/`，11份原件及3项既有纯任务状态测试另记：

| 所需量 | 已见源码声明 | 接手前仍须核实 |
|---|---|---|
| 任务/路线及版本 | mission String、黑板目标、active_plan_waypoints_xy_m 诊断 | autostart 的 mission_id 可缺；发布结束不是任务完成；有效参数、坐标与同任务关联待核 |
| 导航与源时间 | `/auv/state/filtered` Odometry | 内部估计不是独立真值；ENU转换、原采样header与clock/boot映射待核 |
| 航向/速度设定值 | `/auv/control/setpoint` Setpoint | 仅发布意图；无原生任务/路线ID或执行ACK，不推实际动作 |
| 自主许可 | `/auv/arbiter/status` ArbiterStatus | 软件许可/命令有效性不等于固件接纳或实体运动 |
| 任务结束状态 | inspection_task_status及bridge operational_status JSON | 已有SOFTWARE_ROUTE_COMPLETE，超时回UNKNOWN；不直接当per-task已核终止事件或独立物理完成 |
| 人工干预与进度锚 | manual setpoint/ownership及任务计划 | 缺topic不等于无人工操作；当前合成锚不冒充已具备原生事件接口，不从估计最近点反推锚 |

近距平行、自交宽窗、缺测/失鲜与未知锚均可能撤回关联，不能为了填满指标自动跨缺口连线或调参数选中目标段。完整18条件与回归须读取实际验收终态；运行中的service状态不是PASS。

## AE-C02：PCAP 原件与时钟接手

[PCAP.md](PCAP.md) 限定文件观察和显式来源/profile的S0/S3回放。现有console两份pcapng内容相同，当前协议可解码不证明历史固件/物理来源；只做UNVERIFIED inventory，不为它们编造REAL来源见证。源采样/接收monotonic/UTC均不从capture时间猜测；PC104 uptime、DVL uptime、downlink echo只是原生字段。原始动作状态未知与本次回放无执行分开。

S0解析率仅已识别所选UDP子集，不是网络送达率；S3响应M01–M06 null，F02因缺标注故障与clock映射BLOCKED_DATA。现场先审已有原始来源/固件/profile、捕获位置、发送/捕获分母、clock/boot与误差、同次故障/许可/命令/独立动作反馈。缺项保留AE-S0-02-G005、AE-S3-02-G005，不能从帧计数、命令或回显推定已停稳；不自动启动在线抓包或重做实物试验。

## AE-S6-06：已有方法配对的实际数据前提

[ATTRIBUTION.md](ATTRIBUTION.md) 只验证原有常数比例/仿射宽度标定的配对和三段拆分入口，生成器分离参数不是独立物理参考。真实方法归因须冻结同一输入、实际软件/固件/参数、安全基线、采集身份/clock/标定和独立参考；TRAIN、接受HOLDOUT、最终TEST以原采集会话分离，保留全部拒绝/失败/干预。

不能把接受检查所用HOLDOUT再次当最终独立验证，或用文件改名/参数微变充当独立采集。已有仿射范围门和常数方法的资格差异如实保留，不为实采对照关闭保护。实际kernel counter、功耗或控制平滑没有测量时保持NOT_RUN；不从一/两个标定参数推断计算代价。Jetson、独立动作反馈与源时刻传播的既有缺口不因此关闭。

## AE-S6-04：退化与重捕的直接 API 边界

`DEGRADATION.md` 及 `degradation.py` 执行完整既有纯 v2 API，但只消费声明的脚本导航/磁输入。独立场景标签不进入算法，算法输出派生的标签必须撤回错误率；实际补采需独立源状态/目标标签及原始时钟、完整计划窗口和失败/退出记录。

直接 API 的 magnetic.time_s 被保留，因此能够观察其失鲜 hold；部署回调是否传播原采样时刻依然是 G003，不能从此测试推定 ROS 端已经闭合。声明 profile 下，缓存横向资格可能在短暂丢失、假峰或背景变化中继续存在；几何资格不等于命名目标身份或执行许可，不能为美化离线结果改变生产保护。

现场先只读核实可用的源开关/独立标注、原采样 clock、导航质量、检测/几何/任务/制导输出、实际接纳与独立动作反馈。缺反馈则物理恢复 M07 继续 null；缺已知标签就不算检测/误接受率。源切换和故障注入需要现场独立安全方案，本工具不实施。


## AE-S4-03 空间参考的真实数据前提

[SPATIAL_REFERENCE.md](SPATIAL_REFERENCE.md)只实现显式空间位置/姿态的离线合同。真实接手须提供独立参考装置原件、未参与导航的来源见证、三维位置/姿态质量与界、传感器位置协方差的含义、同session原生clock/boot配对和不外推映射，以及分离于评价段的R_NL/R_SB/原点/杆臂标定。ENU上向坐标不自动等于水面基准深度；竖直或参考角界无法限制yaw时不报航向误差。不能利用被评导航姿态校正参考杆臂，也不能把同源轨迹对齐的低残差当独立精度。代码/图/指标同版验收以永久OUTPUT实际终态为准；真实外参、装置和现场验收仍NOT_RUN，field_release_authorized=false。
