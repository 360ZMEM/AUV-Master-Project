"""File-only directed-polyline observations using existing repository geometry.

This evaluates logged navigation against a planned route. It does not execute
guidance, prove independent navigation accuracy or authorize vehicle control.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

from . import core
from .metrics import integer_ns,metric,wrapped_error_rad

sys.path.insert(0,str(core.ROOT/'AUV-Master-Mag/src'))
from auv_mag_tracking import math_utils as native

ADAPTER='directed_polyline_observation_v1'
MAX_COORDINATE_M=1e8
SOURCE_FILES=('AUV-Master-Mag/src/auv_mag_tracking/math_utils.py','AUV-Master-Mag/src/auv_mag_tracking/__init__.py')
SCENARIOS=tuple('polyline_'+s for s in ('turns','crossing','revisit','near_parallel','missing_point','gap','reanchor',
    'unknown_anchor','ambiguous_window','invalid_navigation','manual_intervention','early_abort','teleport','backtrack',
    'unknown_clock','bad_units','bad_geometry','bad_source_version'))
FIELDS={'sample_id':'text','task_id':'text','route_id':'text','nav_east':'m','nav_north':'m','nav_heading':'rad',
    'nav_valid':'bool','frame':'enum','nav_mapped_t_ns':'ns_string','nav_mapping_verified':'bool','nav_mapping_id':'text',
    'nav_mapping_error_ns':'ns_string','task_state':'enum','autonomy_allowed':'bool','intervention':'bool',
    'heading_command':'rad','speed_setpoint':'m/s','anchor_event_id':'text_or_null','terminal_event_id':'text_or_null',
    'terminal_event_kind':'enum_or_null','terminal_event_verified':'bool',
    'fixture_declared_progress_m':'m','fixture_declared_segment':'count'}
FORMULA=('Legacy M01 remains north-axis RMSE for the old declared-segment recipe, and is null for this polyline variant. '
 'M02 counts marked intervention samples, not independent events; null on missing planned records. M03 is documented '
 'unassisted task outcome only with a verified terminal event, all planned observations and qualified route association/coverage; '
 'an explicit abort/failure remains false. M04=planar finite-directed-route distance RMSE over ALL frozen evaluation points '
 'including holds/manual/corrections, null if any association is missing; not absolute navigation accuracy. '
 'M05=wrapped navigation-to-local-route-heading RMSE on the full planned grid, null at unresolved corners/missing headings. '
 'M06=qualified position associations/all planned points. M07=point-occupied route arc cells/all frozen route cells, no '
 'interpolation or gap bridging. M08=recorded/all planned points. M09=RMS adjacent wrapped heading-command rate rad/s '
 'on the complete planned grid; missing samples withdraw the value. M10=observed verified task termination minus planned '
 'start seconds, including abort, not successful completion time. M11=null physical autonomous task success NOT_RUN. '
 'M12=qualified heading comparisons/all planned points. M13=global-vs-windowed arc disagreement/all planned points '
 'only with complete associations; disagreement is not a physical misclassification rate. Generator progress/segment '
 'annotations never enter either runtime projection. Source code, route, initial/reanchor events, clocks and all samples '
 'are frozen before analysis; conservative loss needs an explicit predeclared task anchor to resume.')


def finite(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def fingerprint(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def source_hashes():return {p:core.digest(core.ROOT/p) for p in SOURCE_FILES}


def fixture(scenario='polyline_turns'):
    if scenario not in SCENARIOS:raise ValueError('unknown directed-polyline scenario')
    points=[[0.,0.],[5.,0.],[5.,3.],[1.,6.]]
    if scenario in {'polyline_crossing','polyline_ambiguous_window'}:points=[[-3.,-3.],[3.,3.],[-3.,3.],[3.,-3.]]
    if scenario=='polyline_revisit':points=[[0.,0.],[6.,0.],[6.,1.],[0.,1.],[0.,0.],[6.,0.]]
    if scenario=='polyline_near_parallel':points=[[0.,0.],[8.,0.],[8.,.4],[0.,.4]]
    lengths=[math.dist(a,b) for a,b in zip(points,points[1:])];total=sum(lengths)
    count=math.ceil(total/.25)+1;duration=(count-1)*.25
    plans=[{'sample_id':str(i),'t_ns':str(i*250_000_000)} for i in range(count)]
    config={'adapter':ADAPTER,'scenario':scenario,'scope':'LOGGED_NAVIGATION_VS_DECLARED_DIRECTED_PLANAR_ROUTE_ONLY',
      'task_id':'fixture_task','route_id':'fixture_route','route_vertices_enu_m':points,'route_sha256':fingerprint(points),
      'planned_samples':plans,'evaluation_window_ns':['0',str(round(duration*1e9))],
      'anchors':[{'event_id':'planned_start','t_ns':'0','progress_m':0.,'verified':True,'source':'PREDECLARED_TASK_PLAN'}],
      'maximum_gap_s':.4,'maximum_speed_mps':2.,'backtrack_slack_m':.35,'forward_slack_m':.35,
      'association_limit_m':.6,'ambiguity_distance_m':.15,'ambiguity_arc_separation_m':.5,
      'corridor_half_width_m':.5,'coverage_cell_m':.5,'completion_tolerance_m':.3,
      'maximum_source_age_ns':'100000000','maximum_mapping_error_ns':'1000000',
      'mapping_id':'NUMERIC_EXACT_FIXTURE_MAPPING','source_hashes':source_hashes(),
      'threshold_source':'Illustrative frozen association/coverage gates; no approved field thresholds',
      'runtime_annotation_policy':'fixture_declared_progress_m/segment are generator audit labels, NEVER projection inputs',
      'physical_trials':0,'field_release_authorized':False}
    rows=[]
    for i,plan in enumerate(plans):
        progress=total*i/(count-1)
        if scenario=='polyline_backtrack' and i>count//2:progress=max(0.,2*total*(count//2)/(count-1)-progress)
        segment=0;local=progress
        while segment<len(lengths)-1 and local>lengths[segment]:local-=lengths[segment];segment+=1
        a,b=points[segment],points[segment+1];dx=(b[0]-a[0])/lengths[segment];dy=(b[1]-a[1])/lengths[segment]
        offset=.25 if scenario=='polyline_near_parallel' else .2
        x=a[0]+local*dx-offset*dy;y=a[1]+local*dy+offset*dx;heading=math.atan2(dy,dx)
        rows.append({'sample_id':str(i),'t_ns':plan['t_ns'],'time_s':i*.25,'task_id':config['task_id'],'route_id':config['route_id'],
          'nav_east':x,'nav_north':y,'nav_heading':heading+.02,'nav_valid':True,'frame':'ENU',
          'nav_mapped_t_ns':plan['t_ns'],'nav_mapping_verified':True,'nav_mapping_id':config['mapping_id'],'nav_mapping_error_ns':'0',
          'task_state':'COMPLETED' if i==count-1 else 'TRACK','autonomy_allowed':True,'intervention':False,
          'heading_command':heading,'speed_setpoint':1.,'anchor_event_id':'planned_start' if i==0 else None,
          'terminal_event_id':'fixture_terminal' if i==count-1 else None,'terminal_event_kind':'COMPLETED' if i==count-1 else None,
          'terminal_event_verified':i==count-1,'fixture_declared_progress_m':progress,'fixture_declared_segment':segment})
    middle=count//2
    if scenario in {'polyline_gap','polyline_reanchor'}:rows=[r for i,r in enumerate(rows) if i not in range(middle,middle+3)]
    if scenario=='polyline_missing_point':rows.pop(middle)
    if scenario=='polyline_reanchor':
        i=middle+3;event={'event_id':'planned_reanchor','t_ns':plans[i]['t_ns'],'progress_m':total*i/(count-1),
                         'verified':True,'source':'PREDECLARED_TASK_PLAN'}
        config['anchors'].append(event);next(r for r in rows if r['sample_id']==str(i))['anchor_event_id']=event['event_id']
    if scenario=='polyline_unknown_anchor':config['anchors'][0]['verified']=False
    if scenario=='polyline_ambiguous_window':config.update(maximum_speed_mps=100.,forward_slack_m=100.,backtrack_slack_m=100.)
    if scenario=='polyline_invalid_navigation':rows[middle]['nav_valid']=False
    if scenario=='polyline_manual_intervention':
        for r in rows[middle:middle+3]:r.update(intervention=True,autonomy_allowed=False,task_state='HOLD',speed_setpoint=0.)
    if scenario=='polyline_early_abort':
        rows=rows[:middle+1];rows[-1].update(task_state='ABORTED',terminal_event_id='fixture_abort',terminal_event_kind='ABORTED',terminal_event_verified=True)
    if scenario=='polyline_teleport':rows[middle].update(nav_east=points[-1][0],nav_north=points[-1][1])
    if scenario=='polyline_unknown_clock':
        for r in rows:r['nav_mapping_verified']=False
    if scenario=='polyline_bad_geometry':config['route_vertices_enu_m'][1]=points[0].copy();config['route_sha256']=fingerprint(config['route_vertices_enu_m'])
    if scenario=='polyline_bad_source_version':config['source_hashes'][SOURCE_FILES[0]]='0'*64
    for r in rows:r['units']=dict(FIELDS)
    if scenario=='polyline_bad_units':rows[middle]['units']['nav_east']='cm'
    return rows,config


def freeze_sources(run,config):
    hashes=source_hashes()
    for name,sha in hashes.items():
        target=run/'raw/route_sources'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((core.ROOT/name).read_bytes())
        if core.digest(target)!=sha:raise ValueError('route native source changed while freezing')
    core.write_json(run/'raw/route_source_contract.json',{'source_hashes':hashes,'declared_source_hashes':config['source_hashes'],
      'native_module_file':str(native.__file__),'executed_apis':['build_polyline_projection_cache','nearest_point_on_polyline',
      'nearest_point_on_polyline_within_progress','closest_point_on_segment'],'scope':'Existing pure geometry only; guidance/control and transport NOT_RUN'})


def issues(rows,c):
    errors=[]
    try:
        vertices=c['route_vertices_enu_m']
        if not 2<=len(vertices)<=1000 or any(not isinstance(v,list) or len(v)!=2 or not all(finite(x) and abs(x)<=MAX_COORDINATE_M for x in v) for v in vertices):raise ValueError('INVALID_ROUTE_VERTICES')
        if any(math.dist(a,b)<1e-4 for a,b in zip(vertices,vertices[1:])):raise ValueError('DEGENERATE_ROUTE_SEGMENT')
        if fingerprint(vertices)!=c['route_sha256']:raise ValueError('ROUTE_HASH_MISMATCH')
        if c['source_hashes']!=source_hashes():raise ValueError('NATIVE_SOURCE_VERSION_MISMATCH')
        plans=c['planned_samples'];ids=[p['sample_id'] for p in plans];times=[integer_ns(p['t_ns']) for p in plans]
        if not 2<=len(plans)<=20000 or any(not isinstance(x,str) or not x for x in ids) or len(ids)!=len(set(ids)) or any(t<0 for t in times) or any(b<=a for a,b in zip(times,times[1:])):raise ValueError('INVALID_PLANNED_GRID')
        if [str(times[0]),str(times[-1])]!=c['evaluation_window_ns']:raise ValueError('INVALID_EVALUATION_WINDOW')
        for key in ('maximum_gap_s','maximum_speed_mps','backtrack_slack_m','forward_slack_m','association_limit_m',
                    'ambiguity_distance_m','ambiguity_arc_separation_m','corridor_half_width_m','coverage_cell_m','completion_tolerance_m'):
            if not finite(c[key]) or c[key]<=0:raise ValueError('INVALID_GATE:'+key)
        if integer_ns(c['maximum_source_age_ns'])<0 or integer_ns(c['maximum_mapping_error_ns'])<0:raise ValueError('INVALID_CLOCK_BOUND')
        if (core.ROOT/SOURCE_FILES[0]).resolve()!=Path(native.__file__).resolve():raise ValueError('WRONG_NATIVE_MODULE_PATH')
        if len({a['event_id'] for a in c['anchors']})!=len(c['anchors']):raise ValueError('DUPLICATE_ANCHOR_EVENT')
        for a in c['anchors']:
            if type(a['verified']) is not bool or a['source']!='PREDECLARED_TASK_PLAN' or not finite(a['progress_m']) or not 0<=a['progress_m']<=sum(math.dist(x,y) for x,y in zip(vertices,vertices[1:])):raise ValueError('INVALID_ANCHOR')
            if integer_ns(a['t_ns']) not in times:raise ValueError('ANCHOR_OUTSIDE_PLANNED_GRID')
        seen=set();domains=set()
        domain_fields=('session_id','clock_id','boot_id','host_id','source_id')
        file_observations=any(any(key in row for key in domain_fields) for row in rows)
        for r in rows:
            if file_observations:
                for key in domain_fields:
                    value=r.get(key)
                    if not isinstance(value,str) or not value.strip() or value.strip().upper() in {'UNKNOWN','UNVERIFIED','NONE'}:
                        raise ValueError('UNVERIFIED_OBSERVATION_DOMAIN:'+key)
            for field in ('sample_id','task_id','route_id','nav_mapping_id'):
                if not isinstance(r[field],str) or not r[field]:raise ValueError('INVALID_ID:'+field)
            for field in ('anchor_event_id','terminal_event_id'):
                if r[field] is not None and (not isinstance(r[field],str) or not r[field]):raise ValueError('INVALID_EVENT_ID:'+field)
            if r['sample_id'] not in ids or r['sample_id'] in seen:raise ValueError('UNPLANNED_OR_DUPLICATE_SAMPLE')
            seen.add(r['sample_id'])
            if integer_ns(r['t_ns'])!=times[ids.index(r['sample_id'])]:raise ValueError('PLANNED_TIME_MISMATCH')
            if r['frame']!='ENU' or r['task_id']!=c['task_id'] or r['route_id']!=c['route_id']:raise ValueError('TASK_ROUTE_OR_FRAME_MISMATCH')
            if r['task_state'] not in {'SEARCH','TRACK','HOLD','COMPLETED','ABORTED','FAILURE'}:raise ValueError('UNKNOWN_TASK_STATE')
            if r['anchor_event_id'] is not None and not any(a['event_id']==r['anchor_event_id'] and a['t_ns']==r['t_ns'] for a in c['anchors']):raise ValueError('UNDECLARED_ANCHOR_EVENT')
            for k in ('nav_mapped_t_ns','nav_mapping_error_ns'):integer_ns(r[k])
            if integer_ns(r['nav_mapping_error_ns'])<0:raise ValueError('NEGATIVE_MAPPING_BOUND')
            domains.add(tuple(r.get(k) for k in ('session_id','clock_id','boot_id','host_id','source_id')))
        if len(domains)>1:raise ValueError('MIXED_OBSERVATION_DOMAIN')
        if [integer_ns(r['t_ns']) for r in rows]!=sorted(integer_ns(r['t_ns']) for r in rows):raise ValueError('OBSERVATIONS_NOT_ORDERED')
        terminal=[r for r in rows if r['terminal_event_id'] is not None]
        if len(terminal)>1 or any(r['terminal_event_kind'] not in {'COMPLETED','ABORTED','FAILURE'} or r['task_state']!=r['terminal_event_kind'] for r in terminal):raise ValueError('INCONSISTENT_TERMINAL_EVENT')
    except (KeyError,TypeError,ValueError,OverflowError) as exc:errors.append(str(exc))
    return errors


def _progress_in_window(progress,lo,hi):
    """Roundoff-sized interval tolerance only, never a physical error bound."""
    if not all(math.isfinite(v) for v in (progress,lo,hi)):return False
    tolerance=max(1e-9,8*math.ulp(max(abs(progress),abs(lo),abs(hi))))
    return lo-tolerance<=progress<=hi+tolerance


def _ambiguous(point,cache,lo,hi,best_progress,best_distance,best_index,c):
    # Separate scalar native segment projections audit the vectorized winner.
    for i,length in enumerate(cache.segment_lengths_m):
        if abs(i-best_index)<=1:continue  # A connected corner is not a remote branch.
        start=float(cache.cumulative_length_m[i]);a=max(lo,start);b=min(hi,start+float(length))
        if b<a:continue
        pa=cache.segment_starts_xy[i]+(a-start)/length*cache.segment_vectors_xy[i]
        pb=cache.segment_starts_xy[i]+(b-start)/length*cache.segment_vectors_xy[i]
        q,u=native.closest_point_on_segment(point,pa,pb);s=a+u*(b-a)
        if np.linalg.norm(point-q)<=best_distance+c['ambiguity_distance_m'] and abs(s-best_progress)>c['ambiguity_arc_separation_m']:return True
    return False


def analyze(records,c):
    problems=issues(records,c)
    if problems:raise ValueError('; '.join(problems))
    cache=native.build_polyline_projection_cache(np.array(c['route_vertices_enu_m'],dtype=float));total=float(cache.cumulative_length_m[-1])
    observed={r['sample_id']:r for r in records};result=[];last=None;anchors={a['event_id']:a for a in c['anchors']}
    for plan in c['planned_samples']:
        original=observed.get(plan['sample_id']);r=copy.deepcopy(original) if original else {
          **{k:(records[0].get(k) if records else None) for k in core.COMMON},
          **{k:None for k in FIELDS},**plan,'record_id':'MISSING:'+plan['sample_id'],
          'source_file':None,'source_offset':None,'source_stamp_ns':None,'receive_monotonic_ns':None,'receive_utc_ns':None,
          'timestamp_kind':'PLANNED_NOT_OBSERVED','value_valid':False,'missing_reason':'PLANNED_POINT_NOT_RECORDED',
          'time_s':integer_ns(plan['t_ns'])/1e9,'missing_planned_observation':True,'analysis_valid':False}
        r.update(route_distance_m=None,route_cross_track_m=None,route_progress_m=None,global_distance_m=None,global_progress_m=None,
                 route_heading_error_rad=None,projection_east=None,projection_north=None,association_valid=False,association_reason=None,
                 allowed_progress_min_m=None,allowed_progress_max_m=None,task_state_code={'SEARCH':0,'TRACK':1,'HOLD':2,'COMPLETED':3,'ABORTED':4,'FAILURE':5}.get(r.get('task_state')))
        stamp=integer_ns(plan['t_ns']);reason=None
        if original is None:reason='PLANNED_POINT_NOT_RECORDED';last=None
        elif r['nav_valid'] is not True or not all(finite(r[k]) and abs(r[k])<=MAX_COORDINATE_M for k in ('nav_east','nav_north')):reason='NAVIGATION_INVALID';last=None
        elif r['nav_mapping_verified'] is not True or r['nav_mapping_id']!=c['mapping_id'] or integer_ns(r['nav_mapping_error_ns'])>integer_ns(c['maximum_mapping_error_ns']):reason='NAVIGATION_CLOCK_UNVERIFIED';last=None
        elif not 0<=stamp-integer_ns(r['nav_mapped_t_ns'])<=integer_ns(c['maximum_source_age_ns']):reason='NAVIGATION_SOURCE_TIME_INVALID';last=None
        if reason is None:
            point=np.array([r['nav_east'],r['nav_north']]);global_result=native.nearest_point_on_polyline(point,cache)
            r.update(global_distance_m=global_result[2],global_progress_m=global_result[3])
            anchor=anchors.get(r['anchor_event_id'])
            if anchor and anchor['verified']:last=(stamp,anchor['progress_m'])
            if last is None:reason='NO_VERIFIED_TASK_ANCHOR'
            elif (stamp-last[0])/1e9>c['maximum_gap_s']:reason='ASSOCIATION_GAP_REQUIRES_ANCHOR';last=None
            else:
                dt=(stamp-last[0])/1e9;lo=max(0.,last[1]-c['backtrack_slack_m']-c['maximum_speed_mps']*dt)
                hi=min(total,last[1]+c['forward_slack_m']+c['maximum_speed_mps']*dt)
                r.update(allowed_progress_min_m=lo,allowed_progress_max_m=hi)
                if hi<=lo:reason='EMPTY_ADMISSIBLE_PROGRESS_WINDOW'
                else:
                    q,tangent,distance,progress,index=native.nearest_point_on_polyline_within_progress(point,cache,lo,hi)
                    if not _progress_in_window(progress,lo,hi):raise ValueError('native progress escaped audited window')
                    if distance>c['association_limit_m']:reason='OUTSIDE_ASSOCIATION_CORRIDOR'
                    elif _ambiguous(point,cache,lo,hi,progress,distance,index,c):reason='AMBIGUOUS_DIRECTED_BRANCH'
                    else:
                        delta=point-q;r.update(route_distance_m=distance,route_cross_track_m=float(tangent[0]*delta[1]-tangent[1]*delta[0]),
                            route_progress_m=progress,projection_east=float(q[0]),projection_north=float(q[1]),association_valid=True)
                        corner=any(abs(progress-float(s))<=1e-8 for s in cache.cumulative_length_m[1:-1])
                        if finite(r['nav_heading']) and not corner:r['route_heading_error_rad']=wrapped_error_rad(r['nav_heading'],math.atan2(tangent[1],tangent[0]))
                        last=(stamp,progress)
                if reason:last=None
        r['association_reason']=reason;result.append(r)
    n=len(result);valid=[r for r in result if r['association_valid']];recorded=len(observed);complete=len(valid)==n
    headings=[r['route_heading_error_rad'] for r in result if r['route_heading_error_rad'] is not None]
    cell_count=math.ceil(total/c['coverage_cell_m']);cells={min(cell_count-1,int(r['route_progress_m']/c['coverage_cell_m'])) for r in valid if r['route_distance_m']<=c['corridor_half_width_m']}
    terminal=next((r for r in result if r.get('terminal_event_id') and r['terminal_event_verified'] is True),None)
    outcome=None;outcome_reason='NO_VERIFIED_TASK_TERMINAL_EVENT'
    if terminal:
        if terminal['terminal_event_kind'] in {'ABORTED','FAILURE'}:outcome=False;outcome_reason=None
        elif recorded<n or not complete:outcome_reason='INCOMPLETE_PLANNED_OBSERVATION_OR_ASSOCIATION'
        elif any(type(r['autonomy_allowed']) is not bool or type(r['intervention']) is not bool for r in result):outcome_reason='AUTHORITY_OR_INTERVENTION_UNRECORDED'
        else:
            outcome=bool(terminal['sample_id']==result[-1]['sample_id'] and all(r['autonomy_allowed'] and not r['intervention'] for r in result) and len(cells)==cell_count and
                         terminal['route_progress_m']>=total-c['completion_tolerance_m'])
            outcome_reason=None
    rates=[]
    if recorded==n and all(finite(r['heading_command']) for r in result):
        rates=[wrapped_error_rad(b['heading_command'],a['heading_command'])/((integer_ns(b['t_ns'])-integer_ns(a['t_ns']))/1e9) for a,b in zip(result,result[1:])]
    rmse=lambda values:math.sqrt(sum(x*x for x in values)/len(values))
    metrics={'M01':metric(None,'m',n,'LEGACY_NORTH_AXIS_METRIC_NOT_APPLICABLE_TO_POLYLINE'),
      'M02':metric(sum(r['intervention'] for r in result) if recorded==n and all(type(r['intervention']) is bool for r in result) else None,'count',n,None if recorded==n and all(type(r['intervention']) is bool for r in result) else 'MISSING_PLANNED_INTERVENTION_OBSERVATIONS'),
      'M03':metric(outcome,'bool',1,outcome_reason),
      'M04':metric(rmse([r['route_distance_m'] for r in valid]) if complete else None,'m',n,None if complete else 'INCOMPLETE_ROUTE_ASSOCIATION',reference='Declared directed finite route; not independent position truth'),
      'M05':metric(rmse(headings) if len(headings)==n else None,'rad',n,None if len(headings)==n else 'MISSING_OR_CORNER_AMBIGUOUS_HEADING'),
      'M06':metric(len(valid)/n,'fraction',n,qualified=len(valid)),
      'M07':metric(len(cells)/cell_count,'fraction',cell_count,occupied_cells=sorted(cells),coverage_kind='Observed sample occupancy only; no continuous route traversal inferred'),
      'M08':metric(recorded/n,'fraction',n,recorded=recorded),
      'M09':metric(rmse(rates) if rates else None,'rad/s',n-1,None if rates else 'INCOMPLETE_COMMAND_GRID'),
      'M10':metric((integer_ns(terminal['t_ns'])-integer_ns(c['evaluation_window_ns'][0]))/1e9 if terminal else None,'s',1,None if terminal else 'NO_VERIFIED_TERMINAL_EVENT',meaning='Observed termination duration, including failure; not successful completion time'),
      'M11':metric(None,'bool',1,'INDEPENDENT_PHYSICAL_AUTONOMOUS_TASK_NOT_RUN'),
      'M12':metric(len(headings)/n,'fraction',n),
      'M13':metric(sum(abs(r['global_progress_m']-r['route_progress_m'])>c['ambiguity_arc_separation_m'] for r in valid)/n if complete else None,'fraction',n,None if complete else 'INCOMPLETE_ASSOCIATION',meaning='Algorithm disagreement, not branch error versus physical truth')}
    return result,metrics


def summary(rows,c):
    from collections import Counter
    return {'scope':c['scope'],'planned_samples':len(c['planned_samples']),'recorded_samples':sum(not r.get('missing_planned_observation') for r in rows),
      'association_reasons':dict(Counter(r['association_reason'] for r in rows if r['association_reason'])),
      'source_hashes':c['source_hashes'],'generator_annotations_used_by_projection':False,'physical_trials':0,'field_release_authorized':False}


def render(rows,c,figure,source_kind):
    from tools import thesis_plot_style as style
    import matplotlib.pyplot as plt
    style.apply_thesis_style(layout='full')
    vertices=np.array(c['route_vertices_enu_m']);t=[integer_ns(r['t_ns'])/1e9 for r in rows]
    values=lambda key:[r.get(key) if r.get(key) is not None else float('nan') for r in rows]
    if figure=='AE-S5-01-F01':
        fig,axes=plt.subplots(2,1,figsize=(6.8,7.2))
        axes[0].plot(vertices[:,0],vertices[:,1],'k--',lw=1.2,label='预定有向折线')
        axes[0].plot(values('nav_east'),values('nav_north'),label='记录导航输入',lw=1.1)
        bad=[r for r in rows if not r['association_valid'] and finite(r.get('nav_east')) and finite(r.get('nav_north'))]
        if bad:axes[0].scatter([r['nav_east'] for r in bad],[r['nav_north'] for r in bad],marker='x',s=18,color=style.WARNING,label='关联未确认')
        manual=[r for r in rows if r.get('intervention')]
        if manual:axes[0].scatter([r['nav_east'] for r in manual],[r['nav_north'] for r in manual],marker='s',facecolors='none',edgecolors='black',s=24,label='标记人工干预')
        axes[0].set_aspect('equal',adjustable='datalim');axes[0].set_xlabel('东向 / m');axes[0].set_ylabel('北向 / m');axes[0].legend(fontsize=8,loc='best')
        axes[1].plot(t,values('global_progress_m'),ls='--',label='全局最近投影（诊断）')
        axes[1].plot(t,values('route_progress_m'),label='受限进度关联')
        axes[1].set_ylabel('路线弧长 / m');axes[1].set_xlabel('冻结评价坐标 / s');axes[1].legend(fontsize=8)
        axes[1].set_xlim(t[0],t[-1])
        if not any(r['association_valid'] for r in rows):axes[1].text(.98,.08,'受限进度无合格关联',ha='right',va='bottom',transform=axes[1].transAxes,fontsize=8)
        if not any(r['global_progress_m'] is not None for r in rows):axes[1].set_yticks([])
    elif figure=='AE-S5-01-F02':
        fig,axes=plt.subplots(5,1,figsize=(6.8,8.8),sharex=True)
        axes[0].plot(t,values('route_distance_m'),label='有界有限路线距离')
        axes[0].plot(t,values('global_distance_m'),ls='--',label='全局最近距离（诊断）');axes[0].set_ylabel('距离 / m');axes[0].set_ylim(bottom=0);axes[0].legend(fontsize=8)
        if not any(r['route_distance_m'] is not None for r in rows):axes[0].text(.02,.08,'受限路线距离不可评价',transform=axes[0].transAxes,fontsize=8)
        if not any(r['global_distance_m'] is not None for r in rows):axes[0].set_yticks([])
        axes[1].plot(t,values('route_heading_error_rad'),label='导航与局部切向之差');axes[1].set_ylabel('航向差 / rad')
        if not any(r['route_heading_error_rad'] is not None for r in rows):
            axes[1].text(.5,.5,'无合格航向比较',ha='center',transform=axes[1].transAxes);axes[1].set_yticks([])
        axes[2].plot(t,values('heading_command'),label='记录航向设定值');axes[2].set_ylabel('设定值 / rad')
        axes[3].step(t,values('task_state_code'),where='post',label='记录任务状态')
        axes[3].set_yticks([0,1,2,3,4,5],['搜索','跟踪','保持','完成','中止','失败']);axes[3].set_ylim(-.3,5.4);axes[3].set_ylabel('日志状态')
        axes[4].step(t,[int(r['autonomy_allowed']) if r.get('autonomy_allowed') is not None else float('nan') for r in rows],where='post',ls='--',label='记录自主许可')
        axes[4].step(t,[int(r['intervention']) if r.get('intervention') is not None else float('nan') for r in rows],where='post',ls=':',label='人工标记')
        axes[4].set_yticks([0,1],['否','是']);axes[4].set_ylim(-.3,1.4);axes[4].set_ylabel('日志标志')
        axes[4].legend(fontsize=8,loc='upper left');axes[-1].set_xlabel('冻结评价坐标 / s')
        for ax in axes:ax.set_xlim(t[0],t[-1])
    else:raise ValueError('unknown route figure')
    for i,ax in enumerate(axes):ax.text(-.095,1.03,f'({chr(97+i)})',transform=ax.transAxes,fontsize=9)
    fig.suptitle(figure+'：有向路线日志评估 / '+source_kind,fontsize=10)
    fig.subplots_adjust(left=.16,right=.97,top=.92,bottom=.14,hspace=.68 if len(axes)==2 else .5)
    fig.text(.10,.035,'全计划点保留；缺测与歧义不补线、不默认为成功。\n仅执行既有纯几何；未执行控制器、ROS 或实物自主任务。',fontsize=8)
    return fig,{'input_columns':list(FIELDS)+['route_distance_m','route_progress_m','global_progress_m','association_valid'],
      'derived_units':{'route_distance_m':'m','route_progress_m':'m','global_progress_m':'m','route_heading_error_rad':'rad'},
      'analysis_time_window_ns':c['evaluation_window_ns'],'export_formats':['pdf','png'],'export_dpi':600,
      'recipe_script':'tools/auv_evidence/route_following.py','recipe_sha256':core.digest(__file__),
      'style_sha256':core.digest(core.ROOT/'tools/thesis_plot_style.py'),
      'selection':'Complete frozen grid, nan breaks for missing/invalid association; no survivor-only aggregate or independent real navigation truth',
      'native_geometry_sources':c['source_hashes'],'physical_trials':0,'field_release_authorized':False}
