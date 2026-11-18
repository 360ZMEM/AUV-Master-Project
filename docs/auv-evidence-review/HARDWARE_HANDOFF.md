# 实物测试交接单

适用：AUV-EVID-S0S6的后续只读采集、已有文件导入和证据评价。软件入口/字段已准备，目标设备与动作验收未完成。`field_release_authorized=false`；编号、PASS、PDF或本单均不授权设备动作。

## 一次接手的最短路径

1. 选择实验ID及图/指标；先查[精简计划](PLAN_BRIEF.md)、[实施说明](IMPLEMENTATION.md)和[资产汇编](ASSET_REVIEW.md)，优先复用已有原件。
2. 复制[会话模板](HARDWARE_SESSION_TEMPLATE.md)到新的现场记录目录；填写真实人员、设备、固件/参数、原件与来源见证。未核实项继续UNVERIFIED。
3. 核实原有只读分流/日志，不抢绑生产端口，不因缺shadow topic切换passive_mode，不启动bridge或发送控制包。
4. 核对采样/接收/容器记录钟、boot、单位、坐标、标定、独立参考及反馈。缺什么就保留null与理由，不用当前时刻/回显/命令替代。
5. 取得原件后，按适配合同只读检查；显式profile/provenance齐全才导入。原始包只存在一份，同一session引用复用，复制不能算独立重复。
6. 只追加分析、图、双报告；保留全部计划窗口、失败/中止、缺测和干预。现场负责人独立评审结论与是否需要补采。

## 先对接的三个缺口

| 编号 | 最小新增证据 | 未得到时保留什么 | 关闭所需复核 |
|---|---|---|---|
| AE-S3-02-G003 | 实际设备源stamp/sequence/boot；从采集到消息/bridge的传播；有效launch/参数；源/接收clock映射与误差 | 源采样新鲜度未知；旧链重打时间戳问题OPEN | 独立核原始来源及有效保护范围。生产策略修复须另行评审，不在本单内自动实施 |
| AE-S3-02-G002 | 同session故障标注、最后有效输入、检测/撤权、所选命令、PC104接纳、独立转速或运动反馈及各时钟 | 物理停止M04=null；不能从零命令或回显推停稳 | 独立反馈确为测量、clock/误差可比，人员复核完整时间线 |
| AE-S3-04-G001 | Jetson型号/载板/BSP/工具版本；实际thermal/hwmon/tegrastats标签；采集生命周期、退出、负担 | 目标监控NOT_RUN/HANDOFF；read时刻不是源采样钟 | 只读profile与测点来源核实，再独立确认目标采集范围/时序。不得改电源、频率或风扇 |

详细边界沿用[目标端HANDOFF](../../tools/auv_evidence/HANDOFF.md)与[Jetson上下文](../JETSON_DEPLOYMENT_CONTEXT.md)。上述G003代码缺口未关闭；现有15条件审计证明了离线反例，不能代替真实部署评审。

## 共用最小记录合同

| 类别 | 必填或明确未知 |
|---|---|
| 身份 | experiment_id、run_id、session_id、canonical采集ID、source_kind；同次复用不新造物理试次 |
| 来源 | 设备/固件/工具版本与哈希、原始文件SHA、来源见证、采集位置/分流方式、profile及负责人 |
| 时间 | source_seq/source_stamp_ns、receive_monotonic_ns/UTC、clock_id、host_id、boot_id、timestamp_kind；各钟角色与误差分别存储 |
| 数值 | 原字段、原单位、转换依据、测点/方向/坐标、频响/标定、有效标志、missing_reason、原件offset |
| 计划与异常 | 预声明窗口/负载/条件/分母；失败、缺测、重启、人工干预、中止与原因；counter复位不求假总数 |
| 独立性 | 独立参考/动作反馈的来源与误差；不得由被评估器自身、回显或模拟标签替代 |
| 准入 | 现场批准范围与证据引用；本工具不写授权值、不操作执行器。阈值无来源则UNSET |

原生纳秒用整数/十进制字符串。没有clock/boot/来源身份不能拼同次或比较延迟。没有原计数/采样时刻不逆造NPZ输入。未经确认的厂商量程、采样率或端口保持UNVERIFIED。

## 按阶段最小补采

| 阶段 | 先取得的原件 | 不能由软件例子替代 |
|---|---|---|
| S0 | 设备/固件与接口盘点、模式来源、原帧、存储与异常日志 | 原PID/STM32责任、源钟、断电持久性与真实归档完整性 |
| S1 | 已批准试验的通道/命令/独立反馈、测点、V/I/T、真实窗口 | 动作方向、推力/转速、死区/阶跃/停止与安全限值 |
| S2 | 分配矩阵和限幅来源、各供电轨/温度/资源、磁原信号与工况标签 | 总轨/子轨可加性、磁频响、实际长时稳定性 |
| S3 | 同会话输入/接纳/反馈/事件、原native clock与只读Jetson日志 | 有效保护范围、真实执行/停稳、目标求解期限与监控开销 |
| S4 | 现场条件与独立参考装置、外参/杆臂/坐标/clock及独立运动记录 | 真实下水批准、导航绝对误差、接管与回收 |
| S5 | 冻结路线/任务/锚、计划分母、导航、干预/失败、匹配基线 | 实艇自主任务完成率、独立物理重复与算法归因 |
| S6 | 原磁计数/尺度/clock/标定、独立目标/几何/海床参考、分会话TRAIN/HOLDOUT/TEST | 命名目标身份、真实声磁融合、绝对埋深/覆盖厚度与真实方法收益 |

## 可以先执行的离线命令

在仓库根、已准备的Python 3.10环境中：

```bash
python tools/auv_evidence/ae.py resume --id AE-S3-02 --dry-run
python tools/auv_evidence/ae.py doctor --offline
python tools/auv_evidence/ae.py prepare --id AE-S3-02 --mode offline
# 只读本地原件盘点；文件必须真实存在，不启动网络回放：
python tools/auv_evidence/ae.py inspect-pcap --source LOCAL_CAPTURE
python tools/auv_evidence/ae.py inspect-bag --source LOCAL_BAG
python tools/auv_evidence/ae.py inspect-npz --source LOCAL_NPZ
```

CSV须有显式profile；PCAP/bag/NPZ/CSV导入还须来源与尺度/clock合同。具体参数见[PCAP](../../tools/auv_evidence/PCAP.md)、[bag说明](../../tools/auv_evidence/README.md)、[NPZ](../../tools/auv_evidence/INSTRUMENT_NPZ.md)、[CSV](../../tools/auv_evidence/CSV.md)。不要把LOCAL_*占位符或合成profile直接用于实物。

数据齐全后的离线追加示例：

```bash
python tools/auv_evidence/ae.py analyze --run VERIFIED_RUN_ID
python tools/auv_evidence/ae.py plot --run VERIFIED_RUN_ID --figure AE-S3-02-F01
python tools/auv_evidence/ae.py report --run VERIFIED_RUN_ID --audience both
```

报告会更新原始PLAN/OUTPUT。新结果应单列新的验收/日期/源码；本目录精简版是冻结阅读快照，需要随后重建。`collect --live-passive`当前拒绝未经核实的profile，不能将它改为直接放行。

## 对接完成时交付

- 填好的会话模板、设备/profile/来源/clock/标定与独立反馈证据。
- 原始文件、SHA与manifest；同次数据引用关系，全部计划/失败/中止/干预。
- 原始报告/图/CSV/sidecar、metrics与分母/缺项、实际命令/退出/日志。
- 哪些G已具备关闭证据、哪些仍OPEN，以及独立人工复核记录；不得由脚本自动签发现场放行。
