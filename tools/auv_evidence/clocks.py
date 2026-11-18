"""Explicit affine clock maps, relative arithmetic and reset segmentation."""
from __future__ import annotations
import math

from .metrics import integer_ns


def known_clock_identity(value):
    return isinstance(value,str) and bool(value.strip()) and value.strip().casefold() not in {'unknown','unverified','none','null'}


def segment_pairs(pairs, *, utc_jump_tolerance_ns=1_000_000):
    segments=[]
    for pair in pairs:
        p=dict(pair)
        for k in ("device_ns","reference_ns","reference_monotonic_ns"):
            p[k]=integer_ns(p[k])
        split = not segments
        if segments:
            previous=segments[-1][-1]
            delta_dev=p["device_ns"]-previous["device_ns"]
            delta_ref=p["reference_ns"]-previous["reference_ns"]
            delta_mono=p["reference_monotonic_ns"]-previous["reference_monotonic_ns"]
            split=(p["boot_id"]!=previous["boot_id"] or p["clock_id"]!=previous["clock_id"]
                   or delta_dev<=0 or delta_mono<=0 or abs(delta_ref-delta_mono)>utc_jump_tolerance_ns)
        if split:
            segments.append([])
        segments[-1].append(p)
    return segments


def fit_map(pairs, *, pair_error_bound_ns):
    if len(pairs)<2 or pair_error_bound_ns is None or pair_error_bound_ns<0:
        raise ValueError("clock fit needs >=2 pairs and an explicit measurement error bound")
    if len(segment_pairs(pairs))!=1:
        raise ValueError("clock reset/jump must be segmented before fitting")
    device0,ref0=integer_ns(pairs[0]["device_ns"]),integer_ns(pairs[0]["reference_ns"])
    x=[integer_ns(p["device_ns"])-device0 for p in pairs]
    y=[integer_ns(p["reference_ns"])-ref0 for p in pairs]
    mx,my=sum(x)/len(x),sum(y)/len(y)
    denominator=sum((v-mx)**2 for v in x)
    if denominator<=0:
        raise ValueError("clock fit has no device time span")
    a=sum((u-mx)*(v-my) for u,v in zip(x,y))/denominator
    b=my-a*mx
    if not math.isfinite(a) or a<=0:
        raise ValueError("clock map slope must be positive")
    residuals=[v-(a*u+b) for u,v in zip(x,y)]
    return {"device_origin_ns":str(device0),"reference_origin_ns":str(ref0),
            "slope":a,"relative_intercept_ns":b,"drift_ppm":(a-1)*1e6,
            "residuals_ns":residuals,"residual_max_ns":max(abs(r) for r in residuals),
            "pair_error_bound_ns":pair_error_bound_ns,"observed_interval_ns":[str(min(x)+device0),str(max(x)+device0)],
            "clock_id":pairs[0]["clock_id"],"boot_id":pairs[0]["boot_id"],
            "bound_scope":"observed calibration interval only; no unmodeled clock behavior guarantee"}


def apply_map(stamp_ns, mapping, *, clock_id, boot_id):
    if not all(known_clock_identity(v) for v in (clock_id,boot_id,mapping.get('clock_id'),mapping.get('boot_id'))):
        raise ValueError('known native clock and boot identities required; equal unknown identities do not establish association')
    stamp=integer_ns(stamp_ns)
    lo,hi=map(integer_ns,mapping["observed_interval_ns"])
    if not lo<=stamp<=hi or clock_id!=mapping["clock_id"] or boot_id!=mapping["boot_id"]:
        raise ValueError("map outside calibration interval or wrong clock/boot")
    relative=stamp-integer_ns(mapping["device_origin_ns"])
    mapped=integer_ns(mapping["reference_origin_ns"])+round(mapping["slope"]*relative+mapping["relative_intercept_ns"])
    return {"reference_ns":str(mapped),"error_bound_ns":mapping["pair_error_bound_ns"]+mapping["residual_max_ns"]+.5}
