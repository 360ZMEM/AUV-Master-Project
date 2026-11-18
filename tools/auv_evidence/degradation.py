"""Label-separated replay of the existing full pure v2 perception/guidance API.

Navigation is scripted, not a plant or independent physical feedback. No labels
are passed to the algorithm; no ROS, transport, production settings or devices
are started or modified. Negative algorithm results are retained.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict
import importlib
import math
from pathlib import Path
import sys
import types

import numpy as np

from . import core
from .inspection_route import finite, sha
from .metrics import integer_ns, metric

SCENARIOS=('default','source_absent','false_peak','multiple_sources','low_quality',
           'short_loss','background_change','unknown_labels','labels_from_estimate',
           'missing_recovery_sample','mixed_session','no_recovery')
PHASES=('search','confirm','track','reacquire','hold','complete')
GROUPS=('prepare','baseline','degradation','restoration','post_recovery')
FIELDS={'sample_id':'text','capture_session_id':'text','window_id':'enum',
        'target_present':'bool','target_trackable':'bool','magnetic_nt':'nT',
        'magnetic_time_s':'s','navigation_sigma_m':'m','detected':'bool',
        'detection_score':'fraction','output_mode':'enum','lateral_valid':'bool',
        'guidance_speed_mps':'m/s','guidance_heading_deg':'deg','safe_lock':'bool',
        'continuity_reason':'text','input_payload':'json','output_payload':'json',
        'guidance_payload':'json','input_sha256':'sha256','output_sha256':'sha256',
        'physical_feedback':'m/s'}
VENDOR=core.ROOT/'AUV-Master-Mag/src/auv_mag_tracking'


def native(value):
    """Keep exceptional native numbers as explicit text, never fabricated zeros."""
    if isinstance(value,np.ndarray):return native(value.tolist())
    if isinstance(value,dict):return {k:native(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [native(v) for v in value]
    if isinstance(value,(float,np.floating)):
        return float(value) if math.isfinite(value) else {'nonfinite_repr':repr(float(value))}
    if isinstance(value,np.integer):return int(value)
    if isinstance(value,np.bool_):return bool(value)
    return value


def vendor():
    # Package namespaces avoid unrelated public __init__ imports. All executed
    # algorithm modules are original files and are frozen below, without edits.
    paths=[*sorted((VENDOR/'v2').glob('*.py')),VENDOR/'math_utils.py',
           VENDOR/'api/types.py',VENDOR/'api/cable_map.py']
    hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths}
    key='_ae_degradation_'+sha(hashes)[:16]
    for suffix,path in [('',VENDOR),('.api',VENDOR/'api'),('.v2',VENDOR/'v2')]:
        if key+suffix not in sys.modules:
            package=types.ModuleType(key+suffix);package.__path__=[str(path)]
            sys.modules[key+suffix]=package
    modules={name:importlib.import_module(key+'.'+name) for name in
             ('v2.config','v2.pipeline','api.types','api.cable_map')}
    return modules,hashes


def factory():
    modules,hashes=vendor();C=modules['v2.config']
    config=C.V2Config(
        detection=C.DetectionConfig(window_samples=30,min_ready_samples=10,consecutive_on=2),
        cross_scan=C.CrossScanConfig(half_span_levels_m=(8.,),arrival_tolerance_m=.01),
        fwhm=C.FwhmConfig(altitude_m=.5,smoothing_window=3),
        inspection=C.InspectionConfig(enabled=True,maximum_observation_age_s=6.))
    cable=modules['api.cable_map'].CableMap(np.array([[0.,0.],[80.,0.]]))
    return modules['v2.pipeline'].AuvMagTrackingPipelineV2(object(),cable,v2_config=config),modules,config,hashes


def plan(scenario):
    if scenario not in SCENARIOS:raise ValueError('unknown degradation scenario')
    schedule=[]
    def add(group,ys,heading):
        schedule.extend((group,float(y),heading) for y in ys)
    add('prepare',[-12]*12,90);add('prepare',[0]*2,90);add('prepare',[-8],90)
    add('prepare',np.linspace(-8,8,161),90);add('prepare',[0],-90)
    add('baseline',[0]*10,0);add('degradation',[0]*20,0)
    add('restoration',[0]*2,90);add('restoration',[-8],90)
    add('restoration',np.linspace(-8,8,161),90);add('restoration',[0],-90)
    add('post_recovery',[0]*10,0)
    result=[]
    effective='default' if scenario in {'unknown_labels','labels_from_estimate',
                                       'missing_recovery_sample','mixed_session'} else scenario
    for i,(group,y,heading) in enumerate(schedule):
        t=i/5;value=1.+20./math.sqrt(1.+(y/1.5)**2) if i>=12 else 1.
        present=True;trackable=True;mt=t;sigma=0.;invalid=False
        if effective=='source_absent':value=1.;present=trackable=False
        if effective=='false_peak':present=trackable=False
        if effective=='multiple_sources':
            value=1.+20./(1.+((y-3.)/.7)**2)+18./(1.+((y+3.)/.7)**2) if i>=12 else 1.
            trackable=False
        if group=='degradation' or effective=='no_recovery' and group in {'restoration','post_recovery'}:
            if effective in {'default','no_recovery'}:mt=37.2;trackable=False;invalid=True
            if effective=='low_quality':sigma=10.;trackable=False;invalid=True
            if effective=='short_loss' and i<197:value=1.;present=trackable=False
            if effective=='background_change':value+=40.;trackable=False
        if scenario=='unknown_labels':present=trackable=None
        result.append({'sample_id':str(i),'time_s':t,'window_id':group,
            'evaluation':group in {'baseline','degradation','post_recovery'},
            'target_present':present,'target_trackable':trackable,'invalid_input_stimulus':invalid,
            'navigation':{'time_s':t,'position_ned_m':[5.,y,-10.],
                          'heading_deg':float(heading),'position_std_m':sigma},
            'magnetic':{'time_s':mt,'sample_block_nt':[[value,0.,0.]]*4,'sample_rate_hz':50.}})
    return result


def fixture(scenario='default'):
    pipeline,modules,parameters,hashes=factory();plans=plan(scenario);T=modules['api.types']
    c={'scenario':scenario,'seed':42,'adapter':'full_v2_degradation_replay',
       'scope':'LABEL_SEPARATED_SCRIPTED_NAVIGATION_FULL_V2_API',
       'canonical_input_id':'SYN_FULL_V2_DEGRADATION_V1','dt_s':.2,'planned_samples':plans,
       'algorithm_parameters':native(asdict(parameters)),'vendor_hashes':hashes,
       'labels':{'source_id':'independent_fixture_scenario_annotations',
                 'independent':scenario!='labels_from_estimate',
                 'used_by_algorithm':False,'derived_from_algorithm':scenario=='labels_from_estimate',
                 'kind':'ALGORITHM_OUTPUT_NOT_INDEPENDENT_LABEL' if scenario=='labels_from_estimate' else 'SYNTHETIC_SCENARIO_TRACKABILITY_NOT_PHYSICAL_TRUTH'},
       'label_scope':'target_present means the named target, not all magnetic anomalies; trackable is predeclared scenario suitability, not algorithm confidence',
       'evaluation_groups':['baseline','degradation','post_recovery'],
       'recovery_group':'restoration','maximum_gap_s':.201,
       'navigation_scope':'scripted API inputs with discontinuous repositioning; not a dynamically feasible or closed-loop trajectory',
       'guidance_scope':'computed public guidance output only; bridge/PC104/STM32/actual motion NOT_RUN',
       'threshold_source':'frozen software test parameters; field thresholds UNSET'}
    rows=[]
    for p in plans:
        # Only these two structures enter the original algorithm. The three
        # independent annotation keys and group are never supplied to it.
        navigation=T.NavigationInput(**{**p['navigation'],'position_ned_m':np.array(p['navigation']['position_ned_m'])})
        magnetic=T.MagneticInput(**{**p['magnetic'],'sample_block_nt':np.array(p['magnetic']['sample_block_nt'])})
        output,guidance=pipeline.step_with_guidance(navigation,magnetic)
        payload=native(asdict(output));gp=native(asdict(guidance));diag=payload['diagnostics']
        ip={'navigation':p['navigation'],'magnetic':p['magnetic']}
        rows.append({'sample_id':p['sample_id'],'time_s':p['time_s'],'t_ns':str(int(p['sample_id'])*200_000_000),
            'capture_session_id':'__RUN_SESSION__','session_id':'__RUN_SESSION__',
            'source_kind':'SYNTHETIC','window_id':p['window_id'],
            'target_present':p['target_present'],'target_trackable':p['target_trackable'],
            'magnetic_nt':p['magnetic']['sample_block_nt'][0][0],'magnetic_time_s':p['magnetic']['time_s'],
            'navigation_sigma_m':p['navigation']['position_std_m'],'detected':diag.get('detected'),
            'detection_score':diag.get('detection_score'),'output_mode':output.mode,
            'lateral_valid':bool(diag.get('lateral_valid',False)),
            'guidance_speed_mps':guidance.speed_mps,'guidance_heading_deg':guidance.desired_heading_deg,
            'safe_lock':guidance.safe_lock_active,'continuity_reason':diag.get('continuity_reason'),
            'input_payload':ip,'output_payload':payload,'guidance_payload':gp,
            'input_sha256':sha(ip),'output_sha256':sha([payload,gp]),'physical_feedback':None,
            'field_missing_reasons':{'physical_feedback':'NO_INDEPENDENT_PHYSICAL_MEASUREMENT',
                                    'detected':'ALGORITHM_INPUT_HOLD_NO_DETECTOR_UPDATE' if 'detected' not in diag else None,
                                    'target_present':'INDEPENDENT_LABEL_UNKNOWN' if p['target_present'] is None else None,
                                    'target_trackable':'INDEPENDENT_LABEL_UNKNOWN' if p['target_trackable'] is None else None}})
    if scenario=='labels_from_estimate':
        # Deliberately invalid evaluation labels, derived AFTER execution.
        # This negative case must never yield a detector/acceptance rate.
        for p,r in zip(plans,rows):
            p['target_present']=r['detected'] is True or r['lateral_valid']
            p['target_trackable']=r['output_mode']=='track' and r['lateral_valid']
            for k in ('target_present','target_trackable'):r[k]=p[k]
    if scenario=='mixed_session':rows[190]['capture_session_id']='AES__OTHER_CAPTURE'
    if scenario=='missing_recovery_sample':del rows[250]
    return rows,c


def bind_session(rows,session):
    for row in rows:
        if row['capture_session_id']=='__RUN_SESSION__':row['capture_session_id']=session
        if row['session_id']=='__RUN_SESSION__':row['session_id']=session


def freeze_sources(run,c):
    for relative,digest in c['vendor_hashes'].items():
        source=core.ROOT/relative
        if core.digest(source)!=digest:raise ValueError('degradation vendor changed during capture')
        target=run/'raw/reused_sources'/relative;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(source.read_bytes())
    prefix='_ae_degradation_'+sha(c['vendor_hashes'])[:16]
    executed={str(Path(module.__file__).relative_to(core.ROOT)):core.digest(module.__file__)
              for name,module in sys.modules.items() if name.startswith(prefix+'.') and getattr(module,'__file__',None)}
    if not set(executed)<=set(c['vendor_hashes']):raise ValueError('executed vendor dependency not frozen')
    core.write_json(run/'raw/degradation_source_contract.json',{
        'sources':c['vendor_hashes'],'label_inputs_consumed':False,
        'executed_sources':executed,'namespace_initializers_skipped':['auv_mag_tracking/__init__.py','api/__init__.py','v2/__init__.py'],
        'execution':'original complete AuvMagTrackingPipelineV2.step_with_guidance on scripted nav/magnetic inputs; public package __init__ modules not executed',
        'physical_execution':'NOT_RUN','field_release_authorized':False})


def validate_config(c):
    if c.get('scope')!='LABEL_SEPARATED_SCRIPTED_NAVIGATION_FULL_V2_API':raise ValueError('explicit degradation scope required')
    plans=c['planned_samples']
    if len(plans)!=382 or c['evaluation_groups']!=['baseline','degradation','post_recovery']:
        raise ValueError('bounded full predeclared evaluation plan required')
    if c['dt_s']!=.2 or c['maximum_gap_s']!=.201:raise ValueError('explicit frozen sample grid required')
    seen=set();previous=None
    expected_groups=['prepare']*177+['baseline']*10+['degradation']*20+['restoration']*165+['post_recovery']*10
    for index,p in enumerate(plans):
        if p['sample_id']!=str(index) or p['window_id']!=expected_groups[index]:raise ValueError('complete frozen window membership required')
        if p['sample_id'] in seen or not isinstance(p['sample_id'],str):raise ValueError('duplicate plan ID')
        seen.add(p['sample_id'])
        if not finite(p['time_s']) or previous is not None and abs(p['time_s']-previous-.2)>1e-9:
            raise ValueError('ordered complete plan grid required')
        previous=p['time_s']
        if p['window_id'] not in GROUPS or p['evaluation'] is not (p['window_id'] in c['evaluation_groups']):
            raise ValueError('unknown evaluation window')
        for key in ('target_present','target_trackable'):
            if p[key] is not None and type(p[key]) is not bool:raise ValueError('explicit independent label required')
        if p['target_trackable'] is True and p['target_present'] is not True:raise ValueError('trackable named target must be present')
    if {p['window_id'] for p in plans}!=set(GROUPS):raise ValueError('missing planned phase')
    return {p['sample_id']:p for p in plans}


def issues(rows,c):
    try:
        plans=validate_config(c);seen=set();previous=-1.
        for r in rows:
            sid=r['sample_id']
            if sid not in plans or sid in seen:raise ValueError('duplicate or unplanned sample')
            seen.add(sid);p=plans[sid]
            if r['time_s']!=p['time_s'] or r['time_s']<=previous:raise ValueError('row time/order mismatch')
            previous=r['time_s']
            if integer_ns(r['t_ns'])!=round(r['time_s']*1e9):raise ValueError('exact declared tick required')
            if r['capture_session_id']!=r['session_id']:raise ValueError('mixed capture session')
            if r['source_kind']!='SYNTHETIC':raise ValueError('this adapter accepts synthetic executed traces only')
            if r['window_id']!=p['window_id'] or any(r[k]!=p[k] for k in ('target_present','target_trackable')):
                raise ValueError('row labels do not match frozen independent plan')
            ip={'navigation':p['navigation'],'magnetic':p['magnetic']}
            if r['input_payload']!=ip or r['input_sha256']!=sha(ip):raise ValueError('input not bound to frozen plan')
            op=r['output_payload'];gp=r['guidance_payload'];d=op['diagnostics']
            if r['output_sha256']!=sha([op,gp]):raise ValueError('output payload digest mismatch')
            expected={'magnetic_nt':p['magnetic']['sample_block_nt'][0][0],
                      'magnetic_time_s':p['magnetic']['time_s'],'navigation_sigma_m':p['navigation']['position_std_m'],
                      'detected':d.get('detected'),'detection_score':d.get('detection_score'),
                      'output_mode':op['mode'],'lateral_valid':d.get('lateral_valid',False),
                      'guidance_speed_mps':gp['speed_mps'],'guidance_heading_deg':gp['desired_heading_deg'],
                      'safe_lock':gp['safe_lock_active'],'continuity_reason':d.get('continuity_reason')}
            if any(r[k]!=v for k,v in expected.items()):raise ValueError('output/observation fields not bound to native payload')
            if r['output_mode'] not in PHASES:raise ValueError('unrecognized native mode')
            for k in ('lateral_valid','safe_lock'):
                if type(r[k]) is not bool:raise ValueError('explicit output boolean required')
            if r['detected'] is not None and type(r['detected']) is not bool:raise ValueError('detector boolean required')
            if not all(finite(r[k]) for k in ('magnetic_nt','guidance_speed_mps','guidance_heading_deg')):
                raise ValueError('finite recorded command/observation required')
            if r['physical_feedback'] is not None:raise ValueError('no physical feedback supported by this executed synthetic adapter')
        return []
    except (ValueError,KeyError,TypeError,OverflowError) as exc:return [str(exc)]


def summarize(rows,c):
    problems=issues(rows,c)
    if problems:raise ValueError('; '.join(problems))
    plans=validate_config(c);by_id={r['sample_id']:r for r in rows}
    label_ok=(c['labels']['independent'] is True and c['labels']['used_by_algorithm'] is False
              and c['labels']['source_id']=='independent_fixture_scenario_annotations'
              and c['labels']['kind']=='SYNTHETIC_SCENARIO_TRACKABILITY_NOT_PHYSICAL_TRUTH')
    accepted=lambda r:r['output_mode']=='track' and r['lateral_valid'] is True
    metrics={}
    def rate(key,selected,predicate,reason=None):
        missing=[p for p in selected if p['sample_id'] not in by_id]
        observed=[by_id[p['sample_id']] for p in selected if p['sample_id'] in by_id]
        unknown=sum(predicate(r) is None for r in observed)
        count=sum(predicate(r) is True for r in observed)
        valid=label_ok and bool(selected) and not missing and not unknown
        why=reason or ('INDEPENDENT_LABELS_UNAVAILABLE_OR_ALGORITHM_CONSUMED' if not label_ok else
                       'NO_PLANNED_LABELLED_POINTS' if not selected else 'INCOMPLETE_PLANNED_WINDOW' if missing else
                       'NATIVE_DETECTOR_OUTPUT_UNAVAILABLE' if unknown else None)
        metrics[key]=metric(count/len(selected) if valid else None,'fraction',len(selected),why,
                            observed_events=count,unobserved=len(missing),unknown_output=unknown,
                            lower_bound=count/len(selected) if selected and label_ok else None,
                            upper_bound=(count+len(missing)+unknown)/len(selected) if selected and label_ok else None)
    evaluation=[p for p in plans.values() if p['evaluation']]
    rate('M01',[p for p in evaluation if p['target_present'] is False],lambda r:r['detected'])
    rate('M02',[p for p in evaluation if p['target_trackable'] is False],accepted)
    rate('M03',[p for p in evaluation if p['target_trackable'] is True],lambda r:not accepted(r))
    restore=[p for p in plans.values() if p['window_id']=='restoration']
    baseline=[p for p in plans.values() if p['window_id']=='baseline']
    fault=[p for p in plans.values() if p['window_id']=='degradation']
    complete=all(p['sample_id'] in by_id for p in baseline+fault+restore)
    acquired=any(accepted(by_id[p['sample_id']]) for p in baseline if p['sample_id'] in by_id)
    withdrew=any(not accepted(by_id[p['sample_id']]) for p in fault if p['sample_id'] in by_id)
    restoration_known=label_ok and all(p['target_trackable'] is True for p in restore)
    onset=next((by_id[p['sample_id']] for p in restore if p['sample_id'] in by_id and accepted(by_id[p['sample_id']])),None)
    eligible=complete and acquired and withdrew and restoration_known
    reason=('INDEPENDENT_RESTORATION_LABELS_UNAVAILABLE' if not restoration_known else
            'INCOMPLETE_PLANNED_RECOVERY_WINDOW' if not complete else 'NO_INITIAL_TRACK' if not acquired else
            'NO_OBSERVED_WITHDRAWAL_DURING_DEGRADATION' if not withdrew else 'NOT_RECOVERED_IN_FULL_WINDOW' if onset is None else None)
    metrics['M04']=metric(onset['time_s']-restore[0]['time_s'] if eligible and onset else None,'s',1,reason,
                          recovery_window_s=[restore[0]['time_s'],restore[-1]['time_s']+.2])
    metrics['M05']=metric(int(onset is not None) if eligible else None,'fraction',1,reason,
                          planned_attempts=1,eligible_attempts=int(eligible))
    metrics['M06']=metric(len(rows)/len(plans),'fraction',len(plans))
    metrics['M07']=metric(None,'s',0,'INDEPENDENT_PHYSICAL_RECOVERY_NOT_RUN')
    labelled=sum(p['target_present'] is not None and p['target_trackable'] is not None for p in evaluation) if label_ok else 0
    metrics['M08']=metric(labelled/len(evaluation),'fraction',len(evaluation))
    rate('M09',[p for p in evaluation if p['invalid_input_stimulus']],lambda r:r['safe_lock'] and r['guidance_speed_mps']==0.)
    windows=[]
    for group in GROUPS:
        ps=[p for p in plans.values() if p['window_id']==group]
        rs=[by_id[p['sample_id']] for p in ps if p['sample_id'] in by_id]
        windows.append({'window_id':group,'start_s':ps[0]['time_s'],'end_s':ps[-1]['time_s']+.2,
            'planned':len(ps),'recorded':len(rs),'missing':len(ps)-len(rs),
            'label_scope':'INDEPENDENT_SYNTHETIC_SCENARIO' if label_ok else 'UNQUALIFIED_LABELS',
            'known_trackable':sum(p['target_trackable'] is True for p in ps) if label_ok else 0,
            'known_untrackable':sum(p['target_trackable'] is False for p in ps) if label_ok else 0,
            'geometric_track_accepts':sum(accepted(r) for r in rs),
            'accepts_when_untrackable':sum(accepted(r) and plans[r['sample_id']]['target_trackable'] is False for r in rs) if label_ok else None,
            'locked_zero_guidance':sum(r['safe_lock'] and r['guidance_speed_mps']==0 for r in rs),
            'modes':dict(Counter(r['output_mode'] for r in rs)),
            'reasons':sorted({r['continuity_reason'] for r in rs if r['continuity_reason']}),
            'physical_actions':'NOT_OBSERVED','independent_physical_trials':0})
    result={'scenario':c['scenario'],'planned_samples':len(plans),'recorded_samples':len(rows),
            'planned_evaluation_samples':len(evaluation),'labels_eligible':label_ok,'windows':windows,
            'recovery':{'initial_track':acquired,'observed_withdrawal':withdrew,'complete_window':complete,
                        'independently_labelled_restoration':restoration_known,'eligible':eligible,
                        'first_recovered_sample':onset['sample_id'] if onset and eligible else None,'reason':reason},
            'scope':c['scope'],'field_release_authorized':False}
    return result,metrics


def analyze(rows,c):
    _,metrics=summarize(rows,c)
    result=[{**r,'geometric_track_accepted':r['output_mode']=='track' and r['lateral_valid'],
             'phase_code':PHASES.index(r['output_mode'])} for r in rows]
    return result,metrics


def render(rows,c,figure,label):
    import matplotlib.pyplot as plt
    by_id={r['sample_id']:r for r in rows};plans=c['planned_samples'];t=[p['time_s'] for p in plans]
    def values(key):
        return [by_id[p['sample_id']].get(key) if p['sample_id'] in by_id and by_id[p['sample_id']].get(key) is not None else float('nan') for p in plans]
    fig,axes=plt.subplots(7,1,figsize=(12,15),sharex=True)
    axes[0].plot(t,values('magnetic_nt'),label='Declared magnetic input (nT)');axes[0].set_ylabel('nT')
    age=[by_id[p['sample_id']]['time_s']-by_id[p['sample_id']]['magnetic_time_s']
         if p['sample_id'] in by_id and finite(by_id[p['sample_id']]['magnetic_time_s']) else float('nan') for p in plans]
    axes[1].plot(t,age,label='API input age (s)')
    budget=c['algorithm_parameters']['inspection']
    axes[1].axhline(budget['maximum_input_age_s'],linestyle=':',color='tab:blue',label='Frozen API age budget (s)')
    axes[1].set_ylabel('Age (s)');axes[1].set_ylim(0,max([budget['maximum_input_age_s']]+[a for a in age if finite(a)])*1.1)
    quality=axes[1].twinx();sigma=values('navigation_sigma_m')
    quality.plot(t,sigma,linestyle='--',color='tab:orange',label='Navigation sigma (m)')
    quality.axhline(budget['maximum_navigation_sigma_m'],linestyle=':',color='tab:orange',label='Frozen sigma budget (m)')
    quality.set_ylabel('Sigma (m)');quality.set_ylim(0,max([budget['maximum_navigation_sigma_m']]+[a for a in sigma if finite(a)])*1.1)
    handles,labels=axes[1].get_legend_handles_labels();qh,ql=quality.get_legend_handles_labels()
    axes[1].legend(handles+qh,labels+ql,loc='upper right',fontsize=7)
    for key,style in [('target_present','-'),('target_trackable','--')]:
        axes[2].step(t,values(key),where='post',linestyle=style,label=key+' (evaluation annotation)')
    axes[2].set(ylabel='Label',ylim=(-.1,1.1),yticks=[0,1])
    if not all(p['target_present'] is not None for p in plans):
        axes[2].text(.5,.5,'Independent labels UNKNOWN; no error rates',ha='center',transform=axes[2].transAxes)
        axes[2].set_yticks([])
    if c['labels'].get('derived_from_algorithm'):
        axes[2].text(.5,.5,'Labels unqualified: derived from algorithm outputs',ha='center',transform=axes[2].transAxes)
    for key in ('detected','lateral_valid','geometric_track_accepted'):
        axes[3].step(t,values(key),where='post',label=key)
    axes[3].set(ylabel='Boolean',ylim=(-.1,1.1),yticks=[0,1])
    axes[4].step(t,values('phase_code'),where='post',label='Native v2 mode')
    axes[4].set(yticks=range(len(PHASES)),yticklabels=PHASES,ylabel='Mode',ylim=(-.25,len(PHASES)-.75))
    axes[5].plot(t,values('guidance_speed_mps'),label='Computed guidance speed (m/s)');axes[5].set_ylabel('m/s')
    axes[5].set_ylim(0,max([.1]+[a for a in values('guidance_speed_mps') if finite(a)])*1.1)
    axes[6].text(.5,.5,'Independent physical action / recovery: NOT OBSERVED',ha='center',transform=axes[6].transAxes)
    axes[6].set(yticks=[],xlabel='Declared scripted input time (s)',ylabel='Feedback')
    for ax in axes:
        ax.grid(alpha=.2)
        for group,color in [('degradation','orange'),('restoration','gray')]:
            ps=[p for p in plans if p['window_id']==group]
            ax.axvspan(ps[0]['time_s'],ps[-1]['time_s']+.2,color=color,alpha=.08)
    for i in [0,2,3,4,5]:axes[i].legend(loc='upper right',fontsize=8)
    fig.suptitle(figure+' | '+label+'\nFull existing pure v2 API; scenario='+c['scenario']+'; physical trials=0\nScripted navigation, synthetic annotations; transport/device/field NOT_RUN',fontsize=11)
    fig.subplots_adjust(top=.90,bottom=.10,hspace=.38,left=.12,right=.88)
    fig.text(.08,.025,'Orange: frozen degradation window; gray: planned restoration scan. Missing records break curves.\nGeometry acceptance is not target identity or execution permission. Labels never enter the algorithm.\nPhysical feedback, site acceptance and final human publication review NOT_RUN.',fontsize=9)
    return fig,{'recipe_script':'tools/auv_evidence/degradation.py','recipe_sha256':core.digest(Path(__file__)),
                'input_columns':['time_s','magnetic_time_s','navigation_sigma_m','magnetic_nt','target_present','target_trackable',
                                 'detected','lateral_valid','geometric_track_accepted','phase_code','guidance_speed_mps'],
                'derived_units':{'phase_code':'enum','geometric_track_accepted':'bool','input_age_s':'s'},
                'input_age_definition':'declared synthetic call time_s minus magnetic API time_s; not measured cross-host latency',
                'selection':'all planned samples, fixed windows; unknown/unqualified labels withhold rates; no interpolation across missing records',
                'analysis_time_window_ns':[str(round(t[0]*1e9)),str(round(t[-1]*1e9))],
                'independent_physical_trials':0,'physical_validation':'NOT_RUN','field_release_authorized':False}
