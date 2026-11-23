# -*- coding: utf-8 -*-
"""auv_decode: $AUV 145B / $CKTH 72B 帧解码适配层（U4 W1 复盘工具第2层依赖）。

优先级：
1. 仓库权威 common/protocol.py parse_uplink_packet（--repo 或环境变量 AUV_REPO）；
2. 内置同偏移回退解码器（与 protocol.py:1608 逐字段一致，2026-11-22 抄录）。
任何字段语义改动必须双处同步（本文件顶部偏移表 = 单一真值源的镜像）。
"""
from __future__ import annotations

import importlib.util
import os
import struct
import sys
from pathlib import Path

UPLINK_SIZE = 145
UPLINK_HEADER = bytes((0x24, 0x41, 0x55, 0x56, 0x91))

# 回退解码字段表：name -> (offset, struct格式, 缩放)  与 common/protocol.py 一致
_UPLINK_FIELDS = [
    ("frame_number", 5, "B", 1.0),
    ("auv_address", 6, "B", 1.0),
    ("control_mode_byte", 7, "B", 1.0),
    ("work_instruction", 22, "B", 1.0),
    ("main_motor_rpm", 23, ">h", 1.0),
    ("side_motor_rpm", 25, ">h", 1.0),
    ("left_fin_deg", 27, ">h", 1.0),
    ("right_fin_deg", 29, ">h", 1.0),
    ("top_fin_deg", 31, ">h", 1.0),
    ("bottom_fin_deg", 33, ">h", 1.0),
    ("orientation_deg", 35, ">H", 0.1),
    ("internal_temp_c", 37, "b", 1.0),
    ("depth_m", 38, ">H", 0.1),
    ("pc104_downlink_recv_uptime_ms", 40, ">i", 1.0),  # Para1
    ("pc104_uptime_ms", 48, ">i", 1.0),           # Para3（权威 protocol.py:1652）
    ("pc104_dvl_bi_uptime_ms", 52, ">i", 1.0),    # Para4
    ("time_marker", 70, ">h", 1.0),               # Para12 = 0x5453 时统有效标记
    ("dvl_body_x_mps", 56, ">h", 0.001),
    ("dvl_body_y_mps", 58, ">h", 0.001),
    ("dvl_body_z_mps", 60, ">h", 0.001),
    ("gyro_x_rps", 62, ">h", 0.001),
    ("gyro_y_rps", 64, ">h", 0.001),
    ("gyro_z_rps", 66, ">h", 0.001),
    ("forward_sonar_slope", 68, ">h", 0.0001),
    ("heading_deg", 72, ">h", 0.1),
    ("pitch_deg", 74, ">h", 0.1),
    ("roll_deg", 76, ">h", 0.1),
    ("gps_heading_deg", 78, ">H", 0.1),
    ("gps_speed_mps", 80, ">H", 0.1),
    ("dvl_speed_mps", 82, ">h", 0.1),
    ("altitude_m", 84, ">H", 0.1),
    ("dead_reckoning_lon_deg", 86, ">i", 1e-6),
    ("dead_reckoning_lat_deg", 90, ">i", 1e-6),
    ("gps_lon_deg", 94, ">i", 1e-6),
    ("gps_lat_deg", 98, ">i", 1e-6),
    ("total_voltage_v", 102, ">H", 0.1),
    ("total_current_a", 104, ">H", 0.1),
    ("soc", 106, "B", 1.0),
    ("soh", 107, "B", 1.0),
    ("device_power_status", 114, ">I", 1.0),
    ("operation_feedback", 118, ">I", 1.0),
    ("task_status", 122, ">I", 1.0),
    ("sys_abnorm_info", 126, ">I", 1.0),
    ("system_alarm", 127, "B", 1.0),
    ("depth_alarm", 128, "B", 1.0),
    ("bottom_alarm", 129, "B", 1.0),
    ("dev_abnorm_info", 130, ">I", 1.0),
    ("bms_abnorm_info", 134, ">I", 1.0),
    ("dev_abnorm_detail", 138, ">I", 1.0),
]

_authority = None


def load_authority(repo_path: str | None = None):
    """尝试加载仓库权威 protocol.py；失败返回 None（用内置回退）。"""
    global _authority
    if _authority is not None:
        return _authority
    cand = repo_path or os.environ.get("AUV_REPO")
    if not cand:
        return None
    proto = Path(cand) / "common" / "protocol.py"
    if not proto.is_file():
        return None
    try:
        # common 是纯 stdlib 包但用相对导入 → 以包方式加载
        if str(cand) not in sys.path:
            sys.path.insert(0, str(cand))
        from common import protocol as mod  # noqa: PLC0415
        _authority = mod
        return mod
    except Exception as exc:  # 权威加载失败不致命，回退
        print(f"[auv_decode] 权威 protocol.py 加载失败({exc})，使用内置回退解码器", file=sys.stderr)
        return None


def checksum_ok(packet: bytes) -> bool:
    return (sum(packet[0:142]) & 0xFF) == packet[142]


def decode_uplink(packet: bytes, repo_path: str | None = None) -> dict | None:
    """解码 145B $AUV 帧 -> dict；非法帧返回 None。"""
    if len(packet) != UPLINK_SIZE or packet[0:5] != UPLINK_HEADER:
        return None
    mod = load_authority(repo_path)
    if mod is not None:
        try:
            t = mod.parse_uplink_packet(packet)
            out = {k: getattr(t, k) for k in dir(t) if not k.startswith("_") and not callable(getattr(t, k))}
            out["_authority"] = "repo:common/protocol.py"
            return out
        except Exception:
            pass  # 落回内置
    if not checksum_ok(packet):
        return None
    out = {"_authority": "builtin-fallback"}
    for name, off, fmt, scale in _UPLINK_FIELDS:
        size = struct.calcsize(fmt)
        out[name] = struct.unpack(fmt, packet[off:off + size])[0] * scale
    return out


def decode_jsonl_uplink(line_obj: dict, repo_path: str | None = None) -> dict | None:
    """listen_telemetry jsonl 行 -> 解码 dict（含 ts/src/len 元数据）。"""
    hx = line_obj.get("hex")
    if not hx or not line_obj.get("is_auv"):
        return None
    packet = bytes.fromhex(hx)
    d = decode_uplink(packet, repo_path)
    if d is None:
        return None
    d["_ts"] = line_obj.get("ts")
    d["_src"] = line_obj.get("src")
    d["_len"] = line_obj.get("len")
    return d
