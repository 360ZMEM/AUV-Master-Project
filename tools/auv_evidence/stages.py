"""Stage-specific file contracts, analytic fixtures and conservative metrics.

No fixture is device telemetry. Fixture matrices, limits, roles and thresholds
are illustrative frozen inputs, never production settings or field approvals.
"""
from __future__ import annotations

import math
import sys

from .core import ROOT
from .metrics import deadline_metrics, energy_wh, independent_rmse, metric, wrapped_error_rad

# Required value fields and explicit native units. Common metadata lives in core.
CONTRACTS = {
    "AE-S0-01": {"feature": "text", "attribution": "enum", "evidence_path": "path", "confirmed": "bool"},
    "AE-S0-02": {"packet_hex": "hex_bytes", "direction": "enum", "arrival_s": "s"},
    "AE-S0-03": {"mode": "enum", "source": "enum", "transition_allowed": "bool"},
    "AE-S0-04": {"stream": "text", "sample_received": "bool", "queue_dropped": "count", "free_bytes": "byte"},
    "AE-S1-01": {"channel": "text", "expected_actuator": "text", "observed_actuator": "text", "command": "percent", "feedback": "rpm", "feedback_kind": "enum"},
    "AE-S1-02": {"trial_id":"text", "repeat_id":"text", "channel":"text", "command":"percent",
                 "feedback":"explicit_feedback_unit", "feedback_unit":"enum", "feedback_kind":"enum",
                 "feedback_independent":"bool", "command_source_id":"text", "feedback_source_id":"text",
                 "command_clock_id":"text", "feedback_clock_id":"text", "mapping_verified":"bool",
                 "mapping_id":"text_or_null", "mapping_error_s":"s", "calibration_id":"text_or_null",
                 "voltage":"V", "current":"A", "load_medium":"enum"},
    "AE-S1-03": {"stop_requested": "bool", "permission": "bool", "command": "percent", "feedback": "rpm", "feedback_kind": "enum"},
    "AE-S1-04": {"voltage":"V", "current":"A", "temperature":"degC", "rail":"text",
                 "electrical_point":"text", "temperature_point":"text", "current_sign_convention":"enum", "load_active":"bool",
                 "voltage_native":"explicit_native_numeric_or_null", "voltage_native_unit":"enum",
                 "current_native":"explicit_native_numeric_or_null", "current_native_unit":"enum",
                 "temperature_native":"explicit_native_numeric_or_null", "temperature_native_unit":"enum"},
    "AE-S2-01": {"request": "normalized", "expected": "normalized", "command": "normalized", "saturated": "bool", "channel": "text"},
    "AE-S2-02": {"rail": "text", "voltage": "V", "current": "A", "power": "W", "temperature": "degC"},
    "AE-S2-04": {"cpu": "percent", "ram": "MB", "queue_dropped": "count", "stream_received": "bool", "restart_count": "count"},
    "AE-S3-01": {"input_id": "text", "start_ns": "ns_string", "accepted_ns": "ns_string", "start_clock": "text", "accepted_clock": "text", "map_valid": "bool", "map_offset_ns": "ns_string", "map_error_ns": "ns_string"},
    "AE-S3-03": {"cycle_id": "count", "elapsed_ms": "ms", "deadline_ms": "ms", "status": "enum", "fallback": "bool"},
    "AE-S3-04": {"tegrastats_raw": "text", "solver_ms": "ms", "same_session_timing": "bool"},
    "AE-S2-03": {"magnetic_off": "nT", "magnetic_on": "nT", "sample_rate": "Hz", "saturated": "bool"},
    "AE-S4-01": {"check": "text", "confirmed": "bool", "human_signoff": "text_or_null", "evidence_path": "path_or_null"},
    "AE-S4-02": {"heading": "rad", "target_heading": "rad", "velocity": "m/s", "depth": "m", "target_depth": "m", "east": "m", "north": "m", "frame": "enum", "reference_kind": "enum"},
    "AE-S4-04": {"takeover": "bool", "command": "percent", "velocity": "m/s", "east": "m", "depth": "m", "feedback_kind": "enum"},
    "AE-S5-01": {"east": "m", "north": "m", "segment": "count", "target_east": "m", "target_north": "m", "state": "enum", "intervention": "bool", "command": "percent", "frame": "enum"},
    "AE-S5-03": {"quality": "fraction", "state": "enum", "permission": "bool", "confirmation": "bool", "command": "percent"},
    "AE-S5-04": {"attempt_id": "text", "outcome": "enum", "configuration": "text", "interventions": "count", "error": "m"},
    "AE-S6-02": {"x": "m", "envelope": "nT", "leg": "text", "position_valid": "bool", "calibration_id": "text", "model": "enum"},
    "AE-S6-05": {"relative_z": "m", "relative_valid": "bool", "height": "m", "reference_fresh": "bool", "same_origin": "bool", "radius": "m"},
}

from .overhead import FIELDS as OVERHEAD_FIELDS
CONTRACTS['AE-S3-05']=OVERHEAD_FIELDS
from .external_reference import FIELDS as REFERENCE_FIELDS
CONTRACTS['AE-S4-03']=REFERENCE_FIELDS
from .baseline import FIELDS as BASELINE_FIELDS
CONTRACTS['AE-S5-02']=BASELINE_FIELDS
from .magnetic_calibration import FIELDS as MAGNETIC_CALIBRATION_FIELDS
CONTRACTS['AE-S6-01']=MAGNETIC_CALIBRATION_FIELDS
from .inspection_route import FIELDS as INSPECTION_FIELDS
CONTRACTS['AE-S6-03']=INSPECTION_FIELDS

# Each figure has its own variables; no unrelated generic curve fills an ID.
RECIPES = {
    "AE-S0-02-F01": ("arrival_s", [("interval_ms", "Arrival interval (ms)")]),
    "AE-S0-03-F01": ("time_s", [("mode_code", "Mode code"), ("source_code", "Source code"), ("transition_allowed", "Declared transition legal")]),
    "AE-S0-04-F01": ("time_s", [("sample_received", "Stream received"), ("queue_dropped", "Recorder dropped (count)")]),
    "AE-S1-01-F01": ("time_s", [("command", "Command (%)"), ("feedback", "Synthetic RPM")]),
    "AE-S1-02-F01": ("trial_elapsed_s", [("command","Recorded command (%)"), ("feedback_for_analysis","Independent feedback (declared unit)")]),
    "AE-S1-02-F02": ("command", [("steady_feedback","Stable independent feedback (declared unit)")]),
    "AE-S1-03-F01": ("time_s", [("stop_requested", "Stop request"), ("command", "Command (%)"), ("feedback", "Synthetic RPM")]),
    "AE-S1-04-F01": ("time_s", [("voltage","Observed branch voltage (V)"), ("current","Signed branch current (A)"), ("load_active","Declared load event")]),
    "AE-S1-04-F02": ("time_s", [("temperature","Case-sensor temperature (degC)"), ("temperature_rise","Rise above unloaded baseline (degC)"), ("load_active","Declared load event")]),
    "AE-S2-01-F01": ("time_s", [("request", "DOF request (normalized)"), ("command", "Channel command (normalized)")]),
    "AE-S2-01-F02": ("time_s", [("saturated", "Command saturation"), ("residual", "Command configuration residual")]),
    "AE-S2-02-F01": ("time_s", [("voltage", "Rail voltage (V)"), ("current", "Rail current (A)")]),
    "AE-S2-04-F01": ("time_s", [("cpu", "CPU (%)"), ("ram", "RAM (MB)"), ("stream_received", "Stream received"), ("restart_count", "Restarts")]),
    "AE-S3-01-F01": ("time_s", [("latency_ms", "Input to acceptance (ms)"), ("mapping_uncertainty_ms", "Clock-map error bound (ms)")]),
    "AE-S3-01-F02": ("time_s", [("latency_ms", "Associated latency (ms)"), ("association_valid", "Valid association")]),
    "AE-S3-03-F01": ("cycle_id", [("elapsed_ms", "Compute latency (ms)"), ("deadline_ms", "Deadline (ms)"), ("fallback", "Fallback")]),
    "AE-S3-03-F02": ("cycle_id", [("elapsed_ms", "Successful/late compute time (ms)"), ("miss", "All planned cycles: miss flag")]),
    "AE-S3-04-F01": ("time_s", [("cpu_temperature", "CPU labelled temperature (degC)"), ("gpu_frequency", "GPU frequency (MHz; if scalar)")]),
    "AE-S3-04-F02": ("time_s", [("input_power", "VDD_IN module power (W)"), ("cpu_temperature", "CPU temperature (degC)"), ("solver_ms", "Synthetic same-session compute (ms)")]),
    "AE-S2-03-F01": ("time_s", [("magnetic_off", "Equipment-off magnetic (nT)"), ("magnetic_on", "Equipment-on magnetic (nT)")]),
    "AE-S2-03-F02": ("frequency", [("psd_off", "Off PSD (nT^2/Hz)"), ("psd_on", "On PSD (nT^2/Hz)")]),
    "AE-S4-02-F01": ("time_s", [("heading_error", "Wrapped heading error (rad)"), ("velocity", "Estimated velocity (m/s)"), ("depth", "Estimated depth (m)")]),
    "AE-S4-02-F02": ("east", [("north", "Estimated path north (m)")]),
    "AE-S4-04-F01": ("time_s", [("takeover", "Takeover event"), ("command", "Command (%)"), ("velocity", "Synthetic motion (m/s)"), ("depth", "Depth (m)")]),
    "AE-S5-01-F01": ("east", [("north", "Estimated route north (m)"), ("target_north", "Planned route north (m)")]),
    "AE-S5-01-F02": ("time_s", [("cross_track", "Declared-segment error (m)"), ("command", "Command (%)"), ("state_code", "Task state code")]),
    "AE-S5-03-F01": ("time_s", [("quality", "Quality"), ("state_code", "Task state code"), ("permission", "Permission (fixture)"), ("command", "Command (%)")]),
    "AE-S5-04-F01": ("time_s", [("outcome_code", "Outcome code"), ("error", "Declared error (m)"), ("interventions", "Interventions")]),
    "AE-S6-02-F01": ("x", [("envelope", "Envelope (nT)"), ("half_level", "Half-height (nT)")]),
    "AE-S6-02-F02": ("x", [("center", "Centre (m)"), ("width", "FWHM (m)"), ("relative_z", "Model-qualified relative z (m)")]),
    "AE-S6-05-F01": ("time_s", [("relative_z", "Relative z (m)"), ("height", "Same-origin height (m)"), ("axis_depth", "Axis depth (m)"), ("cover", "Cover thickness (m)")]),
}
RECIPES['AE-S3-05-F01']=('cycle_id',[('response_ms','Native observer response (ms)'),('arm_cpu_ms','Process CPU per arm (ms)'),('arm_rss_peak_mb','Sampled process RSS (MiB)')])
RECIPES['AE-S4-03-F01']=('nav_east',[('nav_north','Internal ENU body-origin path (m)'),('reference_body_north','Eligible external ENU body-origin path (m)')])
RECIPES['AE-S4-03-F02']=('time_s',[('position_error_m','Conditional horizontal error (m)'),('heading_error_rad','Wrapped heading error (rad)'),('eligible','Reference eligibility')])
RECIPES['AE-S5-02-F01']=('cycle_elapsed_s',[('route_sample_distance_m','Sampled planned-route distance (m)'),('heading_command_rad','Heading command (rad)')])
RECIPES['AE-S6-01-F01']=('sample_time_s',[('voltage_x','Native voltage (V)'),('calibrated_y_ut','Calibrated magnetic component (uT)'),('source_current_a','Declared source current (A)')])
RECIPES['AE-S6-01-F02']=('sample_time_s',[('norm_residual_ut','Scalar norm residual (uT)'),('vector_error_ut','Independent vector error (uT)')])
from .degradation import FIELDS as DEGRADATION_FIELDS
CONTRACTS['AE-S6-04']=DEGRADATION_FIELDS
from .attribution import FIELDS as ATTRIBUTION_FIELDS
CONTRACTS['AE-S6-06']=ATTRIBUTION_FIELDS
RECIPES['AE-S6-06-F01']=('time_s',[('method_results','Native paired width-method outputs')])
RECIPES['AE-S6-04-F01']=('time_s',[('magnetic_nt','Declared magnetic input (nT)'),('guidance_speed_mps','Computed guidance speed (m/s)')])
RECIPES['AE-S6-03-F01']=('pose_east_m',[('pose_north_m','Recorded numeric fixture motion (m)')])
RECIPES['AE-S6-03-F02']=('time_s',[('magnetic_nt','Magnetic (nT)'),('chain_complete','Complete modeled trace'),('cross_track_m','Conditional target cross-track (m)')])


def fixtures(eid, scenario="default", seed=42):
    if eid=='AE-S5-01' and scenario.startswith('polyline_'):
        from .route_following import fixture
        rows,config=fixture(scenario);config['seed']=seed
        return rows,[],config
    if eid=='AE-S6-06':
        from .attribution import fixture
        rows,config=fixture(scenario);config['seed']=seed
        for row in rows:row['units']=CONTRACTS[eid]
        return rows,[],config
    if eid=='AE-S6-04':
        from .degradation import fixture
        rows,config=fixture(scenario);config['seed']=seed
        for row in rows:row['units']=CONTRACTS[eid]
        return rows,[],config
    if eid=='AE-S6-03':
        from .inspection_route import fixture
        rows,config=fixture(scenario);config['seed']=seed
        for row in rows:row['units']=CONTRACTS[eid]
        return rows,[],config
    if eid=='AE-S6-01':
        from .magnetic_calibration import fixture
        rows,config=fixture(scenario);config['seed']=seed
        for row in rows:row['units']=CONTRACTS[eid]
        return rows,[],config
    if eid=='AE-S5-02':
        from .baseline import fixture
        rows,config=fixture(scenario);config['seed']=seed
        for row in rows:row['units']=CONTRACTS[eid]
        return rows,[],config
    if eid=='AE-S4-03':
        from .external_reference import fixture
        rows,config=fixture(scenario);config['seed']=seed
        fields=CONTRACTS[eid]
        if config.get('adapter')=='spatial_independent_reference_v1':
            from .spatial_reference import FIELDS
            fields=FIELDS
        for row in rows:row['units']=fields
        return rows,[],config
    if eid=='AE-S3-05':
        from .overhead import fixture
        rows,config=fixture(scenario);config['seed']=seed
        for row in rows:row['units']=CONTRACTS[eid]
        return rows,[],config
    if eid=='AE-S1-02':
        from .actuator_step import fixture
        rows, config = fixture(scenario)
        config['seed'] = seed
        for row in rows:
            row['units'] = {**CONTRACTS[eid], 'feedback':row['feedback_unit']}
        events = [{'event':'declared_step', 'trial_id':t['trial_id'], 't_ns':str(round(t['step_s']*1e9)),
                   'command_percent':t['command_percent'], 'source_kind':'SYNTHETIC'} for t in config['planned_trials']]
        return rows, events, config
    if eid=='AE-S1-04':
        from .health import fixture
        rows, config = fixture(scenario)
        config.update({'scenario':scenario, 'seed':seed, 'sample_rate_hz':None,
                       'threshold_source':'fixture-only analytic example; field thresholds UNSET'})
        for row in rows:
            row['t_ns'] = str(round(row['time_s']*1e9))
            row['units'] = CONTRACTS[eid]
        return rows, [], config
    if scenario not in {"default", "no_feedback", "missing_reference", "broken_leg", "wrong_model", "one_sided"}:
        raise ValueError("unknown stage fixture scenario")
    rows = []
    config = {"scenario": scenario, "seed": seed, "sample_rate_hz": 1,
              "threshold_source": "fixture-only analytic example; field thresholds UNSET"}
    if eid == "AE-S0-01":
        rows = [{"feature": "command_arbitration", "attribution": "new_software", "evidence_path": "brain_linux/src/auv_bridge/auv_bridge/arbiter.py", "confirmed": True},
                {"feature": "thrust_allocation", "attribution": "original_STM32_user_statement", "evidence_path": None, "confirmed": False},
                {"feature": "PID_placement", "attribution": "UNVERIFIED", "evidence_path": None, "confirmed": False}]
    elif eid == "AE-S0-02":
        # Independent golden frame: manually specified bytes, no builder oracle.
        p = bytearray(72)
        p[:5] = b"$CKTH"
        p[5:8] = bytes([1,1,1])
        p[23:25] = (120).to_bytes(2, "big", signed=True)
        p[69] = sum(p[:69]) & 255
        p[70:72] = b"\xff\xff"
        bad = bytearray(p)
        bad[24] ^= 1
        rows = [{"packet_hex": packet.hex(), "direction": "DOWNLINK_FILE_ONLY", "arrival_s": i/10}
                for i,packet in enumerate((bytes(p), bytes(p[:-1]), bytes(bad)))]
    elif eid == "AE-S0-03":
        rows = [{"mode": m, "source": s, "transition_allowed": allowed} for m,s,allowed in
                [("REMOTE","PC",True),("AUTONOMOUS","JETSON",True),("UNDEFINED","UNKNOWN",False),("REMOTE","PC",True)]]
    elif eid == "AE-S0-04":
        rows = [{"stream": "fixture_stream", "sample_received": i not in {3,4}, "queue_dropped": 1 if i>=4 else 0, "free_bytes": 1000000} for i in range(8)]
    elif eid == "AE-S1-01":
        rows = [{"channel": f"fixture_{i}", "expected_actuator": f"fixture_{i}", "observed_actuator": f"fixture_{1-i}",
                 "command": 10 if i==0 else -10, "feedback": 100 if i==0 else 100,
                 "feedback_kind": "COMMAND_ECHO" if scenario=="no_feedback" else "SYNTHETIC_MEASURED_RPM"} for i in range(2)]
    elif eid == "AE-S1-03":
        rows = [{"stop_requested": i>=2, "permission": i<2, "command": 20 if i<2 else 0,
                 "feedback": (100 if i<2 else max(0,100-(i-2)*25)) if scenario!="no_feedback" else None,
                 "feedback_kind": "SYNTHETIC_MEASURED_RPM" if scenario!="no_feedback" else "COMMAND_ONLY"} for i in range(9)]
    elif eid == "AE-S2-01":
        config["mixing_matrix"] = [[1],[-1]]
        config["channel_limit"] = 1.0
        for i,u in enumerate((0,.5,2)):
            for channel,sign in enumerate((1,-1)):
                expected = sign*u
                rows.append({"time_s": float(i), "request": u, "channel": str(channel), "expected": expected,
                             "command": max(-1,min(1,expected)), "saturated": abs(expected)>1})
    elif eid == "AE-S2-02":
        config["maximum_gap_s"] = 2
        config["rails"] = {"fixture_input": {"includes": ["fixture_subrail"]}}
        rows = [{"rail": "fixture_input", "voltage": v, "current": 2.0, "power": v*2,
                 "temperature": None} for v in (50,49,48,50)]
    elif eid == "AE-S2-04":
        rows = [{"cpu": 20+i, "ram": 100, "queue_dropped": int(i>=4), "stream_received": i not in {3,4}, "restart_count": int(i>=5)} for i in range(8)]
    elif eid == "AE-S3-01":
        rows = [{"input_id": str(i), "start_ns": str(1_700_000_000_000_000_001+i*100000000),
                 "accepted_ns": str(1_700_000_000_000_000_001+i*100000000+12000000),
                 "start_clock": "fixture_A", "accepted_clock": "fixture_B", "map_valid": i!=2,
                 "map_offset_ns": "10000000", "map_error_ns": "100000"} for i in range(4)]
    elif eid == "AE-S2-03":
        config.update({"sample_rate_hz":128, "window":"boxcar", "nperseg":128, "noverlap":0,
                       "band_hz":[7,9], "detrend":False})
        rows = [{"time_s":i/128,"magnetic_off":2*math.sin(2*math.pi*8*i/128),
                 "magnetic_on":2*math.sin(2*math.pi*8*i/128)+math.sin(2*math.pi*20*i/128),
                 "sample_rate":128,"saturated":False} for i in range(128)]
    elif eid == "AE-S3-04":
        rows = [{"tegrastats_raw":line,"solver_ms":i+1,"same_session_timing":True} for i,line in enumerate([
          "RAM 1/20MB CPU [off,12%@729] cpu@40C GR3D_FREQ 50%@300 VDD_IN 10000mW/9000mW",
          "VDD_IN 12000mW/11000mW gpu@42C cpu@45C RAM 2/20MB CPU [30%@729,off] GR3D_FREQ 90%@[300,600]",
          "CPU [off,20%@729] RAM 2/20MB cpu@44C VDD_IN 14000mW/12000mW"]) ]
    elif eid == "AE-S3-03":
        rows = [{"cycle_id": i, "elapsed_ms": elapsed, "deadline_ms": 50, "status": status, "fallback": status!="ok" or (elapsed or 0)>50}
                for i,(status,elapsed) in enumerate((("ok",10),("ok",60),("timeout",None),("empty",None),("not_scheduled",None)))]
    elif eid == "AE-S4-01":
        rows = [{"check": check, "confirmed": False, "human_signoff": None, "evidence_path": None}
                for check in ("site", "seal", "buoyancy", "recovery", "responsibility")]
    elif eid == "AE-S4-02":
        rows = [{"heading": -math.pi+.1, "target_heading": math.pi-.1, "velocity": 1.0, "depth": 2.1,
                 "target_depth": 2.0, "east": i, "north": .2*i, "frame": "ENU", "reference_kind": "INTERNAL_ESTIMATE"} for i in range(8)]
    elif eid == "AE-S4-04":
        rows = [{"takeover": i>=2, "command": 20 if i<2 else 0, "velocity": max(0,1-(i-2)*.2) if i>=2 else 1,
                 "east": i*.5, "depth": 2+.1*max(i-2,0), "feedback_kind": "SYNTHETIC_MEASURED_MOTION"} for i in range(9)]
    elif eid == "AE-S5-01":
        # Revisit x coordinates on an explicitly identified return leg.
        rows = [{"east": x, "north": north+.2, "segment": segment, "target_east": x, "target_north": north,
                 "state": "TRACK" if i>0 else "SEARCH", "intervention": i==5, "command": 10+i,
                 "frame": "ENU"} for i,(x,north,segment) in enumerate([(0,0,0),(1,0,0),(2,0,0),(3,0,0),(3,1,1),(2,1,1),(1,1,1),(0,1,1)])]
    elif eid == "AE-S5-03":
        rows = [{"quality": q, "state": state, "permission": permission, "confirmation": confirm,
                 "command": 10 if permission else 0} for q,state,permission,confirm in
                [(1,"TRACK",True,True),(.1,"HOLD",False,False),(.9,"HOLD",False,False),(1,"TRACK",True,True)]]
    elif eid == "AE-S5-04":
        rows = [{"attempt_id": str(i), "outcome": outcome, "configuration": "fixture_v1", "interventions": int(i>=2),
                 "error": .1 if outcome=="success" else None}
                for i,outcome in enumerate(("success","success","failure","aborted","invalid"))]
        rows.append(dict(rows[0]))  # Duplicate retained but excluded as independent attempt.
    elif eid == "AE-S6-02":
        config.update({"calibration_id": "fixture_lorentzian_v1", "shape_factor": .5,
                       "shape_model": "thesis_dipole", "altitude_m": 0, "maximum_spatial_gap_m": .11})
        x = [i/10 for i in range(-100,101)]
        if scenario == "one_sided":
            x = [v for v in x if v>=0]
        rows = [{"x": v, "envelope": 10/(1+v*v), "leg": "first" if scenario!="broken_leg" or v<0 else "second",
                 "position_valid": True, "calibration_id": "fixture_lorentzian_v1",
                 "model": "wrong" if scenario=="wrong_model" else "thesis_dipole"} for v in x]
    elif eid == "AE-S6-05":
        rows = [{"relative_z": 3.0, "relative_valid": True, "height": None if i==0 else 1.0,
                 "reference_fresh": i in {1,2}, "same_origin": i!=2, "radius": .1 if i>=2 else None} for i in range(4)]
    else:
        raise ValueError(f"BLOCKED_CODE: stage fixture {eid}")
    for i,row in enumerate(rows):
        row.setdefault("time_s", float(i))
        row["t_ns"] = str(round(row["time_s"]*1e9))
        row["units"] = CONTRACTS[eid]
    return rows, [], config


def analyze(eid, records, config):
    if eid=='AE-S5-01' and config.get('adapter')=='directed_polyline_observation_v1':
        from .route_following import analyze
        return analyze(records,config)
    if eid=='AE-S6-06':
        from .attribution import analyze
        return analyze(records,config)
    if eid=='AE-S6-04':
        from .degradation import analyze
        return analyze(records,config)
    if eid=='AE-S6-03':
        from .inspection_route import analyze
        return analyze(records,config)
    if eid=='AE-S6-01':
        from .magnetic_calibration import analyze
        rows,metrics,_=analyze(records,config)
        return rows,metrics
    if eid=='AE-S5-02':
        from .baseline import analyze
        return analyze(records,config)
    if eid=='AE-S4-03':
        from .external_reference import analyze
        return analyze(records,config)
    if eid=='AE-S3-05':
        from .overhead import analyze
        return analyze(records,config)
    if eid=='AE-S1-02':
        from .actuator_step import analyze
        return analyze(records, config)
    if eid=='AE-S1-04':
        from .health import analyze
        return analyze(records, config)
    rows = [dict(r) for r in records]
    m = {}
    def add(key, value, unit, n=None, reason=None, **kw):
        m[key] = metric(value, unit, len(rows) if n is None else n, reason, **kw)
    if eid == "AE-S0-01":
        add("M01", sum(r["confirmed"] for r in rows), "count", expected=len(rows))
        add("M02", sum(not r["confirmed"] for r in rows), "count")
    elif eid == "AE-S0-02":
        from common.protocol import parse_downlink_packet
        for i,r in enumerate(rows):
            r["interval_ms"] = None if i==0 else (r["arrival_s"]-rows[i-1]["arrival_s"])*1000
            try:
                parsed = parse_downlink_packet(bytes.fromhex(r["packet_hex"]))
                r.update(parse_valid=True, main_motor_rpm=parsed.main_motor_rpm, parse_reason=None)
            except ValueError as exc:
                r.update(parse_valid=False, main_motor_rpm=None, parse_reason=str(exc))
        add("M01", sum(r["parse_valid"] for r in rows)/len(rows), "fraction")
        add("M02", sum(not r["parse_valid"] for r in rows), "count")
        add("M03", None, "fraction", reason="NO_VERIFIED_SENDER_SEQUENCE_OR_COUNT")
    elif eid == "AE-S0-03":
        modes, sources = {}, {}
        for r in rows:
            r["mode_code"] = modes.setdefault(r["mode"], len(modes))
            r["source_code"] = sources.setdefault(r["source"], len(sources))
        add("M01", sum(not r["transition_allowed"] for r in rows), "count", definition="declared fixture transition legality, not inferred production policy")
    elif eid == "AE-S0-04":
        add("M01", sum(r["sample_received"] for r in rows)/len(rows), "fraction")
        add("M02", max(r["queue_dropped"] for r in rows), "count")
    elif eid == "AE-S1-01":
        measured = [r for r in rows if r["feedback_kind"] == "SYNTHETIC_MEASURED_RPM" and r["feedback"] is not None]
        add("M01", sum(r["expected_actuator"]==r["observed_actuator"] for r in measured) if measured else None,
            "count", len(measured), "NO_MEASURED_MAPPING" if not measured else None)
        add("M02", sum(r["command"]*r["feedback"]>0 for r in measured) if measured else None,
            "count", len(measured), "COMMAND_ECHO_IS_NOT_RPM" if not measured else None)
    elif eid == "AE-S1-03":
        start = next((r["time_s"] for r in rows if r["stop_requested"]), None)
        def latency(predicate):
            candidate = next((r["time_s"] for r in rows if start is not None and r["time_s"]>=start and predicate(r)), None)
            return None if candidate is None else (candidate-start)*1000
        add("M01", latency(lambda r: not r["permission"]), "ms", 1)
        add("M02", latency(lambda r: r["command"]==0), "ms", 1)
        add("M03", latency(lambda r: r["feedback_kind"]=="SYNTHETIC_MEASURED_RPM" and r["feedback"]==0),
            "ms", 1, "NO_MEASURED_FEEDBACK" if not any(r["feedback_kind"]=="SYNTHETIC_MEASURED_RPM" for r in rows) else None,
            scope="synthetic RPM decay only, never real actuator stopping")
    elif eid == "AE-S2-01":
        for r in rows:
            expected = sum(a*r["request"] for a in config["mixing_matrix"][int(r["channel"])] )
            if not math.isclose(expected, r["expected"]):
                raise ValueError("fixture allocation configuration mismatch")
            r["residual"] = r["command"]-max(-config["channel_limit"],min(config["channel_limit"],expected))
        add("M01", max(abs(r["residual"]) for r in rows), "normalized")
        add("M02", sum(r["saturated"] for r in rows)/len(rows), "fraction")
        add("M03", None, "N", reason="NO_CALIBRATED_FORCE_MEASUREMENT")
    elif eid == "AE-S2-02":
        if len(set(r["rail"] for r in rows)) != 1:
            raise ValueError("separate rails; no implicit summation of inclusive rails")
        m["M01"] = energy_wh([r["time_s"] for r in rows], [r["power"] for r in rows], maximum_gap_s=config["maximum_gap_s"])
        add("M02", max(r["voltage"] for r in rows)-min(r["voltage"] for r in rows), "V", definition="sampled range, not high-frequency ripple")
        add("M03", None, "degC", reason="TEMPERATURE_SENSOR_ABSENT")
    elif eid == "AE-S2-04":
        add("M01", sum(r["stream_received"] for r in rows)/len(rows), "fraction")
        add("M02", max(r["cpu"] for r in rows), "percent")
        add("M03", max(r["restart_count"] for r in rows), "count")
    elif eid == "AE-S3-01":
        seen = set()
        for r in rows:
            latency = None
            reason = "CLOCK_MAP_UNVERIFIED"
            if r["input_id"] not in seen and r["accepted_ns"] is not None and (r["start_clock"]==r["accepted_clock"] or r["map_valid"]):
                offset = 0 if r["start_clock"]==r["accepted_clock"] else int(r["map_offset_ns"])
                latency = (int(r["accepted_ns"])-offset-int(r["start_ns"]))/1e6
                reason = None
                if latency < 0:
                    reason, latency = "NEGATIVE_LATENCY", None
            seen.add(r["input_id"])
            r.update(latency_ms=latency, association_valid=latency is not None,
                     mapping_uncertainty_ms=int(r["map_error_ns"])/1e6 if r["map_valid"] else None, association_reason=reason)
        valid = [r["latency_ms"] for r in rows if r["association_valid"]]
        add("M01", len(valid)/len(rows), "fraction")
        add("M02", sum(valid)/len(valid) if valid else None, "ms", len(valid), "NO_CLOCK_VALID_ASSOCIATION" if not valid else None)
    elif eid == "AE-S2-03":
        import numpy as np
        from scipy.signal import welch
        fs = config["sample_rate_hz"]
        if any(r["sample_rate"]!=fs or r["saturated"] for r in rows):
            raise ValueError("spectral sample rate changed or saturation present")
        if any(not math.isclose(rows[i]["time_s"]-rows[i-1]["time_s"],1/fs,rel_tol=1e-6,abs_tol=1e-9) for i in range(1,len(rows))):
            raise ValueError("spectral gap or irregular sample clock; no interpolation")
        for field,psd_field,key in (("magnetic_off","psd_off","M01"),("magnetic_on","psd_on","M02")):
            values=np.array([r[field] for r in rows])
            freq,psd=welch(values,fs=fs,window=config["window"],nperseg=config["nperseg"],noverlap=config["noverlap"],detrend=False,scaling="density")
            add(key,float(np.sqrt(np.mean(values**2))),"nT",spectral_unit="nT^2/Hz",window=config["window"],nperseg=config["nperseg"],noverlap=config["noverlap"],bandwidth_hz=fs/2)
            for i,r in enumerate(rows):
                r["frequency"] = float(freq[i]) if i<len(freq) else None
                r[psd_field] = float(psd[i]) if i<len(psd) else None
            add("M03" if key=="M01" else "M04",float(sum(psd)*(freq[1]-freq[0])),"nT^2",len(values),definition="one-sided density integral over observed Nyquist band")
    elif eid == "AE-S3-04":
        from .adapters import parse_tegrastats
        for r in rows:
            parsed = parse_tegrastats(r["tegrastats_raw"])
            r["cpu_temperature"] = parsed["temperatures_c"].get("cpu")
            r["input_power"] = parsed["power_w"].get("VDD_IN",{}).get("instant_w")
            raw_frequency = (parsed.get("gpu") or {}).get("frequency_raw")
            r["gpu_frequency"] = float(raw_frequency) if raw_frequency and raw_frequency.isdecimal() else None
            r["parse_missing"] = parsed["missing"]
        temp=[r["cpu_temperature"] for r in rows if r["cpu_temperature"] is not None]
        add("M01",max(temp) if temp else None,"degC",len(temp),"CPU_LABEL_ABSENT" if not temp else None,scope="CPU-labelled chip sensor, not cabin")
        m["M02"] = energy_wh([r["time_s"] for r in rows],[r["input_power"] for r in rows],maximum_gap_s=2)
        add("M03",max(r["solver_ms"] for r in rows) if all(r["same_session_timing"] for r in rows) else None,"ms",
            reason=None if all(r["same_session_timing"] for r in rows) else "UNASSOCIATED_COMPUTE_CLOCK",
            causal_claim="NONE: correlation does not establish thermal throttling")
    elif eid == "AE-S3-03":
        m["M01"] = deadline_metrics(rows)
        for r in rows:
            r["miss"] = r["status"]!="ok" or r["elapsed_ms"] is None or r["elapsed_ms"]>r["deadline_ms"]
        add("M02", sum(r["fallback"] for r in rows), "count")
    elif eid == "AE-S4-01":
        add("M01", sum(r["confirmed"] and bool(r["human_signoff"]) and bool(r["evidence_path"]) for r in rows), "count")
        add("M02", None, "bool", reason="SOFTWARE_CANNOT_ISSUE_FIELD_RELEASE")
    elif eid == "AE-S4-02":
        if any(r["frame"]!="ENU" for r in rows):
            raise ValueError("unknown coordinate conversion; require verified transform")
        for r in rows:
            r["heading_error"] = wrapped_error_rad(r["heading"], r["target_heading"])
        add("M01", math.sqrt(sum(r["heading_error"]**2 for r in rows)/len(rows)), "rad")
        add("M02", None, "m", reason="INTERNAL_ESTIMATE_IS_NOT_INDEPENDENT_TRUTH")
    elif eid == "AE-S4-04":
        start = next(r["time_s"] for r in rows if r["takeover"])
        after = [r for r in rows if r["time_s"]>=start]
        add("M01", after[-1]["east"]-after[0]["east"], "m", len(after), scope="synthetic inertial motion")
        add("M02", after[-1]["depth"]-after[0]["depth"], "m", len(after))
        add("M03", None, "ms", reason="NO_REAL_INDEPENDENT_MOTION_FEEDBACK")
    elif eid == "AE-S5-01":
        if any(r["frame"]!="ENU" for r in rows):
            raise ValueError("unverified frame")
        for r in rows:
            r["cross_track"] = r["north"]-r["target_north"]
            r["state_code"] = 1 if r["state"]=="TRACK" else 0
        track = [r for r in rows if r["state"]=="TRACK"]
        add("M01", math.sqrt(sum(r["cross_track"]**2 for r in track)/len(track)), "m", len(track),
            reference="declared fixture route segment; not absolute navigation accuracy", weighting="per-sample; all declared Track including correction")
        add("M02", sum(r["intervention"] for r in rows), "count")
        add("M03", None, "bool", reason="NO_TASK_COMPLETION_EVENT")
    elif eid == "AE-S5-03":
        for r in rows:
            r["state_code"] = int(r["state"]=="TRACK")
        add("M01", sum(rows[i]["state"]!=rows[i-1]["state"] for i in range(1,len(rows))), "count")
        add("M02", sum(r["permission"] and not r["confirmation"] for r in rows), "count")
    elif eid == "AE-S5-04":
        seen, unique, signatures = set(), [], {}
        codes = {"success":1,"failure":0,"aborted":-1,"invalid":-2}
        for r in rows:
            signature=tuple(r[k] for k in ('outcome','configuration','interventions','error'))
            if r['attempt_id'] in signatures and signatures[r['attempt_id']]!=signature:
                raise ValueError('duplicate attempt ID has conflicting result/configuration')
            signatures[r['attempt_id']]=signature
            r["outcome_code"] = codes[r["outcome"]]
            r["duplicate_attempt"] = r["attempt_id"] in seen
            if not r["duplicate_attempt"]:
                unique.append(r)
            seen.add(r["attempt_id"])
        add("M01", sum(r["outcome"]=="success" for r in unique)/len(unique), "fraction", len(unique),
            all_outcomes={k:sum(r["outcome"]==k for r in unique) for k in codes}, duplicate_records=len(rows)-len(unique))
        add("M02", len(set(r["configuration"] for r in unique)), "configuration_count")
    elif eid == "AE-S6-02":
        sys.path.insert(0, str(ROOT / "AUV-Master-Mag/src"))
        import numpy as np
        from auv_mag_tracking.v2.fwhm import estimate_fwhm
        from auv_mag_tracking.v2.config import FwhmConfig
        reason = None
        if len(set(r["leg"] for r in rows)) != 1:
            reason = "DISCONTINUOUS_SCAN_LEGS"
        elif any(not r["position_valid"] or r["calibration_id"]!=config["calibration_id"] or r["model"]!=config["shape_model"] for r in rows):
            reason = "POSITION_CALIBRATION_MODEL_UNVERIFIED"
        elif any(rows[i]["x"]-rows[i-1]["x"]>config["maximum_spatial_gap_m"] or rows[i]["x"]<=rows[i-1]["x"] for i in range(1,len(rows))):
            reason = "SPATIAL_GAP_OR_REVERSAL"
        result = None if reason else estimate_fwhm(np.array([r["x"] for r in rows]), np.array([r["envelope"] for r in rows]),
                    FwhmConfig(altitude_m=config["altitude_m"], smoothing_window=1,
                               shape_factor=config["shape_factor"],shape_model=config["shape_model"]), baseline_nt=0, noise_nt=.001)
        if result is not None and not result.valid:
            reason = ",".join(result.reason_codes)
        valid = result is not None and result.valid
        for key,value in (("M01",result.center_x_m if valid else None),("M02",result.width_m if valid else None),
                          ("M03",result.vertical_separation_m if valid else None)):
            add(key,value,"m",reason=reason)
        add("M04", None, "m", reason="NO_SAME_LOCATION_SEABED_REFERENCE")
        for r in rows:
            r.update(center=m["M01"]["value"],width=m["M02"]["value"],relative_z=m["M03"]["value"],
                     half_level=result.half_level_nt if result else None, geometry_reason=reason)
    elif eid == "AE-S6-05":
        for r in rows:
            valid = r["relative_valid"] and r["height"] is not None and r["reference_fresh"] and r["same_origin"]
            r["axis_depth"] = r["relative_z"]-r["height"] if valid else None
            r["cover"] = r["axis_depth"]-r["radius"] if valid and r["radius"] is not None else None
            r["axis_reason"] = None if valid else "REFERENCE_ABSENT_STALE_OR_WRONG_ORIGIN"
            r["cover_reason"] = r["axis_reason"] or ("RADIUS_UNKNOWN" if r["radius"] is None else None)
        add("M01", sum(r["axis_depth"] is not None for r in rows)/len(rows), "fraction")
        add("M02", sum(r["cover"] is not None for r in rows)/len(rows), "fraction")
        add("M03", None, "m", reason="NO_INDEPENDENT_BURIAL_REFERENCE")
    else:
        raise ValueError("BLOCKED_CODE")
    return rows, m
