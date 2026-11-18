"""File-only controlled magnetic calibration with session-disjoint holdout.

Existing ADC/calibration mathematics is reused without starting its controller,
GUI or transport. Sphere fit, independent vector agreement, sampling provenance
and calibration uncertainty are distinct results, never a field-release gate.
"""
from __future__ import annotations

import ast
from collections import Counter
from dataclasses import asdict
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import types

import numpy as np

from . import core
from .metrics import integer_ns,metric

VENDOR_ROOT='hardware_wrappers/fangkong_adc'
SOURCES={
    'calibration':VENDOR_ROOT+'/core/calibration.py',
    'adc_decoder':VENDOR_ROOT+'/protocol/adc_decoder.py',
    'generator':VENDOR_ROOT+'/scripts/simulate_calibration_recording.py',
    'wire':VENDOR_ROOT+'/scripts/joint_biot_savart_analysis.py',
    'recorder':VENDOR_ROOT+'/core/recorder.py',
}
SCENARIOS=('default','unknown_scale','axis_reversed','wrong_version','point_random_split',
           'session_alias','missing_holdout','saturated_samples','no_reference')
FIELDS={
    'acquisition_id':'text','canonical_acquisition_id':'text','split':'enum','sample_index':'count',
    'sample_time_s':'s','sample_native_ns':'ns_string_or_null','acquisition_clock_id':'text_or_null',
    'sample_time_role':'enum','instrument_profile_id':'text','scale_verified':'bool',
    'reference_kind':'enum','reference_valid':'bool','reference_frame_verified':'bool',
    'magnetic_source_id':'text','reference_source_id':'text','reference_independent':'bool','reference_used_for_fit':'bool',
    'reference_clock_verified':'bool','geometry_verified':'bool','reference_bound_ut':'uT',
    'source_current_a':'A','excitation_hz':'Hz','source_x_m':'m','source_y_m':'m','source_z_m':'m',
    'sensor_x_m':'m','sensor_y_m':'m','sensor_z_m':'m','reference_delay_s':'s',
    **{f'counts_{a}':'count_or_null' for a in 'xyz'},
    **{f'voltage_{a}':'V' for a in 'xyz'},
    **{f'reference_{a}_ut':'uT' for a in 'xyz'},
}


def finite(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)


def sha(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def vendor(name,expected_hash=None):
    """Load reviewed repository code, never executable code supplied by a dataset."""
    if name not in {'calibration','adc_decoder','generator'}:raise ValueError('unsupported pure vendor module')
    path=core.ROOT/SOURCES[name];digest=core.digest(path)
    if expected_hash is not None and digest!=expected_hash:raise ValueError('reviewed vendor source version changed: '+name)
    key='_auv_evidence_vendor_'+name+'_'+digest[:16]
    if key not in sys.modules:
        spec=importlib.util.spec_from_file_location(key,path);module=importlib.util.module_from_spec(spec)
        sys.modules[key]=module
        try:spec.loader.exec_module(module)
        except BaseException:sys.modules.pop(key,None);raise
    return sys.modules[key]


def wire_function(expected_hash=None):
    path=core.ROOT/SOURCES['wire']
    if expected_hash is not None and core.digest(path)!=expected_hash:raise ValueError('reviewed wire source changed')
    tree=ast.parse(path.read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='wire_field_vector')
    # Reuse exactly this pure function, without importing the CLI's path/network
    # setup or unrelated fitting/plotting code.
    namespace={'np':np};exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),namespace)
    return namespace['wire_field_vector']


def fixture(scenario='default'):
    if scenario not in SCENARIOS:raise ValueError('unknown magnetic calibration scenario')
    adc=vendor('adc_decoder');generator=vendor('generator');wire=wire_function()
    hashes={name:core.digest(core.ROOT/rel) for name,rel in SOURCES.items()}
    c={'scenario':scenario,'seed':42,'split_unit':'CANONICAL_ACQUISITION_SESSION',
       'sessions':[],'representative_acquisition_id':'holdout_ac','vendor_hashes':hashes,
       'instrument_profile':{'id':'NUMERIC_ADC_MAG_V1','channels':[0,1,2],'signed_bits':24,
           'voltage_range_v':10.,'sensitivity_mv_per_ut':[20.,20.,20.],
           'evidence_kind':'SYNTHETIC_DECLARED_LINEAR_FREQUENCY_INDEPENDENT_TRANSFER',
           'valid_frequency_hz':[0.,100.]},
       'fit':{'target_magnitude_ut':50.,'target_verified':True,'target_source':'NUMERIC_GENERATOR_NOT_DEVICE',
              'minimum_train_samples':100,'maximum_condition_number':8.,'minimum_direction_rank':3},
       'numeric_reference_gate_ut':.1,'threshold_source':'synthetic software/reference gate only; field limits UNSET',
       'calibration_parameter_uncertainty':'NOT_ESTIMATED','frame':'FIXTURE_SENSOR_XYZ',
       'fixture_forward_matrix':[[1.1,.03,-.01],[.03,.95,.02],[-.01,.02,1.05]],
       'fixture_bias_ut':[2.,-3.,1.], 'measurement_scope':'SYNTHETIC counts/voltage/vector/geometry; no device or water data'}
    rows=[];matrix=np.asarray(c['fixture_forward_matrix']);bias=np.asarray(c['fixture_bias_ut'])
    definitions=[('train_a','TRAIN',128,'STATIC_SPHERE',0.),('train_b','TRAIN',128,'STATIC_SPHERE',.37),
                 ('holdout_a','HOLDOUT',128,'STATIC_SPHERE',.71),('holdout_b','HOLDOUT',128,'STATIC_SPHERE',1.13),
                 ('holdout_ac','HOLDOUT',400,'IDEAL_SINGLE_WIRE_AC',0.)]
    for j,(aid,split,n,kind,angle) in enumerate(definitions):
        canonical='NUMERIC_SESSION_'+aid
        session={'acquisition_id':aid,'canonical_acquisition_id':canonical,'split':split,'planned_samples':n,
                 'sample_rate_hz':2000.,'native_origin_ns':str(1_800_000_000_000_000_001+j*1_000_000_000),
                 'clock_id':'fixture_sample_clock_'+canonical,'kind':kind,'frequency_hz':50. if kind.endswith('AC') else 0.,
                 'source_kind':'SYNTHETIC','data_identity':sha(['independent numerical realization',aid])}
        c['sessions'].append(session)
        if kind=='STATIC_SPHERE':
            directions=generator.fibonacci_sphere(n)
            # Different full-sphere realizations per session; no point-random
            # split of one source file masquerading as an independent holdout.
            cy,sy=math.cos(angle),math.sin(angle)
            rotation=np.array([[cy,-sy,0.],[sy,cy,0.],[0.,0.,1.]])
            reference=50.*(directions@rotation.T)
            current=np.full(n,np.nan);positions=np.full((n,3),np.nan)
        else:
            current=np.cos(2*np.pi*50.*np.arange(n)/2000.)
            positions=np.column_stack((np.linspace(1.,1.2,n),np.zeros(n),np.zeros(n)))
            reference=np.asarray([wire(p[None,:],np.zeros(3),np.array([0.,0.,1.]),.2*i)[0][0] for p,i in zip(positions,current)])
        raw_field=reference@np.linalg.inv(matrix).T+bias
        if scenario=='axis_reversed':raw_field[:,1]*=-1  # Norm fit alone cannot resolve this sign.
        volts=raw_field*.02
        counts=np.rint(volts/10.*(1<<23)).astype(np.int64)
        if scenario=='saturated_samples' and aid in {'train_a','holdout_a'}:counts[0,0]=(1<<23)-1
        payload=b''.join(adc.encode_test_sample(int(v),ch) for sample in counts for ch,v in enumerate(sample))
        decoded=adc.ActiveChannelDecoder([0,1,2],voltage_range=10.).decode(payload)
        if not np.array_equal(decoded.raw24,counts):raise ValueError('ADC fixture decode mismatch')
        for i in range(n):
            time_s=i/2000.;native=int(session['native_origin_ns'])+i*500_000
            row={'acquisition_id':aid,'canonical_acquisition_id':canonical,'split':split,'sample_index':i,
                 'sample_time_s':time_s,'sample_native_ns':str(native),'acquisition_clock_id':session['clock_id'],
                 'sample_time_role':'SYNTHETIC_EXACT_SOURCE_CLOCK','instrument_profile_id':'NUMERIC_ADC_MAG_V1',
                 'scale_verified':scenario!='unknown_scale','reference_kind':'SYNTHETIC_INDEPENDENT_VECTOR',
                 'magnetic_source_id':'fixture_adc_observation','reference_source_id':'fixture_analytic_reference',
                 'reference_independent':True,'reference_used_for_fit':False,
                 'reference_valid':not(scenario=='no_reference' and split=='HOLDOUT'),
                 'reference_frame_verified':True,'reference_clock_verified':True,'geometry_verified':True,
                 'reference_bound_ut':0.,'source_current_a':float(current[i]) if kind.endswith('AC') else None,
                 'excitation_hz':session['frequency_hz'],'source_x_m':0. if kind.endswith('AC') else None,
                 'source_y_m':0. if kind.endswith('AC') else None,'source_z_m':0. if kind.endswith('AC') else None,
                 'sensor_x_m':float(positions[i,0]) if kind.endswith('AC') else None,
                 'sensor_y_m':0. if kind.endswith('AC') else None,'sensor_z_m':0. if kind.endswith('AC') else None,
                 'reference_delay_s':0.,'wire_sample_hex':payload[i*12:(i+1)*12].hex(),
                 **{f'counts_{a}':int(decoded.raw24[i,k]) for k,a in enumerate('xyz')},
                 **{f'voltage_{a}':float(decoded.voltages[i,k]) for k,a in enumerate('xyz')},
                 **{f'reference_{a}_ut':float(reference[i,k]) for k,a in enumerate('xyz')}}
            if scenario=='wrong_version':row['instrument_profile_id']='NUMERIC_ADC_MAG_V2_UNVERIFIED'
            if scenario=='missing_holdout' and aid=='holdout_b':continue
            rows.append(row)
    if scenario=='point_random_split':c['split_unit']='POINT_RANDOM'
    if scenario=='session_alias':
        c['sessions'][2]['canonical_acquisition_id']=c['sessions'][0]['canonical_acquisition_id']
        for r in rows:
            if r['acquisition_id']=='holdout_a':r['canonical_acquisition_id']=c['sessions'][0]['canonical_acquisition_id']
    for i,r in enumerate(rows):r.update(time_s=i*.0005,t_ns=str(i*500_000))
    return rows,c


def validate_plan(c):
    sessions=c.get('sessions')
    if c.get('split_unit')!='CANONICAL_ACQUISITION_SESSION':raise ValueError('holdout must be split by original acquisition session, not points')
    if not isinstance(sessions,list) or not sessions:raise ValueError('full acquisition/session plan required')
    if len({s['acquisition_id'] for s in sessions})!=len(sessions):raise ValueError('duplicate acquisition plan')
    canonical=[s['canonical_acquisition_id'] for s in sessions]
    if any(not isinstance(x,str) or not x.strip() for x in canonical) or len(set(canonical))!=len(canonical):
        raise ValueError('canonical acquisition alias/leakage across train/holdout')
    identities=[s.get('data_identity') for s in sessions if s.get('data_identity')]
    if len(set(identities))!=len(identities):raise ValueError('same original file/content cannot inflate independent sessions')
    if not {'TRAIN','HOLDOUT'}<={s['split'] for s in sessions}:raise ValueError('both training and holdout sessions required')
    for s in sessions:
        if s['split'] not in {'TRAIN','HOLDOUT'} or type(s['planned_samples']) is not int or s['planned_samples']<=0:
            raise ValueError('explicit split and positive full planned sample count required')
        if not finite(s['sample_rate_hz']) or s['sample_rate_hz']<=0:raise ValueError('positive stored sample rate required')
        if type(s.get('maximum_native_grid_error_ns',0)) is not int or s.get('maximum_native_grid_error_ns',0)<0:
            raise ValueError('native grid error bound must be nonnegative integer ns')
    if c.get('representative_acquisition_id') not in {s['acquisition_id'] for s in sessions}:
        raise ValueError('representative acquisition must be declared before analysis')
    p=c['instrument_profile']
    if p['channels']!=[0,1,2] or p['signed_bits']!=24 or not finite(p['voltage_range_v']) or p['voltage_range_v']<=0:
        raise ValueError('explicit reviewed three-channel 24-bit profile required')
    if len(p['sensitivity_mv_per_ut'])!=3 or any(not finite(x) or x<=0 for x in p['sensitivity_mv_per_ut']):raise ValueError('explicit per-axis sensitivity required; never infer defaults')
    if len(p['valid_frequency_hz'])!=2 or not all(finite(x) for x in p['valid_frequency_hz']) or not 0<=p['valid_frequency_hz'][0]<=p['valid_frequency_hz'][1]:
        raise ValueError('declared calibration applicability frequency interval required')
    fit=c['fit']
    if fit.get('target_verified') is not True or not finite(fit['target_magnitude_ut']) or fit['target_magnitude_ut']<=0:
        raise ValueError('independently declared positive calibration target required')
    if type(fit['minimum_train_samples']) is not int or fit['minimum_train_samples']<30:raise ValueError('at least 30 train samples required by reused fitter')
    if not finite(fit['maximum_condition_number']) or fit['maximum_condition_number']<1:raise ValueError('explicit fit conditioning limit required')
    if fit.get('minimum_direction_rank')!=3:raise ValueError('three independent magnetic axes required')
    if not finite(c['numeric_reference_gate_ut']) or c['numeric_reference_gate_ut']<=0:raise ValueError('explicit reference software gate required')
    return {s['acquisition_id']:s for s in sessions}


def prepare(records,c):
    plans=validate_plan(c);p=c['instrument_profile'];rows=[];seen=set();domains={k:set() for k in plans}
    for original in records:
        r=dict(original);aid=r.get('acquisition_id')
        if aid not in plans:raise ValueError('unregistered acquisition')
        s=plans[aid];i=r.get('sample_index')
        if type(i) is not int or not 0<=i<s['planned_samples']:raise ValueError('unregistered sample index')
        if (aid,i) in seen:raise ValueError('duplicate canonical source sample must not bias calibration')
        seen.add((aid,i))
        if r.get('canonical_acquisition_id')!=s['canonical_acquisition_id'] or r.get('split')!=s['split']:
            raise ValueError('acquisition identity/split differs from frozen plan')
        domains[aid].add(tuple(r.get(k) for k in ('session_id','source_kind','host_id','boot_id','clock_id','acquisition_clock_id','sample_time_role')))
        if not finite(r.get('sample_time_s')) or abs(r['sample_time_s']-i/s['sample_rate_hz'])>1e-9:
            raise ValueError('sample coordinate differs from recorded/declared grid')
        if r.get('sample_native_ns') is not None:
            stamp=integer_ns(r['sample_native_ns'])
            if stamp<0 or s.get('native_origin_ns') is None or abs(stamp-integer_ns(s['native_origin_ns'])-round(i*1e9/s['sample_rate_hz']))>s.get('maximum_native_grid_error_ns',0)+1:
                raise ValueError('native sample clock reset/grid mismatch')
            if r.get('acquisition_clock_id')!=s['clock_id']:raise ValueError('native sample clock identity mismatch')
        counts=[r.get('counts_'+a) for a in 'xyz'];volts=[r.get('voltage_'+a) for a in 'xyz']
        if any(v is not None and (type(v) is not int or not -(1<<23)<=v<(1<<23)) for v in counts):raise ValueError('invalid native 24-bit integer counts')
        known_counts=all(v is not None for v in counts)
        if any(v is None for v in counts) and not all(v is None for v in counts):raise ValueError('partial ADC count triplet')
        if not all(finite(v) for v in volts):raise ValueError('three finite native voltage columns required')
        if known_counts:
            expected=np.asarray(counts)*p['voltage_range_v']/(1<<23)
            if not np.allclose(volts,expected,rtol=0,atol=1e-12):raise ValueError('recorded counts/voltage conflict with explicit active-decoder transfer')
        saturated=any(v in {-(1<<23),(1<<23)-1} for v in counts) if known_counts else None
        reasons=[]
        if r.get('instrument_profile_id')!=p['id']:reasons.append('INSTRUMENT_CALIBRATION_VERSION_MISMATCH')
        if r.get('scale_verified') is not True:reasons.append('UNKNOWN_MAGNETIC_SCALE')
        if saturated:reasons.append('ADC_RAIL_CODE')
        if not finite(r.get('excitation_hz')) or not p['valid_frequency_hz'][0]<=r['excitation_hz']<=p['valid_frequency_hz'][1]:
            reasons.append('CALIBRATION_FREQUENCY_OUTSIDE_DECLARED_SCOPE')
        if r.get('source_kind','SYNTHETIC')!='SYNTHETIC' and p['evidence_kind'].startswith('SYNTHETIC_'):
            reasons.append('SYNTHETIC_TRANSFER_CANNOT_VALIDATE_REAL_DATA')
        r.update(adc_saturated=saturated,magnetic_input_eligible=not reasons,input_exclusions=reasons,
                 **{f'raw_{a}_ut':None for a in 'xyz'})
        rows.append(r)
    if len({r.get('source_kind','SYNTHETIC') for r in rows})>1:raise ValueError('mixed source grades')
    if any(len(v)>1 for v in domains.values()):raise ValueError('mixed acquisition source/clock domains')
    return rows,plans


def analyze(records,c):
    rows,plans=prepare(records,c)
    calmod=vendor('calibration',c['vendor_hashes']['calibration']);p=c['instrument_profile'];fit=c['fit']
    eligible=[r for r in rows if r['magnetic_input_eligible']]
    if eligible:
        raw=calmod.voltage_to_magnetic_field(np.asarray([[r['voltage_'+a] for a in 'xyz'] for r in eligible]),p['sensitivity_mv_per_ut'])
        for r,v in zip(eligible,raw):r.update({f'raw_{a}_ut':float(v[k]) for k,a in enumerate('xyz')})
    training=[r for r in eligible if r['split']=='TRAIN' and plans[r['acquisition_id']]['kind']=='STATIC_SPHERE']
    profile=None;fit_reasons=[]
    if len(training)<fit['minimum_train_samples']:fit_reasons.append('INSUFFICIENT_ELIGIBLE_TRAINING')
    else:
        train=np.asarray([[r['raw_'+a+'_ut'] for a in 'xyz'] for r in training])
        centered=(train-train.mean(axis=0))/fit['target_magnitude_ut']
        x,y,z=centered.T
        design=np.column_stack((x*x,y*y,z*z,2*x*y,2*x*z,2*y*z,x,y,z))
        if np.linalg.matrix_rank(centered)<3 or np.linalg.matrix_rank(design)<9:
            fit_reasons.append('TRAINING_GEOMETRY_RANK_DEFICIENT')
        else:
            profile=calmod.fit_ellipsoid_calibration(train,channels=p['channels'],sensitivity_mv_per_ut=p['sensitivity_mv_per_ut'],
                name='AE-S6-01_OFFLINE_TRAIN_ONLY_NOT_DEVICE_RELEASE',target_magnitude_ut=fit['target_magnitude_ut'],
                notes='fit uses declared training sessions only; scalar sphere fit cannot identify vector orientation/sign; field release false')
            matrix=np.asarray(profile.matrix);bias=np.asarray(profile.bias_ut)
            if not np.all(np.isfinite(matrix)) or not np.all(np.isfinite(bias)) or np.min(np.linalg.eigvalsh(matrix))<=0 or np.linalg.cond(matrix)>fit['maximum_condition_number']:
                fit_reasons.append('CALIBRATION_MATRIX_INVALID_OR_ILL_CONDITIONED');profile=None
    train_hash=sha([{k:r.get(k) for k in ('acquisition_id','canonical_acquisition_id','sample_index','sample_native_ns',
                                       'instrument_profile_id','voltage_x','voltage_y','voltage_z')} for r in training])
    calibration_id=sha({'train_input_sha256':train_hash,'fit':fit,'instrument':p,'vendor_sha256':c['vendor_hashes']['calibration']}) if profile else None
    quant_bound=None
    if profile:
        rounding=(p['voltage_range_v']/(1<<23)/2)/(np.asarray(p['sensitivity_mv_per_ut'])/1000.)
        if any(r['adc_saturated'] is not None for r in eligible):
            quant_bound=float(np.linalg.norm(np.asarray(profile.matrix),2)*np.linalg.norm(rounding))
        corrected=profile.apply(np.asarray([[r['raw_'+a+'_ut'] for a in 'xyz'] for r in eligible]))
        for r,v in zip(eligible,corrected):r.update({f'calibrated_{a}_ut':float(v[k]) for k,a in enumerate('xyz')})
    for r in rows:
        for a in 'xyz':r.setdefault('calibrated_'+a+'_ut',None)
        r.update(norm_residual_ut=None,vector_error_ut=None,reference_evaluation_valid=False,
                 adc_rounding_component_bound_ut=quant_bound if r['adc_saturated'] is not None and r['magnetic_input_eligible'] else None,
                 calibration_parameter_uncertainty_ut=None)
        ref=[r.get('reference_'+a+'_ut') for a in 'xyz'];cal=[r.get('calibrated_'+a+'_ut') for a in 'xyz']
        reference_ok=(r.get('reference_valid') is True and r.get('reference_kind') in {'SYNTHETIC_INDEPENDENT_VECTOR','EXTERNAL_INDEPENDENT_VECTOR'}
                      and r.get('reference_independent') is True and r.get('reference_used_for_fit') is False
                      and isinstance(r.get('reference_source_id'),str) and bool(r['reference_source_id'].strip())
                      and isinstance(r.get('magnetic_source_id'),str) and bool(r['magnetic_source_id'].strip())
                      and r.get('reference_source_id')!=r.get('magnetic_source_id')
                      and r.get('reference_clock_verified') is True and r.get('reference_frame_verified') is True
                      and r.get('geometry_verified') is True and all(finite(v) for v in ref)
                      and finite(r.get('reference_delay_s')) and r['reference_delay_s']>=0
                      and finite(r.get('reference_bound_ut')) and r['reference_bound_ut']>=0)
        if r.get('reference_kind')=='SYNTHETIC_INDEPENDENT_VECTOR' and r.get('source_kind','SYNTHETIC')!='SYNTHETIC':reference_ok=False
        if all(finite(v) for v in cal):
            if r['split']=='TRAIN':r['norm_residual_ut']=float(np.linalg.norm(cal)-fit['target_magnitude_ut'])
            if reference_ok:
                r.update(reference_evaluation_valid=True,vector_error_ut=float(np.linalg.norm(np.asarray(cal)-ref)))
                if r['split']=='HOLDOUT':r['norm_residual_ut']=float(np.linalg.norm(cal)-np.linalg.norm(ref))
    planned=sum(s['planned_samples'] for s in plans.values());hold_plan=sum(s['planned_samples'] for s in plans.values() if s['split']=='HOLDOUT')
    known=[r for r in rows if r['adc_saturated'] is not None];train_res=[r['norm_residual_ut'] for r in rows if r['split']=='TRAIN' and r['norm_residual_ut'] is not None]
    hold=[r for r in rows if r['split']=='HOLDOUT' and r['reference_evaluation_valid']]
    sessions=[]
    for aid,s in plans.items():
        group=[r for r in rows if r['acquisition_id']==aid]
        residual=[r['vector_error_ut'] for r in group if r['reference_evaluation_valid']]
        sessions.append({'acquisition_id':aid,'canonical_acquisition_id':s['canonical_acquisition_id'],'split':s['split'],
            'planned_samples':s['planned_samples'],'recorded_samples':len(group),'eligible_magnetic_samples':sum(r['magnetic_input_eligible'] for r in group),
            'independent_reference_samples':len(residual),'vector_rmse_ut':math.sqrt(sum(v*v for v in residual)/len(residual)) if residual else None,
            'norm_rmse_ut':math.sqrt(sum(r['norm_residual_ut']**2 for r in group if r['norm_residual_ut'] is not None)/sum(r['norm_residual_ut'] is not None for r in group)) if any(r['norm_residual_ut'] is not None for r in group) else None,
            'complete_independent_holdout':s['split']=='HOLDOUT' and len(group)==s['planned_samples'] and len(residual)==s['planned_samples'],
            'missing_samples':s['planned_samples']-len(group),'input_exclusions':dict(Counter(reason for r in group for reason in r['input_exclusions']))})
    complete_holdout=[s for s in sessions if s['complete_independent_holdout']]
    holdout_sessions=sum(s['split']=='HOLDOUT' for s in plans.values())
    m={'M01':metric(len(rows)/planned,'fraction',planned,scope='recorded/declaration coverage; not unknown hardware loss probability'),
       'M02':metric(sum(bool(r['adc_saturated']) for r in known)/len(known) if known else None,'fraction',len(known),None if known else 'NATIVE_ADC_COUNTS_NOT_RECORDED',planned_samples=planned),
       'M03':metric(math.sqrt(sum(v*v for v in train_res)/len(train_res)) if train_res else None,'uT',len(train_res),None if train_res else 'NO_ELIGIBLE_TRAINING_CALIBRATION',scope='sample-weighted train residual; not independent trial count'),
       'M04':metric(float(np.median([s['norm_rmse_ut'] for s in complete_holdout])) if complete_holdout else None,'uT',len(complete_holdout),None if complete_holdout else 'NO_COMPLETE_INDEPENDENT_HOLDOUT',all_planned_holdout_sessions=holdout_sessions,weighting='equal-session median'),
       'M05':metric(float(np.median([s['vector_rmse_ut'] for s in complete_holdout])) if complete_holdout else None,'uT',len(complete_holdout),None if complete_holdout else 'NO_COMPLETE_INDEPENDENT_HOLDOUT',all_planned_holdout_sessions=holdout_sessions,weighting='equal-session median'),
       'M06':metric(len(hold)/hold_plan,'fraction',hold_plan,eligible_reference_samples=len(hold)),
       'M07':metric(sum(s['vector_rmse_ut']<=c['numeric_reference_gate_ut'] for s in complete_holdout)/len(complete_holdout) if complete_holdout else None,'fraction',len(complete_holdout),None if complete_holdout else 'NO_COMPLETE_INDEPENDENT_HOLDOUT',scope='predeclared numerical reference consistency gate; not device acceptance'),
       'M08':metric(None,'uT',0,'CALIBRATION_PARAMETER_AND_MODEL_UNCERTAINTY_NOT_ESTIMATED'),
       'M09':metric(len(complete_holdout)/holdout_sessions,'fraction',holdout_sessions,complete_holdout_sessions=len(complete_holdout))}
    summary={'calibration_id':calibration_id,'training_input_sha256':train_hash,'fit_reasons':fit_reasons,
             'profile':asdict(profile) if profile else None,'training_acquisitions':[s['acquisition_id'] for s in plans.values() if s['split']=='TRAIN'],
             'holdout_acquisitions':[s['acquisition_id'] for s in plans.values() if s['split']=='HOLDOUT'],
             'planned_samples':planned,'sessions':sessions,'vendor_source_sha256':c['vendor_hashes'],
             'adc_rounding_component_bound_ut':quant_bound,'total_uncertainty_ut':None,
             'optimizer_termination_status':'NOT_EXPOSED_BY_REUSED_LIBRARY; finite SPD and condition checked, not convergence certification',
             'uncertainty_reason':'reference/ADC rounding are components only; calibration/model/temperature/frame uncertainty not estimated',
             'selected_for_device':'NOT_SELECTED','field_release_authorized':False,
             'warning':'norm fit and library health do not establish vector sign/orientation, field scale accuracy or cable burial accuracy'}
    return rows,m,summary


def issues(rows,c):
    try:prepare(rows,c);return []
    except (KeyError,ValueError,TypeError,OverflowError) as e:return [type(e).__name__+': '+str(e)]


def freeze_sources(run,c):
    for name,relative in SOURCES.items():
        p=core.ROOT/relative;dest=run/'raw/reused_sources'/relative;dest.parent.mkdir(parents=True,exist_ok=True)
        if core.digest(p)!=c['vendor_hashes'][name]:raise ValueError('source version changed before freeze')
        with dest.open('xb') as f:f.write(p.read_bytes())
    core.write_json(run/'raw/source_contract.json',{'vendor_hashes':c['vendor_hashes'],
        'primary_decoder':'ActiveChannelDecoder, signed24 * range / 2^23',
        'legacy_fixed_channel_decoder':'different 2^31 scale; not used/interchangeable',
        'recorder_limit':'NPZ voltage may be resampled to 2000Hz; absent original counts/timestamps cannot be reconstructed',
        'field_release_authorized':False})


def render(rows,c,figure,summary,source_label):
    """Render frozen derived values; never fit or choose a better session here."""
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(4 if figure.endswith('F01') else 3,1,
                          figsize=(11,12 if figure.endswith('F01') else 11))
    fig.set_dpi(150)
    aid=c['representative_acquisition_id']
    def planned_end(sessions):
        return max(max(s['planned_samples']-1,1)/s['sample_rate_hz'] for s in sessions)
    def series(ax,group,field,label,**kw):
        points=[(r['sample_time_s'],r.get(field)) for r in group]
        values=[v if finite(v) else np.nan for _,v in points]
        if any(finite(v) for _,v in points):
            ax.plot([t for t,_ in points],values,label=label,**kw)
            return True
        return False
    if figure.endswith('F01'):
        group=sorted((r for r in rows if r['acquisition_id']==aid),key=lambda r:r['sample_index'])
        for axis in 'xyz':
            series(axes[0],group,'counts_'+axis,axis.upper())
            series(axes[1],group,'voltage_'+axis,axis.upper())
        for axis in 'xyz':
            series(axes[2],group,'calibrated_'+axis+'_ut','calibrated '+axis.upper())
        refs=[dict(r,**{f'reference_{a}_ut':r.get('reference_'+a+'_ut') if r.get('reference_evaluation_valid') else None for a in 'xyz'}) for r in group]
        series(axes[2],refs,'reference_y_ut','independent reference Y',linestyle='--',color='black')
        series(axes[3],group,'source_current_a','analytic source current (A)')
        labels=['Native ADC codes\n(count)','Recorded voltage\n(V)',
                'Magnetic components\n(uT)','Declared source current\n(A)']
        for ax,label in zip(axes,labels):ax.set_ylabel(label);ax.set_xlabel('Acquisition sample coordinate (s)')
        for ax in axes:ax.set_xlim(0,planned_end([s for s in c['sessions'] if s['acquisition_id']==aid]))
        geometry=[r['sensor_x_m']-r['source_x_m'] for r in group if finite(r.get('sensor_x_m')) and finite(r.get('source_x_m'))]
        geometry_note=f'Ideal z-directed single wire; sensor x = {min(geometry):.2f} to {max(geometry):.2f} m' if geometry else 'Geometry unavailable; no position or lever-arm inference'
        axes[3].set_title(geometry_note,fontsize=10)
        subtitle=f'Predeclared acquisition: {aid}; independent physical trials = 0'
    elif figure.endswith('F02'):
        for session in c['sessions']:
            group=sorted((r for r in rows if r['acquisition_id']==session['acquisition_id']),key=lambda r:r['sample_index'])
            if session['split']=='TRAIN':
                series(axes[0],group,'norm_residual_ut',session['acquisition_id'])
            else:series(axes[1],group,'norm_residual_ut',session['acquisition_id'])
        axes[0].set_ylabel('Training norm residual (uT)')
        axes[1].set_ylabel('Holdout norm residual (uT)')
        for ax in axes[:2]:ax.set_xlabel('Per-session sample coordinate (s); clocks not concatenated')
        axes[0].set_xlim(0,planned_end([s for s in c['sessions'] if s['split']=='TRAIN']))
        axes[1].set_xlim(0,planned_end([s for s in c['sessions'] if s['split']=='HOLDOUT']))
        hold=[s for s in summary['sessions'] if s['split']=='HOLDOUT']
        for i,s in enumerate(hold):
            if s['vector_rmse_ut'] is not None:
                axes[2].plot(i,s['vector_rmse_ut'],'o',color='tab:blue' if s['complete_independent_holdout'] else 'tab:orange')
                axes[2].annotate(f"{s['vector_rmse_ut']:.3g}",(i,s['vector_rmse_ut']),xytext=(0,9),textcoords='offset points',ha='center')
            else:axes[2].text(i,.2,'NOT EVALUABLE',transform=axes[2].get_xaxis_transform(),rotation=30,ha='center',fontsize=8)
        axes[2].set_xticks(range(len(hold)),[s['acquisition_id'] for s in hold])
        axes[2].set_xlim(-.6,len(hold)-.4);axes[2].set_ylabel('Independent vector RMSE (uT)')
        axes[2].set_xlabel('Acquisition session; orange = incomplete (excluded from equal-session median)')
        axes[2].margins(y=.3)
        if axes[2].lines:axes[2].set_ylim(bottom=0)
        subtitle='Norm agreement cannot establish vector sign, orientation or field accuracy'
    else:raise ValueError('unknown magnetic figure')
    for ax in axes:
        ax.grid(alpha=.25)
        handles,labels=ax.get_legend_handles_labels()
        if handles:ax.legend(fontsize=8,loc='best')
        if not ax.lines:
            ax.set_yticks([])
            ax.text(.5,.5,'Required data / valid calibration unavailable',ha='center',va='center',transform=ax.transAxes,fontsize=10)
    complete=sum(s['complete_independent_holdout'] for s in summary['sessions'])
    total=len(summary['holdout_acquisitions'])
    bound=summary['adc_rounding_component_bound_ut']
    bound_text=f'{bound:.3g} uT' if bound is not None else 'NOT EVALUABLE'
    fig.suptitle(figure+' | '+source_label+'\n'+subtitle,fontsize=12)
    fig.text(.08,.035,f'Complete independent-reference holdout sessions: {complete}/{total}; device profile NOT_SELECTED.\n'
             f'ADC rounding component (native-count rows only): {bound_text}; total uncertainty NOT_ESTIMATED.\n'
             'Synthetic sphere directions and frequency transfer are model assumptions; no physical motion or AC calibration proof.',fontsize=9)
    fig.tight_layout(rect=(0,.09,1,.94))
    return fig,{'input_columns':list(FIELDS)+['calibrated_'+a+'_ut' for a in 'xyz']+['norm_residual_ut','vector_error_ut'],
                'derived_units':{'calibrated_'+a+'_ut':'uT' for a in 'xyz'}|{'norm_residual_ut':'uT','vector_error_ut':'uT'},
                'representative_acquisition_id':aid,'selection':'frozen plan; no best-session selection; missing/invalid values remain gaps',
                'holdout_aggregation':'equal-session median over complete eligible sessions; all planned sessions retained in coverage',
                'calibration_id':summary['calibration_id'],'total_uncertainty_ut':None,
                'uncertainty_scope':'ADC rounding component is not total uncertainty or confidence interval',
                'field_release_authorized':False}
