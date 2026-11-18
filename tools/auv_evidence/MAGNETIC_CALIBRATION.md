# AE-S6-01：受控磁采集、训练与留出

本模块完成文件级离线标定与参考评估，不启动 ADC/GUI/网络，不选择或激活设备标定。固定资产为 F01 原始信号/几何、F02 标定与留出残差；P01 实拍仍缺真实原件和审核。

```bash
python tools/auv_evidence/ae.py prepare --id AE-S6-01 --mode offline
python tools/auv_evidence/ae.py fixture --id AE-S6-01 --scenario default --seed 42
python tools/auv_evidence/ae.py run --run RUN_ID
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-01-F01
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S6-01-F02
python tools/auv_evidence/run_magnetic_acceptance.py
```

`run` 只用一次训练拟合得到 normalized、metrics、magnetic_summary、acquisition_results 和未选用的 calibration_profile，再从派生值出图。单独补图不重新拟合。raw、代码/参数、初始/最终 manifest 和 events 封口；每版 derived/figures/reports 单独封口。初始与分析/图源码胶囊，加上 raw/reused_sources 的五份供应代码，共同定位实现。

## 已审计并实际复用的入口

- `hardware_wrappers/fangkong_adc/protocol/adc_decoder.py` 的 **ActiveChannelDecoder**、encode_test_sample：有符号 24 位，`V = count * range / 2^23`。固定通道旧函数 decode_24bit_samples 用 `2^31`，差 256 倍，不能互换。独立手写半量程字节测试验证 ±4194304 → ±5 V。
- `core/calibration.py` 的 voltage_to_magnetic_field、fit_ellipsoid_calibration、MagnetometerCalibration.apply：只对冻结训练会话的电压按显式灵敏度转换并拟合，已知球模长作为独立声明输入。训练点三维秩和九参数设计秩均须充分；矩阵有限、正定和条件数另检查。供应库未暴露优化器终止状态，不将这些检查称为收敛证明。
- `scripts/simulate_calibration_recording.py` 的 fibonacci_sphere：生成确定性完整球面方向列表。静态列表的时间步仅是软件坐标，不是可实现的传感器旋转速度。
- `scripts/joint_biot_savart_analysis.py` 的纯函数 wire_field_vector：只提取该函数 AST，避免 CLI 顶层导入副作用。受控源是理想单导线模型，不能称真实三相海缆。
- `core/recorder.py` 作为来源合同保留：生产 recorder 存 voltage，可能重采样为 2000 Hz；calibration_enabled 等是头部元数据，不能据此把原 voltage 当作已校正场。

## 字段与计划

每行保留共同 run/session/source/host/boot/clock/record 与原生时间字段，另包括：

| 字段 | 语义与缺失处理 |
|---|---|
| acquisition_id / canonical_acquisition_id / split | 冻结采集计划、原始会话身份、TRAIN/HOLDOUT；不允许同会话或同内容文件换名跨集合 |
| sample_index / sample_time_s | 采集内样本索引与声明采样坐标；必须在完整计划范围内，重复样本拒绝 |
| sample_native_ns / acquisition_clock_id / sample_time_role | 原生整数/十进制字符串纳秒与明确角色；未知原时钟保持 null，不经 float epoch 重建 |
| counts_x/y/z / voltage_x/y/z | 原生有符号 24 位计数或全三轴 null；V 始终保留。计数已知时逐值复核转换，轨码样本保留并排除拟合 |
| instrument_profile_id / scale_verified | 量程、通道、灵敏度、版本和频率适用域必须显式冻结；比例或版本未核实时不输出 µT 拟合 |
| reference_kind/source_id/independent/used_for_fit/valid | 独立矢量参考，不与磁源同 ID，不参与拟合；参考未核实时矢量误差 null |
| reference_frame_verified / reference_clock_verified / geometry_verified | 单独核实坐标、时间与受控几何；任一缺失则撤回参考误差，不能从曲线相似倒推 |
| reference_x/y/z_ut / reference_bound_ut / reference_delay_s | 参考矢量、声明误差界及已声明时延；非有限或缺失不当作零 |
| source_current_a / excitation_hz / source_x/y/z_m / sensor_x/y/z_m | 实际或合成源/位置记录分开；可得才记录，不推断源电流或杆臂 |

默认夹具共五个合成采集，训练两组各128点，留出两组各128点及单导线交流400点，总912点，留出656点/3个会话。50 µT 球面训练，显式20 mV/µT、±10 V、2000 Hz；交流为50 Hz、传感器 x 从1到1.2 m、理想 z 向单线源。频率无关线性转移及0–100 Hz适用域都是**合成模型假设**，不证明静态球标定可直接用于真实交流相位/幅值。无实测传感器噪声，不报告实测噪声性能。

原生仪器 NPZ 的有界显式采集导入见 [INSTRUMENT_NPZ.md](INSTRUMENT_NPZ.md)。现有工具 `analyze_tmr_recording.py` 的缺灵敏度回退不用于这里；原 count、原 fs、每点采样时刻未记录时不能从重采样电压逆造。原件schema/dtype/shape/hash、浮点头部原义、采集身份和来源均保留；真实原件、频响/尺度及独立装置的核验仍缺，不自动采用默认灵敏度或历史标定健康分数。

`DataStorage` 的多个时间戳快照仍可能来自同一次采集及滚动窗口。文件名或文件哈希不同不能独自证明会话独立；未来导入必须另核原始采集身份，不能把同一次采集的多个 NPZ 分到训练和留出两侧。

## M01–M09 与不确定度

| 指标 | 定义与分母 |
|---|---|
| M01 | 实际记录点数 / 全部声明计划点数；不是未知硬件丢样概率 |
| M02 | 轨码点数 / 有原生计数的点数；无计数为 null，不能用0代替 |
| M03 | 训练校正模长相对声明球模长的 RMS，µT；按样本加权，不当独立试次 |
| M04/M05 | 完整且独立参考有效留出会话的模长/矢量 RMSE 的等会话中位数；分母为这些完整会话，另保留全部计划数 |
| M06 | 有效留出参考点 / 全部计划留出点（含缺整个会话） |
| M07 | 满足预声明数值矢量门槛的完整留出会话 / 完整留出会话；仅软件比较，现场阈值 UNSET |
| M08 | 标定参数及模型总不确定度；目前 null / NOT_ESTIMATED |
| M09 | 完整有效参考留出会话 / 全部计划留出会话 |

ADC 半 LSB 经每轴灵敏度与拟合矩阵范数传播的界，仅适用于保留原生计数的有效行。这不是总不确定度或置信区间；缺少标定参数、模型、温度、姿态及设备频响误差。供应库的相对自身平均模长残差和 health 另存原义，不冒充相对独立参考误差或现场审批。

九个验收场景：default、unknown_scale、axis_reversed、wrong_version、point_random_split、session_alias、missing_holdout、saturated_samples、no_reference。逐点切分/会话别名是质量 FAIL、无指标且拒绝出图；其余负面条件保留原记录与明确 null/排除。反号场景即使模长拟合优良，也必须保留较大的矢量误差。F01 使用预声明代表会话，F02 显示全部会话条件与未估总不确定度，不挑最好一段。

可引用结论仅为 AE-S6-01-C01 软件记录/训练隔离/参考拒绝/出图流程实现。现场 G002 仍需原生仪器、独立来源及时间/几何证据；不能由球面拟合、合成 AC 曲线或设备历史健康分数推出真实海缆埋深精度。`selected_for_device=NOT_SELECTED`，`field_release_authorized=false`。
