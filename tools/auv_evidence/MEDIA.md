# AE-C09 媒体原件与同步索引

```bash
python tools/auv_evidence/ae.py index-media --run RUN_ID --manifest /本地路径/media.input.json
python tools/auv_evidence/ae.py audit --id AUV-EVID-S0S6
python tools/auv_evidence/run_media_acceptance.py
```

需要离线 Python 与 Pillow，版本写入每次环境快照。index-media索引已有原件，只读引用并锁定SHA，不拍摄、不剪辑、不启动ROS/网络。视频解码由显式probe-video命令完成；index-media只复核其冻结证据。向已封口 run 的 `media/rNNN/` 追加；不改raw、初始manifest或原件。

输入为UTF-8 JSON；占位值必须替换为实际路径、run/session和SHA，否则拒绝：

```json
{
  "schema_version": 1,
  "run_id": "RUN_ID", "session_id": "AES__ACTUAL_SESSION",
  "entries": [{
    "media_id": "equipment-original", "asset_id": "AE-S0-01-P01",
    "media_kind": "physical_photo", "source_kind": "REAL",
    "original": {"path": "/原件/IMG_ORIGINAL.jpg", "sha256": "ACTUAL_SHA256"},
    "origin_evidence": [{"path": "/原始记录/capture.json", "sha256": "ACTUAL_SHA256"}],
    "captured_utc": null, "capture_time_confidence": "UNVERIFIED",
    "description": "原艇与新增设备全景，待核对铭牌和接线",
    "can_support": "仅展示可见安装关系，不证明控制功能或安全放行",
    "edited_variants": []
  }]
}
```

`source_kind` 必须与run一致。类型：`physical_photo/physical_video`、`screenshot/screen_recording`、`data_replay_image/data_replay_video`、`layout_fixture_image/layout_fixture_video`、`historical_figure`。前者仅REAL，布局夹具仅SYNTHETIC；资产须为本实验已登记P/V且类型匹配。相同原件哈希不重复计条，更不计独立试次。

`capture_time_confidence` 是提交者声明的 `UNVERIFIED/DECLARED/CORROBORATED`，不是程序核实结论；有时间必须明确UTC时区。未知用null；文件mtime、导入时间不填成拍摄时间。实拍与CORROBORATED声明都需要origin_evidence，但仍待人工核对内容。所有条目保持NEEDS_REVIEW；代码不签认现场安全。

裁切/标注版用 `edited_variants=[{"file":{"path":"...","sha256":"..."},"operations":["裁去边框","标注传感器"]}]`，保留原件和处理说明。图片验证实际容器/尺寸；未提供video_probe的视频仅检查容器签名，decode_validation=NOT_RUN。附已验证探测证据时为DECODER_EXIT_ZERO_NO_ERRORS。`recording_metadata`可附相机/流/fps/持续时间/掉帧声明，但不作为实测时钟。

## 帧时间与同步合同

无同步标记仍可索引，sync_status=UNVERIFIED。不使用mtime、并排播放或frame_number/标称fps推算严格同步。已有帧时间导出时，条目增加：

```json
{
  "frame_timestamps": {
    "path": "frame_pts.jsonl", "sha256": "ACTUAL_SHA256",
    "timing_basis": "DECLARED_MEDIA_PTS_NS", "coverage": "SELECTED_FRAMES",
    "extraction_description": "实际解码工具/版本、命令、流编号、time_base换算和舍入规则，待人工核对"
  }
}
```

JSONL每行含 `frame_number` 整数、`media_ns` 十进制整数字符串；两者严格递增，时钟重置先拆段。完整解码帧索引用ALL_DECODED_FRAMES。帧号缺口仅说明索引缺口，不断言相机掉帧。无同步时frame_index.csv仍保留PTS，reference_ns为null。

有标记时，条目的 `synchronization` 包含 `media_clock_id,media_boot_id,reference_clock_id,reference_boot_id,reference_host_id,marks`。marks至少两组，每组为：

```json
{
  "media_ns": "ACTUAL_INTEGER_NS", "pair_error_bound_ns": "ACTUAL_ERROR_BOUND_NS",
  "visible_mark_description": "实际可见标记及定位依据",
  "reference": {"path": "events.jsonl", "sha256": "ACTUAL_SHA256"},
  "reference_record_id": "ACTUAL_EVENT_ID", "reference_time_field": "receive_monotonic_ns"
}
```

误差必须来自实际帧定位、采集与参考时钟依据，不能套默认数字。参考JSONL/CSV各记录含 `record_id,session_id,source_kind,host_id,boot_id,clock_id,value_valid,receive_monotonic_ns` 和所选时间字段；时间用整数或十进制字符串，value_valid为JSON布尔。reference_time_field只允许source_stamp_ns或receive_monotonic_ns，所有标记保持同一种字段。跨session/来源/主机/boot/clock、重复事件、参考UTC跳变和重置拒绝混拟合。

复用clocks.fit_map/apply_map，在去除大整数原点后拟合仿射时间。输出漂移、每对残差和校准区间，基础界为声明配对误差最大值+观测最大残差+0.5ns映射舍入项。DECODED_VIDEO_PTS_NS另对拟合标记和映射帧各增加abs(slope)*0.5ns的PTS换算舍入贡献，见mapping及frame_index.csv，不能漏掉数值换算误差。人工误差仍须覆盖标记识别、帧定位与时钟依据，不由数值界代替。仅在校准区间内映射，区间外null，不外推。状态ESTIMATED_FROM_DECLARED_MARKS/NEEDS_REVIEW不是时钟硬保证、因果或实际动作证据。

## 本地视频解码与原生PTS

```bash
python tools/auv_evidence/ae.py probe-video --source /原件/clip.mp4 --timeout-seconds 60
# 得到实际探测目录后，将下面字段加入对应V条目
python tools/auv_evidence/ae.py index-media --run RUN_ID --manifest MEDIA.json
# 使用实际本地ffmpeg生成数值图样CFR/VFR+B帧夹具，解码、索引与针对性回归
python tools/auv_evidence/run_video_acceptance.py
```

```json
{
  "video_probe": {"path": "/实际探测目录/probe_manifest.json", "sha256": "ACTUAL_SHA256"}
}
```

probe-video只接受已有常规本地文件，拒绝LFS指针/设备。应用层离线钩子仅放行固定ffprobe参数形状：协议仅file、限定容器demuxer、元数据或首视频流v:0逐帧读取，以及版本查询；不开放任意ffprobe/ffmpeg命令。未知工具明确BLOCKED_TOOL；不暗中安装。超时只终止本次子进程，保留部分stdout/stderr/命令和ABORTED记录，不全局停止其他进程。

探测目录保留原样metadata/frames stdout、stderr、三条命令/退出码/耗时、工具版本与二进制SHA、原文件SHA、frame_pts.jsonl/CSV、quality、probe_manifest、环境/源码和封口。独立探测source_kind始终UNVERIFIED，不能凭视频解码推断REAL。导入时按既有run来源和原件归属核实。

仅使用原生pts或旧版ffprobe的pkt_pts；保留DTS和best_effort_timestamp，但不拿其补缺PTS。时间计算为 `(pts-first_valid_pts)*time_base*1e9`，用Fraction有理数、最后四舍六入五成双为整数ns；原生PTS即使大于2^53或负数也以十进制字符串保留。time_base必须是显式正有理数字符串，不从fps推导。帧列表保留全部解码记录，缺失/重复/倒退/舍入碰撞/容器帧数冲突/解码stderr均PARTIAL，不过滤坏帧冒充完整。

仅PASS且封口、原件哈希、三条命令退出与冻结解码输出/PTS重新计算一致的证据可自动接入。自动生成DECODED_VIDEO_PTS_NS/ALL_DECODED_FRAMES索引；手工frame_timestamps不能自行冒称该等级。原PTS零点在probe中保留，media_ns从首个有效PTS起算，不等于拍摄UTC。容器r_frame_rate/avg_frame_rate只作容器声明，实际间隔来自逐帧PTS；相机掉帧数仍未知。

## 产物与边界

每revision生成input_manifest.json、media_index.csv、frame_index.csv、sync_marks.json、quality.json、media_manifest.json、paper.md、defense.md、环境/源码副本及checksums。原件、编辑版、帧索引、参考事件在前后及后续core.verify/audit重核哈希；丢失/变化、未封口、中止revision报错。转移机器须同时取得原件并复核SHA，不能只搬索引。

新revision是完整当次清单，旧revision及其引用继续审计。台账展示索引状态；P/V实物资产仍保守BLOCKED_DATA，physical条目也须人工审核与对应实验验收。不增加run、不生成假照片、不发布安全许可。外部导航真值误差评估仍属于AE-C09/AE-S4-03未完成部分。
