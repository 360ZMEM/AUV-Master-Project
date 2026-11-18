# 显式 CSV 离线导入

`csv_input.py` 使用 Python 标准库，不需安装新依赖。只读普通本地文件；不打开设备、管道或网络。当前实际验收的是 `AE-S1-04` 的 synthetic 供电／温度示例；历史控制和磁扫描 CSV 仅做结构检查，来源仍为 UNVERIFIED。

```bash
python tools/auv_evidence/ae.py inspect-csv --source /绝对路径/input.csv
python tools/auv_evidence/ae.py inspect-csv --source /绝对路径/input.csv --profile configs/auv_evidence/profiles/csv_health_fixture.yaml
python tools/auv_evidence/ae.py import --id AE-S1-04 --format csv --source /绝对路径/input.csv --profile configs/auv_evidence/profiles/csv_health_fixture.yaml --provenance /绝对路径/provenance.json --mode offline
# 使用返回的真实 run_id
python tools/auv_evidence/ae.py run --run RUN_ID
```

`inspect-csv` 无 profile 时只检查 UTF-8 CSV 结构，保留列名、行数与错误，不猜数字类型、单位、时钟或来源。传 profile 后增加显式映射检查；输出仍为 UNVERIFIED，不能代替正式来源证据。JSON CLI 的退出码表示检查命令是否执行成功，库存表中的 PASS/PARTIAL/FAIL 才是内容质量。

正式导入需要 profile 和 provenance。扩展名为 YAML 的现有 profile 使用严格 JSON 子集；不解释任意 YAML 表达式。示例 profile 只允许 SYNTHETIC，不能直接用于真实仪器。实际仪器须另建 profile，核实测点、方向、原始单位、标定、采样带宽、时间角色、分析窗口和缺测原因。已有单位转换只处理显式物理单位，不把 ADC count、PWM 或未核标定转换为电压、力。

| Profile 字段 | 约束 |
|---|---|
| schema_version / experiment_id | 当前 1；必须是已实现的 stage 合同；S3 故障事件 CSV 需要专用适配，当前拒绝 |
| allowed_source_kinds / source_id | 显式允许的原始来源和数据源；不从文件名推断 |
| csv | 明确 utf-8 或 utf-8-sig、单字符 delimiter/quotechar |
| clock | 列名、ns/us/ms/s、clock_id、SOURCE_STAMP / RECEIVE_MONOTONIC / RELATIVE_COORDINATE |
| fields | 每个目标字段恰有 column 或 constant；type 为 number/integer/integer_string/boolean/string；unit 必须匹配 stage 合同 |
| number/integer | 明确 native_unit，自动从同一个单元格保存 `<field>_native` 和 `<field>_native_unit` |
| boolean | 明确互不相交的 true_values/false_values；typed boolean 常量可直接使用；未知状态不能当 false |
| nullable | 必须给出 missing_reason；可指定 missing_tokens；无效数字和未知布尔 token 不属于合法缺测 |
| parameters | 显式分析参数；不借用其他 fixture 的标定、基线或阈值 |

纳秒按 Decimal/Fraction 精确转换为十进制字符串，原生 epoch 的最低位不会经过浮点数。不能精确到整数 ns 的输入会被拒绝，不暗中舍入。`native_time_ns` 原样保留；`analysis_time_ns` 是相对首个可解析时间的坐标，`time_s` 是该坐标的显示值。负数只允许预触发的 RELATIVE_COORDINATE。输入顺序保持原样，倒退、重复和重置均标错，不排序或重新基准化掩盖。

仅对应的 clock.role 可填 source_stamp_ns 或 receive_monotonic_ns；receive_utc_ns 与没有记录的其他共同时间字段保持 null，并附缺失原因。RELATIVE_COORDINATE 不填上述任何采集时钟。`CSV_NATIVE_COORDINATE_ONLY` 关联只支持文件内的时间积分／窗口，不证明网络延迟、跨主机同步或源样本失鲜。原录制 host/boot 未知时保持 UNVERIFIED，不使用导入主机冒充录制主机。

Provenance 示例（所有路径为实际绝对路径，哈希为真实 SHA-256）：

```json
{
  "source_kind": "SYNTHETIC",
  "original_run_id": "原始试次编号",
  "session_id": "原始canonical_session",
  "source_hashes": {"/实际路径/input.csv": "精确文件SHA256"},
  "origin_evidence": [{"path": "/实际路径/origin.json", "sha256": "来源证据SHA256"}]
}
```

来源见证支持核查声明，不构成自动真实性认证。相同原始试次的导出、转换和错误变种共用 canonical session；不能加到独立重复分母。记录处理为 REPLAY，原始 source_kind 不升级。

导入包冻结 `raw/source.original.csv` 的全部原字节，另存 records.jsonl、csv_inventory.json、原 profile 字节、规范 profile、provenance 和来源见证副本。每行保留原始全部单元格、物理起止行、字节起止和片段 SHA；UTF-8 BOM、带引号的跨行单元格也按原字节定位。未映射列列入清单，不悄悄删去原件。

CSV 包的原件副本完整，后续移动或更新外部导出不改变已冻结版本；manifest 的 source_path 是历史来源位置。`core.verify` 审计包内原件 SHA、全部 raw 和每个已封口 revision；篡改包内副本会失败。bag 大文件使用外部只读引用，验证依赖与此不同。

结构完整但存在坏单元格／时间重置时，记录状态可 COMPLETE，analysis 必须 FAIL，指标为空、出图拒绝、报告显式 FAIL、claim NOT_EVALUABLE。语法截断时保留完整原件、已解析行及坏尾段，状态 ABORTED，导入退出 2。合法的缺温度仍可计算有足够电量数据的指标；温度／温升为 null，不填零。

实际整体验收入口：

```bash
# 需要已有封口的 default synthetic health run；缺时先执行此命令
python tools/auv_evidence/run_health_acceptance.py
python tools/auv_evidence/run_csv_acceptance.py
```

验收生成五个 CSV 变种（正常、缺温度、坏数字、时间重置、语法截断），所有来源保持 SYNTHETIC，独立试次新增 0。运行真实 CLI、保留命令／退出码／stdout/stderr、数值手算检查、源文件前后哈希、pytest XML 与最终审计。产物在 `artifacts/auv-evidence/csv_acceptance/`。PCAP、原生仪器 NPZ／标定和真实测量适配仍未收口；此 CSV 接口不替代它们。
