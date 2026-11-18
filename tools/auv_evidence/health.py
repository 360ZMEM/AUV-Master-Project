"""Single-actuator electrical/thermal observations, not a safety release."""
from __future__ import annotations

import math

from .metrics import energy_wh, metric
from .units import convert

SCENARIOS = ('default', 'missing_temperature', 'reverse_current', 'sparse_sampling',
             'unknown_current_sign', 'missing_baseline')


def normalize_sample(sample):
    """Convert explicitly named native units, retaining every native value/unit."""
    result = dict(sample)
    reasons = dict(sample.get('field_missing_reasons', {}))
    for name, target, allowed in (('voltage', 'V', {'V','mV'}), ('current','A',{'A','mA'}),
                                 ('temperature','degC',{'degC','mC'})):
        value, unit = sample[f'{name}_native'], sample[f'{name}_native_unit']
        if unit not in allowed:
            raise ValueError(f'unknown {name} native unit: {unit}')
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int,float)) or not math.isfinite(value)):
            raise ValueError(f'invalid native {name}')
        result[name] = None if value is None else convert(value, unit, target)
        if value is None:
            reasons[name] = reasons.get(name) or 'MEASUREMENT_NOT_AVAILABLE'
    result['field_missing_reasons'] = reasons
    result['normalization_basis'] = 'explicit native unit -> SI; tools/auv_evidence/units.py; no inferred sensor/API'
    return result


def fixture(scenario):
    if scenario not in SCENARIOS:
        raise ValueError(f'unknown AE-S1-04 scenario: {scenario}')
    times = [0.,1.,10.,11.] if scenario=='sparse_sampling' else [0.,1.,2.,3.]
    rows = []
    for i, (t, mv, ma, mc) in enumerate(zip(times, [50000,49000,48000,50000], [2000]*4, [20000,20000,21000,23000])):
        if scenario=='reverse_current' and i>=2:
            ma = -ma
        if scenario=='missing_temperature' or (scenario=='missing_baseline' and i<2):
            mc = None
        rows.append(normalize_sample({'time_s':t, 'voltage_native':mv, 'voltage_native_unit':'mV',
            'current_native':ma, 'current_native_unit':'mA', 'temperature_native':mc, 'temperature_native_unit':'mC',
            'rail':'fixture_actuator_input', 'electrical_point':'fixture_branch_input',
            'temperature_point':'fixture_case_surface', 'load_active':i>=2,
            'current_sign_convention':'UNKNOWN' if scenario=='unknown_current_sign' else 'POSITIVE_DRAW'}))
    config = {'maximum_gap_s':2., 'temperature_baseline_interval_s':[0.,1.],
              'analysis_window_s':[times[0],times[-1]],
              'rail':'fixture_actuator_input', 'electrical_point':'fixture_branch_input',
              'temperature_point':'fixture_case_surface',
              'voltage_min_V':None, 'temperature_max_degC':None,
              'threshold_source':'UNSET; descriptive fixture values only',
              'sample_bandwidth_note':'Four low-rate fixture samples; no ripple or winding-temperature claim'}
    return rows, config


def analyze(records, config):
    if not records:
        raise ValueError('empty health data')
    rows = [dict(r) for r in records]
    domains = {tuple(r.get(k) for k in ('session_id','source_id','host_id','boot_id','clock_id')) for r in rows}
    if len(domains)!=1:
        raise ValueError('separate health clock/session/source domains before integration')
    for field in ('rail','electrical_point','temperature_point'):
        if not config.get(field) or any(r[field]!=config[field] for r in rows):
            raise ValueError(f'separate/verify measurement points; mixed {field}')
    window = config['analysis_window_s']
    if any(isinstance(t,bool) or not isinstance(t,(int,float)) or not math.isfinite(t) for t in window):
        raise ValueError('invalid health window time')
    if any(isinstance(r['time_s'],bool) or not isinstance(r['time_s'],(int,float)) or not math.isfinite(r['time_s']) for r in rows):
        raise ValueError('invalid health sample time')
    if isinstance(config['maximum_gap_s'],bool) or not math.isfinite(config['maximum_gap_s']) or config['maximum_gap_s']<=0:
        raise ValueError('maximum health integration gap must be finite and positive')
    if len(window)!=2 or window[1]<=window[0] or any(not window[0]<=r['time_s']<=window[1] for r in rows):
        raise ValueError('invalid/predeclared health time window')
    times = [r['time_s'] for r in rows]
    if any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError('health time must increase; split resets')
    sign = {r['current_sign_convention'] for r in rows}
    if len(sign)!=1 or not sign <= {'POSITIVE_DRAW','POSITIVE_CHARGE','UNKNOWN'}:
        raise ValueError('current direction convention must be consistent and explicit')
    convention = next(iter(sign))
    for row in rows:
        canonical = normalize_sample(row)
        for name in ('voltage','current','temperature'):
            value = row[name]
            if value is not None and (isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value)):
                raise ValueError(f'invalid canonical {name}')
            if (value is None)!=(canonical[name] is None) or (value is not None and not math.isclose(value,canonical[name],rel_tol=1e-12,abs_tol=1e-12)):
                raise ValueError(f'canonical/native {name} unit conversion disagrees')
        if row['voltage'] is not None and row['voltage']<0:
            raise ValueError('negative supply voltage needs a separately verified measurement contract')
        row['power'] = (row['voltage']*row['current']*(1 if convention=='POSITIVE_DRAW' else -1)
                        if convention!='UNKNOWN' and row['voltage'] is not None and row['current'] is not None else None)
        if row['power'] is None:
            row['field_missing_reasons'] = {**row.get('field_missing_reasons',{}),
                'power':'CURRENT_SIGN_UNVERIFIED' if convention=='UNKNOWN' else 'VOLTAGE_OR_CURRENT_MISSING'}
    voltage = [r['voltage'] for r in rows if r['voltage'] is not None]
    current = [r['current'] for r in rows if r['current'] is not None]
    temperature = [r['temperature'] for r in rows if r['temperature'] is not None]
    baseline_window = config['temperature_baseline_interval_s']
    if (len(baseline_window)!=2 or any(isinstance(t,bool) or not isinstance(t,(int,float)) or not math.isfinite(t) for t in baseline_window)
            or not window[0]<=baseline_window[0]<=baseline_window[1]<=window[1]):
        raise ValueError('invalid temperature baseline window')
    baseline = [r['temperature'] for r in rows if baseline_window[0]<=r['time_s']<=baseline_window[1]
                and r['temperature'] is not None and not r['load_active']]
    baseline_mean = sum(baseline)/len(baseline) if baseline else None
    for row in rows:
        row['temperature_rise'] = row['temperature']-baseline_mean if baseline_mean is not None and row['temperature'] is not None else None
    energy = energy_wh(times, [r['power'] for r in rows], maximum_gap_s=config['maximum_gap_s'])
    if convention=='UNKNOWN':
        energy['missing_reason'] = 'CURRENT_SIGN_UNVERIFIED'
    energy.update({'definition':'signed trapezoid V*I in positive-draw convention, same rail only; no bridging long/missing intervals',
                   'current_sign_convention':convention, 'measured_window_s':window,
                   'time_axis':'same-source local relative seconds; not cross-host subtraction'})
    missing_temp = 'NO_VALID_TEMPERATURE_DATA' if not temperature else None
    temperature_missing = {}
    for row in rows:
        if row['temperature'] is None:
            reason = row.get('field_missing_reasons',{}).get('temperature') or 'MEASUREMENT_NOT_AVAILABLE'
            temperature_missing[reason] = temperature_missing.get(reason,0)+1
    m = {'M01':metric(sum(voltage)/len(voltage) if voltage else None,'V',len(voltage),
                       'NO_VOLTAGE' if not voltage else None, weighting='per valid sample, not time weighted'),
         'M02':metric(max(map(abs,current)) if current else None,'A',len(current),
                       'NO_CURRENT' if not current else None, definition='peak observed current magnitude; signed raw/SI values retained'),
         'M03':energy,
         'M04':metric(max(temperature) if temperature else None,'degC',len(temperature),missing_temp,
                       field_missing_reason_counts=temperature_missing),
         'M05':metric(max(temperature)-baseline_mean if temperature and baseline_mean is not None else None,
                       'degC',len(temperature),missing_temp or ('NO_VALID_PRELOAD_BASELINE' if baseline_mean is None else None),
                       baseline_samples=len(baseline), baseline_mean_degC=baseline_mean,
                       baseline_interval_s=baseline_window, definition='max observed case-sensor temperature minus predeclared unloaded baseline mean'),
         'M06':metric(energy['coverage_s']/(window[1]-window[0]),'fraction',window[1]-window[0],
                       covered_seconds=energy['coverage_s'], excluded_intervals=energy['excluded_intervals'],
                       definition='valid V/I integration seconds / entire predeclared window seconds'),
         'M07':metric(None,'assessment',len(rows),'NO_REVIEWED_FIELD_THRESHOLDS_OR_INDEPENDENT_ACCEPTANCE')}
    for value in m.values():
        value['measurement_scope'] = {k:config[k] for k in ('rail','electrical_point','temperature_point')}
    return rows, m
