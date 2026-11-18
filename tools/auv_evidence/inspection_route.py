"""Finite, same-session inspection trace accounting; no transport or actuation.

The fixture executes existing v2 detector/state/correction components. Geometry
confirmation, lower layers and plant are explicitly numeric fixture adapters,
not the complete v2 perception pipeline or a physical closed-loop experiment.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict
import hashlib
import importlib
import json
import math
from pathlib import Path
import sys
import types

from . import core
from .metrics import integer_ns, metric

LAYERS=('observation','estimate','mission','setpoint','bridge','pc104','stm32','motion')
PHASES=('SEARCH','CONFIRM','TRACK','REACQUIRE')
SCENARIOS=('default','mixed_session','missing_pc104','preset_route','unverified_clock',
           'no_reference','missing_core_sample','human_intervention','wrong_parent','altered_motion')
VENDOR='AUV-Master-Mag/src/auv_mag_tracking/v2/'
SOURCES={name:VENDOR+name+'.py' for name in ('types','config','detection','state_machine','tracking')}
FIELDS={
    'sample_id':'text','magnetic_nt':'nT','observed_offset_m':'m','detected':'bool',
    'detection_score':'fraction','estimated_target_y_m':'m','observation_qualified':'bool',
    'task_phase':'enum','geometry_allowed':'bool','autonomy_allowed':'bool',
    'surge_setpoint_mps':'m/s','lateral_setpoint_mps':'m/s','guidance_origin':'enum',
    'pose_east_m':'m','pose_north_m':'m','motion_kind':'enum',
    'reference_y_m':'m','reference_valid':'bool','reference_independent':'bool',
    'reference_source_id':'text','reference_kind':'enum','frame':'enum',
    'intervention':'bool','mission_result':'enum','chain':'eight_explicit_layer_records',
}


def finite(v):
    return isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v)


def sha(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def vendor():
    hashes={key:core.digest(core.ROOT/path) for key,path in SOURCES.items()}
    key='_auv_inspection_vendor_'+sha(hashes)[:16]
    if key not in sys.modules:
        module=types.ModuleType(key);module.__path__=[str(core.ROOT/VENDOR)];sys.modules[key]=module
    return {name:importlib.import_module(key+'.'+name) for name in SOURCES},hashes


def payloads(r):
    command={'surge_mps':r['surge_setpoint_mps'],'lateral_mps':r['lateral_setpoint_mps']}
    return {'observation':{'envelope_nt':r['magnetic_nt'],'offset_m':r['observed_offset_m']},
            'estimate':{'target_y_m':r['estimated_target_y_m'],'qualified':r['observation_qualified']},
            'mission':{'phase':r['task_phase'],'permission':r['autonomy_allowed']},
            **{name:dict(command) for name in ('setpoint','bridge','pc104','stm32')},
            'motion':{'east_m':r['pose_east_m'],'north_m':r['pose_north_m']}}


def fixture(scenario='default'):
    if scenario not in SCENARIOS:raise ValueError('unknown inspection route scenario')
    modules,hashes=vendor();config_module=modules['config']
    detector_config=config_module.DetectionConfig(window_samples=80,min_ready_samples=5,consecutive_on=2)
    tracking_config=config_module.TrackingConfig(offset_deadband_m=0.02)
    detector=modules['detection'].MagneticDetector(detector_config)
    machine=modules['state_machine'].V2StateMachine()
    c={'scenario':scenario,'seed':42,'scope':'FINITE_STRAIGHT_LINE_TRACE_ONLY',
       'adapter':'same_session_inspection_fixture','canonical_input_id':'SYN_FINITE_ROUTE_SEED42',
       'dt_s':.2,'planned_samples':[{'sample_id':str(i),'time_s':(i+1)/5} for i in range(120)],
       'core_track_window_s':[3.,22.], 'route_x_m':[0.,10.], 'route_y_m':0.,
       'coverage_bins':20,'corridor_half_width_m':.5,'initial_pose_m':[0.,.8],
       'clock_id':'fixture_inspection_tick','native_origin_ns':'1800000000000000001',
       'maximum_link_span_s':.2,'maximum_gap_s':.201,
       'detector_parameters':asdict(detector_config),'tracking_parameters':asdict(tracking_config),
       'vendor_hashes':hashes,'reference_scope':'SYNTHETIC_MODEL_TARGET_NOT_PHYSICAL_REFERENCE',
       'confirmation_scope':'declared qualified synthetic offset, not FWHM/complete perception',
       'execution_scope':'bridge/PC104/STM32 are numeric adapters, motion is a kinematic fixture',
       'velocity_adapter':'vendor lateral correction in m / frozen 1s fixture response time -> m/s; not actuator calibration',
       'threshold_source':'numeric fixture/trace gates; field acceptance UNSET'}
    rows=[];x,y=c['initial_pose_m'];done=False
    for i,planned in enumerate(c['planned_samples']):
        t=i/5
        # A declared ramp exercises detector history; not a physical cable model.
        envelope=10.+(i*.5 if i>=8 else 0.)
        detection=detector.update(t,envelope)
        observed=y # Synthetic offset observation. No claim of an implemented inversion.
        qualified=bool(detection.detected)
        decision=machine.update(detected=detection.detected,scan_complete=qualified,
            lateral_valid=qualified,tracking_confidence=.9 if qualified else 0.)
        phase=decision.phase.name
        geometry=qualified and phase=='TRACK'
        permission=geometry and not done
        correction=modules['tracking'].compute_tracking_correction(observed,.9,tracking_config)
        surge=.6 if permission else 0.
        lateral=max(-.4,min(.4,correction.lateral_correction_m)) if permission else 0.
        origin='OBSERVATION_DRIVEN_VENDOR_COMPONENTS'
        if scenario=='preset_route':
            origin='PRESET_ROUTE';surge=.6 if not done else 0.;lateral=0.
        x+=surge*c['dt_s'];y+=lateral*c['dt_s']
        done=done or x>=c['route_x_m'][1]
        r={'sample_id':str(i),'time_s':planned['time_s'],'t_ns':str((i+1)*200_000_000),
           'session_id':'__RUN_SESSION__','source_kind':'SYNTHETIC',
           'magnetic_nt':envelope,'observed_offset_m':observed,'detected':detection.detected,
           'detection_score':detection.score,'estimated_target_y_m':y-lateral*c['dt_s']-observed,
           'observation_qualified':qualified,'task_phase':phase,'geometry_allowed':geometry,
           'autonomy_allowed':permission,'surge_setpoint_mps':surge,'lateral_setpoint_mps':lateral,
           'guidance_origin':origin,'pose_east_m':x,'pose_north_m':y,
           'motion_kind':'NUMERIC_MODEL_STATE_NOT_PHYSICAL_MEASUREMENT',
           'reference_y_m':0.,'reference_valid':True,'reference_independent':True,
           'reference_source_id':'fixture_target_definition','reference_kind':'SYNTHETIC_MODEL_TARGET',
           'frame':'FIXTURE_XY','intervention':False,
           'mission_result':'MODEL_COMPLETED' if done else 'IN_PROGRESS'}
        values=payloads(r);previous=None;chain={}
        for j,layer in enumerate(LAYERS):
            rid=f'{i}:{layer}'
            # Stages share one discrete model tick; no hardware latency inferred.
            stamp=integer_ns(c['native_origin_ns'])+(i*200_000_000 if layer!='motion' else (i+1)*200_000_000)
            chain[layer]={'record_id':rid,'parent_id':previous,'session_id':'__RUN_SESSION__',
                          'clock_id':c['clock_id'],'stamp_ns':str(stamp),'source_kind':'SYNTHETIC',
                          'record_kind':'NUMERIC_FIXTURE_ADAPTER','recorded':True,
                          'payload':values[layer]}
            previous=rid
        r['chain']=chain;rows.append(r)
    if scenario=='mixed_session':rows[30]['chain']['pc104']['session_id']='AES__OTHER_CAPTURE'
    if scenario=='missing_pc104':
        for r in rows:r['chain']['pc104']=None
    if scenario=='unverified_clock':
        for r in rows:r['chain']['motion']['clock_id']='UNMAPPED_OTHER_CLOCK'
    if scenario=='no_reference':
        for r in rows:r.update(reference_y_m=None,reference_valid=False,reference_independent=False)
    if scenario=='missing_core_sample':del rows[30]
    if scenario=='human_intervention':rows[30]['intervention']=True
    if scenario=='wrong_parent':rows[30]['chain']['pc104']['parent_id']='UNRELATED_REQUEST'
    if scenario=='altered_motion':rows[30]['pose_north_m']+=1.
    return rows,c


def bind_session(rows,session):
    for r in rows:
        if r.get('session_id')=='__RUN_SESSION__':r['session_id']=session
        for link in r['chain'].values():
            if link and link['session_id']=='__RUN_SESSION__':link['session_id']=session


def freeze_sources(run,c):
    sources={}
    for name,relative in SOURCES.items():
        data=(core.ROOT/relative).read_bytes()
        if hashlib.sha256(data).hexdigest()!=c['vendor_hashes'][name]:raise ValueError('vendor changed during capture')
        dest=run/'raw/reused_sources'/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        sources[relative]=c['vendor_hashes'][name]
    helper_record={'status':'NOT_USED'}
    helper=sys.modules.get('sitecustomize')
    if helper is not None and hasattr(helper,'ExactRootFinder'):
        path=Path(helper.__file__);data=path.read_bytes()
        dest=run/'raw/execution_helpers/sitecustomize.py';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        helper_record={'path':str(path),'frozen_path':str(dest.relative_to(run)),
                       'sha256':hashlib.sha256(data).hexdigest(),
                       'scope':'isolated venv import lookup workaround for vboxsf root readdir EPROTO; actual source files loaded unchanged'}
    core.write_json(run/'raw/inspection_source_contract.json',{'sources':sources,'execution_helper':helper_record,
        'scope':'detector/state/tracking pure code executed; geometry, lower layers and plant are numeric fixture adapters; full v2 perception/transport/vehicle NOT_RUN',
        'physical_validation':'NOT_RUN','field_release_authorized':False})


def validate_config(c):
    if c.get('scope')!='FINITE_STRAIGHT_LINE_TRACE_ONLY':raise ValueError('explicit finite straight route contract required')
    plans=c['planned_samples'];times=[p['time_s'] for p in plans]
    if (not plans or len(plans)>100_000 or len({p['sample_id'] for p in plans})!=len(plans)
            or not all(finite(t) for t in times) or any(b<=a for a,b in zip(times,times[1:]))):
        raise ValueError('unique ordered bounded complete sample plan required')
    for k in ('dt_s','maximum_link_span_s','maximum_gap_s','corridor_half_width_m'):
        if not finite(c.get(k)) or c[k]<=0:raise ValueError('positive trace parameter '+k)
    if abs(times[0]-c['dt_s'])>1e-9 or any(abs(b-a-c['dt_s'])>1e-9 for a,b in zip(times,times[1:])):
        raise ValueError('complete planned tick grid must match declared dt')
    if (type(c['coverage_bins']) is not int or not 1<=c['coverage_bins']<=10000
            or len(c['route_x_m'])!=2 or not all(finite(x) for x in c['route_x_m'])
            or c['route_x_m'][0]>=c['route_x_m'][1] or not finite(c['route_y_m'])):
        raise ValueError('finite declared target line/bins required')
    lo,hi=c['core_track_window_s']
    if not finite(lo) or not finite(hi) or not times[0]<=lo<hi<=times[-1]:raise ValueError('fixed core Track window required')
    if sum(lo<=t<=hi for t in times)<2:raise ValueError('at least two planned core samples required')
    if len(c['initial_pose_m'])!=2 or not all(finite(x) for x in c['initial_pose_m']):raise ValueError('initial model pose required')
    if integer_ns(c['native_origin_ns'])<0:raise ValueError('nonnegative source clock required')
    return {p['sample_id']:p for p in plans}


def issues(rows,c):
    try:
        plans=validate_config(c);seen=set();previous=-math.inf
        for r in rows:
            sid=r['sample_id']
            if sid not in plans or sid in seen:raise ValueError('unplanned/duplicate sample')
            seen.add(sid)
            if r['time_s']!=plans[sid]['time_s'] or r['time_s']<=previous:raise ValueError('sample coordinate/order mismatch')
            previous=r['time_s']
            for field in ('magnetic_nt','observed_offset_m','detection_score','estimated_target_y_m',
                          'surge_setpoint_mps','lateral_setpoint_mps','pose_east_m','pose_north_m'):
                if not finite(r.get(field)):raise ValueError('finite required trace field: '+field)
            for field in ('detected','observation_qualified','geometry_allowed','autonomy_allowed',
                          'reference_valid','reference_independent','intervention'):
                if type(r.get(field)) is not bool:raise ValueError('explicit trace boolean: '+field)
            if r['task_phase'] not in PHASES or not isinstance(r['chain'],dict) or set(r['chain'])!=set(LAYERS):
                raise ValueError('explicit phase and all eight layer keys required')
            for layer,link in r['chain'].items():
                if link is None:continue
                if not isinstance(link,dict):raise ValueError('invalid layer record')
                if link.get('session_id')!=r['session_id'] or link.get('source_kind')!=r['source_kind']:
                    raise ValueError('mixed layer session/source grade: '+layer)
            if r['frame']!='FIXTURE_XY':raise ValueError('only explicit local XY supported; no automatic frame conversion')
        return []
    except (ValueError,KeyError,TypeError,OverflowError) as exc:return [str(exc)]


def analyze(records,c):
    problems=issues(records,c)
    if problems:raise ValueError('; '.join(problems))
    plans=validate_config(c);rows=[dict(r) for r in records];by_id={r['sample_id']:r for r in rows}
    core_ids=[p['sample_id'] for p in c['planned_samples'] if c['core_track_window_s'][0]<=p['time_s']<=c['core_track_window_s'][1]]
    counts=Counter();reason_counts=Counter();seen_ids=set();initial=c['initial_pose_m'];previous=None
    for r in rows:
        expected=payloads(r);links=r['chain'];eligible={};reasons=[];prior=None;prior_stamp=None
        expected_origin=integer_ns(c['native_origin_ns'])+round((r['time_s']-c['dt_s'])*1e9)
        for layer in LAYERS:
            link=links[layer];why=[]
            if link is None:why.append('NOT_RECORDED')
            else:
                rid=link.get('record_id')
                if not isinstance(rid,str) or not rid or rid in seen_ids:why.append('MISSING_OR_REUSED_RECORD_ID')
                seen_ids.add(rid if isinstance(rid,str) else '')
                if link.get('recorded') is not True:why.append('NOT_OBSERVED')
                if link.get('parent_id')!=prior or layer!='observation' and not eligible[LAYERS[LAYERS.index(layer)-1]]:
                    why.append('PARENT_ASSOCIATION_NOT_ESTABLISHED')
                if link.get('payload')!=expected[layer]:why.append('PAYLOAD_NOT_BOUND_TO_ROW')
                if link.get('clock_id')!=c['clock_id']:why.append('CLOCK_UNMAPPED')
                try:
                    stamp=integer_ns(link['stamp_ns'])
                    if (stamp<expected_origin or stamp>expected_origin+round(c['maximum_link_span_s']*1e9)
                            or prior_stamp is not None and stamp<prior_stamp):why.append('OUTSIDE_ORDERED_TICK')
                    prior_stamp=stamp
                except (KeyError,TypeError,ValueError,OverflowError):why.append('NATIVE_NS_UNAVAILABLE')
            eligible[layer]=not why;counts[layer]+=not why
            reasons.extend(layer+':'+item for item in why)
            prior=link.get('record_id') if link else None
        # Model feedback is checked against the applied command across the tick.
        # This is an equation consistency check, never independent physical feedback.
        consistent=None
        if r['motion_kind']=='NUMERIC_MODEL_STATE_NOT_PHYSICAL_MEASUREMENT':
            adjacent=previous is None and r['sample_id']==c['planned_samples'][0]['sample_id'] or previous is not None and abs(r['time_s']-previous['time_s']-c['dt_s'])<1e-9
            if adjacent:
                start=initial if previous is None else [previous['pose_east_m'],previous['pose_north_m']]
                consistent=all(abs(actual-(old+velocity*c['dt_s']))<1e-9 for actual,old,velocity in zip(
                    [r['pose_east_m'],r['pose_north_m']],start,[r['surge_setpoint_mps'],r['lateral_setpoint_mps']]))
        previous=r
        reference=(r['reference_valid'] is True and r['reference_independent'] is True
                   and r['reference_kind']=='SYNTHETIC_MODEL_TARGET' and r['source_kind']=='SYNTHETIC'
                   and r['reference_source_id']=='fixture_target_definition' and finite(r['reference_y_m'])
                   and r['reference_y_m']==c['route_y_m'])
        xte=r['pose_north_m']-r['reference_y_m'] if reference else None
        driven=(r['guidance_origin']=='OBSERVATION_DRIVEN_VENDOR_COMPONENTS'
                and (r['task_phase']!='TRACK' or r['geometry_allowed'] is True and r['observation_qualified'] is True))
        policy_ok=(r['autonomy_allowed'] is True and r['task_phase']=='TRACK' and r['geometry_allowed'] is True
                   and r['observation_qualified'] is True or r['autonomy_allowed'] is False
                   and r['surge_setpoint_mps']==0 and r['lateral_setpoint_mps']==0)
        complete=all(eligible.values()) and driven and consistent is True and policy_ok
        if not driven:reasons.append('OBSERVATION_DEPENDENCE_NOT_ESTABLISHED')
        if consistent is not True:reasons.append('MODEL_MOTION_UNCONFIRMED_OR_INCONSISTENT')
        if not policy_ok:reasons.append('SETPOINT_WITHOUT_DECLARED_ADMISSION')
        r.update(chain_complete=complete,layer_eligible=eligible,inspection_exclusions=reasons,
                 cross_track_m=xte,reference_eligible=reference,model_motion_consistent=consistent,
                 phase_code=PHASES.index(r['task_phase']),in_core_track_window=r['sample_id'] in core_ids)
        reason_counts.update(reasons)
    core_rows=[by_id[sid] for sid in core_ids if sid in by_id]
    # by_id initially refers to the original copied rows; they were updated above.
    core_complete=len(core_rows)==len(core_ids) and all(r['chain_complete'] and r['task_phase']=='TRACK' for r in core_rows)
    error_complete=len(core_rows)==len(core_ids) and all(r['reference_eligible'] and r['layer_eligible']['motion'] for r in core_rows)
    confirm=next((r for r in rows if r['task_phase']=='CONFIRM' and r['layer_eligible']['mission']),None)
    track=next((r for r in rows if r['task_phase']=='TRACK' and r['layer_eligible']['mission']),None)
    onset=next((r for r in rows if r['task_phase']=='TRACK' and r['chain_complete'] and r['surge_setpoint_mps']>0),None)
    occupied=set();lo,hi=c['route_x_m'];bins=c['coverage_bins']
    for r in rows:
        if (r['task_phase']=='TRACK' and r['reference_eligible'] and r['layer_eligible']['motion']
                and abs(r['cross_track_m'])<=c['corridor_half_width_m'] and lo<=r['pose_east_m']<=hi):
            occupied.add(min(bins-1,int((r['pose_east_m']-lo)/(hi-lo)*bins)))
    interventions=sum(r['intervention'] is True for r in rows)
    ordered_onsets=confirm is not None and track is not None and confirm['time_s']<track['time_s']
    complete_trace=(core_complete and error_complete and not interventions and len(rows)==len(plans)
                    and len(occupied)==bins and rows[-1]['mission_result']=='MODEL_COMPLETED'
                    and ordered_onsets and not any('SETPOINT_WITHOUT_DECLARED_ADMISSION' in r['inspection_exclusions'] for r in rows))
    m={}
    def add(i,value,unit,n,reason=None,**kw):m[f'M{i:02}']=metric(value,unit,n,reason,**kw)
    add(1,None if confirm is None else confirm['time_s']-c['planned_samples'][0]['time_s'],'s',1,'NO_ASSOCIATED_CONFIRM' if confirm is None else None)
    add(2,track['time_s']-confirm['time_s'] if ordered_onsets else None,'s',1,None if ordered_onsets else 'ORDERED_CONFIRM_TRACK_NOT_ESTABLISHED')
    add(3,None if track is None or onset is None else onset['time_s']-track['time_s'],'s',1,'NO_COMPLETE_MODEL_EXECUTION_LINK' if track is None or onset is None else None,scope='discrete model log onset only; not physical response latency')
    add(4,math.sqrt(sum(r['cross_track_m']**2 for r in core_rows)/len(core_ids)) if error_complete else None,'m',len(core_ids),None if error_complete else 'INCOMPLETE_CORE_MOTION_OR_REFERENCE',core_window_s=c['core_track_window_s'])
    add(5,sum(r['chain_complete'] and r['task_phase']=='TRACK' for r in core_rows)/len(core_ids),'fraction',len(core_ids))
    add(6,len(occupied)/bins if any(r['reference_eligible'] for r in rows) else None,'fraction',bins,None if any(r['reference_eligible'] for r in rows) else 'NO_INDEPENDENT_DECLARED_MODEL_TARGET',definition='sample-occupied route cells within corridor; no interpolation or continuous coverage inference')
    add(7,int(complete_trace),'bool',1,definition='complete declared numeric trace contract and model outcome; not causal or physical mission certification')
    add(8,sum(counts.values())/(len(plans)*len(LAYERS)),'fraction',len(plans)*len(LAYERS))
    add(9,len(rows)/len(plans),'fraction',len(plans))
    add(10,interventions,'count',len(plans))
    add(11,None,'bool',1,'PHYSICAL_INSPECTION_AND_INDEPENDENT_ACTION_FEEDBACK_NOT_RUN')
    return rows,m


def summary(rows,c):
    return {'planned_samples':len(c['planned_samples']),'recorded_samples':len(rows),
            'core_window_s':c['core_track_window_s'],
            'layers':{layer:{'eligible':sum(r['layer_eligible'][layer] for r in rows),
                             'denominator':len(c['planned_samples'])} for layer in LAYERS},
            'exclusions':dict(Counter(reason for r in rows for reason in r['inspection_exclusions'])),
            'core_rows':[r['sample_id'] for r in rows if r['in_core_track_window']],
            'scope':c['execution_scope'],'reference_scope':c['reference_scope'],
            'physical_validation':'NOT_RUN','field_release_authorized':False}


def render(rows,c,figure,label):
    import matplotlib.pyplot as plt
    t=[r['time_s'] for r in rows];fig=None
    if figure.endswith('F01'):
        fig,axes=plt.subplots(2,1,figsize=(11,9),gridspec_kw={'height_ratios':[3,1]})
        ax=axes[0];lo,hi=c['route_x_m']
        if any(r['reference_eligible'] for r in rows):
            ax.plot([lo,hi],[c['route_y_m']]*2,'k--',label='Declared synthetic target')
        else:ax.text(.5,.9,'Independent target reference unavailable',ha='center',transform=ax.transAxes)
        estimates=[r for r in rows if r['observation_qualified'] and r['layer_eligible']['motion']]
        ax.scatter([r['pose_east_m'] for r in estimates],[r['estimated_target_y_m'] for r in estimates],
                   marker='x',s=8,color='gray',label='Synthetic observed target estimate')
        # Break paths on missing planned samples, never connect a data dropout.
        for phase in PHASES:
            xx=[];yy=[];previous=None
            for r in rows:
                valid=r['task_phase']==phase and r['layer_eligible']['motion']
                gap=previous is not None and r['time_s']-previous>c['maximum_gap_s']
                if not valid or gap:xx.append(float('nan'));yy.append(float('nan'))
                xx.append(r['pose_east_m'] if valid else float('nan'));yy.append(r['pose_north_m'] if valid else float('nan'));previous=r['time_s']
            if any(math.isfinite(v) for v in xx):ax.plot(xx,yy,marker='.',markersize=3,label=phase)
        ax.set(xlabel='Fixture local X (m)',ylabel='Fixture local Y (m)');ax.legend(ncol=2);ax.grid(alpha=.25)
        spatial_values=[c['route_y_m']-c['corridor_half_width_m'],c['route_y_m']+c['corridor_half_width_m'],c['initial_pose_m'][1]]
        spatial_values += [r['pose_north_m'] for r in rows if r['layer_eligible']['motion']]
        spatial_values += [r['estimated_target_y_m'] for r in estimates]
        low,high=min(spatial_values),max(spatial_values);padding=.1*(high-low)
        ax.set_ylim(low-padding,high+padding)
        if not any(r['layer_eligible']['motion'] for r in rows):
            ax.text(.5,.5,'No associated motion records; spatial trace NOT_EVALUABLE',ha='center',transform=ax.transAxes)
        by_time={r['time_s']:r for r in rows};grid=[p['time_s'] for p in c['planned_samples']]
        axes[1].step(grid,[by_time[time]['phase_code'] if time in by_time else float('nan') for time in grid],where='post',label='Recorded mission phase')
        axes[1].set(yticks=range(4),yticklabels=PHASES,xlabel='Declared fixture time (s)');axes[1].grid(alpha=.25)
        axes[0].set_title('Numeric motion and declared target; no physical navigation/target validation',fontsize=10)
    else:
        fig,axes=plt.subplots(5,1,figsize=(11,12),sharex=True)
        by_time={r['time_s']:r for r in rows};grid=[p['time_s'] for p in c['planned_samples']]
        def values(field):return [by_time[time][field] if time in by_time else float('nan') for time in grid]
        axes[0].plot(grid,values('magnetic_nt'),label='Synthetic magnetic envelope (nT)')
        axes[1].step(grid,values('autonomy_allowed'),where='post',label='Fixture admission')
        axes[1].step(grid,values('chain_complete'),where='post',linestyle='--',label='Complete modeled record chain')
        axes[2].plot(grid,values('surge_setpoint_mps'),label='Surge setpoint (m/s)')
        axes[2].plot(grid,values('lateral_setpoint_mps'),linestyle='--',label='Lateral setpoint (m/s)')
        axes[3].plot(grid,values('cross_track_m'),label='Conditional target cross-track (m)')
        if not any(r['reference_eligible'] for r in rows):
            axes[3].text(.5,.5,'Target reference unavailable',ha='center',transform=axes[3].transAxes)
            axes[3].set_ylim(-c['corridor_half_width_m'],c['corridor_half_width_m']);axes[3].set_yticks([])
        for j,layer in enumerate(LAYERS):
            axes[4].scatter(t,[j if r['layer_eligible'][layer] else float('nan') for r in rows],s=2)
        axes[4].set(yticks=range(len(LAYERS)),yticklabels=LAYERS,xlabel='Declared fixture time (s)')
        for ax in axes[:4]:ax.legend(loc='upper right',fontsize=8);ax.grid(alpha=.25)
        for ax in axes:ax.axvspan(*c['core_track_window_s'],alpha=.06,color='gray')
        axes[0].set_ylabel('nT');axes[1].set_ylabel('Boolean');axes[2].set_ylabel('m/s');axes[3].set_ylabel('m')
    fig.suptitle(figure+' | '+label+'\nScenario: '+c['scenario']+'; independent physical trials = 0\nVendor detector/state/correction; geometry/transport/plant = fixtures; field NOT_RUN',fontsize=12)
    fig.subplots_adjust(top=.88,bottom=.14,hspace=.4)
    fig.text(.08,.035,'All planned samples and core Track window are frozen; missing links are retained.\nObserved chain association is not causal proof; physical feedback and final human review NOT_RUN.',fontsize=9)
    return fig,{'recipe_script':'tools/auv_evidence/inspection_route.py','recipe_sha256':core.digest(Path(__file__)),
                'input_columns':list(FIELDS)+['time_s','layer_eligible','cross_track_m','chain_complete'],
                'selection':'all recorded points; core window fixed before analysis; reference and per-layer exclusions explicit',
                'analysis_time_window_ns':[str(round(c['planned_samples'][0]['time_s']*1e9)),str(round(c['planned_samples'][-1]['time_s']*1e9))],
                'derived_units':{'cross_track_m':'m','phase_code':'enum','chain_complete':'bool'},
                'physical_validation':'NOT_RUN','field_release_authorized':False}
