# AE-S3-04：只读进程原文与接收时钟

`tegrastats_capture.py` 补充原解析器的采集生命周期，固定本地生产者为 SYNTHETIC。当前验证平台是 Linux x86_64；Jetson、macOS/Windows 原生执行均 NOT_RUN。`field_release_authorized=false`。

原 `tools/run_jetson_clean_benchmark.py` 已只读审计、冻结，不执行其 ROS benchmark。沿用既有 `adapters.parse_tegrastats`、信号上下文、run/source snapshot、哈希封口、分析/图/报告。前台 argv 参考 [NVIDIA tegrastats 文档](https://docs.nvidia.com/jetson/archives/r36.5/DeveloperGuide/AT/JetsonLinuxDevelopmentTools/TegrastatsUtility.html)；文档版本不代表目标实际 BSP。只清理本次新 session 的进程组，不调用 `tegrastats --stop`。

## 本机可复跑入口

使用已装依赖的 Python，进程临时设置专用数据根。不要继承生产控制环境或把此目录当实际 AUV 数据：

```bash
export AUV_EVIDENCE_ROOT="$PWD/.auv_data/evidence-smoke"
mkdir -p "$AUV_EVIDENCE_ROOT"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8 MPLBACKEND=Agg
python -X utf8 tools/auv_evidence/ae.py capture-tegrastats --fixture normal
# 将上条输出的真实 run_id 代入以下命令
python -X utf8 tools/auv_evidence/ae.py analyze --run RUN_ID
python -X utf8 tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-04-F01
python -X utf8 tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-04-F02
python -X utf8 tools/auv_evidence/ae.py report --run RUN_ID
# 重做派生：再次 analyze/plot/report；不会启动生产者或重建原件。
```

固定场景还包括 `fragmented / invalid / empty / nonzero / silent / ignore-term / descendant / closed-pipes / flood / stderr-flood / long-line`。不接受任意命令、shell、用户脚本或附加 argv。CLI 采集正常 EOF 且直接子进程 exit=0 返回0，其他保留证据后返回2；无数据的分析 quality=FAIL 且禁止出曲线。部分有效值的公共记录校验可 PASS，但 observation_status 保持 PARTIAL，分析总状态保持 PARTIAL，因为源采样与同次求解关联未核实。

```bash
python -X utf8 -m pytest -q tools/auv_evidence/tests/test_tegrastats_capture.py
python -X utf8 tools/auv_evidence/run_tegrastats_acceptance.py --phase workflows
python -X utf8 tools/auv_evidence/run_tegrastats_acceptance.py --phase regression --reuse WORKFLOWS_DIR
```

验收驱动保存每条实际 argv、PID、开始/退出、stdout/stderr、预期拒绝、XML、源码胶囊、保护清单与seal。regression 只复用已封口工作流原件，不重新采集。失败/中断保持原状态；当前事实须读 OUTPUT 和实际 acceptance.json，不能把命令存在当通过。

## 字段、分母与来源

| 原件/字段 | 定义与限制 |
| --- | --- |
| `raw/stdout.bin`, `stderr.bin` | 实际读取并保存的独立原字节，坏编码不替换，不合并诊断流 |
| `raw/read_events.jsonl` | 每次 OS read 的流、offset、length、SHA、monotonic/UTC；记录与数据各 flush/fsync。仅接收/本机双钟并列，不推定 UTC↔源钟映射 |
| `raw/records.jsonl` | 仅 LF 分行；保留每行 offset/length/SHA、完成标志、解析状态和原解析字典。最后字节所属 read 的实际时刻作接收时间；同 read 多行可相同时间，分片不伪造多个样本 |
| `source_stamp_ns`, `source_seq` | null。行号/record_id 是本地记录编号，不是原生样本序号 |
| `value_valid` | 原字节接收记录的结构/来源有效；测量可用性另外由 raw_parse_status、标签及逐字段缺项决定 |
| `raw/capture_result.json` | 退出原因、真实wait返回码、TERM/KILL动作、直接子进程回收、字节/read计数、本机collector CPU ns。CPU不含生产者，不是目标监控代价对照 |
| `derived/r*/tegrastats_summary.json` | 全部保留行与各种坏行计数、CPU标签可用行分母；源样本数、源采样率、丢失率和物理反馈保持null |

坏 UTF-8、未知格式、畸形数值、非有限温度、超长行和未终止尾行不消失，也不填0；超长/未终止行在调用parser前排除。温度与功率正则仅从完整标签边界开始，避免长未知标识符在每个字符重试；实际parser可识别的部分字段与未知字段分开。多GPU频率列表不强行平均为单标量。诊断图仅用接收时间散点，不插值或按名义 interval 造时间轴。

M01 是全部可用、profile 指定 CPU 标签观察的最大值，公布可用/全部行分母，不是完整原生窗口峰值、舱温或目标合格判据。M02 缺原生样本时间，保持 null；不积分 pipe 批量到达时间冒充源能量。M03 缺同 session/clock 的计算事件，保持 null。旧 default fixture 和原 M01–M03 定义保留；31个实验/66个资产分母未改变，未新增物理重复。

F01 是CPU标签温度/GPU标量频率，F02 是模块输入功率/CPU温度/空同次求解层；中文统一样式、PDF与600dpi PNG、sidecar及样式源副本。自动canvas检查、实际导出物审查、人工出版/论文页终审分开，未写入论文/PPT。

## 边界、异常与恢复

默认总时长5s、无stdout2s、清理宽限0.5s、双流总字节2MiB、单行64KiB、最低剩余磁盘1MiB、名义interval100ms。参数有界且拒绝非有限数/布尔冒充整数。名义interval只用于目标argv，不是实测速率。

时长门在Python循环操作之间检查，不是内核/磁盘硬实时保证；阻塞中的文件写入或fsync仍受实际文件系统影响。磁盘余量观察与随后写入也不构成原子空间预留。原文/接收记录通过匹配偏移及哈希核对，崩溃留下无配对字节时拒绝推导，不能补造接收时间。

采集器使用双非阻塞pipe/selector；stderr洪泛不会阻塞stdout，只有stderr到达不会重置stdout失联计时。记录超限前最后一次有界读取，原字节最多保留 max_bytes；单行超限可额外保留同一 read 的有界前缀，原件不裁改。余下未读取字节数未知，不声称零丢失或完全排空。

SIGINT/SIGTERM触发保留部分证据并清理；不响应TERM则KILL并wait。session leader已退出但子进程继承pipe也受时长约束，清理原进程组；仅确认直接子进程回收，不声称回收逃逸session或由init负责的孤儿僵尸。清理期间忽略第二次普通终止信号，结束后恢复原信号处理器。SIGKILL、硬断电、真正ENOSPC导致最终收据也无法落盘时，只能保留已有字节，不承诺Python收尾或封口成功；需先独立观察原进程终态，再处理遗留证据，不能直接重采覆盖。

采集器的信号处理使用专用 `CaptureInterrupted`，通过共享上下文的可选 `exception_type` 注入。不能在 selector 等待中沿用普通记录器默认的 `InterruptedError`：Python `selectors` 会捕获该异常并返回空事件，曾造成实际信号被吞掉、最后仅按空闲超时退出。原记录器默认行为保留；实际双信号与阻塞等待回归分别验证，失败原件和修复前复诊见永久 OUTPUT，不把偶发通过当作修复证据。

## Jetson HANDOFF / AE-S3-04-G001

目标可执行文件还拒绝setuid/setgid位；本工具不提升权限。真正通过型号/BSP/工具绑定后的REAL只读记录写入`read_only_measurements/`，本机固定生产者仍在`synthetic/`，不生成目标REAL记录。

`--profile TARGET_PROFILE.json` 必须先在本地核实 Linux/aarch64、实际 `/proc/device-tree/model` 的 Jetson/Orin标识、`/etc/nv_tegra_release` 的原字节SHA、可执行 `tegrastats` 绝对路径/SHA/无组及其他人写位，及 CPU/输入功率标签单位。schema=`tegrastats_process_v1`、read_only=true，字段为 `model_sha256 / bsp_sha256 / executable / executable_sha256 / cpu_label / cpu_label_unit=degC / input_power_label / input_power_label_unit=W`。这些是精确输入绑定，不是设备真实性认证、安全签认或独立目标验收。仅允许固定 `--interval`，不依据profile运行额外命令。

本机x86_64在Popen前拒绝目标模式；`collect --live-passive`原拒绝不变。现阶段目标model/BSP、测点/载板、实际速率、采集额外开销/计算事件关联及独立硬件反馈继续HANDOFF，不生成已审目标profile、不联网设备、不改ROS/生产配置/许可或电源/频率/风扇。
