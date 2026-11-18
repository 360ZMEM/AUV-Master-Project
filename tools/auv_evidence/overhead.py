"""Paired offline recorder cost: artificial timing fixtures and real host counters."""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import platform
import statistics
import time

from . import core
from .metrics import integer_ns, metric
from .recorder import record_jsonl

MODES = ('minimal', 'durable', 'preview')
SCENARIOS = ('default', 'missing_arm', 'record_loss', 'unverified_observer')
FIELDS = {'pair_id':'text', 'mode':'enum', 'cycle_id':'count', 'status':'enum',
          'scheduled_ns':'ns_string', 'start_ns':'ns_string', 'end_ns':'ns_string', 'period_ns':'ns_string',
          'observer_verified':'bool', 'profile_fingerprint':'text', 'workload_sha256':'text',
          'measurement_kind':'enum', 'log_present':'bool', 'arm_cpu_ms':'ms', 'arm_wall_ms':'ms',
          'arm_rss_start_mb':'MiB', 'arm_rss_peak_mb':'MiB', 'arm_write_bytes':'byte'}


def fingerprint(profile):
    return hashlib.sha256(json.dumps(profile, sort_keys=True, separators=(',',':')).encode()).hexdigest()


def configuration(pairs=2, cycles=4, period_ns=10_000_000):
    return {'pairs':[f'p{i:02d}' for i in range(pairs)], 'modes':list(MODES), 'cycles':cycles,
            'period_ns':str(period_ns), 'profile_fingerprint':fingerprint({'cycles':cycles,'period_ns':period_ns,'modes':MODES}),
            'workload_sha256':hashlib.sha256(b'known synthetic file stream').hexdigest(),
            'threshold_source':'analysis deadline only; no approved target/field limits',
            'target_validation':'NOT_RUN / HANDOFF', 'gui_scope':'offscreen Agg only; no Qt/video/ROS',
            'observer_scope':'minimum in-memory timer independent of optional logger; same process, not an external clock'}


def fixture(scenario='default'):
    if scenario not in SCENARIOS:raise ValueError('unknown overhead fixture scenario')
    config=configuration();config.update(scenario=scenario,adapter='overhead_fixture')
    rows=[];origin=1_000_000_000_000
    for p,pair in enumerate(config['pairs']):
        for m,mode in enumerate(MODES):
            if scenario=='missing_arm' and p==0 and mode=='durable':continue
            base=origin+(p*3+m)*1_000_000_000;previous=base
            for i,cost in enumerate({'minimal':[1,2,1,2],'durable':[2,3,2,3],'preview':[4,12,4,12]}[mode]):
                scheduled=base+i*10_000_000;start=max(scheduled,previous);end=start+cost*1_000_000;previous=end
                row={'t_ns':str(end-origin),'time_s':(end-origin)/1e9,'receive_monotonic_ns':str(end),
                     'receive_utc_ns':None,'source_stamp_ns':None,'pair_id':pair,'mode':mode,'cycle_id':i,'status':'ok',
                     'scheduled_ns':str(scheduled),'start_ns':str(start),'end_ns':str(end),'period_ns':config['period_ns'],
                     'observer_verified':scenario!='unverified_observer','profile_fingerprint':config['profile_fingerprint'],
                     'workload_sha256':config['workload_sha256'],'measurement_kind':'SYNTHETIC_TIMING_FIXTURE',
                     'log_present':mode!='minimal' and not(scenario=='record_loss' and p==0 and mode=='durable' and i==2),
                     'arm_cpu_ms':{'minimal':1.,'durable':2.,'preview':4.}[mode], 'arm_wall_ms':42.,
                     'arm_rss_start_mb':100.,'arm_rss_peak_mb':{'minimal':101.,'durable':102.,'preview':103.}[mode],
                     'arm_write_bytes':{'minimal':0,'durable':4096,'preview':8192}[mode]}
                rows.append(row)
    return rows,config


def validate_config(config):
    if (not isinstance(config.get('pairs'),list) or not config['pairs'] or len(set(config['pairs']))!=len(config['pairs'])
            or any(not isinstance(p,str) or not p for p in config['pairs']) or config.get('modes')!=list(MODES)
            or type(config.get('cycles')) is not int or config['cycles']<=0 or integer_ns(config['period_ns'])<=0):
        raise ValueError('explicit unique pairs, three declared modes, positive cycles/period required')
    for key in ('profile_fingerprint','workload_sha256'):
        if not isinstance(config.get(key),str) or len(config[key])!=64:
            raise ValueError('frozen workload/profile SHA required')


def issues(rows,config):
    validate_config(config)
    problems=[];seen=set();domains=set();previous={};arm_resources={}
    for i,r in enumerate(rows):
        bad=[];key=(r.get('pair_id'),r.get('mode'),r.get('cycle_id'))
        if (key[0] not in config['pairs'] or key[1] not in MODES or type(key[2]) is not int or not 0<=key[2]<config['cycles']):bad.append('UNPLANNED_CYCLE')
        if key in seen:bad.append('DUPLICATE_CYCLE')
        seen.add(key)
        for field in ('profile_fingerprint','workload_sha256','period_ns'):
            if r.get(field)!=config[field]:bad.append('PAIR_CONFIGURATION_MISMATCH:'+field)
        if r.get('status') not in {'ok','logger_abort','not_run'}:bad.append('UNKNOWN_CYCLE_STATUS')
        if type(r.get('observer_verified')) is not bool or type(r.get('log_present')) is not bool:bad.append('UNTYPED_OBSERVER_OR_LOG_FLAG')
        domains.add(tuple(r.get(k) for k in ('session_id','source_id','host_id','boot_id','clock_id','source_kind','measurement_kind')))
        arm=key[:2]
        try:
            scheduled=integer_ns(r['scheduled_ns'])
            if arm in previous:
                old_id,old_schedule,old_end=previous[arm]
                if key[2]<=old_id or scheduled-old_schedule!=(key[2]-old_id)*integer_ns(config['period_ns']):bad.append('SCHEDULE_RESET_OR_INCONSISTENT_CYCLE_ID')
                if old_end is not None and r.get('start_ns') is not None and integer_ns(r['start_ns'])<old_end:bad.append('OVERLAPPING_SERIAL_CYCLES')
            previous[arm]=(key[2],scheduled,integer_ns(r['end_ns']) if r.get('end_ns') is not None else None)
            if r.get('start_ns') is not None and integer_ns(r['start_ns'])<scheduled:bad.append('START_BEFORE_SCHEDULE')
            if r.get('end_ns') is not None and (r.get('start_ns') is None or integer_ns(r['end_ns'])<integer_ns(r['start_ns'])):bad.append('END_BEFORE_START')
            if r.get('status')=='ok' and (r.get('start_ns') is None or r.get('end_ns') is None):bad.append('MISSING_COMPLETION_TIME')
        except (ValueError,TypeError,KeyError):bad.append('INVALID_NATIVE_NS')
        resources=tuple(r.get(k) for k in ('arm_cpu_ms','arm_wall_ms','arm_rss_start_mb','arm_rss_peak_mb','arm_write_bytes'))
        if any(v is not None and (not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or v<0) for v in resources):bad.append('INVALID_RESOURCE_COUNTER')
        if arm in arm_resources and resources!=arm_resources[arm]:bad.append('INCONSISTENT_ARM_RESOURCE_SNAPSHOT')
        arm_resources[arm]=resources
        if bad:problems.append({'row':i,'reasons':bad})
    if len(domains)>1:problems.append({'row':None,'reasons':['MIXED_HOST_BOOT_CLOCK_OR_MEASUREMENT_KIND']})
    return problems


def summarize(rows,config):
    bad=issues(rows,config)
    if bad:raise ValueError('invalid overhead pairing: '+json.dumps(bad))
    arms=[]
    for pair in config['pairs']:
        for mode in MODES:
            records=[r for r in rows if r['pair_id']==pair and r['mode']==mode]
            observed={r['cycle_id']:r for r in records};valid=[];misses=0
            clock_ok=bool(records) and all(r['observer_verified'] for r in records)
            for i in range(config['cycles']):
                row=observed.get(i)
                if row is None or row['status']!='ok':misses+=1;continue
                if clock_ok:
                    response=(integer_ns(row['end_ns'])-integer_ns(row['scheduled_ns']))/1e6
                    valid.append(response);misses+=integer_ns(row['end_ns'])>integer_ns(row['scheduled_ns'])+integer_ns(config['period_ns'])
            first=records[0] if records else {}
            complete=clock_ok and len(valid)==config['cycles']
            expected_log=config['cycles'] if mode!='minimal' else 0
            logged=sum(r['log_present'] for r in records) if expected_log else 0
            rss_start,rss_peak=first.get('arm_rss_start_mb'),first.get('arm_rss_peak_mb')
            arms.append({'pair_id':pair,'mode':mode,'observed_cycles':len(records),'planned_cycles':config['cycles'],
                         'eligible':complete,'mean_response_ms':statistics.mean(valid) if complete else None,
                         'miss_or_unobserved_fraction':misses/config['cycles'] if clock_ok or not records else None,
                         'missing_cycles':config['cycles']-len(records),'expected_log_records':expected_log,
                         'logged_records':logged,'lost_log_records':expected_log-logged,
                         'cpu_ms':first.get('arm_cpu_ms') if clock_ok else None,
                         'wall_ms':first.get('arm_wall_ms'),
                         'rss_growth_mb':max(0.,rss_peak-rss_start) if rss_peak is not None and rss_start is not None and clock_ok else None,
                         'write_bytes':first.get('arm_write_bytes'),
                         'reason':None if complete else 'MISSING_OR_FAILED_CYCLES' if clock_ok or not records else 'OBSERVER_CLOCK_UNVERIFIED'})
    paired=[]
    for pair in config['pairs']:
        baseline=next(a for a in arms if a['pair_id']==pair and a['mode']=='minimal')
        for mode in ('durable','preview'):
            arm=next(a for a in arms if a['pair_id']==pair and a['mode']==mode)
            p={'pair_id':pair,'mode':mode,'eligible':baseline['eligible'] and arm['eligible']}
            for key in ('mean_response_ms','miss_or_unobserved_fraction','cpu_ms','rss_growth_mb'):
                a,b=baseline[key],arm[key]
                usable=p['eligible'] or key=='miss_or_unobserved_fraction'
                p[key+'_delta']=b-a if usable and a is not None and b is not None else None
            paired.append(p)
    metrics={}
    definitions=[('M01','durable','mean_response_ms_delta','ms'),('M02','preview','mean_response_ms_delta','ms'),
                 ('M03','durable','miss_or_unobserved_fraction_delta','fraction'),('M04','preview','miss_or_unobserved_fraction_delta','fraction'),
                 ('M05','durable','cpu_ms_delta','ms'),('M06','preview','cpu_ms_delta','ms'),
                 ('M07','durable','rss_growth_mb_delta','MiB'),('M08','preview','rss_growth_mb_delta','MiB')]
    for mid,mode,field,unit in definitions:
        values=[p[field] for p in paired if p['mode']==mode and p[field] is not None]
        metrics[mid]=metric(statistics.median(values) if values else None,unit,len(values),
                            None if values else 'NO_VALID_PAIRED_OBSERVATIONS',planned_pairs=len(config['pairs']),
                            definition='median of candidate minus matched minimal arm; signed differences retained')
    logging=[a for a in arms if a['expected_log_records']]
    expected=sum(a['expected_log_records'] for a in logging);lost=sum(a['lost_log_records'] for a in logging)
    metrics['M09']=metric(lost/expected if expected else None,'fraction',expected,None if expected else 'NO_EXPECTED_LOG_RECORDS',lost_records=lost)
    metrics['M10']=metric(sum(p['eligible'] for p in paired)/len(paired),'fraction',len(paired),
                          definition='eligible baseline/candidate comparisons / ALL declared comparisons')
    modes=[]
    for mode in MODES:
        selected=[a for a in arms if a['mode']==mode]
        def median(field):
            values=[a[field] for a in selected if a[field] is not None and (a['eligible'] or field=='write_bytes')]
            return statistics.median(values) if values else None
        modes.append({'mode':mode,'planned_arms':len(selected),'eligible_arms':sum(a['eligible'] for a in selected),
                      'planned_cycles':len(selected)*config['cycles'],'observed_cycles':sum(a['observed_cycles'] for a in selected),
                      'median_response_ms':median('mean_response_ms'),'median_cpu_ms':median('cpu_ms'),
                      'median_rss_growth_mb':median('rss_growth_mb'),'median_os_write_bytes':median('write_bytes'),
                      'lost_log_records':sum(a['lost_log_records'] for a in selected),
                      'selected_for_target':'NOT_SELECTED; target workload/thresholds NOT_RUN',
                      'policy':'RAM minimum observer only' if mode=='minimal' else 'record_jsonl flush+fsync each row'+('; warmed offscreen Agg preview' if mode=='preview' else '')})
    return {'arms':arms,'paired':paired,'modes':modes},metrics


def analyze(rows,config):
    summary,metrics=summarize(rows,config)
    normalized=[]
    for r in rows:
        row=dict(r)
        row['response_ms']=(integer_ns(r['end_ns'])-integer_ns(r['scheduled_ns']))/1e6 if r['status']=='ok' and r['observer_verified'] else None
        normalized.append(row)
    return normalized,metrics


def add_log_inventory(run,config,summary):
    """Frozen file sizes are separate observations from kernel IO attribution."""
    inventory=[]
    directory=(run/'raw/logs').resolve()
    for pair in config['pairs']:
        for mode in MODES:
            path=(directory/f'{pair}-{mode}.jsonl').resolve()
            if not path.is_relative_to(directory):raise ValueError('log reference escapes frozen log directory')
            present=path.is_file()
            inventory.append({'pair_id':pair,'mode':mode,'path':str(path.relative_to(run)) if present else None,
                              'bytes':path.stat().st_size if present else 0,
                              'sha256':core.digest(path) if present else None,
                              'scope':'frozen file bytes, not physical disk IO; minimal log intentionally absent' if mode=='minimal' else 'frozen optional log bytes'})
    summary['log_file_inventory']=inventory
    for mode in summary['modes']:
        mode['median_frozen_log_file_bytes']=statistics.median(e['bytes'] for e in inventory if e['mode']==mode['mode'])
    return summary


def rss_mb():
    try:
        return int(Path('/proc/self/statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')/1024**2
    except (OSError,ValueError,IndexError,AttributeError):return None


def io_counters():
    try:return {k:int(v) for k,v in (line.split(':') for line in Path('/proc/self/io').read_text().splitlines())}
    except (OSError,ValueError):return None


def capture(profile):
    """Bounded synchronous host microbenchmark; metadata persistence is outside timing."""
    from .stages import CONTRACTS
    required={'pairs':(1,8),'cycles':(4,100),'period_ms':(2,50),'work_iterations':(1,1000),'payload_bytes':(16,4096),'preview_every':(1,100)}
    if set(profile)!=set(required):raise ValueError('host profile accepts only explicit bounded workload keys; no live/transport options')
    for key,(low,high) in required.items():
        if type(profile.get(key)) is not int or not low<=profile[key]<=high:raise ValueError('bounded integer profile required: '+key)
    if 3*profile['pairs']*profile['cycles']*profile['period_ms']>60_000:raise ValueError('host benchmark nominal duration exceeds 60s')
    config=configuration(profile['pairs'],profile['cycles'],profile['period_ms']*1_000_000)
    config.update(adapter='host_overhead',profile=profile,measurement_scope='REAL_HOST_COUNTERS_ON_SYNTHETIC_WORKLOAD',
                  workload_source_kind='SYNTHETIC',sample_rate_hz=1000/profile['period_ms'],scenario='host_measured',
                  clock_information={k:getattr(time.get_clock_info('monotonic'),k) for k in ('implementation','monotonic','adjustable','resolution')})
    workload=[{'cycle_id':i,'payload':('0123456789abcdef'*((profile['payload_bytes']+15)//16))[:profile['payload_bytes']],
               'source_kind':'SYNTHETIC'} for i in range(profile['cycles'])]
    encoded=[json.dumps(p,sort_keys=True,separators=(',',':')).encode() for p in workload]
    workload_bytes=''.join(json.dumps(p,ensure_ascii=False,allow_nan=False)+'\n' for p in workload).encode('utf-8')
    config['workload_sha256']=hashlib.sha256(workload_bytes).hexdigest()
    config['workload_compute_encoding']='preloaded file objects -> sorted compact UTF-8 JSON; file SHA covers original JSONL bytes'
    config['profile_fingerprint']=fingerprint(profile)
    run=core.new_run('AE-S3-05',source_kind='REAL',run_mode='host_microbenchmark',processing='DIRECT',config=config,feedback_kind='UNKNOWN')
    manifest=core.read_json(run/'manifest.initial.yaml');all_rows=[];events=[];arms=[]
    record_jsonl(run/'raw/workload.jsonl',workload)
    if core.digest(run/'raw/workload.jsonl')!=config['workload_sha256']:raise ValueError('workload file byte hash mismatch')
    workload=core.read_records(run/'raw/workload.jsonl')
    encoded=[json.dumps(p,sort_keys=True,separators=(',',':')).encode() for p in workload]
    origin=time.monotonic_ns();host='host-'+hashlib.sha256(platform.node().encode()).hexdigest()[:12]
    try:boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    except OSError:boot='UNVERIFIED_BOOT; process-local scope only'
    clock='python_monotonic_ns:pid'+str(os.getpid())
    setup_start=time.monotonic_ns();setup_rss=rss_mb()
    try:
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        figure=Figure(figsize=(3,2));canvas=FigureCanvasAgg(figure);ax=figure.subplots();line,=ax.plot(range(32),[0]*32)
        ax.set_ylim(0,256);canvas.draw()
        core.write_json(run/'raw/preview_startup.json',{'elapsed_ns':str(time.monotonic_ns()-setup_start),'rss_before_mb':setup_rss,
                        'rss_after_mb':rss_mb(),'scope':'one-time import/initialization/first draw excluded from warmed cycle comparison; baseline also retains preview allocation'})
        for pair_index,pair in enumerate(config['pairs']):
            order=MODES[pair_index%3:]+MODES[:pair_index%3]
            if (pair_index//3)%2:order=tuple(reversed(order))
            for mode in order:
                arm_rows=[];start_rss=rss_mb();peak_rss=start_rss;io_before=io_counters()
                wall_start=time.monotonic_ns();cpu_start=time.process_time_ns();scheduled_origin=wall_start+2_000_000
                events.append({'event':'mode_start','pair_id':pair,'mode':mode,'monotonic_ns':str(wall_start),'gui':'Agg_OFFSCREEN' if mode=='preview' else 'OFF','video':'OFF'})
                outputs=[]
                def observed(i,scheduled,start,end,status):
                    nonlocal peak_rss
                    observed_ns=time.monotonic_ns();rss=rss_mb()
                    if rss is not None:peak_rss=rss if peak_rss is None else max(peak_rss,rss)
                    arm_rows.append({'pair_id':pair,'mode':mode,'cycle_id':i,'status':status,'scheduled_ns':str(scheduled),
                                     'start_ns':str(start) if start is not None else None,'end_ns':str(end) if end is not None else None,
                                     'period_ns':config['period_ns'],'observer_verified':True,'profile_fingerprint':config['profile_fingerprint'],
                                     'workload_sha256':config['workload_sha256'],'measurement_kind':'REAL_HOST_COUNTERS',
                                     'run_id':run.name,'session_id':manifest['session_id'],'source_kind':'REAL','source_id':'minimum_host_observer',
                                     'host_id':host,'boot_id':boot,'clock_id':clock,'record_id':f'{pair}:{mode}:{i}', 'source_seq':len(all_rows)+len(arm_rows),
                                     'source_stamp_ns':None,'receive_monotonic_ns':str(observed_ns),'receive_utc_ns':str(time.time_ns()),
                                     'timestamp_kind':'HOST_OBSERVER_MONOTONIC; not hardware receive', 'value_valid':True,'missing_reason':None,
                                     'source_file':'raw/records.jsonl','source_offset':len(all_rows)+len(arm_rows)+1,
                                     'field_missing_reasons':{'source_stamp_ns':'NO_DEVICE_SOURCE; workload is separate synthetic file',
                                                             'queue_depth':'NO_QUEUE_SYNCHRONOUS_RECORDER'},
                                     't_ns':str(observed_ns-origin),'time_s':(observed_ns-origin)/1e9,'units':CONTRACTS['AE-S3-05']})
                def packets():
                    for i,data in enumerate(encoded):
                        if time.monotonic_ns()-origin>90_000_000_000:raise TimeoutError('bounded host benchmark wall time exceeded 90s')
                        scheduled=scheduled_origin+i*integer_ns(config['period_ns'])
                        remaining=(scheduled-time.monotonic_ns())/1e9
                        if remaining>0:time.sleep(remaining)
                        start=time.monotonic_ns();digest=data
                        for _ in range(profile['work_iterations']):digest=hashlib.sha256(digest).digest()
                        output={'cycle_id':i,'digest':digest.hex(),'payload':workload[i]}
                        outputs.append(output['digest'])
                        if mode=='preview' and i%profile['preview_every']==0:
                            line.set_ydata(list(digest));canvas.draw()
                        success=False
                        try:
                            yield output
                            success=True
                        finally:observed(i,scheduled,start,time.monotonic_ns(),'ok' if success else 'logger_abort')
                generator=packets();path=run/'raw/logs'/f'{pair}-{mode}.jsonl';error=None
                try:
                    if mode=='minimal':
                        for _ in generator:pass
                    else:record_jsonl(path,generator)
                except OSError as exc:
                    error=str(exc);generator.close()
                wall_end=time.monotonic_ns();cpu_end=time.process_time_ns();io_after=io_counters()
                completed={r['cycle_id'] for r in arm_rows}
                for i in range(profile['cycles']):
                    if i not in completed:observed(i,scheduled_origin+i*integer_ns(config['period_ns']),None,None,'not_run')
                logged={}
                if path.is_file():
                    for record in core.read_records(path):logged.setdefault(record['cycle_id'],[]).append(record)
                for row in arm_rows:
                    i=row['cycle_id'];row.update(log_present=mode!='minimal' and i<len(outputs) and logged.get(i)==[{'cycle_id':i,'digest':outputs[i],'payload':workload[i]}],
                        arm_cpu_ms=(cpu_end-cpu_start)/1e6,arm_wall_ms=(wall_end-wall_start)/1e6,
                        arm_rss_start_mb=start_rss,arm_rss_peak_mb=peak_rss,
                        arm_write_bytes=io_after['write_bytes']-io_before['write_bytes'] if io_before is not None and io_after is not None else None)
                    if row['arm_rss_peak_mb'] is None:row['field_missing_reasons']['arm_rss_peak_mb']='RSS_PROVIDER_UNAVAILABLE'
                    if row['arm_write_bytes'] is None:row['field_missing_reasons']['arm_write_bytes']='IO_PROVIDER_UNAVAILABLE'
                all_rows.extend(arm_rows)
                arms.append({'pair_id':pair,'mode':mode,'execution_order':list(order),'error':error,
                             'workload_output_sha256':hashlib.sha256(''.join(outputs).encode()).hexdigest(),
                             'io_before':io_before,'io_after':io_after,'logging_scope':'per-row flush/fsync' if mode!='minimal' else 'independent observer RAM only'})
                events.append({'event':'mode_end','pair_id':pair,'mode':mode,'monotonic_ns':str(wall_end),'error':error})
        core.write_json(run/'raw/arm_capture.json',arms)
        completed_output_hashes={a['workload_output_sha256'] for a in arms if a['error'] is None}
        if len(completed_output_hashes)!=1:raise ValueError('completed arms produced different workload outputs; no paired performance claim')
        record_jsonl(run/'raw/records.jsonl',all_rows);record_jsonl(run/'events.jsonl',events)
        core.finish_run(run)
    except BaseException as exc:
        if 'generator' in locals():
            try:generator.close()
            except Exception:pass
        known_ids={r['record_id'] for r in all_rows}
        for row in locals().get('arm_rows',[]):
            if row['record_id'] in known_ids:continue
            row.update(log_present=False,arm_cpu_ms=None,arm_wall_ms=None,arm_rss_start_mb=None,arm_rss_peak_mb=None,arm_write_bytes=None)
            row['field_missing_reasons']['arm_resources']='INTERRUPTED_BEFORE_FINAL_RESOURCE_SNAPSHOT'
            row['field_missing_reasons']['log_present']='INTERRUPTED_BEFORE_LOG_CONTENT_VALIDATION'
            all_rows.append(row)
        if not (run/'raw/records.jsonl').exists():record_jsonl(run/'raw/records.jsonl',all_rows)
        if not (run/'events.jsonl').exists():record_jsonl(run/'events.jsonl',events)
        if not (run/'manifest.final.yaml').exists():core.finish_run(run,status='ABORTED',reason=str(exc))
        raise
    return run


def render(rows,config,figure_id,caption):
    import matplotlib.pyplot as plt
    summary,_=summarize(rows,config)
    fig,axes=plt.subplots(2,2,figsize=(11,7),constrained_layout=False)
    for ax,field,label in zip(axes.flat,('mean_response_ms_delta','cpu_ms_delta','rss_growth_mb_delta','miss_or_unobserved_fraction_delta'),
                              ('Paired response delta (ms)','Paired process CPU delta (ms)','Paired sampled RSS growth delta (MiB)','Paired miss/unknown fraction delta')):
        found=False
        for mode,marker in [('durable','o'),('preview','x')]:
            selected=[p for p in summary['paired'] if p['mode']==mode and p[field] is not None]
            if selected:
                found=True;ax.scatter([config['pairs'].index(p['pair_id']) for p in selected],[p[field] for p in selected],marker=marker,label=mode)
        if not found:ax.text(.5,.5,'NOT_EVALUABLE: no valid paired observations',ha='center',transform=ax.transAxes,fontsize=9)
        ax.axhline(0,color='black',lw=.7,ls=':');ax.set_ylabel(label,fontsize=9);ax.set_xlabel('Declared pair index');ax.grid(alpha=.2)
    handles,labels=axes[0,0].get_legend_handles_labels()
    if handles:fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.5,.90),ncol=2)
    fig.suptitle(figure_id+'\n'+caption,fontsize=12,y=.98)
    fig.tight_layout(rect=(0,0,1,.90))
    return fig,{'selection':'all predeclared pairs; missing arms/cycles stay in denominators',
                'input_columns':list(FIELDS)+['host_id','boot_id','clock_id','session_id'],
                'plotted_aggregates':['paired candidate-minus-minimal mean response, CPU time, sampled RSS growth, miss-or-unobserved fraction'],
                'resource_scope':'process CPU and sampled RSS growth, warmed shared process; no exclusive allocation claim',
                'target_validation':'NOT_RUN / HANDOFF'}
