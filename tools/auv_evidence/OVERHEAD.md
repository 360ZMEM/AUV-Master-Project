# AE-S3-05：记录与离屏预览开销

实现 `overhead.py`。仅在当前主机运行有界文件工作负载，不启动 ROS、网络接收、控制器或真实 GUI，不修改电源、频率和风扇。Jetson、PC104、Qt、视频、rosbag 和生产负载仍是目标端 HANDOFF；这里的结果不能用于宣称艇载实时性。

```bash
python tools/auv_evidence/ae.py fixture --id AE-S3-05 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
# 实际测量当前主机；默认6组×3配置×20周期，标称总调度时间3.6s
python tools/auv_evidence/ae.py benchmark-recorder --profile configs/auv_evidence/profiles/overhead_host.yaml
python tools/auv_evidence/ae.py run --run HOST_RUN_ID
# 四种人工夹具、一组主机实测、全部离线证据包测试及审计
python tools/auv_evidence/run_overhead_acceptance.py
```

现有 `recorder.record_jsonl` 每条记录都检查剩余磁盘、JSON编码、flush 和 fsync；它是同步写入，没有异步队列。测量复用该函数，不把另一个更轻的写入器冒充现有记录器。原模块及新代码随环境快照冻结；没有修改生产记录/控制配置。

| 配置 | 定时窗口中的处理 |
|---|---|
| minimal | 固定负载、共同最低计时器、RAM观察记录；不写可选日志 |
| durable | 同一负载与最低计时器，加现有record_jsonl逐条flush/fsync |
| preview | durable，加预热的Matplotlib Agg离屏画布，按preview_every更新/绘制 |

共同最低观察器直接读取 `time.monotonic_ns()`，在可选日志处理后、下一周期前保存完整周期事实；可选日志失败不会把它自己的缺失误记为控制周期成功。它与被测循环在同一个进程，仍有计时/字典/RSS采样开销，是共同的最低观察路径，不是外部硬件计时器。RAM观察记录在定时窗口结束后才封存到raw/records.jsonl；这部分封存时间不计入周期成本。

原始输入先写入raw/workload.jsonl，按实际JSONL字节计算SHA，然后只读预载。各配置使用同一预载输入、固定次数SHA256计算和相同输出。完整arm的输出哈希必须一致；否则ABORTED，不产生配对性能结论。配置顺序为三种旋转及其反序，默认六组覆盖全部六种排列，各配置在每个顺位出现两次；不根据观测结果重排或删掉慢组。

一开始统一导入并预热Agg，raw/preview_startup.json单独保存导入/初始化/首次draw的墙钟与前后RSS。所有定时配置都保留该预热分配，因此minimal是共享预热进程中的比较基线，不能代表一个完全未导入可视化库的轻进程。初始化成本没有藏到周期数据中，也没有因而消失。

| 来源与目录 | 严格区分 |
|---|---|
| 人工夹具 | source_kind=SYNTHETIC，measurement_kind=SYNTHETIC_TIMING_FIXTURE；每个手算周期都保留原始数值 |
| 当前主机测量 | host_measurements/RUN_ID；primary source_kind=REAL、run_mode=host_microbenchmark、execution_environment=offline_host、actuation_state=NONE |
| 主机工作负载 | 单独的raw/workload.jsonl逐条标SYNTHETIC；REAL只指本机计时/资源观察，不指合成输入或艇载数据 |
| 目标/实物 | NOT_RUN；全局统计单列host_measurement_coverage，非主机REAL来源与实物结论另算；现场许可false |

实际数据字段：pair_id/mode/cycle_id、status、scheduled_ns/start_ns/end_ns/period_ns、observer_verified、profile_fingerprint、workload_sha256、measurement_kind、log_present、arm_cpu_ms/arm_wall_ms、arm_rss_start_mb/arm_rss_peak_mb、arm_write_bytes，以及共同run/session/source/host/boot/clock等。原生ns始终为十进制字符串；source_stamp_ns为null（没有设备源采样），receive_monotonic_ns是最低观察器的真实记录点，timestamp_kind明确它不是硬件接收。receive_utc_ns仅用于归档；t_ns/time_s为观察器相对本次原点的规范显示坐标，不替代原生计时字段。

CPU是 `process_time_ns()` 在整个arm前后的差，包含共同观察器的处理，不是系统CPU峰值或占用百分比。RSS由Linux `/proc/self/statm` 采样，字节除以1024²，声明单位是 **MiB**（字段后缀_mb不改变units中的单位），只报告采样峰值相对arm开始的增长；共享进程/缓存和采样盲区使它不能解释为可视化的独占分配或真实瞬时峰值。IO来自 `/proc/self/io` 的write_bytes增量，保留原始前后计数；不是存储吞吐、电池功耗或硬件带宽认证。平台不支持时为null并写原因，不补零。计时器标称resolution不等于实际计量精度。

| 指标 | 计算与分母 |
|---|---|
| AE-S3-05-M01/M02 | 每组durable/preview与同组minimal的平均响应差，再取组间中位数。响应=end-scheduled，含调度迟到；不同于end-start纯服务时间 |
| M03/M04 | 配对的deadline miss或未观察比例差；分母为每arm全部计划周期，失败/缺失不剔除；未核实计时器时为null |
| M05/M06 | 完整匹配arm的进程CPU毫秒差中位数；不比较不同完成工作量 |
| M07/M08 | 完整匹配arm的采样RSS增长MiB差中位数；符号保留，不声称独占/因果内存占用 |
| M09 | durable+preview中未找到恰好一条完整匹配日志记录的计划点 / 全部预期可选日志点；minimal本来就不写日志，不算漏记 |
| M10 | 完整、有效、已核最低计时的baseline/candidate配对数 / 全部预登记配对数 |

计划pair/mode/cycle、profile/workload SHA、host/boot/clock/session必须一致；重复周期、混配置/主机/时钟、倒退或不一致日程、重叠串行周期、负/非有限资源数都拒绝。缺失的整arm或周期留在计划分母。缺失/失败arm不计算响应与资源差；miss-or-unobserved和漏记仍保留全部计划分母。负差值保留，不能取abs或改成零改善结果。

raw/arm_capture.json保留执行顺序、相同计算结果哈希、原生IO计数和错误；events.jsonl保存mode_start/end及GUI/视频状态。raw/logs/保存实际可选日志，缺失/失败不删除。失败时独立观察事实和当前arm已完成部分尽量封存；中断为ABORTED，未完成资源/log验证写缺失原因。不会重试或发送控制动作。

派生物包括overhead_summary.json（全部arm、配对、排除与模式汇总）、规范JSONL/CSV、M01–M10、质量和关联表。AE-S3-05-T01是三种记录配置的语义汇总，保留计划/有效arm与周期、过程资源、记录丢失、实际策略；不把逐周期原始表充当配置结论表。主机实测另列median_frozen_log_file_bytes与每个实际日志的路径/大小/SHA清单；它与内核write_bytes分开，后者为零不能解释为没有输出文件。无效配对时不生成T01。selected_for_target保持NOT_SELECTED，缺目标负载/阈值不替Jetson选配置。

AE-S3-05-F01显示所有预登记组的有符号配对响应、CPU、采样RSS增长及miss-or-unobserved差；缺值不补曲线。输入列、分组/排除、规范时间窗、生成命令/环境、原始/规范/指标哈希、renderer源副本均保留。人工夹具与实测主机明确分开，全部NEEDS_REVIEW，不导入论文/答辩为实艇验收。

人工夹具default的minimal响应[1,2,1,2]ms、durable[2,3,2,3]ms，preview串行响应[4,12,6,12]ms；周期10ms，预览2/4越deadline。对应配对差1/7ms、miss差0/0.5；CPU差1/3ms、RSS增长差1/2MiB。missing_arm保留2组×2个比较的4分母、M10=3/4；record_loss为1/16预期可选记录；unverified_observer的时间/资源差均null。它们只检验算法，不预设本机实测必须“更慢”或达到某个阈值。

主机profile只接受pairs/cycles/period_ms/work_iterations/payload_bytes/preview_every这些有界整数；标称调度时间最多60s，实际墙钟90s截止，拒绝传输/控制选项。目标端补采须先核实原有被动接口、固定同一任务负载与配置/顺序、最低独立计时、完整计划周期/记录计数、启动/稳态资源和GUI/video事件；保持目标电源、频率、风扇和执行许可不变。没有目标数据时继续HANDOFF，不在生产端自动升压或开启压力试验。
