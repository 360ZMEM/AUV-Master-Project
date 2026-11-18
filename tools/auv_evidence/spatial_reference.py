"""Explicit ENU spatial reference comparison; no alignment fit or device access.

Matrices act on column vectors. R_NL maps reference-local to navigation ENU,
R_LS maps the reference sensor to local, R_SB maps body FLU to sensor. The
independent body attitude is R_NB = R_NL R_LS R_SB. Navigation attitude never
enters the reference lever correction. Covariance is sensor-position only.
"""
from __future__ import annotations

from collections import Counter
import copy
import math

import numpy as np

from common.sensor_extrinsics import SensorExtrinsics, base_position_to_sensor_world, rpy_deg_to_matrix
from . import core
from .clocks import apply_map
from .external_reference import (calibration_reasons, declared, finite, navigation_plot_reasons,
                                 NAVIGATION_PLOT_FIELDS, SPATIAL_NAVIGATION_PLOT_FIELDS)
from .metrics import integer_ns, metric, wrapped_error_rad

ADAPTER = 'spatial_independent_reference_v1'
SCOPE = 'SPATIAL_BODY_ORIGIN_ENU_POSITION_AND_ATTITUDE'
FORMULA = ('M01/M02=position-eligible points and adjacent duration / full frozen plan; '
           'M03 horizontal RMSE, M04 eligible wrapped ENU yaw RMSE, M05 max horizontal error; '
           'M06/M07 declared position/yaw comparison bounds. M08 3D position RMSE; M09 vertical RMSE; '
           'M10 max 3D error; M11 SO(3) attitude RMSE; M12 max attitude bound; '
           'M13/M14 yaw/attitude point coverage and M15/M16 adjacent duration coverage. '
           'Separate quantity eligibility; unknown yaw is null, not zero. No fit/interpolation; '
           'independent reference attitude alone corrects the original 3D lever helper. '
           'Sensor covariance is not full body covariance or estimator CI; ENU up is not water depth.')
SCENARIOS = ('spatial_default', 'spatial_no_reference', 'spatial_dropout',
             'spatial_wrong_lever', 'spatial_estimate_as_reference', 'spatial_fitted_alignment',
             'spatial_unverified_clock', 'spatial_missing_navigation', 'spatial_missing_nav_attitude',
             'spatial_missing_nav_position', 'spatial_vertical', 'spatial_bad_rotation',
             'spatial_bad_covariance', 'spatial_outside_clock_map')
FIELDS = {
    'sample_id':'text', 'nav_east':'m', 'nav_north':'m', 'nav_up':'m',
    'nav_valid':'bool', 'nav_orientation_valid':'bool', 'nav_R_nb':'matrix_body_FLU_to_ENU',
    'nav_source_id':'text', 'nav_frame':'enum', 'nav_origin_id':'text', 'nav_body_frame':'enum',
    'reference_x':'m', 'reference_y':'m', 'reference_z':'m', 'reference_R_ls':'matrix_sensor_to_local',
    'reference_valid':'bool', 'reference_kind':'enum', 'reference_source_id':'text',
    'reference_independent':'bool', 'reference_used_by_navigation':'bool', 'reference_frame':'enum',
    'reference_sensor_frame':'text', 'reference_quality':'enum',
    'reference_covariance_local_m2':'symmetric_3x3_m2',
    'reference_position_bound_m':'m', 'reference_orientation_bound_rad':'rad',
    'reference_time_s':'s', 'clock_mapping_verified':'bool', 'clock_mapping_id':'text',
    'clock_mapping_bound_s':'s', 'reference_mapped_clock_id':'text', 'navigation_clock_id':'text',
    'reference_native_stamp_ns':'ns_string', 'navigation_native_stamp_ns':'ns_string',
    'reference_native_clock_id':'text', 'reference_native_boot_id':'text',
    'navigation_native_clock_id':'text','navigation_native_boot_id':'text',
}


def register_contract(experiment):
    """Append a variant; preserve the original planar fields, IDs and assets."""
    if experiment.get('id')!='AE-S4-03':raise ValueError('spatial contract belongs to AE-S4-03')
    experiment.setdefault('scope_variants',{})[ADAPTER]={
        'scope':SCOPE,'field_contract':dict(FIELDS),'metric_definition':FORMULA,
        'native_clock_binding_version':1,
        'renderer':'tools/auv_evidence/spatial_reference.py:render',
        'scenario_prefix':'spatial_','physical_validation':'NOT_RUN'}
    identifiers=experiment.setdefault('metric_ids',[])
    for i in range(1,17):
        name=f'AE-S4-03-M{i:02}'
        if name not in identifiers:identifiers.append(name)
    return experiment


def vector(value, length=3):
    if not isinstance(value,list) or len(value)!=length or not all(finite(v) for v in value):
        raise ValueError('explicit finite vector required')
    return np.array(value,dtype=float)


def matrix(value):
    if not isinstance(value,list) or len(value)!=3:
        raise ValueError('explicit finite 3x3 matrix required')
    return np.array([vector(row) for row in value])


def rotation(value):
    a=matrix(value)
    if not np.allclose(a.T@a,np.eye(3),rtol=0,atol=1e-9) or not math.isclose(float(np.linalg.det(a)),1.,abs_tol=1e-9,rel_tol=0):
        raise ValueError('proper SO(3) rotation required; no projection or normalization')
    return a


def covariance(value):
    a=matrix(value)
    if not np.array_equal(a,a.T) or np.any(np.diag(a)<0):
        raise ValueError('symmetric positive semidefinite covariance required')
    tolerance=1e-12*max(1.,float(np.max(np.diag(a))))
    eigenvalues=np.linalg.eigvalsh(a)
    if not np.isfinite(eigenvalues).all() or float(np.min(eigenvalues)) < -tolerance:
        raise ValueError('positive semidefinite covariance required')
    return a  # No fitted or projected covariance; tolerance is reported separately.


def angle(a,b):
    d=a@b.T
    sine=float(np.linalg.norm([d[2,1]-d[1,2],d[0,2]-d[2,0],d[1,0]-d[0,1]]))/2
    cosine=max(-1.,min(1.,(float(np.trace(d))-1)/2))
    return math.atan2(sine,cosine)


def yaw(a, minimum):
    projection=math.hypot(float(a[0,0]),float(a[1,0]))
    return (math.atan2(float(a[1,0]),float(a[0,0])) if projection>=minimum else None),projection


def validate_config(c):
    if c.get('adapter')!=ADAPTER or c.get('scope')!=SCOPE:
        raise ValueError('explicit spatial reference adapter and scope required')
    for key in ('maximum_adjacent_gap_s','maximum_association_s','maximum_clock_bound_s',
                'maximum_position_bound_m','maximum_orientation_bound_rad','maximum_heading_bound_rad',
                'speed_bound_mps','angular_rate_bound_radps'):
        if not finite(c.get(key)) or c[key]<=0:raise ValueError('positive finite spatial parameter required: '+key)
    if not finite(c.get('minimum_yaw_projection')) or not 0<c['minimum_yaw_projection']<=1:
        raise ValueError('declared positive horizontal yaw projection required')
    if not declared(c.get('navigation_origin_id')) or c.get('body_frame')!='BODY_FLU':
        raise ValueError('explicit ENU origin and BODY_FLU convention required')
    window=c.get('evaluation_window_s');planned=c.get('planned_samples')
    if not isinstance(window,list) or len(window)!=2 or not all(finite(v) for v in window) or window[0]<0 or window[0]>=window[1]:
        raise ValueError('ordered full evaluation window required')
    if (not isinstance(planned,list) or len(planned)<2 or any(not isinstance(p,dict) or not declared(p.get('sample_id')) or not finite(p.get('time_s')) for p in planned)
            or len({p['sample_id'] for p in planned})!=len(planned)
            or any(b['time_s']<=a['time_s'] for a,b in zip(planned,planned[1:]))
            or [planned[0]['time_s'],planned[-1]['time_s']]!=window):
        raise ValueError('unique ordered full-window planned samples required')
    t=c.get('transform')
    if not isinstance(t,dict) or any(k not in t for k in ('world_from_reference_R','sensor_from_body_R','translation_m','lever_body_m','from_frame')):
        raise ValueError('explicit spatial transform object and directions required')
    rotation(t['world_from_reference_R']);rotation(t['sensor_from_body_R'])
    vector(t['translation_m']);vector(t['lever_body_m'])
    for key in ('position_bound_m','orientation_bound_rad','lever_bound_m'):
        if not finite(t.get(key)) or t[key]<0:raise ValueError('nonnegative calibration bound required: '+key)
    if not declared(t.get('sensor_frame')):raise ValueError('explicit sensor frame required')
    # Reuse the existing integer-nanosecond affine map contract, not float epochs.
    if 'navigation_origin_ns' not in c:raise ValueError('native navigation origin required')
    integer_ns(c['navigation_origin_ns'])
    if not declared(c.get('evaluation_clock_id')) or not declared(c.get('clock_mapping_id')):
        raise ValueError('explicit evaluation clock and mapping identity required')
    if type(c.get('native_clock_binding_version')) is not int or c['native_clock_binding_version']!=1:
        raise ValueError('explicit native navigation clock binding version required')
    for key in ('navigation_native_clock_id','navigation_native_boot_id'):
        if not declared(c.get(key)):raise ValueError('known native navigation clock/boot required: '+key)
    m=c.get('reference_clock_map')
    if not isinstance(m,dict) or any(k not in m for k in ('device_origin_ns','reference_origin_ns','observed_interval_ns','clock_id','boot_id')):
        raise ValueError('explicit observed reference clock map required')
    if not declared(m['clock_id']) or not declared(m['boot_id']):raise ValueError('known native reference clock and boot required')
    if m.get('reference_clock_id')!=c['navigation_native_clock_id'] or m.get('reference_boot_id')!=c['navigation_native_boot_id']:
        raise ValueError('clock map target must bind the declared native navigation clock and boot')
    for key in ('device_origin_ns','reference_origin_ns'):integer_ns(m[key])
    if (not finite(m.get('slope')) or m['slope']<=0 or not finite(m.get('relative_intercept_ns'))
            or any(not finite(m.get(k)) or m[k]<0 for k in ('pair_error_bound_ns','residual_max_ns'))):
        raise ValueError('bounded affine reference clock map required')
    interval=m['observed_interval_ns']
    if not isinstance(interval,list) or len(interval)!=2 or integer_ns(interval[0])>=integer_ns(interval[1]):raise ValueError('ordered observed clock interval required')
    return planned,t


def common_reasons(r,c,t):
    reasons=calibration_reasons(c,t)
    if (r.get('reference_kind') not in {'EXTERNAL_REFERENCE','SYNTHETIC_EXTERNAL_REFERENCE'}
            or r.get('reference_independent') is not True or r.get('reference_used_by_navigation') is not False
            or not all(declared(r.get(k)) for k in ('nav_source_id','reference_source_id'))
            or r.get('nav_source_id')==r.get('reference_source_id')):reasons.append('REFERENCE_NOT_INDEPENDENT')
    if (r.get('reference_kind')=='SYNTHETIC_EXTERNAL_REFERENCE' or str(t.get('provenance_id')).startswith('NUMERIC_FIXTURE')) and r.get('source_kind','SYNTHETIC')!='SYNTHETIC':
        reasons.append('NUMERIC_FIXTURE_CANNOT_BE_REAL_REFERENCE')
    if r.get('reference_valid') is not True or r.get('reference_quality')!='VALID':reasons.append('REFERENCE_MISSING_OR_BAD_QUALITY')
    if r.get('reference_frame')!=t['from_frame'] or r.get('reference_sensor_frame')!=t['sensor_frame']:
        reasons.append('REFERENCE_FRAME_MISMATCH')
    if r.get('nav_frame')!='ENU' or r.get('nav_origin_id')!=c['navigation_origin_id'] or r.get('nav_body_frame')!=c['body_frame']:
        reasons.append('NAVIGATION_FRAME_OR_ORIGIN_MISMATCH')
    if (r.get('clock_mapping_verified') is not True or r.get('clock_mapping_id')!=c['clock_mapping_id']
            or r.get('navigation_clock_id')!=c['evaluation_clock_id']
            or r.get('reference_mapped_clock_id')!=c['evaluation_clock_id']
            or not finite(r.get('clock_mapping_bound_s')) or not 0<=r['clock_mapping_bound_s']<=c['maximum_clock_bound_s']):
        reasons.append('REFERENCE_CLOCK_MAPPING_UNVERIFIED')
    if (r.get('navigation_native_clock_id')!=c['navigation_native_clock_id']
            or r.get('navigation_native_boot_id')!=c['navigation_native_boot_id']):
        reasons.append('NAVIGATION_NATIVE_CLOCK_OR_BOOT_MISMATCH')
    try:
        mapped=apply_map(r['reference_native_stamp_ns'],c['reference_clock_map'],clock_id=r['reference_native_clock_id'],boot_id=r['reference_native_boot_id'])
        origin=integer_ns(c['navigation_origin_ns'])
        ref_s=(integer_ns(mapped['reference_ns'])-origin)/1e9
        nav_s=(integer_ns(r['navigation_native_stamp_ns'])-origin)/1e9
        if not finite(r.get('reference_time_s')) or abs(ref_s-r['reference_time_s'])>1.1e-9 or abs(nav_s-r['time_s'])>1.1e-9:
            reasons.append('NATIVE_CLOCK_AND_ANALYSIS_COORDINATE_MISMATCH')
        if not finite(r.get('clock_mapping_bound_s')) or r['clock_mapping_bound_s']*1e9+1e-9<mapped['error_bound_ns']:
            reasons.append('REFERENCE_CLOCK_BOUND_UNDERSTATED')
    except (KeyError,TypeError,ValueError,OverflowError):reasons.append('NATIVE_REFERENCE_CLOCK_MAP_INVALID_OR_OUTSIDE_CALIBRATION')
    if not finite(r.get('reference_time_s')) or abs(r['reference_time_s']-r['time_s'])>c['maximum_association_s']:
        reasons.append('REFERENCE_TOO_OLD_OR_UNASSOCIATED')
    key='reference_orientation_bound_rad'
    if not finite(r.get(key)) or not 0<=r[key]<=c['maximum_orientation_bound_rad']:
        reasons.append('REFERENCE_BOUND_MISSING_OR_TOO_LARGE:'+key)
    return reasons


NULL_FIELDS=('reference_body_east','reference_body_north','reference_body_up','reference_body_heading',
             'reference_body_R_nb','reference_covariance_enu_m2','position_error_m','position_error_3d_m',
             'vertical_error_m','heading_error_rad','orientation_error_rad','reference_comparison_bound_m',
             'heading_comparison_bound_rad','orientation_comparison_bound_rad','nav_heading')


def evaluate(r,c,t):
    out={**r,**dict.fromkeys(NULL_FIELDS), 'eligible':False,'orientation_eligible':False,'heading_eligible':False}
    reasons=common_reasons(r,c,t)
    try:rls=rotation(r.get('reference_R_ls'))
    except (ValueError,TypeError,np.linalg.LinAlgError):reasons.append('REFERENCE_ROTATION_INVALID')
    pos_reasons=[];ori_reasons=[];heading_reasons=[]
    try:local=vector([r.get(k) for k in ('reference_x','reference_y','reference_z')])
    except (ValueError,TypeError):pos_reasons.append('REFERENCE_POSITION_INVALID')
    try:cov=covariance(r.get('reference_covariance_local_m2'))
    except (ValueError,TypeError,np.linalg.LinAlgError):pos_reasons.append('REFERENCE_COVARIANCE_NOT_POSITIVE_SEMIDEFINITE')
    if not finite(r.get('reference_position_bound_m')) or not 0<=r['reference_position_bound_m']<=c['maximum_position_bound_m']:
        pos_reasons.append('REFERENCE_BOUND_MISSING_OR_TOO_LARGE:reference_position_bound_m')
    if r.get('nav_valid') is not True or not all(finite(r.get(k)) for k in ('nav_east','nav_north','nav_up')):
        pos_reasons.append('NO_VALID_ENU_NAVIGATION_POSITION')
    try:
        nav=rotation(r.get('nav_R_nb'))
        if r.get('nav_orientation_valid') is not True:raise ValueError('attitude not observed')
    except (ValueError,TypeError,np.linalg.LinAlgError):ori_reasons.append('NO_VALID_NAVIGATION_ATTITUDE')
    if not reasons:
        rnl=rotation(t['world_from_reference_R']);rsb=rotation(t['sensor_from_body_R']);rnb=rnl@rls@rsb
        dt=abs(r['reference_time_s']-r['time_s'])+r['clock_mapping_bound_s']
        angular=min(math.pi,r['reference_orientation_bound_rad']+t['orientation_bound_rad']+c['angular_rate_bound_radps']*dt)
        chord=2*math.sin(angular/2)
        ref_yaw,q=yaw(rnb,c['minimum_yaw_projection'])
        out.update(reference_body_R_nb=rnb.tolist(),reference_body_heading=ref_yaw,
                   orientation_comparison_bound_rad=angular,association_time_bound_s=dt)
        # Missing position/covariance does not erase independently valid attitude.
        ref_position_ok=not any(reason.startswith('REFERENCE_') for reason in pos_reasons)
        if ref_position_ok:
            extrinsic=SensorExtrinsics(vector(t['lever_body_m']),rsb)
            with np.errstate(over='ignore',invalid='ignore'):
                body=rnl@local+vector(t['translation_m'])-base_position_to_sensor_world([0.,0.,0.],rnb,extrinsic)
                cov_n=rnl@cov@rnl.T
            bound=r['reference_position_bound_m']+t['position_bound_m']+t['lever_bound_m']+math.hypot(*t['lever_body_m'])*chord+c['speed_bound_mps']*dt
            if not np.isfinite(body).all() or not np.isfinite(cov_n).all() or not math.isfinite(bound):
                pos_reasons.append('NONFINITE_TRANSFORM_RESULT')
            else:
                out.update(reference_body_east=float(body[0]),reference_body_north=float(body[1]),reference_body_up=float(body[2]),
                           reference_covariance_enu_m2=cov_n.tolist(),reference_comparison_bound_m=bound)
            if not pos_reasons:
                delta=[r[k]-float(v) for k,v in zip(('nav_east','nav_north','nav_up'),body)]
                e3=math.hypot(*delta)
                if not math.isfinite(e3):pos_reasons.append('NONFINITE_POSITION_ERROR')
                else:out.update(eligible=True,position_error_m=math.hypot(*delta[:2]),position_error_3d_m=e3,vertical_error_m=delta[2])
        if not ori_reasons:
            nav_yaw,_=yaw(nav,c['minimum_yaw_projection'])
            out.update(orientation_eligible=True,orientation_error_rad=angle(nav,rnb),nav_heading=nav_yaw)
            if ref_yaw is None or nav_yaw is None:heading_reasons.append('YAW_FORWARD_PROJECTION_TOO_SMALL')
            elif chord>=q:heading_reasons.append('REFERENCE_YAW_BOUND_UNRESOLVED')
            else:
                hbound=math.asin(chord/q)
                if hbound>c['maximum_heading_bound_rad']:heading_reasons.append('REFERENCE_YAW_BOUND_TOO_LARGE')
                else:out.update(heading_eligible=True,heading_error_rad=wrapped_error_rad(nav_yaw,ref_yaw),heading_comparison_bound_rad=hbound)
    out['reference_exclusion_reasons']=reasons+pos_reasons
    out['orientation_exclusion_reasons']=reasons+ori_reasons
    out['heading_exclusion_reasons']=reasons+ori_reasons+heading_reasons
    return out


def analyze(records,c):
    planned,t=validate_config(c);by_id={};domains=set()
    for r in records:
        sid=r.get('sample_id')
        if not declared(sid) or sid in by_id:raise ValueError('duplicate or invalid spatial sample identity')
        by_id[sid]=r
        domains.add(tuple(r.get(k) for k in ('session_id','source_kind','host_id','boot_id','clock_id','nav_source_id','reference_source_id',
            'navigation_clock_id','reference_mapped_clock_id','clock_mapping_id','reference_native_clock_id','reference_native_boot_id',
            'navigation_native_clock_id','navigation_native_boot_id','nav_origin_id','reference_sensor_frame')))
    if len(domains)>1:raise ValueError('mixed spatial measurement source/session/frame/clock domain')
    if set(by_id)-{p['sample_id'] for p in planned}:raise ValueError('unplanned spatial sample')
    rows=[]
    for p in planned:
        if p['sample_id'] not in by_id:
            missing=['MISSING_PLANNED_NAVIGATION_SAMPLE']
            rows.append({**p,**dict.fromkeys(NULL_FIELDS),'t_ns':str(round(p['time_s']*1e9)),
                'record_id':'MISSING_PLANNED:'+p['sample_id'],'timestamp_kind':'PLANNED_GRID_NOT_OBSERVATION',
                'missing_planned_observation':True,'session_id':records[0].get('session_id') if records else None,
                'eligible':False,'orientation_eligible':False,'heading_eligible':False,
                'reference_exclusion_reasons':missing,'orientation_exclusion_reasons':missing,'heading_exclusion_reasons':missing})
        else:
            r=by_id[p['sample_id']]
            if not finite(r.get('time_s')) or abs(r['time_s']-p['time_s'])>1e-9:raise ValueError('sample time differs from frozen grid')
            rows.append(evaluate(r,c,t))
    pos=[r for r in rows if r['eligible']];ori=[r for r in rows if r['orientation_eligible']];heading=[r for r in rows if r['heading_eligible']]
    def intervals(key):return [{'start_s':a['time_s'],'end_s':b['time_s']} for a,b in zip(rows,rows[1:]) if a[key] and b[key] and b['time_s']-a['time_s']<=c['maximum_adjacent_gap_s']]
    duration=c['evaluation_window_s'][1]-c['evaluation_window_s'][0]
    def coverage(key):
        windows=intervals(key);seconds=sum(w['end_s']-w['start_s'] for w in windows)
        return metric(seconds/duration,'fraction',duration,valid_duration_s=seconds,valid_intervals=windows)
    def rms(group,key):return math.hypot(*(r[key] for r in group))/math.sqrt(len(group)) if group else None
    m={'M01':metric(len(pos)/len(planned),'fraction',len(planned),eligible_samples=len(pos)), 'M02':coverage('eligible'),
       'M13':metric(len(heading)/len(planned),'fraction',len(planned),eligible_samples=len(heading)),
       'M14':metric(len(ori)/len(planned),'fraction',len(planned),eligible_samples=len(ori)),
       'M15':coverage('heading_eligible'),'M16':coverage('orientation_eligible')}
    for key,value,unit,group in [('M03',rms(pos,'position_error_m'),'m',pos),('M04',rms(heading,'heading_error_rad'),'rad',heading),
        ('M05',max((r['position_error_m'] for r in pos),default=None),'m',pos),('M06',max((r['reference_comparison_bound_m'] for r in pos),default=None),'m',pos),
        ('M07',max((r['heading_comparison_bound_rad'] for r in heading),default=None),'rad',heading),('M08',rms(pos,'position_error_3d_m'),'m',pos),
        ('M09',rms(pos,'vertical_error_m'),'m',pos),('M10',max((r['position_error_3d_m'] for r in pos),default=None),'m',pos),
        ('M11',rms(ori,'orientation_error_rad'),'rad',ori),('M12',max((r['orientation_comparison_bound_rad'] for r in ori),default=None),'rad',ori)]:
        m[key]=metric(value,unit,len(group),'NO_VALID_INDEPENDENT_REFERENCE_FOR_QUANTITY' if value is None else None,
                      planned_samples=len(planned),claim_scope='conditional spatial comparison; no field acceptance or estimator confidence interval')
    return rows,m


def summary(rows,metrics,c):
    return {'planned_samples':len(c['planned_samples']),'eligible_samples':sum(r['eligible'] for r in rows),
        'orientation_eligible_samples':sum(r['orientation_eligible'] for r in rows),'heading_eligible_samples':sum(r['heading_eligible'] for r in rows),
        'reference_exclusions':dict(Counter(reason for r in rows for reason in r['reference_exclusion_reasons'])),
        'orientation_exclusions':dict(Counter(reason for r in rows for reason in r['orientation_exclusion_reasons'])),
        'heading_exclusions':dict(Counter(reason for r in rows for reason in r['heading_exclusion_reasons'])),
        'valid_intervals':metrics['M02']['valid_intervals'],'metrics':metrics,'calibration':c['transform'],
        'alignment_estimated_from_evaluation':False,'scope':c['scope'],
        'uncertainty_scope':'sensor-position covariance only, PSD tolerance 1e-12*max(1,max diagonal); separate declared comparison bounds; no estimator CI',
        'vertical_scope':'ENU up relative to declared origin; not depth below a verified water surface'}


def fixture(scenario='spatial_default'):
    if scenario not in SCENARIOS:raise ValueError('unknown spatial reference fixture')
    from .external_reference import fixture as planar_fixture
    raw,c=planar_fixture();c=copy.deepcopy(c)
    c.update(adapter=ADAPTER,scope=SCOPE,scenario=scenario,maximum_orientation_bound_rad=.2,angular_rate_bound_radps=.5,
             minimum_yaw_projection=.05,navigation_origin_id='NUMERIC_FIXTURE_ENU_ORIGIN',body_frame='BODY_FLU',
             native_clock_binding_version=1,navigation_native_clock_id='fixture_navigation_native_clock',navigation_native_boot_id='fixture_navigation_native_boot')
    c['reference_clock_map'].update(reference_clock_id=c['navigation_native_clock_id'],reference_boot_id=c['navigation_native_boot_id'])
    c.pop('yaw_rate_bound_radps')
    t=c['transform'];t.pop('yaw_rad');t.pop('sensor_yaw_in_body_rad');t.pop('heading_bound_rad')
    t.update(world_from_reference_R=[[0.,-1.,0.],[0.,0.,-1.],[1.,0.,0.]],sensor_from_body_R=[[-1.,0.,0.],[0.,-1.,0.],[0.,0.,1.]],
             translation_m=[10.,-3.,4.],lever_body_m=[1.,.2,-.3],orientation_bound_rad=.005,lever_bound_m=.003,sensor_frame='FIXTURE_SENSOR')
    rnl=rotation(t['world_from_reference_R']);rsb=rotation(t['sensor_from_body_R'])
    bias=rpy_deg_to_matrix([0.,0.,math.degrees(.02)])
    for i,r in enumerate(raw):
        body=np.array([float(i),.5*i,-2.-.2*i])
        rnb=rpy_deg_to_matrix([15.,90. if scenario=='spatial_vertical' else -20.,179. if i%2==0 else -179.])
        local=rnl.T@(base_position_to_sensor_world(body,rnb,SensorExtrinsics(vector(t['lever_body_m']),rsb))-vector(t['translation_m']))
        for key in ('nav_heading','reference_heading','reference_cov_xx','reference_cov_xy','reference_cov_yy','reference_heading_bound_rad'):r.pop(key)
        r.update(nav_east=float(body[0]+.3),nav_north=float(body[1]+.4),nav_up=float(body[2]-.2),nav_R_nb=(bias@rnb).tolist(),nav_orientation_valid=True,
                 nav_origin_id=c['navigation_origin_id'],nav_body_frame='BODY_FLU',reference_x=float(local[0]),reference_y=float(local[1]),reference_z=float(local[2]),
                 reference_R_ls=(rnl.T@rnb@rsb.T).tolist(),reference_sensor_frame=t['sensor_frame'],reference_orientation_bound_rad=.01,
                 navigation_native_clock_id=c['navigation_native_clock_id'],navigation_native_boot_id=c['navigation_native_boot_id'],
                 reference_covariance_local_m2=[[.01,0.,0.],[0.,.04,0.],[0.,0.,.09]])
    if scenario=='spatial_no_reference':
        for r in raw:r.update(reference_valid=False,reference_quality='NOT_RECORDED',reference_R_ls=None,reference_x=None,reference_y=None,reference_z=None)
    if scenario=='spatial_dropout':
        for r in raw[2:5]:r.update(reference_valid=False,reference_quality='DROPOUT')
    if scenario=='spatial_wrong_lever':t.update(verified=False,lever_body_m=[-1.,-.2,.3])
    if scenario=='spatial_estimate_as_reference':
        for r in raw:r.update(reference_source_id=r['nav_source_id'],reference_independent=False,reference_used_by_navigation=True,reference_kind='INTERNAL_ESTIMATE')
    if scenario=='spatial_fitted_alignment':t.update(fit_scope='EVALUATED_TRACK_FIT',calibration_window_s=[0.,6.])
    if scenario=='spatial_unverified_clock':
        for r in raw:r['clock_mapping_verified']=False
    if scenario=='spatial_missing_navigation':del raw[3]
    if scenario=='spatial_missing_nav_attitude':
        for r in raw:r.update(nav_R_nb=None,nav_orientation_valid=False)
    if scenario=='spatial_missing_nav_position':
        for r in raw:r.update(nav_east=None,nav_north=None,nav_up=None,nav_valid=False)
    if scenario=='spatial_bad_rotation':
        for r in raw:r['reference_R_ls']=[[1.,0.,0.],[0.,1.,0.],[0.,0.,-1.]]
    if scenario=='spatial_bad_covariance':
        for r in raw:r['reference_covariance_local_m2']=[[1.,2.,0.],[2.,1.,0.],[0.,0.,1.]]
    if scenario=='spatial_outside_clock_map':
        for r in raw:r['reference_native_stamp_ns']='1800000010000000001'
    for r in raw:
        r['field_missing_reasons']={k:'SYNTHETIC_NOT_RECORDED:'+scenario for k in FIELDS if r.get(k) is None}
    return raw,c


def render(rows,c,figure,caption):
    validate_config(c)
    from tools import thesis_plot_style as style
    import matplotlib.pyplot as plt
    style.apply_thesis_style(layout='full')
    nan=float('nan');plotted=[]
    for r in rows:
        if plotted and r['time_s']-plotted[-1]['time_s']>c['maximum_adjacent_gap_s']:
            plotted.append({'time_s':(r['time_s']+plotted[-1]['time_s'])/2})
        plotted.append(r)
    nav_mask=[not navigation_plot_reasons(r,c,spatial=True) for r in plotted]
    def values(key):
        return [r.get(key) if finite(r.get(key)) and (key not in ('nav_east','nav_north','nav_up') or nav_mask[i]) else nan
                for i,r in enumerate(plotted)]
    time=values('time_s');series=[]
    if figure.endswith('F01'):
        fig,axes=plt.subplots(2,1,figsize=(6.8,6.7))
        for x,y,label,fmt in [('nav_east','nav_north','内部导航原点','o--'),('reference_body_east','reference_body_north','独立参考原点','x-')]:
            axes[0].plot(values(x),values(y),fmt,ms=3,label=label);series.append({'x':x,'y':y})
        axes[0].set(xlabel='ENU 东向 / m',ylabel='ENU 北向 / m');axes[0].set_aspect('equal',adjustable='datalim')
        for key,label,fmt in [('nav_up','内部导航原点','o--'),('reference_body_up','独立参考原点','x-')]:
            axes[1].plot(time,values(key),fmt,ms=3,label=label);series.append({'x':'time_s','y':key})
        axes[1].set(xlabel='映射评价时间 / s',ylabel='ENU 上向 / m')
        if not any(finite(v) for key in ('nav_east','reference_body_east') for v in values(key)):
            axes[0].text(.5,.5,'无可用原点坐标',ha='center',transform=axes[0].transAxes);axes[0].set_xticks([]);axes[0].set_yticks([])
        time_axes=[axes[1]]
    else:
        fig,axes=plt.subplots(4,1,figsize=(6.8,8.3),sharex=True)
        fields=[('position_error_3d_m','reference_comparison_bound_m','三维误差 / m'),
                ('orientation_error_rad','orientation_comparison_bound_rad','姿态夹角 / rad'),
                ('heading_error_rad','heading_comparison_bound_rad','航向误差 / rad')]
        for ax,(field,bound,label) in zip(axes,fields):
            ax.plot(time,values(field),'o-',ms=3,label='条件误差')
            ax.plot(time,values(bound),'x--',ms=3,label='声明参考比较界')
            if field=='heading_error_rad':ax.plot(time,[-v for v in values(bound)],'x--',ms=3,color='C1')
            ax.set_ylabel(label);series.extend([{'x':'time_s','y':field},{'x':'time_s','y':bound}])
            if not any(finite(r.get(field)) for r in rows):
                ax.text(.98,1.03,'本量不可评价；保留空缺',ha='right',va='bottom',fontsize=8,transform=ax.transAxes);ax.set_yticks([])
        for level,key in enumerate(('eligible','orientation_eligible','heading_eligible')):
            for valid,marker in ((True,'o'),(False,'x')):
                selected=[r for r in rows if r[key]==valid]
                axes[3].scatter([r['time_s'] for r in selected],[level]*len(selected),marker=marker,s=12,color='C'+str(level))
            for a,b in zip(rows,rows[1:]):
                if a[key] and b[key] and b['time_s']-a['time_s']<=c['maximum_adjacent_gap_s']:
                    axes[3].hlines(level+.18,a['time_s'],b['time_s'],lw=2,color='C'+str(level))
            series.append({'x':'time_s','y':key})
        axes[3].set(ylim=(-.4,2.5),yticks=[0,1,2],yticklabels=['位置','姿态','航向'],ylabel='有效性',xlabel='映射评价时间 / s')
        time_axes=list(axes)
    lo,hi=c['evaluation_window_s'];pad=.03*(hi-lo)
    for ax in time_axes:ax.set_xlim(lo-pad,hi+pad)
    for i,ax in enumerate(axes):
        ax.grid(alpha=.2);ax.text(-.10,1.02,f'({chr(97+i)})',transform=ax.transAxes)
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.55,.95),ncol=2,fontsize=8)
    fig.suptitle(figure+'：空间独立参考 / '+caption.split(';')[0],fontsize=10,y=.995)
    fig.subplots_adjust(left=.17,right=.97,top=.88,bottom=.14,hspace=.42)
    fig.text(.09,.025,'全部计划点保留；位置、姿态、航向分别统计，断测不补线。\nENU上向不是已核水深；比较界不是估计器置信区间，实物未验证。',fontsize=8)
    columns={'time_s',*(s['x'] for s in series),*(s['y'] for s in series)}
    if figure.endswith('F01'):columns.update((*NAVIGATION_PLOT_FIELDS,*SPATIAL_NAVIGATION_PLOT_FIELDS))
    return fig,{'input_columns':sorted(columns),
        'series_columns':series,'selection':'All frozen planned samples; no fitting, interpolation or bridging invalid/long intervals',
        'navigation_position_qualification':[{'sample_id':r.get('sample_id'),'time_s':r['time_s'],
            'exclusion_reasons':navigation_plot_reasons(r,c,spatial=True)} for r in rows] if figure.endswith('F01') else None,
        'navigation_identity_scope':'Own declared ENU origin/BODY_FLU, source, explicit native navigation clock/boot and time coordinate; reference validity independent',
        'scope':SCOPE,'caption':caption,'calibration_id':c['transform']['id'],
        'derived_units':{**{k:'m' for k in ('nav_up','reference_body_east','reference_body_north','reference_body_up','position_error_3d_m','reference_comparison_bound_m')},
                         **{k:'rad' for k in ('orientation_error_rad','orientation_comparison_bound_rad','heading_error_rad','heading_comparison_bound_rad')},
                         **{k:'bool' for k in ('eligible','orientation_eligible','heading_eligible')},'time_s':'s'},
        'heading_bound_display':'Both positive and negative declared yaw bound; no yaw when projection/bound invalid',
        'export_formats':['pdf','png'],'export_dpi':600,'recipe_script':'tools/auv_evidence/spatial_reference.py',
        'recipe_sha256':core.digest(__file__),'style_sha256':core.digest(core.ROOT/'tools/thesis_plot_style.py'),
        'physical_trials':0,'field_release_authorized':False}
