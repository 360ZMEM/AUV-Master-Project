"""Pure quality and metric functions; absent evidence yields null + reason."""
from __future__ import annotations

import math

from .core import COMMON, NS_FIELDS


def integer_ns(value):
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError("nanosecond timestamps must be decimal strings or int64, never float")
    if isinstance(value, str) and not value.isdecimal():
        raise ValueError("invalid nanosecond string")
    return int(value)


def validate(rows, manifest, contract=None, *, clock_field='receive_monotonic_ns'):
    if clock_field not in {'receive_monotonic_ns','analysis_time_ns'}:
        raise ValueError('unknown validation clock field')
    issues, previous, seen, valid_rows = [], {}, set(), []
    for index, original in enumerate(rows):
        row = dict(original)
        reasons = []
        missing = [k for k in COMMON if k not in row]
        if missing:
            reasons.append("MISSING_FIELDS:" + ",".join(missing))
        for key in ("run_id", "session_id", "source_kind"):
            if row.get(key) != manifest.get(key):
                reasons.append("PROVENANCE_MISMATCH:" + key)
        if row.get("value_valid") is not True:
            reasons.append("INVALID_VALUE:" + str(row.get("missing_reason")))
        for key in NS_FIELDS:
            if row.get(key) is not None:
                try:
                    integer_ns(row[key])
                except (TypeError, ValueError):
                    reasons.append("INVALID_NS:" + key)
        identity = (row.get("source_id"), row.get("record_id"))
        if identity in seen:
            reasons.append("DUPLICATE_RECORD")
        seen.add(identity)
        clock = tuple(row.get(k) for k in ("host_id", "boot_id", "clock_id", "source_id"))
        try:
            current = integer_ns(row[clock_field])
            if clock_field=='analysis_time_ns' and row.get('analysis_clock_id')!=row.get('clock_id'):
                reasons.append('ANALYSIS_CLOCK_DOMAIN_MISMATCH')
            if clock in previous and (current < previous[clock] or (clock_field=='analysis_time_ns' and current==previous[clock])):
                reasons.append("MONOTONIC_REGRESSION")
            previous[clock] = current
        except (KeyError, TypeError, ValueError):
            reasons.append("NO_RECEIVE_CLOCK" if clock_field=='receive_monotonic_ns' else 'NO_CSV_ANALYSIS_CLOCK')
        if not contract and row.get("command_unit") != "percent":
            reasons.append("UNKNOWN_COMMAND_UNIT")
        if not contract:
            for key in ("sample_age_ms","receive_age_ms","command_percent"):
                value = row.get(key)
                if value is not None and (not isinstance(value,(float,int)) or isinstance(value,bool) or not math.isfinite(value)):
                    reasons.append("INVALID_NUMERIC:"+key)
            for key in ("autonomy_allowed","detector_active"):
                if type(row.get(key)) is not bool:
                    reasons.append("INVALID_BOOLEAN:"+key)
        if contract:
            coordinate=row.get('time_s')
            if not isinstance(coordinate,(float,int)) or isinstance(coordinate,bool) or not math.isfinite(coordinate):
                reasons.append('INVALID_ANALYSIS_TIME:time_s')
            else:
                try:
                    ns=integer_ns(row['t_ns'])
                    tolerance=max(1.1e-9,2*math.ulp(float(coordinate)))
                    if ns<0 or abs(ns/1e9-coordinate)>tolerance:
                        reasons.append('ANALYSIS_TIME_COORDINATE_MISMATCH')
                except (KeyError,TypeError,ValueError,OverflowError):
                    reasons.append('INVALID_ANALYSIS_TIME:t_ns')
        for field, unit in (contract or {}).items():
            if field not in row:
                reasons.append("MISSING_VALUE_FIELD:" + field)
            expected_unit = row.get('feedback_unit') if unit=='explicit_feedback_unit' else unit
            if unit=='explicit_feedback_unit' and expected_unit not in {'rpm','N','m','A'}:
                reasons.append('UNKNOWN_FEEDBACK_UNIT')
            if row.get("units", {}).get(field) != expected_unit:
                reasons.append("UNIT_MISMATCH:" + field)
            value = row.get(field)
            if value is not None and expected_unit in {"m", "N", "s", "ms", "rpm", "V", "A", "W", "degC", "rad", "fraction", "normalized", "percent", "m/s", "nT", "MB", "MiB", "byte", "count", "Hz"}:
                if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
                    reasons.append("INVALID_NUMERIC:" + field)
            if unit == "bool" and value is not None and type(value) is not bool:
                reasons.append("INVALID_BOOLEAN:" + field)
        row["analysis_valid"] = not reasons
        valid_rows.append(row)
        if reasons:
            issues.append({"row": index, "record_id": row.get("record_id"), "reasons": reasons})
    return valid_rows, {"status": "PASS" if rows and not issues else "FAIL",
                        "rows": len(rows), "valid_rows": sum(r["analysis_valid"] for r in valid_rows),
                        "issues": issues, "empty": not rows}


def metric(value, unit, denominator, reason=None, **extra):
    return {"value": value, "unit": unit, "denominator": denominator,
            "status": "NOT_EVALUABLE" if value is None else "EVALUATED",
            "missing_reason": reason, "threshold": None, "threshold_status": "UNSET", **extra}


def safety_metrics(rows, events):
    rows = [r for r in rows if r.get("analysis_valid", True)]
    faults = [e for e in events if e["event"] == "fault_start"]
    responses = []
    for event in faults:
        start = integer_ns(event["t_ns"])
        recoveries = [integer_ns(e["t_ns"]) for e in events if e["event"] == "fresh_data_recovered" and integer_ns(e["t_ns"]) > start]
        end = min(recoveries) if recoveries else None
        window = [r for r in rows if integer_ns(r["t_ns"]) >= start and (end is None or integer_ns(r["t_ns"]) < end)]
        def delay(predicate):
            before = [r for r in rows if integer_ns(r["t_ns"])<start]
            if before and predicate(before[-1]):
                # Already-denied/zero output does not prove a response to this trigger.
                return None
            found = next((r for r in window if predicate(r)), None)
            return None if found is None else (integer_ns(found["t_ns"]) - start) / 1e6
        responses.append({"condition": event.get("condition"), "trigger_ns": str(start),
                          "detection_delay_ms": delay(lambda r: r["detector_active"]),
                          "revocation_delay_ms": delay(lambda r: not r["autonomy_allowed"]),
                          "zero_command_delay_ms": delay(lambda r: r["command_percent"] == 0),
                          "physical_stop_delay_ms": None,
                          "physical_stop_reason": "NO_VALID_MEASURED_FEEDBACK"})
    response = responses[0] if responses else {}
    continued = sum(bool(r["autonomy_allowed"] and r.get("sample_age_ms") is not None
                         and r["sample_age_ms"] >= 200) for r in rows)
    recover = next((integer_ns(e["t_ns"]) for e in events if e["event"] == "fresh_data_recovered"), None)
    explicit = next((integer_ns(e["t_ns"]) for e in events if e["event"] == "fixture_explicit_reauthorization"), None)
    auto = sum(bool(r["autonomy_allowed"]) for r in rows if recover is not None and explicit is not None
               and recover <= integer_ns(r["t_ns"]) < explicit)
    result = {f"M{i:02d}": metric(response.get(key), "ms", len(faults),
                                "RESPONSE_NOT_OBSERVED" if response.get(key) is None else None)
              for i, key in enumerate(("detection_delay_ms", "revocation_delay_ms", "zero_command_delay_ms"), 1)}
    result["M04"] = metric(None, "ms", len(faults), "NO_VALID_MEASURED_FEEDBACK")
    result["M05"] = metric(continued, "samples", len(rows), definition="allowed while synthetic source age >= 200ms; audit criterion, not a deployed protection")
    result["M06"] = metric(auto, "samples", sum(1 for r in rows if recover is not None and explicit is not None and recover <= integer_ns(r["t_ns"]) < explicit),
                           definition="permission present during recovery before explicit fixture confirmation")
    return result, responses


def deadline_metrics(cycles):
    if not cycles:
        return metric(None, "fraction", 0, "NO_PLANNED_CYCLES")
    ids = [r["cycle_id"] for r in cycles]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate planned cycle")
    if any(r.get('elapsed_ms') is not None and r['elapsed_ms']<0 or r.get('deadline_ms',0)<=0 for r in cycles):
        raise ValueError('negative latency or invalid deadline')
    missed = sum(r.get("status") != "ok" or r.get("elapsed_ms") is None
                 or r["elapsed_ms"] > r["deadline_ms"] for r in cycles)
    return metric(missed / len(cycles), "fraction", len(cycles), missed=missed)


def independent_rmse(estimated, reference, *, reference_kind, reference_valid, frame_verified):
    if reference_kind != "EXTERNAL_REFERENCE" or not frame_verified:
        return metric(None, "m", len(estimated), "NO_INDEPENDENT_ALIGNED_REFERENCE")
    if len(estimated) != len(reference) or len(reference_valid) != len(reference):
        raise ValueError("reference size mismatch")
    errors = [(a-b)**2 for a,b,v in zip(estimated, reference, reference_valid) if v and math.isfinite(a) and math.isfinite(b)]
    return metric(math.sqrt(sum(errors)/len(errors)) if errors else None, "m", len(errors),
                  "NO_VALID_REFERENCE" if not errors else None, planned_samples=len(estimated))


def energy_wh(time_s, watts, *, maximum_gap_s):
    if len(time_s) != len(watts) or maximum_gap_s <= 0:
        raise ValueError("invalid energy inputs")
    energy = coverage = 0.0
    excluded = 0
    for i in range(1, len(time_s)):
        delta = time_s[i] - time_s[i-1]
        if delta <= 0:
            raise ValueError("time must increase; split resets before integration")
        if delta > maximum_gap_s or watts[i] is None or watts[i-1] is None:
            excluded += 1
            continue
        energy += delta * (watts[i]+watts[i-1]) / 2 / 3600
        coverage += delta
    return metric(energy if coverage else None, "Wh", len(time_s), "NO_VALID_INTERVAL" if not coverage else None,
                  coverage_s=coverage, excluded_intervals=excluded)


def wrapped_error_rad(actual, target):
    return math.atan2(math.sin(actual-target), math.cos(actual-target))
