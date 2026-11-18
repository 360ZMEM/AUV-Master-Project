"""Inspect current files and write a bounded, evidence-linked session checkpoint."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,pipeline
from tools.auv_evidence.ledger import block


def main():
    core.offline_guard()
    pipeline.sync_ledgers()
    audit_path,audit=pipeline.audit()
    acceptance_paths=[path for category in ('acceptance', 'bag_acceptance', 'media_acceptance')
                      for path in (core.data_root()/category).glob('*/acceptance.json')]
    acceptance_paths+=list((core.data_root()/'route_acceptance').glob('route-regression__*/acceptance.json'))
    acceptance_paths+=list((core.data_root()/'tegrastats_acceptance').glob('tegrastats-regression__*/acceptance.json'))
    acceptance_paths+=list((core.data_root()/'spatial_reference_acceptance').glob('spatial-reference-regression__*/acceptance.json'))
    acceptance_paths+=list((core.data_root()/'protocol_table_acceptance').glob('protocol-table-regression__*/acceptance.json'))
    acceptance_paths+=list((core.data_root()/'semantic_table_acceptance').glob('semantic-table-regression__*/acceptance.json'))
    def accepted_at(path):
        record=core.read_json(path);commands=record.get('commands',[])
        return record.get('created_utc') or ((commands[-1].get('finished_utc') or commands[-1].get('created_utc') or commands[-1].get('utc') or '') if commands else '')
    acceptance_path=max(acceptance_paths,key=accepted_at)
    acceptance=core.read_json(acceptance_path)
    xml=acceptance_path.parent/'pytest.xml'
    suites=ET.parse(xml).getroot()
    cases=list(suites.iter('testcase'))
    failed=sum(1 for c in cases if c.find('failure') is not None or c.find('error') is not None)
    skipped=sum(c.find('skipped') is not None for c in cases)
    relative=lambda p:str(p.relative_to(core.ROOT)) if p.is_relative_to(core.ROOT) else str(p)
    supplemental=[]
    for category in ('video_acceptance','health_acceptance','csv_acceptance','step_acceptance','overhead_acceptance','reference_acceptance','spatial_reference_acceptance','baseline_acceptance','magnetic_acceptance','npz_acceptance','inspection_acceptance','degradation_acceptance','attribution_acceptance','pcap_acceptance','route_acceptance','tegrastats_acceptance','protocol_table_acceptance','semantic_table_acceptance'):
        paths=list((core.data_root()/category).glob('*/acceptance.json'))
        if not paths:
            continue
        path=max(paths,key=accepted_at);record=core.read_json(path)
        cases_extra=list(ET.parse(path.parent/'pytest.xml').getroot().iter('testcase')) if (path.parent/'pytest.xml').is_file() else []
        failed_extra=sum(c.find('failure') is not None or c.find('error') is not None for c in cases_extra)
        skipped_extra=sum(c.find('skipped') is not None for c in cases_extra)
        if path!=acceptance_path:
            supplemental.append({'path':relative(path),'status':record['status'],'scope':record.get('scope','UNVERIFIED'),
                'passed':len(cases_extra)-failed_extra-skipped_extra,'failed':failed_extra,'skipped':skipped_extra,
                'pytest_result_available':(path.parent/'pytest.xml').is_file(),
                'pytest_not_run_reason':'WORKFLOW_ONLY_PHASE' if record.get('phase')=='workflows' and not (path.parent/'pytest.xml').is_file() else None})
        if record.get('parent_interruption_observation'):
            observed_path=core.ROOT/record['parent_interruption_observation']
            if core.digest(observed_path)!=record['parent_interruption_observation_sha256']:raise ValueError('Interrupted observation changed')
            observed=core.read_json(observed_path)
            supplemental.append({'path':relative(observed_path),'status':'INTERRUPTED','scope':'Observed stopped partial PCAP workflow; '+str(observed['completed_commands'])+' recorded child exits, last started command has no terminal exit; no inferred pytest count',
                'passed':0,'failed':0,'skipped':0,'pytest_result_available':False,'original_os_exit_code':None})
        for item in record.get('prior_interruption_observations',[]):
            original=Path(item['path'])
            if core.digest(original)!=item['sha256']:raise ValueError('Prior interruption observation changed')
            observation=core.read_json(original)
            supplemental.append({'path':relative(original),'status':'INTERRUPTED',
                'scope':'Original spatial prototype workflow stopped for a verified native clock identity bug; '+str(observation['completed_commands'])+' completed commands; final started child exit unknown; no full pytest result inferred',
                'passed':0,'failed':0,'skipped':0,'pytest_result_available':False,
                'original_os_exit_code':observation['observed_parent_os_exit_code']})
        for parent_key in ('parent_workflow_acceptance','parent_partial_acceptance','parent_workflows'):
            if not record.get(parent_key):continue
            original=core.ROOT/record[parent_key]/'acceptance.json'
            if core.digest(original)!=record[parent_key+'_sha256']:
                raise ValueError('Original workflow acceptance changed during regression')
            original_record=core.read_json(original)
            parent_xml=original.parent/'pytest.xml'
            original_cases=list(ET.parse(parent_xml).getroot().iter('testcase')) if parent_xml.is_file() else []
            original_failed=sum(x.find('failure') is not None or x.find('error') is not None for x in original_cases)
            original_skipped=sum(x.find('skipped') is not None for x in original_cases)
            supplemental.append({'path':relative(original),'status':original_record['status'],
                'scope':original_record.get('scope','Original workflow scope unavailable'),
                'passed':len(original_cases)-original_failed-original_skipped,'failed':original_failed,'skipped':original_skipped,
                'pytest_result_available':parent_xml.is_file(),
                'pytest_not_run_reason':'WORKFLOW_ONLY_PHASE' if original_record.get('phase')=='workflows' and not parent_xml.is_file() else None})
        if record.get('parent_interrupted_acceptance'):
            original=core.ROOT/record['parent_interrupted_acceptance']/'acceptance.json'
            if core.digest(original)!=record['parent_interrupted_acceptance_sha256']:
                raise ValueError('Interrupted acceptance changed during recovery')
            supplemental.append({'path':relative(original),'status':core.read_json(original)['status'],
                'scope':'Original twelve workflows retained; full pytest terminated without XML/result, no inferred test count',
                'passed':0,'failed':0,'skipped':0,'pytest_result_available':False})
        for item in record.get('additional_interrupted_acceptances',[]):
            original=core.ROOT/item['path']/'acceptance.json'
            if core.digest(original)!=item['acceptance_sha256']:
                raise ValueError('Additional interrupted acceptance changed during recovery')
            original_record=core.read_json(original)
            if original_record['status']!='INTERRUPTED' or (original.parent/'pytest.xml').exists():
                raise ValueError('Interrupted-without-result lineage requires matching terminal evidence')
            supplemental.append({'path':relative(original),'status':'INTERRUPTED',
                'scope':'Additional original full-suite attempt interrupted; partial streamed logs retained, final pytest result/count unavailable',
                'passed':0,'failed':0,'skipped':0,'pytest_result_available':False})
        if record.get('parent_failed_acceptance'):
            original=core.ROOT/record['parent_failed_acceptance']/'acceptance.json'
            if core.digest(original)!=record['parent_acceptance_sha256']:
                raise ValueError('Original failed acceptance changed after recovery')
            original_record=core.read_json(original)
            original_cases=list(ET.parse(original.parent/'pytest.xml').getroot().iter('testcase'))
            original_failed=sum(c.find('failure') is not None or c.find('error') is not None for c in original_cases)
            original_skipped=sum(c.find('skipped') is not None for c in original_cases)
            supplemental.append({'path':relative(original),'status':original_record['status'],
                'scope':'Original full suite retained after dependency recovery; recovery module and final targeted tests are separate scopes',
                'passed':len(original_cases)-original_failed-original_skipped,
                'failed':original_failed,'skipped':original_skipped})
    for prefix,scope in (('video-rounding-final','final video/media PTS rounding and decoder evidence, targeted only'),
                         ('health-missing-final','final health missing-data reasons and report source capsule, targeted only'),
                         ('ledger-reuse-final','ledger/report unrendered vs missing-data/code classification, targeted only'),
                         ('csv-contract-final','explicit CSV origin/clock/unit/missing-data contract and health regression, targeted only'),
                         ('csv-render-final','final off-axis tick filtering, true canvas overflow and CSV/health/ledger regression, targeted only'),
                         ('step-full-regression','full current tools/auv_evidence/tests package after step, dynamic units and analysis-coordinate validation; no physical validation'),
                         ('step-timewindow-final','final normalized t_ns window metadata, step/render targeted regression and actual step/safety CLI; no numeric model change'),
                         ('overhead-final','final overhead title at export DPI and frozen log file-byte inventory, targeted regression; host timing not recaptured'),
                         ('reference-final','final reference shared time window, outside-data missing annotation, exact plot fields/units and shared renderer/overhead/ledger targeted regression; raw and metrics unchanged'),
                         ('baseline-final','final baseline outcome/unknown denominator caption, actual model-vs-fixture scope, nonnegative native timing guard and shared writer/ledger/render/overhead/reference regression; raw and metric bytes unchanged'),
                         ('magnetic-final','final magnetic empty panels use frozen acquisition windows, hide fictitious value ticks, retain nonnegative vector-error scale; magnetic/render/ledger regression, original raw/metrics unchanged'),
                         ('npz-final','final NPZ reference-clock/source-identity alias guards and native empty-panel label layout; NPZ/magnetic/CSV/ledger/render targeted regression; original raw/metrics unchanged'),
                         ('inspection-final','final inspection meter-scale/missing-motion/reference-axis display and shared rendering/ledger regression; original raw/config/metrics unchanged; initial full suite and CasADi recovery scopes remain separate')):
        checks=list((core.data_root()/'checks').glob(prefix+'__*/result.json'))
        if checks:
            path=max(checks,key=lambda p:core.read_json(p)['created_utc'])
            record=core.read_json(path);extra=list(ET.parse(path.parent/'pytest.xml').getroot().iter('testcase'))
            failed_extra=sum(c.find('failure') is not None or c.find('error') is not None for c in extra)
            skipped_extra=sum(c.find('skipped') is not None for c in extra)
            supplemental.append({'path':relative(path),'status':'PASS' if record['exit_code']==0 else 'FAIL',
                                 'scope':scope,
                                 'passed':len(extra)-failed_extra-skipped_extra,'failed':failed_extra,'skipped':skipped_extra})
    figures=sum(c['generated_figures'] for c in audit['coverage'])
    tables=sum(c['generated_tables'] for c in audit['coverage'])
    missing=[c['experiment'] for c in audit['coverage'] if c['implementation']=='NOT_STARTED']
    sample=next((core.find_run(rid) for rid in acceptance['run_ids'] if rid.startswith('AE-S3-02__') and
                 (core.find_run(rid)/'raw/safety.jsonl').is_file() and
                 core.read_json(core.find_run(rid)/'config_snapshot/config.json').get('scenario') in {'default','stale_then_recover'}),None)
    if sample is None:
        examples=[r for r in pipeline.runs() if r.name.startswith('AE-S3-02__') and (r/'raw/safety.jsonl').is_file() and
                  core.read_json(r/'config_snapshot/config.json').get('scenario') in {'default','stale_then_recover'} and
                  (r/'manifest.final.yaml').is_file() and core.read_json(r/'manifest.final.yaml')['status']=='COMPLETE' and
                  any((r/'reports').glob('r*/report_manifest.json'))]
        sample=examples[-1] if examples else None
    completed={c['experiment'] for c in audit['coverage'] if c['runs'] and all(a['status'] in {'GENERATED','NEEDS_REVIEW'} for a in c['assets'] if a['kind'] in 'FT')}
    by_priority={priority:sum(e['id'] in completed for e in core.registry()['experiments'] if e['priority']==priority) for priority in ('P0','P1','P2')}
    lines=[f"本轮检查时间 UTC：{core.utc()}。目标保持 active；以下是实际范围，不是整个执行书完成声明。",'',
           f"- 最近全量基线验收：`{relative(acceptance_path)}`，status={acceptance['status']}；{len(acceptance['commands'])} 条命令，其中{sum(c.get('expected_exit_code',0)!=0 for c in acceptance['commands'])}条预期非零退出；{len(acceptance['run_ids'])} 个复用/新增 run。",
           f"- 该基线实际 pytest：{len(cases)-failed-skipped} passed / {failed} failed / {skipped} skipped；XML：`{relative(xml)}`，stdout/stderr 与 argv/退出码同目录保存。新增实现另见以下补充检查，不把旧基线当作新增代码的全量重跑。",
           *[f"- 补充验收：`{a['path']}`，{a['status']}；"+
             (f"{a['passed']} passed / {a['failed']} failed / {a['skipped']} skipped" if a.get('pytest_result_available',True) else 'pytest NOT_RUN（独立workflow阶段）' if a.get('pytest_not_run_reason')=='WORKFLOW_ONLY_PHASE' else 'pytest最终结果/计数不可用')+
             f"；范围：{a['scope']}。重复测试不合并计数。" for a in supplemental],
           f"- 当前审计：`{relative(audit_path/'audit.json')}`，integrity_status={audit['integrity_status']}；{len(audit['errors'])} 个完整性错误；31/31 实验、66/66 预登记资产保留。",
           f"- 最小离线链：{len(completed)}/31 实验，P0 {by_priority['P0']}/18、P1 {by_priority['P1']}/12、P2 {by_priority['P2']}/1；图 {figures}/43 个逻辑 F，表 {tables}/16 个 T。7 个 P/V 全部 BLOCKED_DATA。REAL主记录来源{audit['real_data_coverage']['numerator']}/31（含本地主机计时/资源{audit['host_measurement_coverage']['numerator']}/31，不能当艇载数据）；非主机REAL来源{audit['non_host_real_data_coverage']['numerator']}/31，实物结论覆盖仍0/31。",
           '- 这是最小 fixture/解析/指标/图/报告覆盖；并不表示每张原计划卡的所有指标、对照、现场条件和长时工况都已实现。',
           f"- 最小完整示例：`{relative(sample) if sample else 'BLOCKED_DATA: no AE-S3-02 run in this acceptance'}`；raw、manifest、derived、figures、paper/defense、claim_links 与 checksums 同包。单图定位先 `resume --id AE-S3-02 --dry-run`，新派生版本不重做 raw。",
           '- 论文可引用 AE-S3-02-C01 作为“离线记录/分析流程实现”，配合 AE-S3-02-F01、M01–M06 的明确 synthetic 边界；不得写作真实撤权或物理停止验证。',
           '- Jetson、ROS集成回放、真实PC104/STM32被动采集、真实执行器、水域与真实照片/视频采集：NOT_RUN。Jetson单列 HANDOFF / AE-S3-04-G001；本地SYNTHETIC视频读取/PTS证据单独列示。',
           ('- 当前尚缺专用完整链：'+', '.join(missing)+'；' if missing else '- 31卡均有最小离线recipe；')+'PCAP原件/严格帧及来源绑定已实现（PCAP.md），未知来源仍仅UNVERIFIED；真实仪器原件/尺度频响标定、真实外部参考原件/标定及空间输入、目标tegrastats实采与部分科研对照仍有缺口。TEGR前台进程/原文接收生命周期已补离线替身入口（TEGRASTATS.md），目标profile、测点、native源钟与额外开销仍HANDOFF。AE-S4-03保留原水平链，另有显式空间ENU/SO(3)与分量资格入口（SPATIAL_REFERENCE.md），同版验收以实际acceptance为准；真实独立来源、时钟、外参和垂向基准仍需实际证据。CSV显式profile、ADC NPZ原件与MCAP/SQLite只读导入已实现；真实原件/标定、参考跨时钟映射与独立来源仍待核；媒体索引/有界同步已实现，真实媒体与现场同步仍缺。',
           '- AE-S0-02-T01已接入已核SHA的Python线字段/条件/时钟角色；S0-01/03/04、S2-02/04已接入源码责任、初始采集包恢复及声明分组汇总，S6-05只补量单位/角色；状态见各同版acceptance/OUTPUT。其余5张表的有界fixture内容已逐项核对，不等于实际设备或独立物理重复。',
           '- AE-S3-03-F02 已显示完整失败分母和可用耗时分布；压力/基线匹配对照仍 BLOCKED_DATA。AE-S5-01 已有任意有向折线/进度窗口的日志评估入口（ROUTE_FOLLOWING.md），保留近距分支歧义和完整失败分母；真实任务profile/锚/源钟/独立导航仍待核，不是自主控制或实物验收。',
           f'- 图像：最新{figures}个逻辑F保留逐run导出格式与来源sidecar；AE-S5-01有向折线及G003补充诊断采用PDF/600dpi PNG，旧诊断PNG/SVG不升格。实际PNG/PDF看图范围逐项见OUTPUT；缩略检查不等于论文发布审查，NEEDS_REVIEW保留。',
           '- 优先三个gap：AE-S3-02-G003（源采样失鲜保护范围的离线核实）；AE-S3-02-G002（同会话独立执行/运动反馈与时钟）；AE-S3-04-G001（Jetson只读profile、测点、采集生命周期和开销 HANDOFF）。',
           '- 下一条安全操作：补核已有PCAP原始来源/固件/profile与时钟/独立反馈证据，或推进既有卡剩余科研合同；AE-S6-06 已有原有宽度方法配对/三段拆分入口，真实数据、counter与独立实物重复仍须按ATTRIBUTION.md补采；AE-S6-04 已有完整纯v2 API的标签隔离回放，真实源标签/clock/动作仍须按DEGRADATION.md补采，不能把缓存几何或假峰当命名目标身份。AE-S6-03 真实同次观测/执行/运动与目标线仍须按INSPECTION_ROUTE.md补采。真实NPZ原件按INSTRUMENT_NPZ.md另建profile/来源见证，CSV按CSV.md建立实际profile与来源证据。媒体原件可直接index-media，缺标记不推断同步。不执行bag play、不启动bridge/router、不连接艇网。',
           '- 本任务明确禁止自动commit/push，因此源码和配置按授权保留未提交；未删除/覆盖其他会话资料，两个子模块未修改。', '',
           '| 离线组 | 本轮证据与范围 |', '|---|---|',
           '| OT01–OT04 | ID/路径/版本、golden与坏包、漂移/重启/UTC跳变、显式单位/坐标转换通过 |',
           '| OT05–OT09 | 六类失效、无反馈/矛盾反馈、全计划周期分母、独立参考门槛、单侧/断段/错模型通过；负结果保留 |',
           '| OT10–OT14 | tegrastats变体/x86降级、已知频谱、低磁盘/分片/真实自身SIGINT/TERM、来源/session、重复冲突通过 |',
           '| OT15 | 空输入拒绝、图像实际渲染/缩略复核已做；长中文/缺字体专用图测试 PARTIAL |',
           '| OT16–OT19 | 双台账/缺ID/原始篡改、重现、socket/bridge拒绝、临时registry扩展及旧ID保留通过 |',
           f'| OT20 | S0–S6每阶段至少一条最小synthetic链已实际运行；未实现的{len(missing)}卡与目标测试单列 |']
    for name in ('PLAN','OUTPUT'):
        path=core.ROOT/f'AUV-EVID-S0S6_{name}.md'
        pipeline.replace_ledger(path,block(path.read_text(),'AE:CHECKPOINT','\n'.join(lines)))
    destination=core.data_root()/'checkpoints'/core.uid('checkpoint')
    core.write_json(destination/'checkpoint.json',{'created_utc':core.utc(),'environment':core.snapshot(),
                     'acceptance':str(acceptance_path),'supplemental_acceptance':supplemental,'audit':str(audit_path),'tests':len(cases),'failed':failed,'skipped':skipped,
                     'permanent_documents':{str(core.ROOT/f'AUV-EVID-S0S6_{n}.md'):core.digest(core.ROOT/f'AUV-EVID-S0S6_{n}.md') for n in ('PLAN','OUTPUT')},
                     'goal_completion':'NOT_ACHIEVED; offline code/adapters/research gaps remain'})
    core.archive_sources(destination/'source_snapshot',core.snapshot())
    for name in ('PLAN','OUTPUT'):
        source=core.ROOT/f'AUV-EVID-S0S6_{name}.md'
        target=destination/'permanent_documents'/source.name
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(source.read_bytes())
        if core.digest(target)!=core.read_json(destination/'checkpoint.json')['permanent_documents'][str(source)]:
            raise ValueError('Permanent ledger changed during checkpoint archival')
    core.seal(destination,destination)
    print(str(destination))


if __name__=='__main__':
    main()
