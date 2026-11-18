"""Paired replay of existing width calibrators, with a separate final TEST.

Synthetic generator separation is an evaluation annotation, not physical
truth. Neither final TEST labels nor this module select production settings.
"""
from __future__ import annotations

from dataclasses import asdict
import importlib
import math
from pathlib import Path
import sys
import types

import numpy as np

from . import core
from .degradation import native
from .inspection_route import sha, finite
from .metrics import integer_ns, metric

ARMS=('constant','affine')
SPLITS=('TRAIN','HOLDOUT','TEST')
SCENARIOS=('default','out_of_range','wrong_shape','partial_native_failure','missing_test_record',
           'unknown_reference','leaked_test_label','split_alias','duplicate_content',
           'wrong_version','mismatched_input','mixed_session','missing_failed_test')
FIELDS={'acquisition_id':'text','canonical_acquisition_id':'text','group_id':'text',
        'split':'enum','capture_session_id':'text','input_payload':'json',
        'input_sha256':'sha256','reference_m':'m','reference_valid':'bool',
        'reference_independent':'bool','reference_usage':'enum','reference_kind':'enum',
        'reference_source_id':'text_or_null','method_results':'json','result_sha256':'sha256'}
BASE=core.ROOT/'AUV-Master-Mag/src/auv_mag_tracking'


def fitting_digest(plans):
    return sha([{k:p[k] for k in ('acquisition_id','canonical_acquisition_id','input_sha256',
                'reference_m','reference_valid','reference_independent','reference_usage')} for p in plans])


def vendor():
    paths=[BASE/'v2'/name for name in ('config.py','types.py','fwhm.py','shape_calibration.py')]
    hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths}
    key='_ae_attribution_'+sha(hashes)[:16]
    for suffix,path in [('',BASE),('.v2',BASE/'v2')]:
        if key+suffix not in sys.modules:
            package=types.ModuleType(key+suffix);package.__path__=[str(path)]
            sys.modules[key+suffix]=package
    return {n:importlib.import_module(key+'.v2.'+n) for n in ('config','shape_calibration')},hashes


def fixture(scenario='default'):
    if scenario not in SCENARIOS:raise ValueError('unknown attribution scenario')
    modules,hashes=vendor();V=modules['shape_calibration']
    setting=modules['config'].FwhmConfig(altitude_m=0.,smoothing_window=3,minimum_prominence_nt=.1)
    profile={'fwhm':native(asdict(setting)),'minimum_train_scans':5,'minimum_holdout_scans':3,
             'minimum_holdout_valid_rate':.9,'maximum_holdout_mae_m':.2,'maximum_holdout_p95_m':.5,
             'calibration_source':'simulation','allow_simulation_calibration':True,
             'scope':'OFFLINE_API_ONLY; existing normal shape/source/acceptance gates retained'}
    c={'adapter':'existing_width_method_attribution','scope':'SYNTHETIC_PAIRED_THREE_SPLIT_WIDTH_API',
       'scenario':scenario,'seed':42,'canonical_input_id':'SYN_WIDTH_PAIRED_V1',
       'profile':profile,'profile_sha256':sha(profile),'vendor_hashes':hashes,
       'methods':{'constant':'calibrate_shape_factor + estimate_with_calibrated_models(single model)',
                  'affine':'calibrate_affine_width + estimate_with_affine_calibration'},
       'planned_acquisitions':[],'executed_calibrations':{},
       'reference_scope':'generator separation parameter, independent of estimates; not physical reference',
       'primary':'mean of three group MAE differences, affine minus constant, only if every planned final TEST pair is eligible',
       'physical_trials':0,'timing_scope':'NOT_MEASURED','threshold_source':'native frozen engineering acceptance choices for synthetic replay; field UNSET'}
    for gi,offset in enumerate((0.,.35,-.25)):
        for split,depths in [('TRAIN',(2.,3.,4.,5.,6.)),('HOLDOUT',(2.5,4.5,5.5)),('TEST',(2.25,3.75,5.75))]:
            for si,depth in enumerate(depths):
                index=len(c['planned_acquisitions']);aid=f'g{gi}_{split}_{si}'
                if scenario=='out_of_range' and split=='TEST':depth=8.+si
                x=np.linspace(-30.,30.,301);amplitude=18.+gi*2.+si*.2
                scale=depth+offset
                bad=split=='TEST' and (scenario=='wrong_shape' or scenario in {'partial_native_failure','missing_failed_test'} and si==0)
                y=2.+amplitude/(np.sqrt(1.+(x/scale)**2) if bad else 1.+(x/scale)**2)
                payload={'x_m':x.tolist(),'envelope_nt':y.tolist(),'baseline_nt':2.,'noise_nt':.02}
                unknown=scenario=='unknown_reference' and split=='TEST'
                c['planned_acquisitions'].append({'acquisition_id':aid,'canonical_acquisition_id':aid,
                    'group_id':f'g{gi}','split':split,'ordinal':index,'input_payload':payload,'input_sha256':sha(payload),
                    'reference_m':None if unknown else depth,'reference_valid':not unknown,
                    'reference_independent':not unknown,'reference_source_id':None if unknown else 'synthetic_generator_parameter',
                    'reference_kind':'SYNTHETIC_GENERATOR_PARAMETER_NOT_PHYSICAL_TRUTH',
                    'reference_usage':{'TRAIN':'FIT_TARGET','HOLDOUT':'ACCEPTANCE_ONLY','TEST':'FINAL_TEST_ONLY'}[split]})
    plans=c['planned_acquisitions']
    test=next(p for p in plans if p['split']=='TEST');train=plans[0]
    if scenario=='split_alias':test['canonical_acquisition_id']=train['canonical_acquisition_id']
    if scenario=='duplicate_content':test['input_payload']=train['input_payload'];test['input_sha256']=train['input_sha256']
    def scan(p):
        q=p['input_payload']
        return V.CalibrationScan(p['acquisition_id'],np.array(q['x_m']),np.array(q['envelope_nt']),
                                 p['reference_m'],q['baseline_nt'],q['noise_nt'])
    results={}
    for group in ('g0','g1','g2'):
        tr=[p for p in plans if p['group_id']==group and p['split']=='TRAIN']
        ho=[p for p in plans if p['group_id']==group and p['split']=='HOLDOUT']
        if scenario=='leaked_test_label':tr += [next(p for p in plans if p['group_id']==group and p['split']=='TEST')]
        kwargs={k:profile[k] for k in ('minimum_train_scans','minimum_holdout_scans','minimum_holdout_valid_rate','maximum_holdout_mae_m','maximum_holdout_p95_m')}
        fits={'constant':V.calibrate_shape_factor([scan(p) for p in tr],[scan(p) for p in ho],setting,source='simulation',**kwargs),
              'affine':V.calibrate_affine_width([scan(p) for p in tr],[scan(p) for p in ho],setting,source='simulation',**kwargs)}
        c['executed_calibrations'][group]={'train_ids':[p['acquisition_id'] for p in tr],
            'acceptance_ids':[p['acquisition_id'] for p in ho],'profile_sha256':c['profile_sha256'],
            'train_input_digest':fitting_digest(tr),'acceptance_input_digest':fitting_digest(ho),
            'fits':{arm:native(asdict(value)) for arm,value in fits.items()}}
        for p in plans:
            if p['group_id']!=group or p['split']!='TEST':continue
            q=p['input_payload'];x=np.array(q['x_m']);y=np.array(q['envelope_nt'])
            common={'baseline_nt':q['baseline_nt'],'noise_nt':q['noise_nt'],'altitude_m':0.,'allow_simulation_calibration':True}
            outputs={'constant':V.estimate_with_calibrated_models(x,y,[(setting,fits['constant'])],**common),
                     'affine':V.estimate_with_affine_calibration(x,y,setting,fits['affine'],**common)}
            results[p['acquisition_id']]={arm:{'input_sha256':p['input_sha256'],'profile_sha256':c['profile_sha256'],
                'payload':native(asdict(value))} for arm,value in outputs.items()}
    rows=[]
    for p in plans:
        row={k:v for k,v in p.items() if k!='ordinal'}
        row.update(time_s=float(p['ordinal']),t_ns=str(p['ordinal']*1_000_000_000),
                   session_id='__RUN_SESSION__',capture_session_id='__RUN_SESSION__',source_kind='SYNTHETIC',
                   method_results=results.get(p['acquisition_id'],{}))
        if scenario=='wrong_version' and p is test:row['method_results']['affine']['profile_sha256']='0'*64
        if scenario=='mismatched_input' and p is test:row['method_results']['affine']['input_sha256']='0'*64
        if scenario=='mixed_session' and p is test:row['capture_session_id']='AES__OTHER'
        row['result_sha256']=sha(row['method_results']);rows.append(row)
    if scenario=='missing_test_record':rows=[r for r in rows if r['acquisition_id']!=test['acquisition_id']]
    if scenario=='missing_failed_test':rows=[r for r in rows if not(r['split']=='TEST' and r['acquisition_id'].endswith('_0'))]
    return rows,c


def bind_session(rows,session):
    for row in rows:
        for key in ('session_id','capture_session_id'):
            if row[key]=='__RUN_SESSION__':row[key]=session


def freeze_sources(run,c):
    for relative,digest in c['vendor_hashes'].items():
        source=core.ROOT/relative
        if core.digest(source)!=digest:raise ValueError('attribution vendor changed during replay')
        target=run/'raw/reused_sources'/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(source.read_bytes())
    prefix='_ae_attribution_'+sha(c['vendor_hashes'])[:16]
    executed={str(Path(module.__file__).relative_to(core.ROOT)):core.digest(module.__file__)
              for name,module in sys.modules.items() if name.startswith(prefix+'.') and getattr(module,'__file__',None)}
    if executed!=c['vendor_hashes']:raise ValueError('executed width-method dependency not frozen')
    core.write_json(run/'raw/attribution_source_contract.json',{'sources':c['vendor_hashes'],'executed_sources':executed,
        'namespace_initializers_skipped':['auv_mag_tracking/__init__.py','v2/__init__.py'],
        'methods':c['methods'],'test_labels_used_for_fit':c['scenario']=='leaked_test_label',
        'executed_calibrations':c['executed_calibrations'],'runtime_test_truth_supplied':False,
        'physical_trials':0,'field_release_authorized':False})


def validate_config(c):
    if c.get('scope')!='SYNTHETIC_PAIRED_THREE_SPLIT_WIDTH_API':raise ValueError('explicit attribution scope required')
    if sha(c['profile'])!=c['profile_sha256']:raise ValueError('profile hash mismatch')
    profile=c['profile']
    if profile['calibration_source']!='simulation' or profile['allow_simulation_calibration'] is not True:
        raise ValueError('explicit isolated simulation calibration scope required')
    plans=c['planned_acquisitions']
    if len(plans)!=33 or {p['group_id'] for p in plans}!={'g0','g1','g2'}:raise ValueError('complete three-group acquisition plan required')
    ids=[p['acquisition_id'] for p in plans];canonical=[p['canonical_acquisition_id'] for p in plans]
    if len(set(ids))!=33 or len(set(canonical))!=33:raise ValueError('canonical acquisition alias or duplicate plan')
    if len({p['input_sha256'] for p in plans})!=33:raise ValueError('duplicate input content across acquisition/split plan')
    if set(c['executed_calibrations'])!={'g0','g1','g2'}:raise ValueError('all planned fits required')
    for group in ('g0','g1','g2'):
        ps=[p for p in plans if p['group_id']==group];fit=c['executed_calibrations'][group]
        if any(sum(p['split']==split for p in ps)!=n for split,n in [('TRAIN',5),('HOLDOUT',3),('TEST',3)]):raise ValueError('full TRAIN/HOLDOUT/TEST split required')
        if fit['train_ids']!=[p['acquisition_id'] for p in ps if p['split']=='TRAIN'] or fit['acceptance_ids']!=[p['acquisition_id'] for p in ps if p['split']=='HOLDOUT']:
            raise ValueError('final TEST leakage or selective fitting inputs')
        if fit['profile_sha256']!=c['profile_sha256'] or set(fit['fits'])!=set(ARMS):raise ValueError('unmatched method profiles')
        if fit['train_input_digest']!=fitting_digest([p for p in ps if p['split']=='TRAIN']) or fit['acceptance_input_digest']!=fitting_digest([p for p in ps if p['split']=='HOLDOUT']):
            raise ValueError('fit inputs/annotations not bound to frozen split plan')
        for arm,value in fit['fits'].items():
            if value['source']!='simulation' or value['shape_model']!=profile['fwhm']['shape_model'] or type(value['accepted']) is not bool:
                raise ValueError('native fit source/model/acceptance mismatch')
    for i,p in enumerate(plans):
        if p['ordinal']!=i or p['split'] not in SPLITS:raise ValueError('explicit frozen assembly order required')
        if sha(p['input_payload'])!=p['input_sha256']:raise ValueError('planned input digest mismatch')
        q=p['input_payload'];x=q['x_m'];y=q['envelope_nt']
        if len(x)!=301 or len(y)!=len(x) or not all(finite(v) for v in x+y):raise ValueError('bounded finite native scan required')
        if any(b<=a for a,b in zip(x,x[1:])):raise ValueError('ordered spatial coordinates required')
        if p['reference_usage']!={'TRAIN':'FIT_TARGET','HOLDOUT':'ACCEPTANCE_ONLY','TEST':'FINAL_TEST_ONLY'}[p['split']]:raise ValueError('final TEST labels must be separate')
        if p['reference_valid'] is not False and not(finite(p['reference_m']) and p['reference_m']>0):raise ValueError('valid separation reference must be positive')
        if type(p['reference_valid']) is not bool or type(p['reference_independent']) is not bool:raise ValueError('explicit annotation qualification required')
        if p['split']!='TEST' and not(p['reference_valid'] and p['reference_independent'] and p['reference_source_id']=='synthetic_generator_parameter'):
            raise ValueError('declared training/acceptance target source required')
        if p['reference_kind']!='SYNTHETIC_GENERATOR_PARAMETER_NOT_PHYSICAL_TRUTH':raise ValueError('unsupported reference grade')
    return {p['acquisition_id']:p for p in plans}


def issues(rows,c):
    try:
        plans=validate_config(c);seen=set();last=-1
        for r in rows:
            aid=r['acquisition_id']
            if aid not in plans or aid in seen:raise ValueError('duplicate or unplanned observed acquisition')
            seen.add(aid);p=plans[aid]
            if p['ordinal']<=last or integer_ns(r['t_ns'])!=p['ordinal']*1_000_000_000 or r['time_s']!=p['ordinal']:
                raise ValueError('assembly coordinate/order mismatch')
            last=p['ordinal']
            if r['session_id']!=r['capture_session_id'] or r['source_kind']!='SYNTHETIC':raise ValueError('mixed capture session or unsupported source grade')
            if any(r[k]!=v for k,v in p.items() if k!='ordinal'):raise ValueError('observed acquisition differs from frozen plan')
            out=r['method_results']
            if sha(out)!=r['result_sha256'] or set(out)!=(set(ARMS) if p['split']=='TEST' else set()):raise ValueError('native output inventory/digest mismatch')
            for arm,value in out.items():
                if value['input_sha256']!=p['input_sha256'] or value['profile_sha256']!=c['profile_sha256']:raise ValueError('unmatched method input/version')
                op=value['payload']
                if type(op['valid']) is not bool or not isinstance(op['reason_codes'],list):raise ValueError('explicit native qualification required')
                if op['valid'] and not finite(op['vertical_separation_m']):raise ValueError('qualified output requires finite separation')
                if not op['valid'] and op['vertical_separation_m'] is not None:raise ValueError('native rejected separation must remain missing')
        return []
    except (KeyError,ValueError,TypeError,OverflowError) as exc:return [str(exc)]


def summarize(rows,c):
    problems=issues(rows,c)
    if problems:raise ValueError('; '.join(problems))
    plans=c['planned_acquisitions'];observed={r['acquisition_id']:r for r in rows};cases=[]
    for p in plans:
        if p['split']!='TEST':continue
        r=observed.get(p['acquisition_id']);label=(p['reference_valid'] is True and p['reference_independent'] is True and p['reference_source_id']=='synthetic_generator_parameter')
        item={'acquisition_id':p['acquisition_id'],'group_id':p['group_id'],'recorded':r is not None,'reference_qualified':label,
              'reference_m':p['reference_m'],'exclusions':[]}
        if r is None:item['exclusions'].append('MISSING_PLANNED_FINAL_TEST_RECORD')
        if not label:item['exclusions'].append('FINAL_TEST_REFERENCE_UNAVAILABLE_OR_NOT_INDEPENDENT_OF_ESTIMATE')
        for arm in ARMS:
            op=r['method_results'][arm]['payload'] if r else None
            valid=op is not None and op['valid'] is True
            item[arm+'_valid']=valid;item[arm+'_estimate_m']=op['vertical_separation_m'] if op else None
            item[arm+'_reason_codes']=op['reason_codes'] if op else ['NOT_RECORDED']
            item[arm+'_error_m']=op['vertical_separation_m']-p['reference_m'] if valid and label else None
            if op is not None and not valid:item['exclusions'].append('NATIVE_REJECTION:'+arm)
        item['paired_eligible']=not item['exclusions']
        item['absolute_error_delta_m']=abs(item['affine_error_m'])-abs(item['constant_error_m']) if item['paired_eligible'] else None
        cases.append(item)
    groups=[]
    for group in ('g0','g1','g2'):
        cs=[x for x in cases if x['group_id']==group];eligible=all(x['paired_eligible'] for x in cs)
        value=sum(x['absolute_error_delta_m'] for x in cs)/len(cs) if eligible else None
        groups.append({'group_id':group,'planned_test_scans':len(cs),'recorded_test_scans':sum(x['recorded'] for x in cs),
            'paired_eligible_test_scans':sum(x['paired_eligible'] for x in cs),'primary_mae_delta_m':value,
            'constant_valid':sum(x['constant_valid'] for x in cs),'affine_valid':sum(x['affine_valid'] for x in cs),
            'constant_fit_accepted':c['executed_calibrations'][group]['fits']['constant']['accepted'],
            'affine_fit_accepted':c['executed_calibrations'][group]['fits']['affine']['accepted'],
            'constant_parameters':1,'affine_parameters':2,'latency_delta_ms':None,
            'evidence_grade':'SYNTHETIC_PAIRED_REPLAY_NOT_PHYSICAL','physical_trials':0,
            'limitation':'conditional original API outputs; missing/rejected cases retained, no controller or field benefit'})
    complete=all(g['primary_mae_delta_m'] is not None for g in groups)
    m={'M01':metric(sum(g['primary_mae_delta_m'] for g in groups)/3 if complete else None,'m',3,
        None if complete else 'INCOMPLETE_OR_UNQUALIFIED_FULL_FINAL_TEST_PLAN',planned_test_scans=9,eligible_groups=sum(g['primary_mae_delta_m'] is not None for g in groups))}
    for key,arm in [('M02','constant'),('M03','affine')]:
        m[key]=metric(sum(x[arm+'_valid'] for x in cases)/9,'fraction',9,None,
            quantity='documented valid output coverage, not true reliability',unrecorded=sum(not x['recorded'] for x in cases),
            observed_rejections=sum(x['recorded'] and not x[arm+'_valid'] for x in cases))
    m['M04']=metric(sum(x['paired_eligible'] for x in cases)/9,'fraction',9,None)
    m['M05']=metric(sum(g['primary_mae_delta_m'] is not None for g in groups)/3,'fraction',3,None)
    m['M06']=metric(len(rows)/33,'fraction',33,None)
    m['M07']=metric(None,'m',0,'PHYSICAL_METHOD_BENEFIT_NOT_RUN',independent_physical_trials=0)
    m['M08']=metric(None,'ms',0,'NATIVE_KERNEL_COUNTERS_NOT_RECORDED')
    m['M09']=metric(sum(x['reference_qualified'] for x in cases)/9,'fraction',9,None)
    return {'groups':groups,'test_cases':cases,'planned_acquisitions':33,'planned_test_scans':9,
            'recorded_acquisitions':len(rows),'primary_full_plan_evaluable':complete,
            'independent_physical_trials':0,'field_release_authorized':False},m


def analyze(rows,c):
    _,metrics=summarize(rows,c)
    return [dict(r) for r in rows],metrics


def render(rows,c,figure,label):
    import matplotlib.pyplot as plt
    summary,_=summarize(rows,c);groups=summary['groups'];cases=summary['test_cases']
    fig,axes=plt.subplots(3,1,figsize=(12,10))
    x=np.arange(9)
    for arm,marker in [('constant','o'),('affine','x')]:
        y=[abs(v[arm+'_error_m']) if v[arm+'_error_m'] is not None else np.nan for v in cases]
        axes[0].plot(x,y,marker=marker,ls='none',label=arm+' eligible absolute error')
        axes[1].step(x,[int(v[arm+'_valid']) if v['recorded'] else np.nan for v in cases],where='mid',label=arm+' documented valid')
    axes[0].set(ylabel='Error (m)',ylim=(0,max([.1]+[abs(v[a+'_error_m']) for v in cases for a in ARMS if v[a+'_error_m'] is not None])*1.25))
    if not any(v[a+'_error_m'] is not None for v in cases for a in ARMS):
        axes[0].set_yticks([])
        axes[0].text(.5,.5,'No qualified final TEST errors: reference or outputs unavailable',ha='center',transform=axes[0].transAxes,fontsize=9)
    axes[1].set(ylabel='Boolean',ylim=(-.15,1.15),yticks=[0,1])
    for ax in axes[:2]:ax.set_xticks(x,[v['acquisition_id'] for v in cases],rotation=25,ha='right');ax.legend(loc='upper left',fontsize=8)
    for i,g in enumerate(groups):
        value=g['primary_mae_delta_m']
        if value is None:axes[2].text(i,.5,'NOT\nEVALUABLE',ha='center',va='center',fontsize=9,transform=axes[2].get_xaxis_transform())
        else:axes[2].scatter([i],[value],marker='D')
    axes[2].axhline(0,color='gray',ls=':');axes[2].set(xlim=(-.6,2.6),xticks=range(3),xticklabels=[g['group_id'] for g in groups],ylabel='Affine - constant\nMAE (m)')
    if not any(g['primary_mae_delta_m'] is not None for g in groups):axes[2].set_yticks([])
    for ax in axes:ax.grid(alpha=.2)
    fig.suptitle(figure+' | '+label+'\nExisting constant-factor vs affine-width API; scenario='+c['scenario']+'\nTRAIN / acceptance HOLDOUT / final TEST separate; physical trials=0',fontsize=11)
    fig.subplots_adjust(top=.85,bottom=.16,left=.12,right=.96,hspace=.65)
    fig.text(.08,.035,'All 9 planned TEST acquisitions and 3 groups remain. Missing/rejected outputs are not zero error.\nPrimary aggregate is withheld unless the full paired plan is eligible; no physical/controller benefit.\nNative release gates retained. Kernel timing and final human publication review NOT_RUN.',fontsize=9)
    return fig,{'recipe_script':'tools/auv_evidence/attribution.py','recipe_sha256':core.digest(Path(__file__)),
        'input_columns':['acquisition_id','group_id','split','input_payload','input_sha256','method_results','reference_m','reference_valid','reference_independent'],
        'analysis_time_window_ns':['0','32000000000'],'time_role':'synthetic record assembly index, not acquisition duration or latency',
        'selection':'all predeclared final TEST scans; no interpolation; native rejected outputs and missing/unknown references retained',
        'physical_validation':'NOT_RUN','independent_physical_trials':0,'field_release_authorized':False}
