"""Condition-matched offline comparisons and repository capability evidence.

No controller is invented here. Numeric fixtures test the analysis; an optional
bounded rollout reuses existing tangent/LOS guidance and the same offline plant.
System capability evidence is kept separate from performance and firmware facts.
"""
from __future__ import annotations

import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import statistics

from . import core
from .metrics import integer_ns, metric, wrapped_error_rad

SCENARIOS=('default','config_mismatch','manual_baseline','missing_failed_run',
           'unsafe_baseline','intervened_run','duplicate_copy','conflicting_duplicate')
FIELDS={
    'attempt_id':'text','pair_id':'text','arm':'enum','canonical_attempt_id':'text',
    'cycle_id':'count','cycle_elapsed_s':'s','profile_sha256':'sha256',
    'route_sample_distance_m':'m','heading_command_rad':'rad',
    'solve_start_ns':'ns_string','solve_end_ns':'ns_string','solve_clock_id':'text',
    'solve_clock_verified':'bool','latency_kind':'enum','attempt_outcome':'enum',
    'intervention_count':'count','state_x':'m','state_y':'m','state_heading':'rad',
    'state_speed':'m/s','thrust_command':'model_input',
}
MATCH_KEYS=('low_level_kind','low_level_sha256','plant_parameters','route_sha256','environment_sha256',
            'initial_state_sha256','target_speed_mps','speed_authority','period_s','cycles',
            'safety_profile_sha256','input_realization_sha256','outcome_scope','measurement_host_id',
            'error_definition','latency_scope','evaluation_window_s')
CAPABILITY_SOURCES=(
    ('protocol_modes','common/enums.py','ControlModeByte',('REMOTE_CONTROL','JETSON_PROTOCOL'),
     'Declared protocol mode enum; device behavior remains unverified','protocol definition'),
    ('command_ownership','brain_linux/src/auv_bridge/auv_bridge/arbiter.py','CommandArbiter',
     ('update_pc_raw_command','update_mpc_command','force_remote','decide'),
     'Software arbitration and explicit ownership branches','new bridge software'),
    ('autonomy_guard','brain_linux/src/auv_bridge/auv_bridge/autonomy_guard.py',None,(),
     'Software guard source; target integration/source freshness still has gaps','new bridge software'),
    ('mission_publication','brain_linux/src/auv_control/auv_decision_ros/cable_mission_autostart_node.py',
     'CableMissionAutostartNode',('_on_timer',),
     'Launch-gated mission publisher; it does not own mission state','new ROS mission publisher'),
)


def finite(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def digest_value(v):
    return isinstance(v,str) and len(v)==64 and all(c in '0123456789abcdef' for c in v)


def fixture(scenario='default'):
    if scenario not in SCENARIOS:raise ValueError('unknown baseline scenario')
    config={'scenario':scenario,'seed':42,'planned_pairs':[],'attempt_profiles':{},
            'representative_pair_id':'p0','threshold_source':'fixture-only; field acceptance UNSET'}
    rows=[]
    for i in range(3):
        pair=f'p{i}';plans={'pair_id':pair}
        for arm in ('baseline','candidate'):
            aid=f'{pair}_{arm}';plans[arm+'_attempt_id']=aid
            profile={'canonical_attempt_id':aid,'mode':'AUTONOMOUS','method_id':arm+'_numeric_fixture',
                'low_level_kind':'NUMERIC_FIXTURE','low_level_sha256':fingerprint('fixture_low_level'),
                'plant_parameters':{'model':'NUMERIC_ONLY','gain':1.},'route_sha256':fingerprint('fixture_route'),
                'environment_sha256':fingerprint('fixture_environment'),'initial_state_sha256':fingerprint(i),
                'target_speed_mps':1.,'speed_authority':'FIXED_THRUST','period_s':1.,'cycles':4,
                'evaluation_window_s':[0.,3.],'safety_profile_enabled':True,'safety_profile_verified':True,
                'safety_profile_sha256':fingerprint('fixture_safety'),'input_realization_sha256':fingerprint(['input',i]),
                'outcome_scope':'FIXED_OFFLINE_WINDOW_COMPLETION','measurement_host_id':'fixture_host',
                'error_definition':'DECLARED_SAMPLED_ROUTE_DISTANCE_NOT_ABSOLUTE_NAVIGATION',
                'latency_scope':'SYNTHETIC_COMMAND_KERNEL_ONLY'}
            config['attempt_profiles'][aid]=profile
            for cycle in range(4):
                heading=([0,.1,0,.1] if arm=='baseline' else [0,.05,0,.05] if i<2 else [0,.2,0,.2])[cycle]
                start=1_700_000_000_000_000_001+(i*20+(0 if arm=='baseline' else 5)+cycle)*1_000_000_000
                rows.append({'attempt_id':aid,'pair_id':pair,'arm':arm,'canonical_attempt_id':aid,
                    'cycle_id':cycle,'cycle_elapsed_s':float(cycle),'profile_sha256':fingerprint(profile),
                    'route_sample_distance_m':1. if arm=='baseline' else .5 if i<2 else 2.,
                    'heading_command_rad':heading,'solve_start_ns':str(start),
                    'solve_end_ns':str(start+(2 if arm=='baseline' else 3 if i<2 else 5)*1_000_000),
                    'solve_clock_id':'fixture_kernel_clock','solve_clock_verified':True,
                    'latency_kind':'SYNTHETIC_FIXTURE','attempt_outcome':'failure' if i==2 and arm=='candidate' else 'success',
                    'intervention_count':0,'state_x':float(cycle),'state_y':0.,'state_heading':0.,
                    'state_speed':1.,'thrust_command':12.})
        config['planned_pairs'].append(plans)
    if scenario=='config_mismatch':config['attempt_profiles']['p1_candidate']['plant_parameters']['gain']=2.
    if scenario=='manual_baseline':
        for p in config['attempt_profiles'].values():
            if p['method_id'].startswith('baseline'):p['mode']='MANUAL'
    if scenario=='unsafe_baseline':
        for p in config['attempt_profiles'].values():
            if p['method_id'].startswith('baseline'):p['safety_profile_enabled']=False
    if scenario=='missing_failed_run':rows=[r for r in rows if r['attempt_id']!='p2_candidate']
    if scenario=='intervened_run':
        for r in rows:
            if r['attempt_id']=='p1_candidate':r['intervention_count']=1
    for r in rows:r['profile_sha256']=fingerprint(config['attempt_profiles'][r['attempt_id']])
    if scenario in {'duplicate_copy','conflicting_duplicate'}:
        copies=[dict(r) for r in rows if r['attempt_id']=='p0_baseline']
        if scenario=='conflicting_duplicate':copies[0]['route_sample_distance_m']=99.
        rows+=copies
    for i,r in enumerate(rows):r.update(time_s=i*.01,t_ns=str(i*10_000_000))
    return rows,config


def validate_config(c):
    pairs=c.get('planned_pairs');profiles=c.get('attempt_profiles')
    if not isinstance(pairs,list) or not pairs or not isinstance(profiles,dict):raise ValueError('frozen full pair/attempt plan required')
    ids=[]
    if len({p['pair_id'] for p in pairs})!=len(pairs):raise ValueError('duplicate planned pair')
    for p in pairs:
        if not isinstance(p.get('pair_id'),str) or not p['pair_id']:raise ValueError('explicit pair identity required')
        ids.extend(p[a+'_attempt_id'] for a in ('baseline','candidate'))
    if len(ids)!=len(set(ids)) or set(ids)!=set(profiles):raise ValueError('exactly one unique planned attempt per pair/arm')
    canonical=[]
    for aid,p in profiles.items():
        if not all(k in p for k in MATCH_KEYS):raise ValueError('missing comparison condition: '+aid)
        if not isinstance(p.get('canonical_attempt_id'),str) or not p['canonical_attempt_id']:raise ValueError('canonical attempt required')
        canonical.append(p['canonical_attempt_id'])
        if not finite(p['period_s']) or p['period_s']<=0 or type(p['cycles']) is not int or p['cycles']<2:
            raise ValueError('positive period and at least two declared cycles required')
        if (not isinstance(p['evaluation_window_s'],list) or len(p['evaluation_window_s'])!=2
                or p['evaluation_window_s']!=[0.,(p['cycles']-1)*p['period_s']]):
            raise ValueError('full declared sample window required')
        for key in ('low_level_sha256','route_sha256','environment_sha256','initial_state_sha256',
                    'safety_profile_sha256','input_realization_sha256'):
            if not digest_value(p[key]):raise ValueError('explicit condition digest required: '+key)
        if not finite(p['target_speed_mps']) or p['target_speed_mps']<=0:raise ValueError('positive declared target speed required')
    if len(canonical)!=len(set(canonical)):raise ValueError('same canonical attempt cannot inflate planned independent attempts')
    if c.get('representative_pair_id') not in {p['pair_id'] for p in pairs}:raise ValueError('representative pair must be fixed before analysis')
    return pairs,profiles


def condition_reasons(b,c):
    reasons=[]
    for key in MATCH_KEYS:
        if b[key]!=c[key]:reasons.append('MISMATCH:'+key)
    for arm,p in (('baseline',b),('candidate',c)):
        if p.get('mode')!='AUTONOMOUS':reasons.append('NOT_AUTONOMOUS:'+arm)
        if p.get('safety_profile_enabled') is not True or p.get('safety_profile_verified') is not True:
            reasons.append('SAFETY_PROFILE_UNVERIFIED_OR_DISABLED:'+arm)
        if p.get('low_level_kind') not in {'NUMERIC_FIXTURE','OFFLINE_KINEMATIC_PLANT','VERIFIED_HARDWARE_FIRMWARE'}:
            reasons.append('LOW_LEVEL_IDENTITY_UNVERIFIED:'+arm)
    return reasons


def summarize(records,config):
    plans,profiles=validate_config(config)
    by_id={aid:{} for aid in profiles};duplicates=Counter();domains={aid:set() for aid in profiles}
    ownership={p[a+'_attempt_id']:(p['pair_id'],a) for p in plans for a in ('baseline','candidate')}
    if len({r.get('source_kind','SYNTHETIC') for r in records})>1:raise ValueError('never aggregate different source grades')
    for r in records:
        aid=r.get('attempt_id')
        if aid not in profiles:raise ValueError('unplanned attempt must not be silently dropped')
        profile=profiles[aid]
        if (r.get('pair_id'),r.get('arm'))!=ownership[aid] or r.get('canonical_attempt_id')!=profile['canonical_attempt_id']:
            raise ValueError('attempt/pair/arm/canonical identity mismatch')
        if r.get('profile_sha256')!=fingerprint(profile):raise ValueError('record profile differs from frozen plan')
        if r.get('host_id',profile['measurement_host_id'])!=profile['measurement_host_id']:
            raise ValueError('recording host differs from matched measurement profile')
        if r.get('source_kind','SYNTHETIC')=='REAL' and profile['low_level_kind']!='VERIFIED_HARDWARE_FIRMWARE':
            raise ValueError('offline plant cannot substitute for real firmware')
        cycle=r.get('cycle_id')
        if type(cycle) is not int or not 0<=cycle<profile['cycles']:raise ValueError('unplanned cycle')
        if not finite(r.get('cycle_elapsed_s')) or abs(r['cycle_elapsed_s']-cycle*profile['period_s'])>1e-9:
            raise ValueError('cycle differs from declared local time grid')
        domains[aid].add(tuple(r.get(k) for k in ('session_id','source_kind','host_id','boot_id','clock_id','solve_clock_id')))
        values={k:r.get(k) for k in FIELDS}
        if cycle in by_id[aid]:
            if values!={k:by_id[aid][cycle].get(k) for k in FIELDS}:raise ValueError('conflicting duplicate source cycle')
            duplicates[aid]+=1;continue
        by_id[aid][cycle]=r
    attempts=[]
    for aid,p in profiles.items():
        if len(domains[aid])>1:raise ValueError('mixed clock/source domains within attempt')
        rows=[by_id[aid][i] for i in sorted(by_id[aid])]
        s={'attempt_id':aid,'canonical_attempt_id':p['canonical_attempt_id'],'recorded_cycles':len(rows),
           'planned_cycles':p['cycles'],'duplicate_copies':duplicates[aid],'outcome':'not_recorded',
           'interventions':None,'unassisted_documented_success':False,'performance_eligible':False,
           'error_eligible':False,'control_eligible':False,'latency_eligible':False,
           'error_rmse_m':None,'command_rate_rms_radps':None,'mean_kernel_ms':None,'reasons':[]}
        if not rows:s['reasons'].append('MISSING_PLANNED_ATTEMPT')
        else:
            outcomes={r.get('attempt_outcome') for r in rows};interventions={r.get('intervention_count') for r in rows}
            if len(outcomes)!=1 or not outcomes<={'success','failure','aborted','invalid'}:raise ValueError('one declared terminal outcome per attempt required')
            if len(interventions)!=1 or any(type(v) is not int or v<0 for v in interventions):raise ValueError('one nonnegative intervention count required')
            s.update(outcome=next(iter(outcomes)),interventions=next(iter(interventions)))
            s['unassisted_documented_success']=s['outcome']=='success' and s['interventions']==0 and len(rows)==p['cycles']
            if len(rows)!=p['cycles']:s['reasons'].append('INCOMPLETE_DECLARED_WINDOW')
            if s['interventions']:s['reasons'].append('HUMAN_INTERVENTION')
            if s['outcome']=='invalid':s['reasons'].append('INVALID_ATTEMPT')
            base_ok=not s['reasons']
            error_ok=all(finite(r.get('route_sample_distance_m')) and r['route_sample_distance_m']>=0 for r in rows)
            control_ok=all(finite(r.get('heading_command_rad')) for r in rows)
            if not error_ok:s['reasons'].append('MISSING_ERROR')
            if not control_ok:s['reasons'].append('MISSING_CONTROL')
            latency=[];latency_ok=True;previous_end=None
            for r in rows:
                try:
                    start,end=integer_ns(r['solve_start_ns']),integer_ns(r['solve_end_ns'])
                    if start<0 or end<start or r.get('solve_clock_verified') is not True or not isinstance(r.get('solve_clock_id'),str) or not r['solve_clock_id'].strip():raise ValueError()
                    kind={'SYNTHETIC':'SYNTHETIC_FIXTURE','SIMULATION':'REAL_HOST_COUNTERS_ON_SIMULATION','REAL':'RECORDED_HOST_DURATION'}[r.get('source_kind','SYNTHETIC')]
                    if r['latency_kind']!=kind or previous_end is not None and start<previous_end:raise ValueError()
                    previous_end=end
                    latency.append((end-start)/1e6)
                except (ValueError,TypeError,KeyError):
                    s['reasons'].append('KERNEL_CLOCK_UNVERIFIED_OR_INVALID');latency_ok=False;break
            s.update(error_eligible=base_ok and error_ok,control_eligible=base_ok and control_ok,latency_eligible=base_ok and latency_ok)
            if s['error_eligible']:
                errors=[r['route_sample_distance_m'] for r in rows]
                s['error_rmse_m']=math.sqrt(statistics.mean(e*e for e in errors))
            if s['control_eligible']:
                rates=[wrapped_error_rad(b['heading_command_rad'],a['heading_command_rad'])/p['period_s'] for a,b in zip(rows,rows[1:])]
                s['command_rate_rms_radps']=math.sqrt(statistics.mean(v*v for v in rates))
            if s['latency_eligible']:s['mean_kernel_ms']=statistics.mean(latency)
            s['performance_eligible']=s['error_eligible'] and s['control_eligible'] and s['latency_eligible']
        attempts.append(s)
    index={s['attempt_id']:s for s in attempts};pairs=[]
    for p in plans:
        b,c=(index[p[a+'_attempt_id']] for a in ('baseline','candidate'))
        reasons=condition_reasons(profiles[b['attempt_id']],profiles[c['attempt_id']])
        pair={'pair_id':p['pair_id'],'conditions_matched':not reasons,'condition_exclusions':reasons,
              'baseline':b,'candidate':c,'performance_eligible':not reasons and b['performance_eligible'] and c['performance_eligible'],
              'error_delta_m':None,'command_rate_delta_radps':None,'kernel_delta_ms':None}
        if not reasons:
            for key,source,gate in (('error_delta_m','error_rmse_m','error_eligible'),('command_rate_delta_radps','command_rate_rms_radps','control_eligible'),('kernel_delta_ms','mean_kernel_ms','latency_eligible')):
                if not b[gate] or not c[gate]:continue
                pair[key]=c[source]-b[source]
        pairs.append(pair)
    matched=[p for p in pairs if p['conditions_matched']];valid=[p for p in pairs if p['performance_eligible']]
    m={'M01':metric(len(matched)/len(plans),'fraction',len(plans),matched_pairs=len(matched)),
       'M08':metric(len(valid)/len(matched) if matched else None,'fraction',len(matched),
                    None if matched else 'NO_MATCHED_SAFE_AUTONOMOUS_PAIRS',all_planned_pairs=len(plans)),
       'M09':metric(sum(s['recorded_cycles']>0 for s in attempts)/len(profiles),'fraction',len(profiles))}
    success={arm:sum(p[arm]['unassisted_documented_success'] for p in matched) for arm in ('baseline','candidate')}
    for key,arm in (('M02','baseline'),('M03','candidate')):
        m[key]=metric(success[arm]/len(matched) if matched else None,'fraction',len(matched),
                      None if matched else 'NO_MATCHED_SAFE_AUTONOMOUS_PAIRS',documented_unassisted_success=success[arm],
                      outcome_counts=dict(Counter(p[arm]['outcome'] for p in matched)),scope='declared run scope only; not vehicle mission success')
    m['M04']=metric((success['candidate']-success['baseline'])/len(matched) if matched else None,'fraction',len(matched),
                   None if matched else 'NO_MATCHED_SAFE_AUTONOMOUS_PAIRS')
    for key,field,unit in (('M05','error_delta_m','m'),('M06','command_rate_delta_radps','rad/s'),('M07','kernel_delta_ms','ms')):
        metric_pairs=[p for p in pairs if p[field] is not None]
        m[key]=metric(statistics.median(p[field] for p in metric_pairs) if metric_pairs else None,unit,len(metric_pairs),
                      None if metric_pairs else 'NO_COMPLETE_UNASSISTED_MATCHED_PAIRS',all_matched_pairs=len(matched),
                      scope='conditional complete-window signed paired delta; failures retained when traces complete; no aggregate causal/field claim')
    m={key:m[key] for key in sorted(m)}
    summary={'pairs':pairs,'attempts':attempts,'planned_pairs':len(plans),'condition_matched_pairs':len(matched),
             'performance_pairs':len(valid),'duplicate_copy_records':sum(duplicates.values()),
             'interpretation':'capability is separate from algorithm performance; incomplete/intervened windows stay in denominators but no imputation',
             'selected_for_vehicle':'NOT_SELECTED','metrics':m}
    return summary,m


def issues(rows,c):
    try:summarize(rows,c);return []
    except (ValueError,TypeError,KeyError,OverflowError) as e:return [type(e).__name__+': '+str(e)]


def analyze(rows,c):
    summary,m=summarize(rows,c);by_id={s['attempt_id']:s for s in summary['attempts']}
    out=[];seen=set()
    for r in rows:
        identity=(r['attempt_id'],r['cycle_id']);copy=identity in seen;seen.add(identity)
        out.append({**r,'duplicate_import_copy':copy,'attempt_performance_eligible':by_id[r['attempt_id']]['performance_eligible']})
    return out,m


def freeze_capabilities(run):
    inventory=[]
    for feature,relative,cls,names,description,owner in CAPABILITY_SOURCES:
        p=core.ROOT/relative;data=p.read_bytes();dest=run/'raw/capability_sources'/relative
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        tree=ast.parse(data);classes=[n for n in ast.walk(tree) if isinstance(n,ast.ClassDef) and n.name==cls]
        identifiers={n.name for n in ast.walk(classes[0]) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))} if classes else set()
        if classes:
            identifiers|={target.id for n in classes[0].body if isinstance(n,ast.Assign) for target in n.targets if isinstance(target,ast.Name)}
        present=bool(classes) and set(names)<=identifiers if cls else bool(data)
        inventory.append({'capability':feature,'original_system_status':'UNVERIFIED_DEVICE_OR_FIRMWARE',
                          'new_system_status':'SOURCE_PRESENT_NOT_DEPLOYMENT_PROOF' if present else 'SOURCE_CONTRACT_MISSING',
                          'responsibility':owner,'description':description,'evidence_kind':'REPOSITORY_SOURCE_AUDIT',
                          'source_path':relative,'frozen_path':str(dest.relative_to(run)),'sha256':hashlib.sha256(data).hexdigest(),
                          'hardware_verification':'NOT_RUN','algorithm_innovation_claim':'NOT_ESTABLISHED'})
    inventory.append({'capability':'low_level_PID_and_force_allocation','original_system_status':'UNVERIFIED_DEVICE_OR_FIRMWARE',
                      'new_system_status':'NOT_MODIFIED_BY_EVIDENCE_TOOL','responsibility':'UNVERIFIED_LOW_LEVEL_IMPLEMENTATION',
                      'description':'No reviewed target firmware artifact identifies placement or validates physical behavior',
                      'evidence_kind':'MISSING_FIRMWARE_EVIDENCE','source_path':None,'frozen_path':None,'sha256':None,
                      'hardware_verification':'NOT_RUN','algorithm_innovation_claim':'NOT_ESTABLISHED'})
    core.write_json(run/'raw/capability_inventory.json',inventory)
    return inventory


def capability_table(run):
    rows=core.read_json(run/'raw/capability_inventory.json')
    for r in rows:
        if r['frozen_path'] and core.digest(run/r['frozen_path'])!=r['sha256']:raise ValueError('frozen capability source changed')
    return rows


def existing_benchmark():
    import matplotlib
    # The legacy module applies a global thesis style when imported. Keep that
    # presentation side effect outside this evidence package and its tests.
    with matplotlib.rc_context():
        from tools import mpc_xy_yaw_extreme_benchmark
    return mpc_xy_yaw_extreme_benchmark


def capture(*, pairs=4, cycles=120):
    """Bounded existing tangent/LOS model rollout, not an actuator/solver launch."""
    import socket
    import time
    from .recorder import record_jsonl,interruption_handlers
    # gethostname does not open a socket. No DNS, transport or ROS is invoked.
    if type(pairs) is not int or not 1<=pairs<=4 or type(cycles) is not int or not 4<=cycles<=120:
        raise ValueError('bounded offline rollout requires 1..4 pairs and 4..120 cycles')
    sources=[x[1] for x in CAPABILITY_SOURCES]+['tools/mpc_xy_yaw_extreme_benchmark.py',
             'algorithm/auv_mpc_controller.py','tools/thesis_plot_style.py','common/env_utils.py']
    source_hashes={r:core.digest(core.ROOT/r) for r in sources}
    old=existing_benchmark()
    import numpy as np
    host=socket.gethostname()
    boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip() if Path('/proc/sys/kernel/random/boot_id').exists() else core.uid('process')
    clock=f'{host}:{boot}:monotonic'
    dt=.1;scenario=old.Scenario('s_turn_long_wave',cycles*dt,1.35,1.35,8.)
    path=old.make_path(scenario);path_list=path.tolist();s_values=old.cumulative_s(path)
    realizations=[{'current_x':.02*(i-1.5),'current_y':.03*(1 if i%2 else -1),
                   'lateral_offset':[-.4,0.,.4,.2][i],'yaw_noise_std':0.} for i in range(pairs)]
    config={'adapter':'bounded_existing_guidance_comparison','scenario':'existing_tangent_vs_los',
            'seed':None,'planned_pairs':[],'attempt_profiles':{},'representative_pair_id':'p0',
            'execution_order':[],'threshold_source':'offline numeric comparison; no approved field limits',
            'measurement_scope':'SIMULATION plant/route states; real host command-kernel counters, not target scheduling or real motion',
            'wall_limit_s':60.,'reused_source_hashes':source_hashes}
    for i,realization in enumerate(realizations):
        pair=f'p{i}';plan={'pair_id':pair}
        initial=old.initial_state(scenario,path,old.Disturbance(**realization))
        for arm in ('baseline','candidate'):
            aid=f'{pair}_{arm}';plan[arm+'_attempt_id']=aid
            config['attempt_profiles'][aid]={
                'canonical_attempt_id':core.uid('model_attempt'),'method_id':'existing_tangent' if arm=='baseline' else 'existing_los',
                'method_parameters':{'kernel':'nearest_path_tangent'} if arm=='baseline' else {'kernel':'existing_LOS','lookahead_m':scenario.lookahead_pid_m},
                'mode':'AUTONOMOUS','low_level_kind':'OFFLINE_KINEMATIC_PLANT',
                'low_level_sha256':source_hashes['tools/mpc_xy_yaw_extreme_benchmark.py'],
                'plant_parameters':{'yaw_rate_gain':8.,'yaw_rate_limit_degps':12.,'drag_coefficient':12.,'mass_parameter':50.,'minimum_speed':.25,'maximum_speed':1.8},
                'route_sha256':fingerprint(path_list),'environment_sha256':fingerprint(realization),
                'initial_state_sha256':fingerprint(initial.tolist()),'target_speed_mps':scenario.target_speed_mps,
                'speed_authority':'FIXED_THRUST','period_s':dt,'cycles':cycles,
                'evaluation_window_s':[0.,(cycles-1)*dt],'safety_profile_enabled':True,'safety_profile_verified':True,
                'safety_profile_sha256':fingerprint({'scope':'OFFLINE_NO_ACTUATION','cycles_max':120,'pairs_max':4,'model_clamps':'frozen plant source'}),
                'input_realization_sha256':fingerprint(realization),'outcome_scope':'FIXED_OFFLINE_WINDOW_COMPLETION',
                'measurement_host_id':host,'error_definition':'DECLARED_SAMPLED_ROUTE_DISTANCE_NOT_ABSOLUTE_NAVIGATION',
                'latency_scope':'HOST_COMMAND_KERNEL_ONLY_EXCLUDES_PLANT_AND_RECORDING'}
        config['planned_pairs'].append(plan)
        config['execution_order'].append({'pair_id':pair,'arms':['baseline','candidate'] if i%2==0 else ['candidate','baseline']})
    run=core.new_run('AE-S5-02',source_kind='SIMULATION',run_mode='offline_guidance_rollout',config=config,
                     feedback_kind='SIMULATED_STATE_NOT_PHYSICAL_SENSOR')
    manifest=core.read_json(run/'manifest.initial.yaml');events=[];terminal=[];origin=time.monotonic_ns()
    try:
        freeze_capabilities(run)
        for rel,h in source_hashes.items():
            dest=run/'raw/reused_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as f:f.write((core.ROOT/rel).read_bytes())
            if core.digest(dest)!=h:raise ValueError('reused source changed while freezing')
        for filename,value in (('path.json',path_list),('input_realizations.json',realizations)):
            with (run/'raw'/filename).open('xb') as f:
                f.write(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
        def records():
            index=0
            for order,realization in zip(config['execution_order'],realizations):
                disturbance=old.Disturbance(**realization)
                for arm in order['arms']:
                    aid=f"{order['pair_id']}_{arm}";profile=config['attempt_profiles'][aid]
                    state=old.initial_state(scenario,path,disturbance);idx=0
                    events.append({'event':'model_arm_start','attempt_id':aid,'host_monotonic_ns':str(time.monotonic_ns()),'source_kind':'SIMULATION'})
                    for cycle in range(cycles):
                        if (time.monotonic_ns()-origin)/1e9>config['wall_limit_s']:raise TimeoutError('bounded model capture wall deadline')
                        start=time.monotonic_ns()
                        idx=old.nearest_index(path,state[:2],idx)
                        if arm=='baseline':heading=float(path[idx,3])
                        else:
                            target=old.sample_by_s(path,s_values,s_values[idx]+scenario.lookahead_pid_m)
                            heading=math.atan2(target[1]-state[1],target[0]-state[0])
                        thrust=12.*scenario.target_speed_mps**2
                        end=time.monotonic_ns()
                        distance=float(np.linalg.norm(state[:2]-path[idx,:2]))
                        next_state=old.plant_step(state,heading,thrust,dt,yaw_rate_gain=8.,disturbance=disturbance,rng=None)
                        observed=time.monotonic_ns();relative=observed-origin
                        yield {'attempt_id':aid,'pair_id':order['pair_id'],'arm':arm,'canonical_attempt_id':profile['canonical_attempt_id'],
                            'cycle_id':cycle,'cycle_elapsed_s':cycle*dt,'profile_sha256':fingerprint(profile),
                            'route_sample_distance_m':distance,'heading_command_rad':heading,'solve_start_ns':str(start),'solve_end_ns':str(end),
                            'solve_clock_id':clock,'solve_clock_verified':True,'latency_kind':'REAL_HOST_COUNTERS_ON_SIMULATION',
                            'attempt_outcome':'success','intervention_count':0,'state_x':float(state[0]),'state_y':float(state[1]),
                            'state_heading':float(state[3]),'state_speed':float(state[4]),'thrust_command':thrust,
                            'time_s':relative/1e9,'t_ns':str(relative),'units':FIELDS,
                            'run_id':run.name,'session_id':manifest['session_id'],'source_id':'existing_offline_guidance_model',
                            'host_id':host,'boot_id':boot,'clock_id':clock,'record_id':str(index),
                            'source_seq':index,'source_stamp_ns':None,'receive_monotonic_ns':str(observed),'receive_utc_ns':str(time.time_ns()),
                            'timestamp_kind':'REAL_HOST_OBSERVATION_OF_SIMULATION_NOT_SENSOR','value_valid':True,'missing_reason':None,
                            'source_file':'raw/records.jsonl','source_offset':index+1,'source_kind':'SIMULATION',
                            'field_missing_reasons':{'source_stamp_ns':'NO_PHYSICAL_SOURCE_SENSOR'},'command_unit':'model_input'}
                        index+=1
                        state=next_state
                    terminal.append({'attempt_id':aid,'model_time_s':cycles*dt,'terminal_state':state.tolist(),
                                     'meaning':'fixed model window completed; no vehicle mission completion claim'})
                    events.append({'event':'model_arm_end','attempt_id':aid,'host_monotonic_ns':str(time.monotonic_ns()),'source_kind':'SIMULATION'})
        with interruption_handlers():record_jsonl(run/'raw/records.jsonl',records())
        for rel,h in source_hashes.items():
            if core.digest(core.ROOT/rel)!=h:raise ValueError('reused source changed during model capture')
        core.write_json(run/'raw/terminal_states.json',terminal);record_jsonl(run/'events.jsonl',events);core.finish_run(run)
    except BaseException as e:
        if not (run/'events.jsonl').exists():record_jsonl(run/'events.jsonl',events)
        if not (run/'raw/terminal_states.json').exists():core.write_json(run/'raw/terminal_states.json',terminal)
        if not (run/'manifest.final.yaml').exists():core.finish_run(run,status='ABORTED',reason=f'{type(e).__name__}: {e}')
        raise
    return run


def render(rows,c,figure,caption):
    import matplotlib.pyplot as plt
    s,m=summarize(rows,c)
    fig,axes=plt.subplots(3,2,figsize=(12,9))
    for ax,field,title,unit in zip(axes[:2].flat,
            ('error_delta_m','command_rate_delta_radps','kernel_delta_ms','conditions_matched'),
            ('Route-distance RMSE delta','Heading-command rate RMS delta','Declared command-kernel mean delta','Matched declared safe autonomous profiles'),
            ('m','rad/s','ms','bool')):
        for i,p in enumerate(s['pairs']):
            v=p[field]
            if v is None:ax.text(i,.5,'NA',ha='center',transform=ax.get_xaxis_transform())
            else:ax.scatter(i,float(v),marker='o')
        ax.set_xticks(range(len(s['pairs'])),[p['pair_id'] for p in s['pairs']]);ax.set_title(title,fontsize=10)
        ax.set_ylabel(unit);ax.grid(alpha=.25)
        if unit!='bool':ax.axhline(0,color='gray',ls=':')
        else:ax.set_ylim(-.1,1.1)
    representative=next(p for p in s['pairs'] if p['pair_id']==c['representative_pair_id'])
    for arm,style in (('baseline','o-'),('candidate','x--')):
        # A rejected pair has no performance comparison trace. Keep raw in package.
        if not representative['conditions_matched']:continue
        selected=[];seen=set()
        for r in rows:
            if r['pair_id']==representative['pair_id'] and r['arm']==arm and r['cycle_id'] not in seen:
                selected.append(r);seen.add(r['cycle_id'])
        profile=c['attempt_profiles'][representative[arm]['attempt_id']]
        grid={r['cycle_id']:r for r in selected}
        x=[i*profile['period_s'] for i in range(profile['cycles'])]
        for ax,key in ((axes[2,0],'route_sample_distance_m'),(axes[2,1],'heading_command_rad')):
            ax.plot(x,[grid[i].get(key) if i in grid else float('nan') for i in range(profile['cycles'])],style,label=arm)
    axes[2,0].set(xlabel='Declared attempt time (s)',ylabel='Sampled route distance (m)')
    axes[2,1].set(xlabel='Declared attempt time (s)',ylabel='Heading command (rad)')
    end=c['attempt_profiles'][representative['baseline']['attempt_id']]['evaluation_window_s'][1]
    for ax in axes[2]:
        ax.set_xlim(-end*.03,end*1.03)
        ax.grid(alpha=.25)
        if representative['conditions_matched']:ax.legend(fontsize=8)
        else:ax.text(.5,.5,'NOT_EVALUABLE: representative pair rejected',transform=ax.transAxes,ha='center',fontsize=9)
    matched_count=s['condition_matched_pairs']
    completion=lambda key: str(m[key]['documented_unassisted_success'])+'/'+str(matched_count) if matched_count else 'NA'
    missing=sum(a['outcome']=='not_recorded' for a in s['attempts'])
    bad=sum(a['outcome'] in {'failure','aborted','invalid'} for a in s['attempts'])
    outcome_line=f"Matched documented completions B {completion('M02')}, C {completion('M03')}; all planned: unobserved {missing}, observed non-success {bad}"
    fig.suptitle(figure+' | '+caption+f"\nDeclared conditions {s['condition_matched_pairs']}/{s['planned_pairs']}; complete-window pairs {s['performance_pairs']}; signed candidate - baseline\n{outcome_line}",fontsize=10.5,y=.99)
    fig.tight_layout(rect=(0,0,1,.93))
    return fig,{'selection':'all planned pairs including missing/failed/intervened; representative pair fixed in config',
                'input_columns':list(FIELDS),'representative_pair_id':c['representative_pair_id'],
                'pair_exclusions':[{p['pair_id']:p['condition_exclusions']} for p in s['pairs']],
                'observed_outcomes':{a['attempt_id']:{'outcome':a['outcome'],'interventions':a['interventions'],
                                     'recorded_cycles':a['recorded_cycles'],'planned_cycles':a['planned_cycles']} for a in s['attempts']},
                'metric_scope':'complete-window conditional paired deltas; success/failure/missing denominators separate',
                'derived_units':{'route_sample_distance_m':'m','heading_command_rad':'rad','cycle_elapsed_s':'s'},
                'time_window_role':'normalized file-record t_ns is separate from per-attempt cycle_elapsed_s'}
