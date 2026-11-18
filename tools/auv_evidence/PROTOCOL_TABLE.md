# AE-S0-02-T01：协议字段与时钟角色

入口复用 `ae.py analyze/report`，不新增实验、指标或图号。`protocol_table.py` 对已审 SHA 的 `common/protocol.py` 做 AST 依赖审计，实际值继续由原始 parser 解码；没有第二份线协议解析器。当前验证进度及证据路径见根 OUTPUT 的本阶段记录。

## 表与文件

每个新 derived revision 含 `AE-S0-02-T01.csv/.json`、`protocol_field_contract.json`、`protocol_decode_observations.json` 和 `protocol_sources/common/{protocol,enums,physics}.py`。旧 revision 不覆盖。源码合同共 72 个公开字段：下行 19、上行 53；不是 72 个已验证物理量。

| record_kind | 内容与边界 |
| --- | --- |
| WIRE_FIELD | 公共返回字段、方向、实际依赖字节/struct 类型、转换表达式、中间绑定、有效标记、声明单位、重叠依赖 |
| FRAME_RULE | 精确长度、5 字节帧头、包含 header 的 checksum、帧尾 |
| PARAMETER_SLOT | 每方向 12 个整数槽，前 4 个 int32、后 8 个 int16；不猜物理用途 |
| RAW_ONLY | 当前 parser 未读的范围；不宣称固件保留/零值 |
| CONSTANT / ENUM_VALUE | Python 声明及源行；枚举不是 parser 允许列表或执行许可 |
| EXTERNAL_CLOCK_OR_EVIDENCE | 未在线上建立的 boot、全局 clock、通用源采样钟、接收钟与独立动作反馈 |
| CAPTURE_INTERFACE | PCAP 既有 interface 汇总，另存 capture_interfaces.csv |

每个 wire access 自带 `source_path/source_line`；枚举行指向 enums.py，但其字节依赖指向 protocol.py。`codec_declared_unit` 是源码声明，`physical_unit_verified=false`、`firmware_match=UNVERIFIED` 始终保留。源码 SHA 变化会拒绝沿用已审解释，而不会执行任意冻结 Python 来生成 AST 表。

`observed_records` 按帧类别计数，`decoded_records` 是通过原 parser 的帧数，`all_observation_records` 保留全部观察分母。`recorded_value_records` 按非 null 统计，保留零/False；`guarded_value_records` 另要求原生有效标记为 true。字段存在、marker 和计数都不证明时钟同步或物理真实性。

## 适配器范围

- 通用 packet fixture 维持原下行 parser 范围：1 个有效、2 个坏帧的原始分母保持 3。即使列出上下行源码合同，也不假造上行观察；框架 source_seq/source_stamp 不改称原生线字段。
- PCAP 使用 raw/protocol_sources 原件和已冻结 decoded/selector，不读取当前工作树解码器重新解释 raw。保留全部记录、未知选择、坏包、截断及捕获接口的有理时间。profile 的 nominal RPM scale 独立记录，不当标定。
- MCAP/SQLite 的 T01 保持 topic/schema/log-time 映射，不增加 wire 字段或 protocol_field_contract.json。历史 SIMULATION 保持 SIMULATION/REPLAY。

M01–M03/F01 各自原有范围保持。回显不等于应用或动作；frame 255→0 不证明丢包或重启；signed32 溢出不自动展开；orientation/pressure、告警/32 位字的别名和上下行舵角缩放差异原样展示。真实 firmware、来源/单位、boot/源钟和独立动作仍 HANDOFF，field_release_authorized=false。

## 复跑与验收

在仓库根使用已装依赖的 Python 3.10 环境，无 ROS、在线抓包或网络回放：

```bash
python -m pytest -q tools/auv_evidence/tests/test_protocol_table.py
python tools/auv_evidence/ae.py analyze --run EXISTING_S0_02_RUN_ID
python tools/auv_evidence/ae.py report --run EXISTING_S0_02_RUN_ID --audience both
python tools/auv_evidence/run_protocol_table_acceptance.py --phase workflows
python tools/auv_evidence/run_protocol_table_acceptance.py --phase regression --reuse WORKFLOW_DIRECTORY
```

验收复用本地已有 S0-02 原件，不补造物理试次；保存命令/PID/退出/stdout/stderr/XML、源快照与全部旧文件 SHA，逐值检查旧指标。缺已有 run 则明确失败，不能把未运行当成功。workflows 复验通用、全部已有 PCAP 和 bag，代表分支追加 F01/双报告；regression 同版重用并运行完整工具测试。Linux 本机结果不升级为 macOS/Windows 原生验收，原生复跑另见 [桌面说明](../desktop_smoke/README.md)。

字节摘要与时钟条件见[协议指南](../../docs/internals/05_binary_protocol.md)；真实捕获导入前提见 [PCAP.md](PCAP.md)。
