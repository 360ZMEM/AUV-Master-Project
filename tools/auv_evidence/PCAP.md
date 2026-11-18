# 原生 PCAP / PCAPNG 文件观察合同

AE-C02 的离线适配器为 `pcap_container.py`、`pcap.py`；确定性原生帧夹具为 `pcap_fixture.py`。仅读取本地文件，不启动 sniff、socket、bag play、网络回放或执行链。Python 标准库解析容器/链路，严格帧解析直接调用当前 `common.protocol`，并冻结 protocol、enums、physics 三份源码；不重写生产协议，不修改许可。`field_release_authorized=false`。

合同与报告使用 UTF-8。非 UTF-8 默认环境以 `python -X utf8 tools/auv_evidence/ae.py ...` 或 `python -X utf8 tools/auv_evidence/run_pcap_acceptance.py ...` 启动，确保共享台账路径也按UTF-8处理；PCAP自身报告写出显式指定UTF-8。本机后台验收另外以仅对子进程生效的PYTHONUTF8/PYTHONIOENCODING和C.UTF-8 locale启动，不修改系统locale。

## 入口与来源

未知来源只检查，不分配 experiment run，不推断 REAL：

```bash
python tools/auv_evidence/ae.py inspect-pcap --source /绝对路径/input.pcapng
# 显式当前协议候选profile可用于严格帧观察，不是历史固件认证
python tools/auv_evidence/ae.py inspect-pcap --source /绝对路径/input.pcapng --profile PROFILE.json
```

输出 `pcap_inventory/inventory__*/` 包含原件 original.capture、部分或全部 packets.jsonl、inventory.json、profile、环境/源码和 checksums。每次追加新目录；坏容器返回 2，保留已完整读取的前序包和错误偏移。文件缺失、超过上限或 LFS 指针则记录失败，不造原件。所有 inventory 来源恒为 UNVERIFIED；文件名、地址、接口和帧解析成功均不证明实物来源。

正式导入目前只映射 AE-S0-02 和 AE-S3-02：

```bash
python tools/auv_evidence/ae.py fixture-pcap --output /新的本地目录/capture --scenario default
# 使用返回的source/profile/provenance路径；fixture始终SYNTHETIC
python tools/auv_evidence/ae.py import --id AE-S0-02 --format pcap \
  --source /新的本地目录/capture/fixture.capture \
  --profile /新的本地目录/capture/profile.json \
  --provenance /新的本地目录/capture/provenance.json --mode offline
python tools/auv_evidence/ae.py analyze --run RUN_ID
python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S0-02-F01
python tools/auv_evidence/ae.py report --run RUN_ID --audience both
```

S3 使用同一导入接口，随后分别 analyze、plot F01、report。F02 因没有标注故障和已核时钟映射返回 `BLOCKED_DATA` / 2；不要使用遍历所有图的通用 `run` 假定该变种全部图可生成。F01 遇多接口或所选包无时间戳则 `BLOCKED_CLOCK`；空文件 `BLOCKED_DATA`。报告仍保留缺图和全部 null 指标。

## Profile / provenance

JSON 合同和每份来源见证限 1 MiB，拒绝重复键和 NaN/Infinity。profile schema_version=1；明确 profile_id、当前三份源码相对路径→SHA、正有限 `nominal_main_motor_rpm_scale`；这只是生产原有 RPM 名义换算，不是推力标定。1–32 个 selectors，每个明确：

| 字段 | 合同 |
| --- | --- |
| source_id | 声明流身份，非自动识别设备 |
| interface_key | section:interface 或显式 `*` |
| source_ip / destination_ip | 规范精确地址或显式 `*` |
| source_port / destination_port | 0–65535 整数或显式 `*` |
| frame_kinds | uplink / downlink 的显式非空列表 |

多个 selector 命中保留 AMBIGUOUS_PROFILE_SELECTION；不能自动挑好包、猜端口或只选帧头正确的负载。NON_IP/NON_UDP 可确认为未选；碎片、未知链路或端点不可知保留 selected=null，独立计入 unresolved。端点已知但 UDP 长度坏仍可计所选拒绝，不悄悄丢弃。

provenance 必须声明原始 source_kind（SYNTHETIC/SIMULATION/REAL）、original_run_id、canonical session_id、精确原件绝对路径→SHA、profile 原字节 SHA，以及 1–16 份本地 JSON 来源见证 path/SHA。每份见证 schema_version=1，绑定同一 source_kind/original_run_id/session_id/capture_sha256；重复见证内容拒绝。见证哈希只绑定声明，不认证物理真实性。原始 actuation_state 缺失保持 UNKNOWN，与本次离线回放无执行分开。现有来源不明抓包不得为通过门槛而编写 REAL 见证。

原件一次有界读取、内存解析并冻结；profile/provenance 原字节、来源见证、协议源码和全部 packet 元数据都封口。后续仅依赖冻结副本；外部原件删除不影响复算，冻结副本篡改会被拒绝。

## 容器、网络与时间

PCAP 限 2.4、四种 endian/微秒/纳秒 magic。PCAPNG 限 1.0，按 section 重置 endian/interface，检查重复块长、有限 section 长、IDB、EPB、旧 PB、SPB、ISB 及有界 TLV；未知块只导出 type/offset/length/SHA，原内容留在原件，不导出 secrets。最大文件 64 MiB、包 1 MiB、100000 包、200000 块、64 section、每 section 64 接口；超限显式失败，不截断冒充完整。

支持 Ethernet/至多4层 VLAN、SLL1/SLL2、RAW/直接IPv4/IPv6、有界 IPv6 扩展及完整 UDP。碎片不重组，source routing/ESP/jumbogram 等明确不支持；坏 IP/UDP 校验仅说明捕获字节，未知 offload 不推断线上丢包或送达失败。原生协议 parser 严格检验长度、帧头、帧尾及帧校验，非有限字段保留缺项原因。

| 原始/规范字段 | 语义 |
| --- | --- |
| source_offset / block_offset | 实际原文件包字节/块偏移，非人为序号 |
| packet_index / packet_sha256 | 完整包序号和精确 captured bytes SHA |
| captured_length / original_length | 捕获与声明原长度，截断标志分列 |
| interface_key / linktype / section endian | 容器原生接口能力，不认证设备 |
| capture_ticks / ticks_per_second / offset_seconds | 原生整数十进制字符串，NG 默认10^6或显式10/2幂，偏移为有符号秒 |
| capture_time_num / capture_time_den | 精确有理数秒；epoch 不经 float 相减 |
| capture_time_ns | 仅精确整数纳秒时为字符串；sub-ns 或无时间戳则 null，不静默舍入 |
| source_stamp_ns / receive_monotonic_ns / receive_utc_ns | 全 null，捕获时刻不冒充采样/接收钟 |
| boot_id / clock_id | boot UNVERIFIED；clock 按捕获 section/interface 分域 |
| decoded / source_seq | 当前原生 parser 字段与8位帧计数；uptime/DVL/echo 不当作同步或反馈 |
| frame_parse_valid / value_valid | 原生帧解析与数值/网络/截断质量分开 |

同一接口、声明流、帧类别的相邻记录计算精确有理数间隔；缺时刻即断开，不跨缺口连线。倒退时刻/非正间隔保留并使质量 PARTIAL。不同接口各自局部原点，无跨钟拼接。SPB 无时间戳保持 null；ISB 原生计数只做能力记录，不由部分 capture drop 值推出端到端丢包率。

## 现有编号的该变种含义

| ID | 输入、分母和结论上限 |
| --- | --- |
| AE-S0-02-M01 | 严格原生帧成功数 / 已识别所选 UDP 数；端点不可确认数量另列；不是整文件/网络送达率 |
| AE-S0-02-M02 | 同一所选 UDP 子集的原生帧拒绝数；坏校验和未知头均保留 |
| AE-S0-02-M03 | null；没有发送端完整分母、boot/计数器解释、捕获丢失见证 |
| AE-S0-02-F01 | 单接口/流/类别记录间隔与全部包序号的解析状态；不是源失鲜/网络延迟 |
| AE-S0-02-T01 | 原生接口/链路/计数、所选解析能力、原生时钟和缺项；不是固件认证 |
| AE-S3-02-M01–M06 | 全 null；故障/撤权/采样接收clock和独立反馈未建立 |
| AE-S3-02-F01 | 单捕获钟观察：源年龄未知、许可未知、已解码名义命令、物理反馈未知四层；不是已同步因果链 |
| AE-S3-02-F02 | BLOCKED_DATA；缺标注故障与可核时钟映射，不能造响应统计 |
| AE-S0-02-G005 / AE-S3-02-G005 | 原始来源/固件/profile、clock、故障及独立反馈补核；先找已有证据，不自动要求补采 |

quality PASS 仅局部文件解析条件满足，PARTIAL 保留缺失/坏帧/未知，不签发实物合格。图同时标具体来源及 REPLAY、NEEDS_REVIEW，最终人工发布审核 NOT_RUN。paper/defense、claim_links、gaps 和永久双账同步。

## 验证与后续

```bash
python -m pytest -q tools/auv_evidence/tests/test_pcap.py
python tools/auv_evidence/run_pcap_acceptance.py --phase workflows
# 仅当已独立核实原进程终止、并冻结部分证据的观察记录时恢复
python tools/auv_evidence/run_pcap_acceptance.py --phase workflows --resume-observation 观察目录/observation.json
python tools/auv_evidence/run_pcap_acceptance.py --phase regression --reuse 工作流验收绝对目录
```

验收驱动记录真实 child PID、开始/终态、argv、退出码、stdout/stderr、预期拒绝和保护断言；回归复用12个原 run，不重造 raw。容器损坏和来源/profile 错误必须保留失败记录。工作流阶段 pytest 明确 NOT_RUN，完整 regression 的 XML 单独计数，历史失败不改成 PASS。

部分工作流恢复需封口的OBSERVED_STOPPED观察记录绑定原目录的全部字节，核实原driver/child身份已不再运行；观察超时不等于终止。已完成原raw/指标/断言验证后复用；只为未完成阶段追加revision，保留原无终态日志及未封口图片，不伪造原退出码。当前验收图是诊断用PNG/SVG，并非论文正式图；纳入论文前按WRITING_AND_FIGURE_RULES完成中文样式、PDF/600dpi导出及实际论文页审核。

若12个场景和来源反例均已封口、仅最后audit收到中断，可用 `--phase workflows --finalize-from 原验收目录`：先核实前序每条真实退出与全部原件/断言/inventory，再只补audit。中断记录不改写PASS；其他命令失败或无终态不能用这个入口掩盖。

容器布局参考 [PCAP draft-09](https://www.ietf.org/ietf-ftp/internet-drafts/draft-ietf-opsawg-pcap-09.html) 与 [PCAPNG draft-06](https://www.ietf.org/ietf-ftp/internet-drafts/draft-ietf-opsawg-pcapng-06.html)，均为工作草案；本实现是有界支持子集，不声称标准认证或任意格式兼容。

现场前须独立核对捕获位置/接口、原固件、配置/单位/标定、发送/捕获分母、源采样与接收 boot/clock 映射误差、同次事件和独立动作反馈。当前没有在线采集生命周期、目标 Jetson/PC104 实测、macOS/Windows 原生验收或现场动作授权。
