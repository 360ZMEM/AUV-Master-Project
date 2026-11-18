"""Declared, file-only planar reference comparison; never fits an evaluated track.

Only body-origin horizontal ENU position and ENU yaw are supported. Native
reference sensor poses are transformed by a separately frozen calibration.
No interpolation, extrapolation, auto frame discovery or device access occurs.
"""
from __future__ import annotations

from collections import Counter
import math

from .metrics import independent_rmse, integer_ns, metric, wrapped_error_rad
from .clocks import apply_map,known_clock_identity

SCENARIOS = ('default', 'no_reference', 'reference_dropout', 'wrong_lever',
             'estimate_as_reference', 'fitted_alignment', 'unverified_clock', 'missing_navigation')
FIELDS = {
    'sample_id':'text', 'nav_east':'m', 'nav_north':'m', 'nav_heading':'rad',
    'nav_valid':'bool', 'nav_source_id':'text', 'nav_frame':'enum',
    'reference_x':'m', 'reference_y':'m', 'reference_heading':'rad',
    'reference_time_s':'s', 'reference_valid':'bool', 'reference_kind':'enum',
    'reference_source_id':'text', 'reference_independent':'bool', 'reference_used_by_navigation':'bool',
    'reference_frame':'enum', 'reference_quality':'enum',
    'reference_cov_xx':'m2', 'reference_cov_xy':'m2', 'reference_cov_yy':'m2',
    'reference_position_bound_m':'m', 'reference_heading_bound_rad':'rad',
    'clock_mapping_verified':'bool', 'clock_mapping_id':'text', 'clock_mapping_bound_s':'s',
    'reference_mapped_clock_id':'text', 'navigation_clock_id':'text',
    'reference_native_stamp_ns':'ns_string', 'navigation_native_stamp_ns':'ns_string',
    'reference_native_clock_id':'text', 'reference_native_boot_id':'text',
}


def finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def declared(v):
    return known_clock_identity(v)


def rotate(x, y, angle):
    c, s = math.cos(angle), math.sin(angle)
    return c*x-s*y, s*x+c*y


def fixture(scenario='default'):
    if isinstance(scenario,str) and scenario.startswith('spatial_'):
        from .spatial_reference import fixture as spatial_fixture
        return spatial_fixture(scenario)
    if scenario not in SCENARIOS:
        raise ValueError('unknown external reference scenario')
    config = {
        'scenario':scenario, 'seed':42, 'scope':'PLANAR_HORIZONTAL_BODY_ORIGIN_ENU_ONLY',
        'evaluation_window_s':[0., 6.],
        'planned_samples':[{'sample_id':str(i), 'time_s':float(i)} for i in range(7)],
        'maximum_adjacent_gap_s':1.01, 'maximum_association_s':.05,
        'maximum_clock_bound_s':.01, 'maximum_position_bound_m':1.,
        'maximum_heading_bound_rad':.2,
        'speed_bound_mps':2., 'yaw_rate_bound_radps':.5,
        'navigation_origin_ns':'1700000000000000001', 'clock_mapping_id':'fixture_exact_map',
        'evaluation_clock_id':'fixture_monotonic',
        'reference_clock_map':{'device_origin_ns':'1800000000000000001',
            'reference_origin_ns':'1700000000000000001','slope':1.,'relative_intercept_ns':0.,
            'pair_error_bound_ns':0.,'residual_max_ns':0.,
            'observed_interval_ns':['1800000000000000001','1800000006050000001'],
            'clock_id':'fixture_reference_clock','boot_id':'fixture_reference_boot',
            'bound_scope':'numeric exact mapping within frozen observed interval; not real synchronization'},
        'transform':{'id':'NUMERIC_FIXTURE_CALIBRATION', 'verified':True,
                     'from_frame':'FIXTURE_REFERENCE_LOCAL', 'to_frame':'ENU',
                     'yaw_rad':math.pi/2, 'translation_m':[10., -3.],
                     'lever_body_m':[1., 0.], 'sensor_yaw_in_body_rad':0.,
                     'position_bound_m':.02, 'heading_bound_rad':.005,
                     'fit_scope':'SEPARATE_CALIBRATION', 'calibration_window_s':[-20., -10.],
                     'provenance_id':'NUMERIC_FIXTURE_NOT_REAL_DEVICE_CALIBRATION'},
        'threshold_source':'synthetic association/quality gates only; field acceptance UNSET',
    }
    rows = []
    for i in range(7):
        # Body heading crosses +/-pi; sensor displaced along body's +x axis.
        heading = math.pi-.1 if i % 2 == 0 else -math.pi+.1
        east, north = float(i), .5*i
        dx, dy = rotate(1., 0., heading)
        x, y = rotate(east+dx-10., north+dy+3., -math.pi/2)
        rows.append({
            'sample_id':str(i), 'time_s':float(i), 't_ns':str(i*1_000_000_000),
            'nav_east':east+.3, 'nav_north':north+.4,
            'nav_heading':wrapped_error_rad(heading+.02, 0), 'nav_valid':True,
            'nav_source_id':'fixture_internal_estimator', 'nav_frame':'ENU',
            'reference_x':x, 'reference_y':y, 'reference_heading':heading-math.pi/2,
            'reference_time_s':float(i), 'reference_valid':True,
            'reference_kind':'SYNTHETIC_EXTERNAL_REFERENCE',
            'reference_source_id':'fixture_independent_reference', 'reference_independent':True,
            'reference_used_by_navigation':False, 'reference_frame':'FIXTURE_REFERENCE_LOCAL',
            'reference_quality':'VALID', 'reference_cov_xx':.01, 'reference_cov_xy':0., 'reference_cov_yy':.04,
            'reference_position_bound_m':.1, 'reference_heading_bound_rad':.01,
            'clock_mapping_verified':True, 'clock_mapping_id':'fixture_exact_map', 'clock_mapping_bound_s':1e-9,
            'reference_mapped_clock_id':'fixture_monotonic', 'navigation_clock_id':'fixture_monotonic',
            'navigation_native_stamp_ns':str(1_700_000_000_000_000_001+i*1_000_000_000),
            'reference_native_stamp_ns':str(1_800_000_000_000_000_001+i*1_000_000_000),
            'reference_native_clock_id':'fixture_reference_clock','reference_native_boot_id':'fixture_reference_boot',
        })
    if scenario == 'no_reference':
        for r in rows:
            r.update(reference_valid=False, reference_x=None, reference_y=None,
                     reference_heading=None, reference_quality='NOT_RECORDED')
    if scenario == 'reference_dropout':
        for r in rows[2:5]:
            r.update(reference_valid=False, reference_x=None, reference_y=None,
                     reference_heading=None, reference_quality='DROPOUT')
    if scenario == 'wrong_lever':
        config['transform']['verified'] = False  # Do not infer the correct lever from the evaluated track.
        config['transform']['lever_body_m'] = [-1., 0.]
    if scenario == 'estimate_as_reference':
        for r in rows:
            r.update(reference_source_id=r['nav_source_id'], reference_used_by_navigation=True,
                     reference_kind='INTERNAL_ESTIMATE', reference_independent=False)
    if scenario == 'fitted_alignment':
        config['transform']['fit_scope'] = 'EVALUATED_TRACK_FIT'
        config['transform']['calibration_window_s'] = [0., 6.]
    if scenario == 'unverified_clock':
        for r in rows:r['clock_mapping_verified'] = False
    if scenario == 'missing_navigation':
        del rows[3]  # Kept in planned_samples and both coverage denominators.
    return rows, config


def validate_config(c):
    if c.get('scope') != 'PLANAR_HORIZONTAL_BODY_ORIGIN_ENU_ONLY':
        raise ValueError('only explicit planar horizontal ENU comparison is implemented')
    for name in ('maximum_adjacent_gap_s', 'maximum_association_s', 'maximum_clock_bound_s',
                 'maximum_position_bound_m', 'maximum_heading_bound_rad', 'speed_bound_mps', 'yaw_rate_bound_radps'):
        if not finite(c.get(name)) or c[name] <= 0:
            raise ValueError('positive reference parameter required: '+name)
    window = c.get('evaluation_window_s')
    if not isinstance(window,list) or len(window)!=2 or not all(finite(v) for v in window) or window[0]>=window[1]:
        raise ValueError('ordered evaluation window required')
    planned = c.get('planned_samples')
    if (not isinstance(planned,list) or len(planned)<2
            or any(not declared(p.get('sample_id')) or not finite(p.get('time_s')) for p in planned)
            or len({p['sample_id'] for p in planned}) != len(planned)
            or any(b['time_s']<=a['time_s'] for a,b in zip(planned,planned[1:]))
            or planned[0]['time_s']!=window[0] or planned[-1]['time_s']!=window[1]):
        raise ValueError('unique ordered full-window planned samples required')
    t = c.get('transform',{})
    for key in ('yaw_rad','sensor_yaw_in_body_rad','position_bound_m','heading_bound_rad'):
        if not finite(t.get(key)) or (key.endswith('bound_m') or key.endswith('bound_rad')) and t[key]<0:
            raise ValueError('finite transform with nonnegative uncertainty required: '+key)
    for key in ('translation_m','lever_body_m'):
        if not isinstance(t.get(key),list) or len(t[key])!=2 or not all(finite(v) for v in t[key]):
            raise ValueError('explicit planar transform vector required: '+key)
    integer_ns(c['navigation_origin_ns'])
    if not declared(c.get('evaluation_clock_id')) or not declared(c.get('clock_mapping_id')):
        raise ValueError('explicit evaluation clock and map identity required')
    mapping=c['reference_clock_map']
    for key in ('device_origin_ns','reference_origin_ns'):
        integer_ns(mapping[key])
    if (not finite(mapping.get('slope')) or mapping['slope']<=0 or not finite(mapping.get('relative_intercept_ns'))
            or any(not finite(mapping.get(k)) or mapping[k]<0 for k in ('pair_error_bound_ns','residual_max_ns'))):
        raise ValueError('invalid bounded affine reference clock map')
    if len(mapping['observed_interval_ns'])!=2 or integer_ns(mapping['observed_interval_ns'][0])>=integer_ns(mapping['observed_interval_ns'][1]):
        raise ValueError('ordered observed reference clock interval required')
    return planned, t


def calibration_reasons(c,t):
    reasons=[]
    if t.get('verified') is not True or not all(declared(t.get(k)) for k in ('id','provenance_id','from_frame')) or t.get('to_frame')!='ENU':
        reasons.append('FRAME_OR_LEVER_CALIBRATION_UNVERIFIED')
    w=t.get('calibration_window_s');e=c['evaluation_window_s']
    if (t.get('fit_scope')!='SEPARATE_CALIBRATION' or not isinstance(w,list) or len(w)!=2
            or not all(finite(v) for v in w) or w[0]>=w[1] or not (w[1]<e[0] or w[0]>e[1])):
        reasons.append('ALIGNMENT_LEAKAGE_OR_UNKNOWN_CALIBRATION_WINDOW')
    return reasons


def evaluate(r,c,t):
    result=dict(r)
    result.update(reference_body_east=None,reference_body_north=None,reference_body_heading=None,
                  position_error_m=None,heading_error_rad=None,reference_comparison_bound_m=None,
                  heading_comparison_bound_rad=None,reference_cov_enu_xx=None,reference_cov_enu_xy=None,
                  reference_cov_enu_yy=None,eligible=False)
    reasons=calibration_reasons(c,t)
    if r.get('nav_valid') is not True or r.get('nav_frame')!='ENU' or not all(finite(r.get(k)) for k in ('nav_east','nav_north','nav_heading')):
        reasons.append('NO_VALID_ENU_NAVIGATION')
    kind=r.get('reference_kind')
    if (kind not in {'EXTERNAL_REFERENCE','SYNTHETIC_EXTERNAL_REFERENCE'}
            or r.get('reference_independent') is not True or r.get('reference_used_by_navigation') is not False
            or not all(declared(r.get(k)) for k in ('nav_source_id','reference_source_id'))
            or r.get('nav_source_id')==r.get('reference_source_id')):
        reasons.append('REFERENCE_NOT_INDEPENDENT')
    if (kind=='SYNTHETIC_EXTERNAL_REFERENCE' or str(t.get('provenance_id')).startswith('NUMERIC_FIXTURE')) and r.get('source_kind','SYNTHETIC')!='SYNTHETIC':
        reasons.append('NUMERIC_FIXTURE_CANNOT_BE_REAL_REFERENCE')
    if r.get('reference_valid') is not True or r.get('reference_quality')!='VALID' or not all(finite(r.get(k)) for k in ('reference_x','reference_y','reference_heading')):
        reasons.append('REFERENCE_MISSING_OR_BAD_QUALITY')
    if r.get('reference_frame')!=t.get('from_frame'):
        reasons.append('REFERENCE_FRAME_MISMATCH')
    if (r.get('clock_mapping_verified') is not True or not declared(r.get('clock_mapping_id'))
            or r.get('clock_mapping_id')!=c.get('clock_mapping_id')
            or r.get('navigation_clock_id')!=c['evaluation_clock_id']
            or not declared(r.get('navigation_clock_id')) or r.get('navigation_clock_id')!=r.get('reference_mapped_clock_id')
            or r.get('clock_id',r.get('navigation_clock_id'))!=r.get('navigation_clock_id')
            or not finite(r.get('clock_mapping_bound_s')) or not 0<=r['clock_mapping_bound_s']<=c['maximum_clock_bound_s']):
        reasons.append('REFERENCE_CLOCK_MAPPING_UNVERIFIED')
    try:
        mapped=apply_map(r['reference_native_stamp_ns'],c['reference_clock_map'],
                         clock_id=r['reference_native_clock_id'],boot_id=r['reference_native_boot_id'])
        origin=integer_ns(c['navigation_origin_ns'])
        ref_s=(integer_ns(mapped['reference_ns'])-origin)/1e9
        nav_s=(integer_ns(r['navigation_native_stamp_ns'])-origin)/1e9
        if (not finite(r.get('reference_time_s')) or abs(ref_s-r['reference_time_s'])>1.1e-9
                or abs(nav_s-r['time_s'])>1.1e-9):
            reasons.append('NATIVE_CLOCK_AND_ANALYSIS_COORDINATE_MISMATCH')
        if not finite(r.get('clock_mapping_bound_s')) or r['clock_mapping_bound_s']*1e9+1e-9<mapped['error_bound_ns']:
            reasons.append('REFERENCE_CLOCK_BOUND_UNDERSTATED')
    except (KeyError,TypeError,ValueError,OverflowError):
        reasons.append('NATIVE_REFERENCE_CLOCK_MAP_INVALID_OR_OUTSIDE_CALIBRATION')
    if not finite(r.get('reference_time_s')) or abs(r['reference_time_s']-r['time_s'])>c['maximum_association_s']:
        reasons.append('REFERENCE_TOO_OLD_OR_UNASSOCIATED')
    for key,limit in (('reference_position_bound_m','maximum_position_bound_m'),('reference_heading_bound_rad','maximum_heading_bound_rad')):
        if not finite(r.get(key)) or not 0<=r[key]<=c[limit]:
            reasons.append('REFERENCE_BOUND_MISSING_OR_TOO_LARGE:'+key)
    xx,xy,yy=(r.get(k) for k in ('reference_cov_xx','reference_cov_xy','reference_cov_yy'))
    if not all(finite(v) for v in (xx,xy,yy)) or xx<0 or yy<0 or xy*xy>xx*yy:
        reasons.append('REFERENCE_COVARIANCE_NOT_POSITIVE_SEMIDEFINITE')
    result['reference_exclusion_reasons']=reasons
    if reasons:return result
    heading=wrapped_error_rad(r['reference_heading']+t['yaw_rad']-t['sensor_yaw_in_body_rad'],0.)
    x,y=rotate(r['reference_x'],r['reference_y'],t['yaw_rad'])
    dx,dy=rotate(*t['lever_body_m'],heading)
    east,north=x+t['translation_m'][0]-dx,y+t['translation_m'][1]-dy
    c0,s0=math.cos(t['yaw_rad']),math.sin(t['yaw_rad'])
    # Position covariance of the sensor only; lever/heading/calibration remain
    # explicit bounds, never silently presented as a fully propagated CI.
    result.update(reference_cov_enu_xx=c0*c0*xx-2*c0*s0*xy+s0*s0*yy,
                  reference_cov_enu_xy=c0*s0*(xx-yy)+(c0*c0-s0*s0)*xy,
                  reference_cov_enu_yy=s0*s0*xx+2*c0*s0*xy+c0*c0*yy)
    time_bound=abs(r['reference_time_s']-r['time_s'])+r['clock_mapping_bound_s']
    hbound=r['reference_heading_bound_rad']+t['heading_bound_rad']+c['yaw_rate_bound_radps']*time_bound
    # |R(a+da)l-R(a)l| <= |l|*|da|, includes motion and yaw at mapped time.
    pbound=r['reference_position_bound_m']+t['position_bound_m']+math.hypot(*t['lever_body_m'])*hbound+c['speed_bound_mps']*time_bound
    result.update(eligible=True,reference_body_east=east,reference_body_north=north,reference_body_heading=heading,
                  position_error_m=math.hypot(r['nav_east']-east,r['nav_north']-north),
                  heading_error_rad=wrapped_error_rad(r['nav_heading'],heading),
                  reference_comparison_bound_m=pbound,heading_comparison_bound_rad=hbound,
                  association_time_bound_s=time_bound)
    return result


def analyze(records,config):
    if config.get('adapter')=='spatial_independent_reference_v1':
        from .spatial_reference import analyze as spatial_analyze
        return spatial_analyze(records,config)
    planned,t=validate_config(config)
    by_id={}
    domains=set()
    for r in records:
        sid=r.get('sample_id')
        if sid in by_id:raise ValueError('duplicate navigation sample; do not select a best reference')
        by_id[sid]=r
        domains.add(tuple(r.get(k) for k in ('session_id','source_kind','host_id','boot_id','clock_id',
                        'nav_source_id','reference_source_id','navigation_clock_id','reference_mapped_clock_id','clock_mapping_id',
                        'reference_native_clock_id','reference_native_boot_id')))
    if len(domains)>1:raise ValueError('mixed reference/navigation session, provenance or clock mapping')
    if set(by_id)-{p['sample_id'] for p in planned}:raise ValueError('unplanned reference comparison sample')
    rows=[]
    for p in planned:
        r=by_id.get(p['sample_id'])
        if r is None:
            r={**p,'t_ns':str(round(p['time_s']*1e9)),'nav_valid':False,
               'record_id':'MISSING_PLANNED:'+p['sample_id'],
               'session_id':records[0].get('session_id') if records else None,
               'timestamp_kind':'PLANNED_GRID_NOT_OBSERVATION', 'missing_planned_observation':True,
               'reference_exclusion_reasons':['MISSING_PLANNED_NAVIGATION_SAMPLE'],'eligible':False,
               **{k:None for k in ('nav_east','nav_north','nav_heading','position_error_m','heading_error_rad',
                                  'reference_body_east','reference_body_north','reference_body_heading',
                                  'reference_comparison_bound_m','heading_comparison_bound_rad')}}
        else:
            if not finite(r.get('time_s')) or abs(r['time_s']-p['time_s'])>1e-9:
                raise ValueError('sample time differs from frozen evaluation grid')
            r=evaluate(r,config,t)
        rows.append(r)
    eligible=[r for r in rows if r['eligible']]
    intervals=[{'start_s':a['time_s'],'end_s':b['time_s']} for a,b in zip(rows,rows[1:])
               if a['eligible'] and b['eligible'] and b['time_s']-a['time_s']<=config['maximum_adjacent_gap_s']]
    duration=sum(w['end_s']-w['start_s'] for w in intervals)
    full_duration=config['evaluation_window_s'][1]-config['evaluation_window_s'][0]
    # Reuse the conservative scalar comparator separately for both ENU axes.
    rmse=[]
    for axis in ('east','north'):
        m=independent_rmse([r['nav_'+axis] for r in eligible],[r['reference_body_'+axis] for r in eligible],
                          reference_kind='EXTERNAL_REFERENCE',reference_valid=[True]*len(eligible),frame_verified=True)
        rmse.append(m['value'])
    metrics={
        'M01':metric(len(eligible)/len(planned),'fraction',len(planned),eligible_samples=len(eligible)),
        'M02':metric(duration/full_duration,'fraction',full_duration,valid_duration_s=duration,valid_intervals=intervals),
    }
    for key,value,unit in (
        ('M03',math.hypot(*rmse) if eligible else None,'m'),
        ('M04',math.sqrt(sum(r['heading_error_rad']**2 for r in eligible)/len(eligible)) if eligible else None,'rad'),
        ('M05',max((r['position_error_m'] for r in eligible),default=None),'m'),
        ('M06',max((r['reference_comparison_bound_m'] for r in eligible),default=None),'m'),
        ('M07',max((r['heading_comparison_bound_rad'] for r in eligible),default=None),'rad')):
        metrics[key]=metric(value,unit,len(eligible),'NO_VALID_INDEPENDENT_REFERENCE' if value is None else None,
                            planned_samples=len(planned),claim_scope='conditional planar comparison; never field accuracy acceptance')
    return rows,metrics


def summary(rows,metrics,config):
    if config.get('adapter')=='spatial_independent_reference_v1':
        from .spatial_reference import summary as spatial_summary
        return spatial_summary(rows,metrics,config)
    return {'planned_samples':len(config['planned_samples']),'eligible_samples':sum(r['eligible'] for r in rows),
            'reference_exclusions':dict(Counter(reason for r in rows for reason in r['reference_exclusion_reasons'])),
            'valid_intervals':metrics['M02']['valid_intervals'],'metrics':metrics,
            'calibration':config['transform'],'alignment_estimated_from_evaluation':False,
            'scope':config['scope'], 'uncertainty_scope':'declared reference/calibration/time bounds; not estimator CI or field acceptance'}


NAVIGATION_PLOT_FIELDS = ('sample_id','nav_valid','nav_frame','nav_source_id',
                          'navigation_clock_id','navigation_native_stamp_ns')
SPATIAL_NAVIGATION_PLOT_FIELDS = ('nav_origin_id','nav_body_frame',
                                'navigation_native_clock_id','navigation_native_boot_id')


def navigation_plot_reasons(r,c,*,spatial=False):
    """Qualify navigation position on its own fields, independently of reference.

    Recompute from preserved inputs so historical normalized rows need no new
    derived flag. Legacy planar data has no explicit native navigation identity;
    never manufacture one from the recorder's common receive clock or boot.
    """
    reasons=[]
    coordinates=('nav_east','nav_north','nav_up') if spatial else ('nav_east','nav_north')
    if r.get('nav_valid') is not True or not all(finite(r.get(k)) for k in coordinates):
        reasons.append('NO_VALID_NAVIGATION_POSITION')
    if r.get('nav_frame')!='ENU' or not declared(r.get('nav_source_id')):
        reasons.append('NAVIGATION_FRAME_OR_SOURCE_UNVERIFIED')
    if spatial:
        if r.get('nav_origin_id')!=c['navigation_origin_id'] or r.get('nav_body_frame')!=c['body_frame']:
            reasons.append('NAVIGATION_ORIGIN_OR_BODY_FRAME_MISMATCH')
        if any(not declared(r.get(k)) or r.get(k)!=c[k] for k in
               ('navigation_native_clock_id','navigation_native_boot_id')):
            reasons.append('NAVIGATION_NATIVE_CLOCK_OR_BOOT_MISMATCH')
    try:
        nav_s=(integer_ns(r['navigation_native_stamp_ns'])-integer_ns(c['navigation_origin_ns']))/1e9
        if (not declared(r.get('navigation_clock_id')) or r['navigation_clock_id']!=c['evaluation_clock_id']
                or not finite(r.get('time_s')) or abs(nav_s-r['time_s'])>1.1e-9):
            reasons.append('NAVIGATION_TIME_COORDINATE_MISMATCH')
    except (KeyError,TypeError,ValueError,OverflowError):
        reasons.append('NAVIGATION_NATIVE_TIME_INVALID')
    return reasons


def render(rows,config,figure,caption):
    if config.get('adapter')=='spatial_independent_reference_v1':
        from .spatial_reference import render as spatial_render
        return spatial_render(rows,config,figure,caption)
    import matplotlib.pyplot as plt
    # Rows already contain planned missing placeholders; recomputation would
    # turn those derived placeholders into purported raw observations.
    fig,axes=plt.subplots(1 if figure.endswith('F01') else 3,1,figsize=(10,5 if figure.endswith('F01') else 8),squeeze=False,sharex=figure.endswith('F02'))
    nan=float('nan')
    plotted=[]
    for r in rows:
        if plotted and r['time_s']-plotted[-1]['time_s']>config['maximum_adjacent_gap_s']:
            plotted.append({'time_s':(r['time_s']+plotted[-1]['time_s'])/2})
        plotted.append(r)
    nav_mask=[not navigation_plot_reasons(r,config) for r in plotted]
    def values(key):
        return [r.get(key) if finite(r.get(key)) and (key not in ('nav_east','nav_north') or nav_mask[i]) else nan
                for i,r in enumerate(plotted)]
    intervals=[(a['time_s'],b['time_s']) for a,b in zip(rows,rows[1:]) if a['eligible'] and b['eligible']
               and b['time_s']-a['time_s']<=config['maximum_adjacent_gap_s']]
    if figure.endswith('F01'):
        ax=axes[0,0]
        ax.plot(values('nav_east'),values('nav_north'),'o--',label='Internal estimate, body origin')
        ax.plot(values('reference_body_east'),values('reference_body_north'),'x-',label='Eligible independent reference, body origin')
        ax.set(xlabel='ENU east (m)',ylabel='ENU north (m)');ax.set_aspect('equal',adjustable='datalim')
        handles,labels=ax.get_legend_handles_labels()
    else:
        x=values('time_s')
        for ax,field,bound,label in zip(axes[:2,0],('position_error_m','heading_error_rad'),
                ('reference_comparison_bound_m','heading_comparison_bound_rad'),('Horizontal error (m)','Wrapped heading error (rad)')):
            ax.plot(x,values(field),'o-',label='Conditional error')
            ax.plot(x,values(bound),'x--',label='Declared reference comparison bound')
            ax.set_ylabel(label,fontsize=9)
        lo,hi=config['evaluation_window_s'];pad=(hi-lo)*.03
        axes[2,0].set_xlim(lo-pad,hi+pad)
        axes[2,0].scatter([r['time_s'] for r in rows],[int(r['eligible']) for r in rows],marker='o')
        for start,end in intervals:axes[2,0].hlines(.5,start,end,linewidth=3)
        axes[2,0].set(ylim=(-.1,1.15),yticks=[0,.5,1],yticklabels=['invalid point','valid interval','valid point'],
                      ylabel='Reference coverage',xlabel='Mapped evaluation time (s)')
        handles,labels=axes[0,0].get_legend_handles_labels()
    for ax in axes[:,0]:ax.grid(alpha=.25)
    n=sum(r['eligible'] for r in rows)
    if not n:
        fig.text(.5,.79,'NOT_EVALUABLE: no eligible independent reference',ha='center',fontsize=10)
    fig.suptitle(figure+' | '+caption+f'\nPlanar comparison; eligible {n}/{len(rows)}; no fitted alignment',fontsize=11,y=.98)
    fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.5,.88),ncol=2,fontsize=8)
    fig.tight_layout(rect=(0,0,1,.82))
    columns=(['time_s','nav_east','nav_north','reference_body_east','reference_body_north','eligible'] if figure.endswith('F01') else
             ['time_s','position_error_m','heading_error_rad','reference_comparison_bound_m','heading_comparison_bound_rad','eligible'])
    series_columns=([{'x':'nav_east','y':'nav_north'},{'x':'reference_body_east','y':'reference_body_north'}]
                    if figure.endswith('F01') else [{'x':'time_s','y':y} for y in columns[1:]])
    if figure.endswith('F01'):columns+=list(NAVIGATION_PLOT_FIELDS)
    return fig,{'selection':'ALL frozen planned samples; invalid reference and missing navigation remain gaps',
                'input_columns':columns,
                'series_columns':series_columns,
                'navigation_position_qualification':[{'sample_id':r.get('sample_id'),'time_s':r['time_s'],
                    'exclusion_reasons':navigation_plot_reasons(r,config)} for r in rows] if figure.endswith('F01') else None,
                'navigation_identity_scope':'Legacy schema: declared source/frame and native time coordinate; no native clock/boot inferred from receive identity',
                'derived_units':{'reference_body_east':'m','reference_body_north':'m','position_error_m':'m',
                                 'heading_error_rad':'rad','reference_comparison_bound_m':'m',
                                 'heading_comparison_bound_rad':'rad','eligible':'bool','time_s':'s'},
                'scope':config['scope'],'calibration_id':config['transform'].get('id'),
                'alignment_estimated_from_evaluation':False,'exclusions':dict(Counter(reason for r in rows for reason in r['reference_exclusion_reasons'])),
                'valid_adjacent_intervals_s':intervals,
                'analysis_time_window_ns':[str(round(v*1e9)) for v in config['evaluation_window_s']],
                'uncertainty':'declared reference comparison bound, not estimator confidence or accuracy acceptance'}
