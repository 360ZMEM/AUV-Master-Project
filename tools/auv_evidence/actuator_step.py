"""File-only step/plateau analysis. An electrical current is never motion or force."""
from __future__ import annotations

from collections import Counter
import math
import statistics

from .metrics import metric

SCENARIOS = ('default', 'no_feedback', 'current_only', 'no_plateau', 'clock_unverified', 'missing_trial')
KINDS = {'MEASURED_RPM': 'rpm', 'MEASURED_FORCE': 'N', 'MEASURED_POSITION': 'm',
         'SYNTHETIC_MEASURED_RPM': 'rpm', 'SYNTHETIC_MEASURED_FORCE': 'N', 'SYNTHETIC_MEASURED_POSITION': 'm'}


def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def declared(value):
    return isinstance(value, str) and bool(value.strip()) and value not in {'UNKNOWN', 'UNVERIFIED', 'NONE', 'NOT_RECORDED'}


def fixture(scenario='default'):
    if scenario not in SCENARIOS:
        raise ValueError('unknown actuator step fixture scenario')
    amplitudes = [0, 2, 4, 6, 10, 20, 40, -2, -4, -6, -10, -20, -40]
    trials = []
    for repeat in (1, 2):
        for amplitude in amplitudes:
            start = len(trials)*8.
            trials.append({'trial_id': f'cmd{amplitude:+d}_r{repeat}', 'repeat_id': f'r{repeat}',
                           'start_s': start, 'step_s': start+1., 'end_s': start+6.,
                           'command_percent': amplitude})
    config = {'planned_trials': trials, 'representative_trial_id': 'cmd+20_r1',
              'baseline_relative_s': [-.5, -.05], 'plateau_relative_s': [4., 5.],
              'maximum_gap_s': .051, 'minimum_plateau_samples': 10, 'minimum_baseline_samples': 5,
              'noise_floor': 1., 'plateau_spread_fraction': .02, 'settling_fraction': .02,
              'settling_dwell_s': .5, 'maximum_mapping_error_s': .01,
              'sample_rate_hz': 20., 'scenario': scenario, 'seed': 42,
              'fixture_model': {'tau_s': .5, 'pure_delay_s': .2, 'deadzone_percent': 5.,
                                'positive_gain': 30., 'negative_gain': 24., 'saturation_rpm': 900.},
              'threshold_source': 'synthetic analysis windows/noise/bands only; no approved field limits',
              'load_medium': 'NUMERIC_FIXTURE_ONLY'}
    rows = []
    for trial in trials:
        if scenario == 'missing_trial' and trial['trial_id'] == 'cmd+20_r2':
            continue  # Keep this attempt in planned_trials and every denominator.
        amplitude = trial['command_percent']
        gain = 30. if amplitude >= 0 else 24.
        steady = math.copysign(min(900., max(0., abs(amplitude)-5.)*gain), amplitude)
        for i in range(121):
            local = i/20.
            t = trial['start_s']+local
            elapsed = local-1.
            command = amplitude if elapsed >= 0 else 0.
            response = steady*(1-math.exp(-max(0., elapsed-.2)/.5))
            if scenario == 'no_plateau' and elapsed > 0 and steady:
                response = steady*elapsed/5.
            current = 0.2+abs(command)*.01
            kind, unit = 'SYNTHETIC_MEASURED_RPM', 'rpm'
            if scenario == 'no_feedback':
                response, kind = None, 'COMMAND_ONLY'
            if scenario == 'current_only':
                response, kind, unit = current, 'CURRENT_ONLY', 'A'
            rows.append({'t_ns': str(round(t*1e9)), 'time_s': t, 'trial_id': trial['trial_id'],
                         'repeat_id': trial['repeat_id'], 'channel': 'fixture_motor_1',
                         'command': command, 'feedback': response, 'feedback_kind': kind, 'feedback_unit': unit,
                         'feedback_independent': scenario not in {'no_feedback', 'current_only'},
                         'command_source_id': 'fixture_command', 'feedback_source_id': 'fixture_independent_numeric_response',
                         'command_clock_id': 'fixture_monotonic', 'feedback_clock_id': 'fixture_monotonic',
                         'mapping_verified': scenario != 'clock_unverified', 'mapping_id': 'fixture_exact_clock',
                         'mapping_error_s': 0., 'calibration_id': 'NUMERIC_FIXTURE_NOT_DEVICE_CALIBRATION',
                         'voltage': 50., 'current': current, 'load_medium': 'NUMERIC_FIXTURE_ONLY'})
    return rows, config


def validate_config(config):
    for key in ('maximum_gap_s', 'minimum_plateau_samples', 'minimum_baseline_samples', 'noise_floor',
                'settling_dwell_s', 'maximum_mapping_error_s'):
        if not finite(config.get(key)) or config[key] <= 0:
            raise ValueError('positive explicit step parameter required: '+key)
    for key in ('plateau_spread_fraction', 'settling_fraction'):
        if not finite(config.get(key)) or not 0 < config[key] < 1:
            raise ValueError('step fraction must be in (0,1): '+key)
    for key in ('minimum_plateau_samples', 'minimum_baseline_samples'):
        if type(config[key]) is not int or config[key] < 2:
            raise ValueError('at least two samples required: '+key)
    for key in ('baseline_relative_s', 'plateau_relative_s'):
        values = config.get(key)
        if not isinstance(values, list) or len(values) != 2 or not all(finite(v) for v in values) or values[0] >= values[1]:
            raise ValueError('explicit ordered interval required: '+key)
    if config['baseline_relative_s'][1] >= 0 or config['plateau_relative_s'][0] <= 0:
        raise ValueError('baseline must precede step and plateau must follow it')
    trials = config.get('planned_trials')
    if not isinstance(trials, list) or not trials:
        raise ValueError('all planned trials, including missing/failed attempts, must be declared')
    if len({t['trial_id'] for t in trials}) != len(trials):
        raise ValueError('duplicate planned trial id')
    for t in trials:
        if (not all(finite(t.get(k)) for k in ('start_s', 'step_s', 'end_s', 'command_percent'))
                or not t['start_s'] < t['step_s'] < t['end_s'] or not t.get('repeat_id')
                or abs(t['command_percent']) > 100):
            raise ValueError('invalid declared trial window/command/repeat')
        if (t['step_s']+config['baseline_relative_s'][0] < t['start_s']-1e-10
                or t['step_s']+config['plateau_relative_s'][1] > t['end_s']+1e-10):
            raise ValueError('analysis windows extend outside declared trial')
    return trials


def feedback_reason(row, config):
    kind = row.get('feedback_kind')
    if kind == 'CURRENT_ONLY':
        return 'CURRENT_IS_NOT_MOTION_OR_FORCE'
    if kind not in KINDS:
        return 'NO_INDEPENDENT_FEEDBACK; kind='+str(kind)
    if row.get('feedback_unit') != KINDS[kind]:
        return 'FEEDBACK_KIND_UNIT_MISMATCH'
    if kind.startswith('SYNTHETIC_') and row.get('source_kind', 'SYNTHETIC') != 'SYNTHETIC':
        return 'SYNTHETIC_FEEDBACK_IN_NONSYNTHETIC_SOURCE'
    if row.get('feedback_independent') is not True or row.get('feedback_source_id') == row.get('command_source_id'):
        return 'FEEDBACK_NOT_INDEPENDENT'
    calibration = row.get('calibration_id')
    if not all(declared(row.get(k)) for k in ('feedback_source_id', 'command_source_id', 'calibration_id')):
        return 'NO_FEEDBACK_SOURCE_OR_CALIBRATION'
    if str(calibration).startswith('NUMERIC_FIXTURE') and row.get('source_kind', 'SYNTHETIC') != 'SYNTHETIC':
        return 'NUMERIC_FIXTURE_IS_NOT_REAL_CALIBRATION'
    if (row.get('mapping_verified') is not True or not declared(row.get('mapping_id'))
            or not declared(row.get('command_clock_id')) or not declared(row.get('feedback_clock_id'))
            or not finite(row.get('mapping_error_s')) or not 0 <= row['mapping_error_s'] <= config['maximum_mapping_error_s']):
        return 'FEEDBACK_CLOCK_MAP_UNVERIFIED'
    if row['command_clock_id'] != row['feedback_clock_id']:
        return 'CROSS_CLOCK_FEEDBACK_NOT_NORMALIZED'
    if row.get('clock_id', row['command_clock_id']) != row['command_clock_id']:
        return 'COMMON_CLOCK_DOMAIN_MISMATCH'
    if not all(declared(row.get(k)) for k in ('channel', 'load_medium')):
        return 'NO_DECLARED_CHANNEL_OR_LOAD_MEDIUM'
    if not finite(row.get('feedback')):
        return 'NO_FINITE_FEEDBACK'
    return None


def trial_summary(rows, trial, config):
    result = {'trial_id': trial['trial_id'], 'repeat_id': trial['repeat_id'],
              'command': trial['command_percent'], 'planned': True, 'recorded_samples': len(rows),
              'baseline': None, 'steady_feedback': None, 'delay10_s': None, 'rise10_90_s': None,
              'settling_s': None, 'reasons': [], 'timing_reason': None, 'unit': None}
    if not rows:
        result['reasons'] = ['MISSING_PLANNED_TRIAL']
        return result
    times = [r['time_s'] for r in rows]
    if any(not finite(t) for t in times):
        result['reasons'].append('TRIAL_TIME_NOT_FINITE')
        return result
    if any(b <= a for a, b in zip(times, times[1:])):
        result['reasons'].append('TRIAL_TIME_NOT_INCREASING')
    if any(b-a > config['maximum_gap_s']+1e-10 for a, b in zip(times, times[1:])):
        result['reasons'].append('GAP_IN_DECLARED_TRIAL')
    if times[0] > trial['start_s']+config['maximum_gap_s'] or times[-1] < trial['end_s']-config['maximum_gap_s']:
        result['reasons'].append('TRUNCATED_DECLARED_WINDOW')
    if any(t < trial['start_s']-1e-10 or t > trial['end_s']+1e-10 for t in times):
        result['reasons'].append('SAMPLE_OUTSIDE_DECLARED_TRIAL')
    if any(r['repeat_id'] != trial['repeat_id'] for r in rows):
        result['reasons'].append('REPEAT_ID_MISMATCH')
    if any(not finite(r.get('command')) or abs(r['command']-(trial['command_percent'] if r['time_s'] >= trial['step_s']-1e-10 else 0)) > 1e-8 for r in rows):
        result['reasons'].append('COMMAND_NOT_DECLARED_STEP')
    reasons = Counter(feedback_reason(r, config) for r in rows)
    result['feedback_reasons'] = {k: v for k, v in reasons.items() if k}
    result['reasons'].extend(result['feedback_reasons'])
    domains = {tuple(r.get(k) for k in ('session_id', 'source_kind', 'host_id', 'boot_id', 'clock_id', 'channel',
                'command_clock_id', 'feedback_clock_id', 'mapping_id', 'feedback_source_id', 'feedback_unit', 'feedback_kind', 'calibration_id', 'load_medium')) for r in rows}
    if len(domains) != 1:
        result['reasons'].append('MIXED_TRIAL_DOMAIN_OR_MEASUREMENT')
    if result['reasons']:
        return result
    result['unit'] = rows[0]['feedback_unit']
    baseline = [r['feedback'] for r in rows if config['baseline_relative_s'][0]-1e-10 <= r['time_s']-trial['step_s'] <= config['baseline_relative_s'][1]+1e-10]
    plateau = [r['feedback'] for r in rows if config['plateau_relative_s'][0]-1e-10 <= r['time_s']-trial['step_s'] <= config['plateau_relative_s'][1]+1e-10]
    result.update(baseline_samples=len(baseline), plateau_samples=len(plateau))
    if len(baseline) < config['minimum_baseline_samples']:
        result['reasons'].append('NO_PREDECLARED_BASELINE')
    if len(plateau) < config['minimum_plateau_samples']:
        result['reasons'].append('NO_PREDECLARED_PLATEAU_WINDOW')
    if result['reasons']:
        return result
    b, final = statistics.mean(baseline), statistics.mean(plateau)
    delta = final-b
    spread_limit = max(config['noise_floor'], abs(delta)*config['plateau_spread_fraction'])
    if max(baseline)-min(baseline) > config['noise_floor']:
        result['reasons'].append('UNSTABLE_BASELINE')
    if max(plateau)-min(plateau) > spread_limit:
        result['reasons'].append('NO_STABLE_PLATEAU')
    if result['reasons']:
        return result
    result.update(baseline=b, steady_feedback=final, delta_feedback=delta, plateau_spread=max(plateau)-min(plateau))
    if not trial['command_percent']:
        result['timing_reason'] = 'NO_COMMAND_STEP'
        return result
    if abs(delta) <= config['noise_floor']:
        result['timing_reason'] = 'RESPONSE_WITHIN_DECLARED_NOISE_FLOOR'
        return result
    post = [r for r in rows if r['time_s'] >= trial['step_s']-1e-10]
    normalized = [(r['feedback']-b)/delta for r in post]
    def crossing(fraction):
        i = next((i for i, y in enumerate(normalized) if y >= fraction), None)
        if i is None:
            return None, None
        hit = post[i]['time_s']-trial['step_s']
        lower = post[i-1]['time_s']-trial['step_s'] if i else 0.
        return hit, [lower, hit]
    t10, bracket10 = crossing(.1)
    t90, bracket90 = crossing(.9)
    result.update(delay10_s=t10, threshold10_bracket_s=bracket10, threshold90_bracket_s=bracket90,
                  rise10_90_s=t90-t10 if t10 is not None and t90 is not None else None,
                  clock_mapping_bound_s=max(r['mapping_error_s'] for r in rows),
                  sampling_max_gap_s=max(b-a for a, b in zip(times, times[1:])))
    band = max(config['noise_floor'], config['settling_fraction']*abs(delta))
    inside = [abs(r['feedback']-final) <= band for r in post]
    settle = next((i for i in range(len(post)) if all(inside[i:])
                   and post[-1]['time_s']-post[i]['time_s'] >= config['settling_dwell_s']-1e-10), None)
    result['settling_s'] = post[settle]['time_s']-trial['step_s'] if settle is not None else None
    result['settling_band'] = band
    if settle is None:
        result['timing_reason'] = 'NO_OBSERVED_SETTLING_WITH_DWELL'
    return result


def summarize(records, config):
    planned = validate_config(config)
    by_id = {t['trial_id']: [] for t in planned}
    for row in records:
        if row.get('trial_id') not in by_id:
            raise ValueError('unregistered trial must not be silently dropped')
        by_id[row['trial_id']].append(row)
    summaries = [trial_summary(by_id[t['trial_id']], t, config) for t in planned]
    eligible = [s for s in summaries if s['steady_feedback'] is not None]
    if len({s['unit'] for s in eligible}) > 1:
        raise ValueError('never aggregate different feedback units')
    if len({tuple(r.get(k) for k in ('session_id', 'source_kind', 'host_id', 'boot_id', 'clock_id',
            'load_medium', 'channel', 'command_source_id', 'feedback_source_id', 'feedback_kind',
            'feedback_unit', 'calibration_id', 'command_clock_id', 'feedback_clock_id', 'mapping_id')) for r in records}) > 1:
        raise ValueError('never aggregate different measurement/clock domains, channels or load media')
    def mean_metric(field):
        valid = [s[field] for s in summaries if s[field] is not None]
        return metric(statistics.mean(valid) if valid else None, 's', len(valid),
                      None if valid else 'NO_ELIGIBLE_OBSERVED_RESPONSE', planned_trials=len(planned),
                      per_trial='trial_results.json; sampled threshold brackets, mapping bounds and missing attempts retained')
    coverage = sum(finite(r.get('command')) for r in records)
    metrics = {'M01': metric(coverage/len(records) if records else None, 'fraction', len(records),
                            None if records else 'NO_COMMAND_RECORDS'),
               'M02': mean_metric('delay10_s'), 'M03': mean_metric('rise10_90_s'), 'M04': mean_metric('settling_s')}
    def onset(direction):
        levels = {}
        for s in summaries:
            if s['command']*direction > 0:
                levels.setdefault(abs(s['command']), []).append(s)
        responding = [a for a, trials in levels.items() if all(s['steady_feedback'] is not None and abs(s['delta_feedback']) > config['noise_floor'] for s in trials)]
        if not responding:
            return metric(None, 'percent', len(levels), 'NO_BRACKETED_RESPONSE_ONSET', planned_trials=len(planned))
        upper = min(responding)
        quiet = [a for a, trials in levels.items() if a < upper and all(s['steady_feedback'] is not None and abs(s['delta_feedback']) <= config['noise_floor'] for s in trials)]
        if not quiet:
            return metric(None, 'percent', len(levels), 'NO_QUIET_LOWER_BRACKET', sampled_response_upper_percent=upper)
        lower = max(quiet)
        return metric(upper, 'percent', len(levels), lower_exclusive_percent=lower, upper_inclusive_percent=upper,
                      definition='sampled onset bracket only; not an exact deadzone calibration', planned_trials=len(planned))
    metrics['M05'], metrics['M06'] = onset(1), onset(-1)
    pairs, excluded_pairs = [], []
    for amplitude in sorted({abs(s['command']) for s in summaries if s['command']}):
        paired = [s for s in summaries if abs(s['command']) == amplitude]
        if any(s['steady_feedback'] is None for s in paired):
            excluded_pairs.append({'amplitude_percent': amplitude, 'reason': 'INELIGIBLE_OR_MISSING_PLANNED_TRIAL'})
            continue
        positive = [abs(s['delta_feedback']) for s in paired if s['command'] == amplitude]
        negative = [abs(s['delta_feedback']) for s in paired if s['command'] == -amplitude]
        if positive and negative and min(statistics.mean(positive), statistics.mean(negative)) > config['noise_floor']:
            a, b = statistics.mean(positive), statistics.mean(negative)
            pairs.append({'amplitude_percent': amplitude, 'positive_mean': a, 'negative_mean': b,
                          'positive_trials': len(positive), 'negative_trials': len(negative),
                          'relative_asymmetry': (a-b)/((a+b)/2)})
    metrics['M07'] = metric(statistics.mean(p['relative_asymmetry'] for p in pairs) if pairs else None,
                            'fraction', len(pairs), None if pairs else 'NO_MATCHED_BIDIRECTIONAL_PLATEAUS',
                            pairs=pairs, excluded_pairs=excluded_pairs,
                            definition='all planned replicas eligible on both signs; equal-weight amplitude pairs, positive-minus-negative over their mean')
    metrics['M08'] = metric(len(eligible)/len(planned), 'fraction', len(planned), eligible_trials=len(eligible),
                            definition='eligible stable independent-feedback trials / ALL declared trials')
    return summaries, metrics


def analyze(records, config):
    summaries, metrics = summarize(records, config)
    by_id = {s['trial_id']: s for s in summaries}
    plans = {t['trial_id']: t for t in config['planned_trials']}
    rows = []
    for original in records:
        row = dict(original)
        s = by_id[row['trial_id']]
        row.update(trial_elapsed_s=row['time_s']-plans[row['trial_id']]['step_s'] if finite(row.get('time_s')) else None,
                   feedback_for_analysis=None if not finite(row.get('time_s')) or feedback_reason(row, config) else row['feedback'],
                   steady_feedback=s['steady_feedback'], trial_analysis_reasons=s['reasons'],
                   timing_reason=s['timing_reason'])
        rows.append(row)
    return rows, metrics


def render(rows, config, figure, caption):
    import matplotlib.pyplot as plt
    summaries, metrics = summarize(rows, config)
    def number(value):
        return 'NOT_EVALUABLE' if value is None else f'{value:.3f}'
    def bracket(m):
        return 'NOT_EVALUABLE' if m['value'] is None else f"({m['lower_exclusive_percent']:g}, {m['value']:g}]%"
    if figure.endswith('F01'):
        selected = [r for r in rows if r['trial_id'] == config['representative_trial_id']]
        if not selected:
            raise ValueError('BLOCKED_DATA: declared representative trial was not recorded')
        summary = next(s for s in summaries if s['trial_id'] == config['representative_trial_id'])
        fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True, constrained_layout=True)
        x = [r['trial_elapsed_s'] for r in selected]
        axes[0].step(x, [r['command'] for r in selected], where='post', label='Command')
        axes[0].set_ylabel('Recorded command (%)')
        y = [r['feedback_for_analysis'] for r in selected]
        if any(v is not None for v in y):
            axes[1].plot(x, [float('nan') if v is None else v for v in y], label='Recorded independent feedback')
            axes[1].set_ylabel('Feedback ('+selected[0]['feedback_unit']+')')
        else:
            axes[1].text(.5, .5, 'NOT_EVALUABLE: independent feedback absent or unverified', ha='center', transform=axes[1].transAxes)
            axes[1].set_ylabel('Independent feedback')
        for ax in axes:
            ax.axvline(0, color='black', ls=':', label='Declared step')
            ax.axvspan(*config['baseline_relative_s'], color='C2', alpha=.12, label='Baseline window')
            ax.axvspan(*config['plateau_relative_s'], color='C1', alpha=.12, label='Plateau window')
            ax.grid(alpha=.25)
        axes[0].legend(loc='upper left',ncol=2,fontsize=8)
        axes[-1].set_xlabel('Time since declared command step (s)')
        axes[1].text(.02, .95, f"Trial {summary['trial_id']}; t10={number(summary['delay10_s'])} s; rise10-90={number(summary['rise10_90_s'])} s\nsettling={number(summary['settling_s'])} s; "+('; '.join(summary['reasons']) or summary['timing_reason'] or 'observed within declared window'),
                     transform=axes[1].transAxes, va='top', fontsize=9, wrap=True,
                     bbox={'facecolor':'white','edgecolor':'none','alpha':.9})
        details = {'selection': config['representative_trial_id'], 'selected_rows': len(selected),
                   'analysis_time_window_ns': [selected[0]['t_ns'], selected[-1]['t_ns']], 'display_window_s': [x[0], x[-1]],
                   'exclusion': 'representative declared trial only; all trials and failures retained in trial_results.json'}
    else:
        fig, ax = plt.subplots(figsize=(10, 5), constrained_layout=True)
        valid = [s for s in summaries if s['steady_feedback'] is not None]
        for i, repeat in enumerate(sorted({s['repeat_id'] for s in valid})):
            subset = [s for s in valid if s['repeat_id'] == repeat]
            ax.scatter([s['command'] for s in subset], [s['steady_feedback'] for s in subset],
                       marker=('o', 'x', '+', 's')[i % 4], label=repeat, alpha=.7)
        if valid:
            ax.set_ylabel('Observed stable feedback ('+valid[0]['unit']+')')
            ax.legend(title='Declared replica IDs',loc='lower right')
        else:
            ax.text(.5, .5, 'NOT_EVALUABLE: no eligible stable independent-feedback trial', ha='center', transform=ax.transAxes)
            ax.set_ylabel('Independent feedback')
        ax.set_xlabel('Declared command amplitude (%)')
        ax.grid(alpha=.25)
        ax.text(.02, .97, f"Eligible {len(valid)}/{len(summaries)} declared trials; replicas are not physical independent trials\nSampled |command| onset: positive {bracket(metrics['M05'])}; negative {bracket(metrics['M06'])}",
                va='top', transform=ax.transAxes, fontsize=9,bbox={'facecolor':'white','edgecolor':'none','alpha':.9})
        details = {'selection': 'one plateau per declared trial; missing/invalid trials retained in denominator',
                   'selected_trials': len(valid), 'planned_trials': len(summaries), 'exclusion': 'ineligible plateaus not drawn; no imputed zeros or confidence intervals'}
    fig.suptitle(figure+'\n'+caption)
    return fig, details
