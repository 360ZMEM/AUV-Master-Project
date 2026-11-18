# AE-C02 / AE-S6-01：原生 ADC NPZ 的只读回放

`instrument_npz.py` 接受现有 Recorder/Storage 的原始电压容器，通过显式采集计划、来源见证和字段绑定进入已有磁标定链。不会连接 ADC，不启动 AcquisitionController/GUI，不激活标定，也不把 NPZ、文件名或哈希当作实物真实性证明。

```bash
# 生成可复核的SYNTHETIC原件与完整示例合同，目录必须尚不存在。
python tools/auv_evidence/ae.py fixture-npz --scenario extended --output LOCAL_DIR
# 可选scenario=recorder/storage：实际调用已审计的纯Recorder或Storage写入函数，输入仍为合成信号。
python tools/auv_evidence/ae.py inspect-npz --source LOCAL_DIR/train_a.npz
python tools/auv_evidence/ae.py import --id AE-S6-01 --format instrument-npz \
  --source LOCAL_DIR/bundle.json --profile LOCAL_DIR/profile.json \
  --provenance LOCAL_DIR/provenance.json --mode offline
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/run_npz_acceptance.py
# 只允许对尚未封口的验收驱动续跑；保留已完成的输入、run、分析及失败记录。
python tools/auv_evidence/run_npz_acceptance.py --resume INCOMPLETE_ACCEPTANCE_DIR
```

Recorder/Storage 场景的原始文件路径由 bundle.entries[].instrument.path 给出，不照搬 extended 的文件名。`fixture-npz` 只写合成文件；它不是实物采集入口。命令返回的 profile/provenance 是合成示例，不能改一个 source_kind 就用于真实数据。

## 原件检查

`inspect-npz` 始终输出 source_kind=UNVERIFIED。只读 ZIP，不解包至磁盘；每个 NPY 先核 header、dtype/shape 与实际载荷长度，再 `np.load(...allow_pickle=False)`。拒绝对象数组/pickle、重名/越界成员、损坏/不支持压缩、超大/虚假shape、未取回的LFS指针和不支持的头版本。

当前有界范围：单原件64 MiB、单容器展开256 MiB、128成员；bundle原件总256 MiB、展开512 MiB、64个计划采集、100万个计划样本。超限明确拒绝，不静默截断；更大文件/分片流式适配仍需另做。NPY v1/v2已支持；其他头版本不猜解。

仪器必须实际存 `voltage`（非空N×3实数）、`sample_rate_hz`（正有限标量）、`channels`（原生整数[0,1,2]）。不自动选择前三轴或重排。参考容器可以只存显式绑定的矢量/时间/几何数组，不制造名为voltage的假参考。

保留所有成员的shape/dtype、成员SHA、小型头部值的原义repr，以及浮点头部的原生IEEE字节。`start_timestamp` / `timestamp` 不能变成源采样ns或接收时间。非有限电压使结构检查PARTIAL、后续分析FAIL；原件及坏值位置保留。坏容器的检查目录保留原字节及FAIL原因，CLI返回2。

## 三份显式合同

**bundle.json**（schema_version=1）列 `entries`：每项包含 `acquisition_id`、`canonical_acquisition_id`、`instrument`原件 `{path,sha256}` 与 `acquisition_evidence`原始采集身份JSON见证。可另列 `reference`原件及 `reference_evidence`。相对路径以bundle目录解析。一个NPZ绑定一个声明采集；多文件分片/滚动快照不自动合并为独立采集。

采集见证必须对应同一 canonical_acquisition_id、source_kind、original_run_id。参考见证还需独立参考source_id、independent=true、used_for_fit=false及明确clock_id。它们是有哈希的来源声明，不是程序签发的真实性认证。

**profile.json**（schema_version=1、experiment_id=AE-S6-01）包含 `source_id`、显式 `allowed_source_kinds`、完整 `parameters` 和覆盖所有计划采集的 `acquisitions`。parameters直接采用磁标定合同：完整session/split/计划点数/fs、明确量程/灵敏度/版本/适用频段、训练目标与来源、reviewed vendor SHA、数值门槛及预声明代表采集。不得借用夹具默认灵敏度、目标或频率适用域用于未核实真实输入。

每个 acquisitions 条目必须声明：

- `sample_processing`：ORIGINAL_UNFILTERED / RECORDER_POSSIBLY_RESAMPLED / SNAPSHOT_WINDOW_UNVERIFIED；后两者不能绑定原始ADC计数作为量化依据。
- `scale_verified`、`instrument_profile_id`：显式版本/尺度声明；错版本/未核比例可保存原件和V，但不生成µT标定。
- `constants`：明确的参考有效性、独立性、坐标/几何、频率、误差界等；缺参考默认不具备评估前提，不制造矢量常量。
- `array_fields`：`field -> {input: instrument|reference, key: ARRAY_NAME, column: OPTIONAL_INTEGER, unit: EXACT_REGISTERED_UNIT}`。引用数组必须存在且与N同长，不插值、裁切或猜单位。示例：`counts_x -> {input: instrument,key:raw24,column:0,unit:count_or_null}`。

原生计数必须三轴齐备且为整数；原生sample_index为整数，未存时只使用存储行序，不称ADC计数器。sample_native_ns、reference_sample_native_ns仅接受整数或明确十进制字符串数组，不接受float epoch。Ns/索引/计数不能从参考文件或常量冒充仪器原始字段。

独立参考矢量只能来自另一个有哈希的原件及见证；不能是仪器原件或其副本，也不能由常量补出。当前评估仅支持逐点Ns完全相等、命名时钟相同、已声明时延为0的配对。缺时钟、不同域、数值不等或非零时延会撤回参考评估；跨时钟映射/时延校正和参考插值尚未实现，不用“同样的数字”代替同一时钟证据。

**provenance.json**：显式原source_kind/original_run_id/canonical replay session_id、记录host/boot（未知可标UNVERIFIED）和origin_evidence。source_hashes必须准确覆盖bundle、全部传感器/参考原件和全部身份/来源见证，不能少列或混入另一份源文件。来源必须与profile及采集见证一致；SYNTHETIC不能静默升级REAL。

canonical会话别名、相同电压内容换ZIP/头部时间/文件名再跨集合的副本、重复绑定和与计划不符均拒绝。不同文件哈希本身不证明不同实物采集；Storage滚动快照尤其须另核原始身份。

## 回放与结果

全部原件/见证原字节冻结在 raw/originals，完整profile/provenance原字节在config_snapshot。raw/instrument_inventory.json记录外部路径→内部原件、源/成员hash、dtype/shape、头部和绑定。raw/reused_sources除磁模块五份源码，另冻结Storage写入源码。

规范记录保留 `.source_file`内部NPZ路径、源数组行/列与存储行索引；压缩数组无法提供逐点字节偏移时source_offset=null，原因明确。缺原计数、采样时钟、接收monotonic/UTC均null。人工复合analysis_time_ns只用于按计划排列存储坐标，不能算网络时延、真实源age或原硬件丢样率。

既有Recorder可能把非2000 Hz输入重采样至2000 Hz后覆盖头部采样率；Storage还可能不存灵敏度。导入不逆造原fs/计数/时间。灵敏度头部存在时必须与显式profile一致；缺头部只允许使用明确的profile，不用回退数值。calibration_enabled/name/bias/matrix全部留原义，不再作用于原电压；当前训练profile仍NOT_SELECTED。

分析、F01/F02和paper/defense复用磁模块。图上区分source_kind与REPLAY；M02无原计数为null，M04/M05无独立参考/同步为null，M08总标定/模型不确定度仍null。M01仅记录/声明计划覆盖。旧头部或软件自写NPZ不能证明ADC真实频响、噪声、绝对场精度、海缆埋深或整艇闭环。

完整性检查核对冻结原件与声明源hash、raw/配置/各revision封口；原外部文件移走后仍可复核冻结回放。中止run保留ABORTED及当时可得原件；负面分析保留quality FAIL和空metrics，不删除坏行以获得通过。所有现场许可false，实物、源标定/频响、总不确定度和独立装置审核继续NOT_RUN。

来源身份约束：磁源只来自固定profile.source_id；reference_source_id须是与见证一致的固定常量。reference_sample_native_ns须从独立参考NPZ原件绑定，不允许从主测数组借用；即使Ns数字相等，不同clock_id仍不具参考资格。
