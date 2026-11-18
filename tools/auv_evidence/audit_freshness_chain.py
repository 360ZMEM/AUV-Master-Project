#!/usr/bin/env python3
"""G003 original-method offline observations, never a ROS/vehicle run."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core


def verify_sealed(directory, revision):
    directory=Path(directory).resolve();revision=Path(revision).resolve()
    if not revision.is_relative_to(directory):raise ValueError('revision outside audit scope')
    for line in (revision/'checksums.sha256').read_text(encoding='utf-8').splitlines():
        sha,name=line.split('  ',1);path=(directory/name).resolve()
        if not path.is_relative_to(revision) or not path.is_file() or core.digest(path)!=sha:
            raise ValueError('sealed G003 audit file changed: '+name)


def verify_raw(directory):
    directory=Path(directory).resolve();verify_sealed(directory,directory)
    meta=core.read_json(directory/'raw_manifest.json')
    scope=core.read_json(directory/'scope.json')
    if meta['status']!='COMPLETE' or scope['source_kind']!='SYNTHETIC' or scope['is_experiment_run'] is not False or scope['physical_trials']!=0 or scope['field_release_authorized'] is not False:
        raise ValueError('invalid G003 audit scope')
    scenarios=scope['scenario_ids']
    if not scenarios or len(scenarios)!=len(set(scenarios)):raise ValueError('invalid scenario inventory')
    expected_raw={f'raw/{s}{ext}' for s in scenarios for ext in ('.jsonl','.contract.json')}
    actual_raw={str(p.relative_to(directory)) for p in (directory/'raw').rglob('*') if p.is_file()}
    if expected_raw!=actual_raw:raise ValueError('raw G003 audit inventory changed')
    for name,sha in meta['files'].items():
        path=(directory/name).resolve()
        if not path.is_relative_to(directory) or not path.is_file() or core.digest(path)!=sha:raise ValueError('frozen G003 audit input changed: '+name)
    return meta


def create(scenarios):
    from tools.auv_evidence import freshness_chain as f
    from tools.auv_evidence.recorder import record_jsonl
    out=core.data_root()/'freshness_chain'/core.uid('scope');out.mkdir(parents=True)
    print(json.dumps({'scope':str(out),'stage':'STARTED'}),flush=True)
    environment=core.snapshot();core.write_json(out/'environment.json',environment);core.archive_sources(out/'tooling_snapshot',environment)
    vendor={name:core.digest(core.ROOT/name) for name in f.SOURCE_FILES}
    for name,sha in vendor.items():
        path=out/'original_sources'/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((core.ROOT/name).read_bytes())
        if core.digest(path)!=sha:raise ValueError('original callback source changed during freeze')
    core.write_json(out/'scope.json',{'schema_version':1,'experiment_id':'AE-S3-02','gap_id':'AE-S3-02-G003',
      'audit_scope_id':out.name,'source_kind':'SYNTHETIC','scenario_ids':list(scenarios),'original_sources':vendor,
      'is_experiment_run':False,'physical_trials':0,'field_release_authorized':False,
      'scope':'Supplemental original-AST-body/pure-core audit with mock messages/clocks/publishers/wiring. No ROS/node/transport or PID/MPC kernel execution. No registered F/T/M identifiers allocated.'})
    for scenario in scenarios:
        rows,contract=f.fixture(scenario)
        if contract['source_hashes']!=vendor:raise ValueError('executed source differs from frozen version')
        record_jsonl(out/'raw'/(scenario+'.jsonl'),rows)
        core.write_json(out/'raw'/(scenario+'.contract.json'),contract)
        print(json.dumps({'scenario':scenario,'observations':len(rows),'stage':'RAW_WRITTEN'}),flush=True)
    if any(core.digest(core.ROOT/name)!=sha for name,sha in vendor.items()):raise ValueError('original source changed during observations')
    files=[p for folder in ('raw','original_sources','tooling_snapshot') for p in (out/folder).rglob('*') if p.is_file()]
    files += [out/'scope.json',out/'environment.json']
    core.write_json(out/'raw_manifest.json',{'status':'COMPLETE','created_utc':core.utc(),
        'files':{str(path.relative_to(out)):core.digest(path) for path in files},
        'semantics':'raw is the original generated logical-message/API observation trace, not serialized sensor or ROS wire bytes',
        'independent_physical_trials':0,'field_release_authorized':False})
    core.seal(out,out)
    return out


def analyze(directory):
    from tools.auv_evidence import freshness_chain as f
    raw=verify_raw(directory);scope=core.read_json(directory/'scope.json');out=core.revision(directory,'derived')
    summaries=[]
    for scenario in scope['scenario_ids']:
        rows=core.read_records(directory/'raw'/(scenario+'.jsonl'));contract=core.read_json(directory/'raw'/(scenario+'.contract.json'))
        if contract['scenario']!=scenario or contract['source_hashes']!=scope['original_sources']:
            raise ValueError('raw contract/source binding differs from declared scope')
        summaries.append(f.summarize(rows,contract))
    core.write_json(out/'observations.json',summaries);core.write_csv(out/'observations.csv',summaries)
    environment=core.snapshot();core.archive_sources(out/'source_snapshot',environment)
    core.write_json(out/'analysis_manifest.json',{'scope_id':directory.name,'created_utc':core.utc(),'environment':environment,
       'raw_manifest_sha256':core.digest(directory/'raw_manifest.json'),'raw_input_files':raw['files'],
       'status':'PASS','meaning':'All planned observations retained and typed. This does not assert that every source-freshness condition was detected.',
       'firmware_and_runtime_profile':'UNVERIFIED','ros_integration':'NOT_RUN','physical_stop':'NOT_EVALUABLE','field_release_authorized':False})
    core.seal(directory,out);return out


def verified_analysis(directory):
    verify_raw(directory);analysis=core.latest(directory,'derived','analysis_manifest.json')
    verify_sealed(directory,analysis)
    if core.read_json(analysis/'analysis_manifest.json')['raw_manifest_sha256']!=core.digest(directory/'raw_manifest.json'):
        raise ValueError('analysis no longer bound to frozen raw manifest')
    return analysis


LABELS={'fresh':'新鲜输入基线','frozen_magnetic':'冻结磁消息头','frozen_navigation':'冻结导航消息头',
 'frozen_candidate':'冻结候选时刻','source_gates_absent':'未接源时间门','controller_source_gate':'控制器源时间门',
 'supervisor_stops':'监督器停止输出','controller_stops':'控制器停止输出','fresh_pid_ignores_hold':'新命令忽略保持',
 'future_magnetic':'未来磁时间戳','zero_magnetic_stamp':'磁时间戳为零','covariance_invalid':'协方差无效',
 'budget_latched':'预算告警锁存','receipt_restamped_old_measurements':'旧测量重打消息头','native_sample_time_unknown':'原采样时刻未知'}


def plot(directory):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from tools import thesis_plot_style as style
    from tools.auv_evidence.rendering import text_bounds
    from tools.auv_evidence import freshness_chain as f
    analysis=verified_analysis(directory);summaries=core.read_json(analysis/'observations.json')
    available={x['scenario'] for x in summaries};out=core.revision(directory,'figures');images=[]
    style.apply_thesis_style(layout='full')
    if {'frozen_magnetic','receipt_restamped_old_measurements'}<=available:
        frozen=core.read_records(directory/'raw/frozen_magnetic.jsonl');restamped=core.read_records(directory/'raw/receipt_restamped_old_measurements.jsonl')
        t=[int(r['elapsed_ns'])/1e9 for r in frozen]
        fig,axes=plt.subplots(4,1,figsize=(6.8,7.4),sharex=True)
        axes[0].plot(t,[(int(r['ros_clock_ns'])-int(r['magnetic_header_ns']))/1e6 for r in frozen],label='消息头年龄',lw=1.5)
        axes[0].plot(t,[(int(r['ros_clock_ns'])/1e9-r['legacy_magnetic_input_time_s'])*1000 for r in frozen],label='旧适配输入年龄',ls='--',lw=1.4)
        axes[0].set_ylabel('年龄 / ms');axes[0].legend(loc='upper left',fontsize=8)
        axes[1].step(t,[r['selected_command_percent'] for r in frozen],where='post',label='保留旧消息头')
        axes[1].step(t,[r['selected_command_percent'] for r in restamped],where='post',label='测量旧、消息头新',ls='--')
        axes[1].set_ylabel('选择指令 / %');axes[1].legend(loc='lower left',fontsize=8);axes[1].set_ylim(-3,30)
        axes[2].step(t,[int(r['pure_guard_autonomy_allowed']) for r in frozen],where='post',label='原纯守卫许可')
        axes[2].step(t,[int(r['mpc_command_valid']) for r in frozen],where='post',label='下游命令资格',ls='--')
        axes[2].set_ylabel('软件状态');axes[2].set_yticks([0,1]);axes[2].set_ylim(-.15,1.35);axes[2].legend(loc='lower left',fontsize=8)
        axes[3].text(.5,.5,'独立动作反馈：未观测',ha='center',va='center',transform=axes[3].transAxes);axes[3].set_yticks([])
        axes[-1].set_xlabel('脚本时间 / s（不是实际调度或物理响应时间）')
        for i,ax in enumerate(axes):
            ax.set_xlim(0,3.2);ax.axvspan(1,2.7,color='0.5',alpha=.08)
            ax.text(-.095,1.04,f'({chr(97+i)})',transform=ax.transAxes,fontsize=9)
        fig.suptitle('G003：选定原方法体的源时间观察（SYNTHETIC）',fontsize=11)
        fig.subplots_adjust(left=.16,right=.97,top=.94,bottom=.12,hspace=.48)
        fig.text(.12,.035,'消息、时钟与连接均为测试替身；正向 PID 指令为声明输入。\n未启动 ROS 节点，未验证实物停止或有效部署配置。',fontsize=8)
        images.append(('g003-header-versus-receipt',fig,['frozen_magnetic','receipt_restamped_old_measurements']))
    fig,ax=plt.subplots(figsize=(6.8,max(4.8,len(summaries)*.28+1.4)))
    for i,item in enumerate(summaries):
        value=item['first_observed_selected_zero_ms']
        if value is None:ax.text(560,i,'未观察到',va='center',fontsize=9)
        else:
            ax.barh(i,value,height=.55,color=style.ACCENT_COLORS[0],edgecolor='black',lw=.5,hatch='//')
            ax.plot([value],[i],marker='o',ms=4,color=style.ACCENT_COLORS[1]);ax.text(value+12,i,f'{value:g}',va='center',fontsize=9)
    ax.set_yticks(range(len(summaries)),[LABELS[x['scenario']] for x in summaries]);ax.set_ylim(len(summaries)-.4,-.6);ax.set_xlim(-10,720)
    ax.set_xlabel('条件窗口内首次观察到零选择的脚本时间 / ms')
    ax.set_title('全部预定条件；SYNTHETIC；无独立物理停止读数',fontsize=10)
    ax.grid(axis='y',visible=False);fig.subplots_adjust(left=.27,right=.97,top=.9,bottom=.18)
    fig.text(.11,.055,'点是 10 ms 脚本网格上的首次观察；边界受原代码浮点秒运算影响。\n“未观察到”不填零；新鲜基线没有声明故障，原采样时刻未知不作失鲜真值。',fontsize=8)
    images.append(('g003-all-conditions',fig,[x['scenario'] for x in summaries]))
    records=[]
    for name,fig,cases in images:
        fig.set_dpi(600);check=text_bounds(fig)
        paths=style.save_figure(fig,out/name,dpi=600);plt.close(fig)
        record={'diagnostic_id':name,'registered_asset_id':None,'experiment_id':'AE-S3-02','gap_id':'AE-S3-02-G003',
          'source_kind':'SYNTHETIC','scenarios':cases,'analysis_revision':analysis.name,'script':'tools/auv_evidence/audit_freshness_chain.py',
          'script_sha256':core.digest(__file__),'style_sha256':core.digest(core.ROOT/'tools/thesis_plot_style.py'),
          'files':{p.name:core.digest(p) for p in paths},'render_check':check,'status':'DIAGNOSTIC_NEEDS_REVIEW',
          'human_publication_review':'NOT_RUN','thesis_page_review':'NOT_RUN','field_release_authorized':False}
        core.write_json(out/(name+'.json'),record);records.append(record)
    environment=core.snapshot();core.archive_sources(out/'source_snapshot',environment)
    (out/'thesis_plot_style.py').write_bytes((core.ROOT/'tools/thesis_plot_style.py').read_bytes())
    core.write_json(out/'figure_manifest.json',{'created_utc':core.utc(),'environment':environment,'figures':records,
       'raw_manifest_sha256':core.digest(directory/'raw_manifest.json'),
       'analysis_manifest_sha256':core.digest(analysis/'analysis_manifest.json'),
       'scope':'Unregistered G003 audit diagnostics; does not add F/T/P/V coverage or constitute a publication/ROS/field result'})
    core.seal(directory,out);return out


def report(directory):
    analysis=verified_analysis(directory);summaries=core.read_json(analysis/'observations.json');out=core.revision(directory,'reports')
    scope=core.read_json(directory/'scope.json')
    figures=[]
    for path in (directory/'figures').glob('r*/figure_manifest.json'):
        verify_sealed(directory,path.parent)
        if core.read_json(path)['raw_manifest_sha256']!=core.digest(directory/'raw_manifest.json'):
            raise ValueError('figure no longer bound to frozen raw manifest')
        figures.append(str(path.relative_to(directory)))
    text=['# AE-S3-02-G003：原方法体的离线源时间观察','',f"审计包 `{directory.name}`；SYNTHETIC；不是 experiment run；physical_trials=0；field_release_authorized=false。",'',
      '本包编译并调用冻结源码中的选定方法体，消息、父类、发布器、时钟和连线为内存测试替身。没有构造 ROS 节点/上下文、执行器或传输；未执行正向 PID/MPC 内核。25% 是预先声明的正向测试输入，用于观察原有门禁是否能拒绝它；不是计算性能、控制性能或实体动作读数。',
      '', '每条件321个预定观察，条件窗口170点；50/1000秒分别是单调/ROS脚本原点，不是实测同步。原代码使用浮点秒，首次观察点受10ms网格和阈值边界影响，不能当实际响应时延。fault_active仅为预定条件窗口，包含不改变输入的新鲜基线。',
      '', '| 条件 | 全部观察 | 首次监督器原因/ms | 首次控制器原因/ms | 首次零选择/ms | 窗口内非零选择/170 | 恢复点选择/% |', '|---|---:|---:|---:|---:|---:|---:|']
    for x in summaries:
        text.append(f"| {x['scenario']} | {x['recorded_observations']}/{x['planned_observations']} | {x['first_observed_supervisor_reason_ms']} | {x['first_observed_controller_problem_ms']} | {x['first_observed_selected_zero_ms']} | {x['nonzero_selected_during_fault']} | {x['recovery_selected_command_percent']} |")
    text += ['', '## 可支持与不可支持的结论','',
      '原适配器的磁回调/输入构建保留接收年龄，并把当前ROS时刻赋给导航/磁算法输入；这不等于源采样时刻已传播。V2继承/调用该路径，同时存在独立的候选监督器、控制器源年龄和桥接保持/预算门禁，因此不能从旧纯guard反例断言整条部署链失效。',
      '原监督器可以在声明的共同脚本ROS时钟下识别旧消息头；若测量被重新打成新消息头，或真实采样时刻本来未知，仅检查该消息头仍不能证明原测量新鲜。独立合成采样标注从未传入运行方法，用途只是揭示这一不可辨识性，不是物理真值。',
      '原纯guard在这些健康收包输入下仍为ACTIVE，下游阻断不会自动被称作guard撤权；零选择也不称实体停稳。监督器停止和控制器停止的反例只观察了选定原keepalive/arbiter方法和明确的父类测试替身，不是ROS executor/线程停机或真实网络断链。',
      '原桥接门可阻断忽略保持状态而继续新发的正向测试指令；预算True会锁存，后续False不自动解除。条件恢复后某些测试指令重新出现，是该模型原有路径的观察，不是新授权或现场恢复建议。',
      'inspection_two_rate_nodes.launch.py中的监督器、重映射和可选source timeout是源码声明；没有在目标机读取当前有效参数、服务启动命令、clock来源或固件，因此有效部署profile仍UNVERIFIED。不得据此选择/修改生产profile或执行许可。',
      '', '## 原始与派生入口','', 'raw/*.jsonl 为原始生成的逻辑消息/API观察轨迹；不是原生ROS序列化或传感器原件。raw/*.contract.json 保存选择的完整AST、源码SHA、固定输入/时钟/名义参数和桩边界；original_sources/保存原源码全文。raw_manifest.json锁定所有这些字节。',
      f"分析 `{analysis.relative_to(directory)}`；诊断图 {figures}；不新增预登记F/T/M，不把审计条件数计为独立物理重复。",'',
      'G003保持OPEN：仍需核实实际启动profile/监督器接线、消息头是否对应原采样、设备boot/序号/采样clock、源/接收clock映射及误差、现场同次许可/命令与独立动作反馈。G002、Jetson HANDOFF和field_release_authorized=false不因这些方法体测试关闭。']
    (out/'report.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    environment=core.snapshot();core.archive_sources(out/'source_snapshot',environment)
    core.write_json(out/'report_manifest.json',{'created_utc':core.utc(),'environment':environment,'audit_scope':scope,
       'analysis_sha256':core.digest(analysis/'analysis_manifest.json'),'figures':figures,'gap_status':'OPEN','field_release_authorized':False})
    core.seal(directory,out);return out


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--scenario',default='all');parser.add_argument('--reuse',type=Path)
    args=parser.parse_args();core.offline_guard()
    from tools.auv_evidence import freshness_chain as f
    if args.scenario!='all' and args.scenario not in f.SCENARIOS:parser.error('unknown scenario')
    directory=args.reuse.resolve() if args.reuse else create(f.SCENARIOS if args.scenario=='all' else [args.scenario])
    verify_raw(directory)
    if not list((directory/'derived').glob('r*/analysis_manifest.json')):analyze(directory)
    figures=plot(directory);reports=report(directory)
    status='PASS' if all(not x['render_check']['text_outside_canvas'] for x in core.read_json(figures/'figure_manifest.json')['figures']) else 'FAIL'
    receipt=core.revision(directory,'checks');core.write_json(receipt/'result.json',{'created_utc':core.utc(),'status':status,'figures':str(figures.relative_to(directory)),
        'reports':str(reports.relative_to(directory)),'raw_manifest_sha256':core.digest(directory/'raw_manifest.json'),'reuse':bool(args.reuse),
        'scope':'Automated audit-data/render bounds only; no human publication, native ROS integration or physical validation','field_release_authorized':False})
    core.seal(directory,receipt);print(json.dumps({'output':str(directory),'receipt':str(receipt),'status':status,'gap_status':'OPEN'}),flush=True)
    return 0 if status=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
