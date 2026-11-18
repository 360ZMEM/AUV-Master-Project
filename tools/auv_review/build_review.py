#!/usr/bin/env python3
"""Read existing evidence into a portable document/asset review, never run tests."""
from __future__ import annotations
import argparse,csv,hashlib,json,os,re,shutil,subprocess,sys
from collections import Counter
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_review.content import STAGES,NOTES,FOUNDATIONS,SUPPLEMENTS

ROOT=Path(__file__).resolve().parents[2]
EVID=ROOT/'artifacts/auv-evidence'
PUBLIC=ROOT/'docs/auv-evidence-review'
CHECKPOINT=EVID/'checkpoints/offline-software-delivery__20261111T150831805352Z__37cf0676575a'
REVIEW_DATE=datetime.now(ZoneInfo('Asia/Shanghai')).date().isoformat()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for data in iter(lambda:f.read(1024*1024),b''):h.update(data)
 return h.hexdigest()
def relative(path):return Path(path).relative_to(ROOT).as_posix()
def link(path,label):return '['+label+']('+Path(os.path.relpath(path,PUBLIC)).as_posix().replace(' ','%20')+')'
def latest(run,folder,required):
 candidates=[p for p in (run/folder).glob('r*') if (p/required).is_file() and (p/'checksums.sha256').is_file()]
 return max(candidates) if candidates else None
SEALS={}
def sealed_digest(run,path):
 seal=path.parent/'checksums.sha256'
 if not seal.is_file():return None
 if seal not in SEALS:
  entries={}
  for line in seal.read_text(encoding='utf-8').splitlines():
   digest,name=line.split('  ',1);assert re.fullmatch('[0-9a-f]{64}',digest)
   entries[name]=digest
  SEALS[seal]=entries
 return SEALS[seal].get(path.relative_to(run).as_posix())
def rows(path):
 with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def write_csv(path,items):
 columns=list(dict.fromkeys(k for item in items for k in item))
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,columns);writer.writeheader();writer.writerows(items)
def short(value,n=48):
 text=str(value).replace('|','/').replace('\n',' ')
 return text if len(text)<=n else text[:n-1]+'…'

def discover():
 runs=[];figures=[];tables=[];products=[]
 for initial in sorted(EVID.glob('*/*/manifest.initial.yaml')):
  run=initial.parent;m=read(initial);config=read(run/'config_snapshot/config.json')
  final=read(run/'manifest.final.yaml') if (run/'manifest.final.yaml').exists() else {}
  d=latest(run,'derived','analysis_manifest.json');report=latest(run,'reports','report_manifest.json')
  analysis=read(d/'analysis_manifest.json') if d else {}
  scenario=config.get('scenario') or config.get('profile',{}).get('scenario') or config.get('original_run_id') or 'UNSPECIFIED'
  item=dict(eid=m['experiment_id'],run=run,run_id=run.name,manifest=m,config=config,scenario=scenario,
   adapter=config.get('adapter'),final=final,analysis=d,analysis_status=analysis.get('analysis_status','NOT_RUN'),report=report,figures={},tables={})
  for path in sorted((run/'figures').glob('r*/AE-*.json')):
   fid=path.stem
   if not re.fullmatch('AE-S[0-6]-[0-9]{2}-F[0-9]{2}',fid) or not path.with_suffix('.png').is_file():continue
   meta=read(path);png=path.with_suffix('.png');digest=sealed_digest(run,png)
   f=dict(asset_id=fid,run_id=run.name,experiment_id=m['experiment_id'],scenario=scenario,adapter=item['adapter'] or 'default',
    source_kind=m['source_kind'],processing_mode=m.get('processing_mode'),analysis_revision=meta.get('analysis_revision'),
    path=relative(png),sidecar=relative(path),revision=path.parent.name,sha256=digest or '',
    digest_scope='RECORDED_REVISION_SEAL_NOT_FRESHLY_REHASHED' if digest else 'UNSEALED_NOT_A_REVIEW_CANDIDATE',
    artifact_status=meta.get('artifact_status','UNKNOWN'),render_overflows=len(meta.get('render_check',{}).get('text_outside_canvas',[])),
    export_dpi=meta.get('export_dpi','UNRECORDED'),formats=','.join(ext[1:] for ext in ('.png','.svg','.pdf') if path.with_suffix(ext).is_file()))
   figures.append(f)
   if digest and final.get('status')=='COMPLETE':item['figures'][fid]=f
  for path in sorted((run/'derived').glob('r*/AE-*-T*.csv')):
   digest=sealed_digest(run,path)
   t=dict(asset_id=path.stem,run_id=run.name,experiment_id=m['experiment_id'],scenario=scenario,source_kind=m['source_kind'],path=relative(path),revision=path.parent.name,sha256=digest or '',digest_scope='RECORDED_REVISION_SEAL_NOT_FRESHLY_REHASHED' if digest else 'UNSEALED')
   tables.append(t)
   if digest and d and path.parent==d:item['tables'][path.stem]=t
  for category,folder in (('raw',run/'raw'),('config',run/'config_snapshot'),('analysis',d),('report',report)):
   if not folder:continue
   for path in sorted(folder.rglob('*') if category=='raw' else folder.iterdir()):
    if not path.is_file() or path.name=='checksums.sha256':continue
    products.append(dict(run_id=run.name,experiment_id=m['experiment_id'],kind=category,path=relative(path),bytes=path.stat().st_size,source_kind=m['source_kind'],scope='PATH_INDEX; raw integrity belongs to prior sealed acceptance; selected review copies rehashed separately'))
  runs.append(item)
 return runs,figures,tables,products

def choose_primaries(experiments,runs):
 result={}
 preferred={'AE-S3-04':('tegrastats_process_v1','normal'),'AE-S3-05':('host_overhead','host_measured'),
  'AE-S4-03':('spatial_independent_reference_v1','spatial_default'),
  'AE-S5-01':('directed_polyline_observation_v1','polyline_near_parallel'),
  'AE-S5-02':('bounded_existing_guidance_comparison','existing_tangent_vs_los')}
 for e in experiments:
  eid=e['id'];wanted={a['id'] for a in e['assets'] if a['kind'] in ('F','T')}
  candidates=[r for r in runs if r['eid']==eid and r['final'].get('status')=='COMPLETE' and r['analysis_status'] in ('PASS','PARTIAL')
   and wanted <= (r['figures'].keys()|r['tables'].keys())]
  pair=preferred.get(eid)
  if pair:eligible=[r for r in candidates if (r['adapter'],r['scenario'])==pair]
  else:eligible=[r for r in candidates if r['scenario'] in ('default','stale_then_recover')]
  assert eligible,('No complete primary',eid,[(r['adapter'],r['scenario']) for r in candidates])
  result[eid]=max(eligible,key=lambda r:r['run_id'])
 return result

def metric_text(metric):
 value=metric.get('value');unit=metric.get('unit','');den=metric.get('denominator')
 number='不可评价' if value is None else f'{value:.6g}' if isinstance(value,float) else str(value)
 return f'{number} {unit}；分母={den}'+('；'+str(metric.get('missing_reason')) if value is None else '')

def make_documents(out,experiments,primary,runs,inventory_counts,checkpoint):
 def put(name,lines):(out/name).write_text('\n'.join(lines)+'\n',encoding='utf-8')
 common=f'整理日期：{REVIEW_DATE}（Asia/Shanghai）；验收快照：2026-11-11。范围：AUV-EVID-S0S6离线软件交付；field_release_authorized=false。'
 plan=['# S0–S6 精简计划', '', common,'',
  '仅保留当前目标、接口、判据和下一步。原始[完整PLAN](../../AUV-EVID-S0S6_PLAN.md)与[完整OUTPUT](../../AUV-EVID-S0S6_OUTPUT.md)逐字保留；探索/中断/重复日志仍在原件，本版不复制。','',
  '## 统一执行合同','',
  '- 固定31个实验、43个F、16个T、7个实拍P/V，不重命名旧ID。P0/P1/P2为18/12/1。',
  '- 记录顺序：登记 → 原件/来源 → 校验 → 指标 → 图表 → paper/defense → 审计/gap。旧raw不覆盖，重分析追加revision。',
  '- 共用身份：run/session/source/host/boot/clock/record；时刻区分源采样、接收单调、接收UTC与容器记录钟。单位、原文件位置与缺失理由随行。',
  '- 没有独立参考不报绝对误差；没有独立动作反馈不报物理停止；跨session/boot/clock不擅自拼接。阈值默认UNSET。',
  '- 全部失败、缺测、中止和无效尝试保留在相应计划分母；重复导入不增加物理重复。',
  '- 设备/固件、真实profile、时钟/误差、标定、独立反馈及现场权限未核实前只进行离线/只读工作。','',
  '## 当前优先对接','',
  '| 顺序 | 编号 | 当前还缺什么 |', '|---|---|---|',
  '| 1 | AE-S3-02-G003 | 实际源采样/sequence传播、有效部署参数与保护范围的独立评审；不改生产策略 |',
  '| 2 | AE-S3-02-G002 | 同session原生时钟/误差、实际接纳与独立转速/运动反馈 |',
  '| 3 | AE-S3-04-G001 | Jetson型号/BSP/profile、测点、实际生命周期与记录开销 |','',
  '现场填写[实物交接单](HARDWARE_HANDOFF.md)，先核既有文件；该单不签发设备动作权限。','',
  '## 按实验接手','']
 impl=['# 功能实施说明', '',common,'',
  '## 已交付什么','',
  '本次建立的是可复用的记录与证据工具：把不同来源的文件变成可追溯的指标、图表、报告和缺项。它使用既有协议/控制纯核心/磁模型与几何API，不接管艇体，不把软件样例当真实任务。31项都有最小离线链，专用分支覆盖文件适配、监控、路线、空间参考、磁标定与方法对照。','',
  '```mermaid','flowchart LR',' A[原件与来源] --> B[不可覆盖记录]',' B --> C[时钟/单位/质量校验]',' C --> D[有条件指标]',' D --> E[图表与双报告]',' E --> F[台账/缺项/现场交接]','```','',
  '## 共用能力','']
 for title,code,description,outputs in FOUNDATIONS:
  impl += ['### '+title,'',description,'','实现位置：`tools/auv_evidence/` 下的 '+code+'。','', '输出与限制：'+outputs,'']
 impl += ['## 实验功能清单与完整说明','']
 output=['# S0–S6 精简结果日志','',common,'',
  '这是一份最终状态摘要，不复制探索过程。保留当前有效负结果与未测项；历史FAIL/INTERRUPTED及其原始收据在[完整OUTPUT](../../AUV-EVID-S0S6_OUTPUT.md)中原样保留。','',
  '## 已执行的验收','',
  '| 范围 | 实际结果 | 解释 |','|---|---|---|',
  f"| 同版完整工具测试 | {checkpoint['tests']} passed / {checkpoint['failed']} failed / {checkpoint['skipped']} skipped | 30个模块；45项新科研表测试已包含在内 |",
  '| 科研表相关组 | 81 passed；34条CLI命令 | 11份既有SYNTHETIC输入复用，旧M不改 |',
  '| 独立本地checkout | 45 passed；14条命令 | 同HEAD/子模块pin、已有Linux环境；实际归档恢复及完整CLI |',
  '| 原件/台账保护 | 8,371份既有文件未改；测试前后双账SHA一致 | 不是8,371次试验；重复测试不累加 |',
  '| 图像与表 | 43个逻辑F、16个T有最小样例 | 人工发布/论文页审查仍单列，7个实拍P/V缺数据 |','',
  '932项是已封口的软件验收结果，本次文档整理没有重跑该全量测试。当前运行源码SHA须与其冻结清单一致；汇编生成器另以实际构建验证。','',
  link(Path(checkpoint['acceptance']),'完整验收/命令/日志入口')+'；'+link(CHECKPOINT/'checkpoint.json','最终软件交付检查点')+'。','',
  '## 当前证据范围','',
  f"已登记{len(runs)}个文件run：{dict(Counter(r['manifest']['source_kind'] for r in runs))}。其中REAL仅AE-S3-05本地主机计时/资源测量，非主机REAL数据和真实水下结论均未完成；run数不是物理试次。",'',
  'G003仍OPEN，旧链重打时间戳的源采样问题不能用接收新鲜掩盖；G002缺独立动作反馈，物理停止为null；Jetson G001及macOS/Windows原生、ROS目标集成、真实标定/水域与实拍仍NOT_RUN/HANDOFF。','',
  '## 最终功能结果（按阶段）','']
 for stage,title in STAGES.items():
  plan += ['### '+stage+' '+title,''];impl += ['### '+stage+' '+title,'']
  output += ['### '+stage+' '+title,'','| 编号 | 记录范围与当前结果 | 样例/源文件 |','|---|---|---|']
  for e in experiments:
   if e['stage']!=stage:continue
   eid=e['id'];r=primary[eid];description,limit,doc=NOTES[eid]
   module=link(ROOT/'tools/auv_evidence'/doc,'合同说明') if doc else '[工具总说明](../../tools/auv_evidence/README.md)'
   fields='；'.join(k+' ['+str(v)+']' for k,v in e['field_contract'].items())
   plan += ['#### '+eid+' '+e['title']+'（'+e['priority']+'）','',
    '- 当前功能：'+description, '- 输入与单位：'+fields+'。',
    '- 指标：'+e['metric_definition'],
    '- 图/表/实拍：'+', '.join(a['id'] for a in e['assets'])+'。',
    '- 实物前提：'+e['hardware_preconditions'].split(' 未满足时')[0]+'；'+limit,
    '- 实际合同：'+module+'；样例见[资产汇编](ASSET_REVIEW.md#'+eid.lower()+')。','']
   impl += ['#### '+eid+' '+e['title'],'',description,'',
    '输入：'+e['input_contract'].split('每个逻辑字段')[0].rstrip('。')+'。','',
    '输出：'+', '.join(a['id'] for a in e['assets'] if a['kind'] in ('F','T'))+'；指标覆盖 '+', '.join(x.rsplit('-',1)[-1] for x in e['metric_ids'])+'。',
    '', '未验证/不可推断：'+limit+' '+module+'。','']
   output += ['| '+eid+' | '+r['manifest']['source_kind']+' / '+short(r['scenario'],38)+'；分析 '+r['analysis_status']+'，仅限该记录范围 | '+link(r['analysis']/'metrics.json','全部指标/分母')+' · '+link(r['run']/'manifest.initial.yaml','run身份')+' |']
  output += ['']
 impl += ['## 如何使用与复现','',
  '现有环境使用Python 3.10；实际依赖版本在验收environment中。入口为`tools/auv_evidence/ae.py`。优先读取现有原件并追加派生；没有需要时不重新采集或重跑模拟。','',
  '```bash','python tools/auv_evidence/ae.py resume --id AE-S3-02 --dry-run',
  'python tools/auv_evidence/ae.py prepare --id AE-S3-02 --mode offline',
  '# 对已核实的既有run，按需追加分析/图/报告：',
  'python tools/auv_evidence/ae.py analyze --run RUN_ID',
  'python tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S3-02-F01',
  'python tools/auv_evidence/ae.py report --run RUN_ID --audience both','```','',
  '`RUN_ID`需用真实返回值替换；执行report会更新原始台账，精简版与本汇编是本次冻结阅读快照，应另行重建。`collect --live-passive`仍拒绝未经核实的目标profile。本说明不批准启动设备或切换passive_mode。','',
  '完整命令/字段见[工具README](../../tools/auv_evidence/README.md)；实物补采见[交接单](HARDWARE_HANDOFF.md)；视觉与列选择详见[资产评审汇编](ASSET_REVIEW.md)。']
 output += ['## 可直接引用的编号与下一操作','',
  '- AE-S3-02-F01：分层时间线；G003源采样传播与G002独立动作反馈分别跟进。',
  '- AE-S3-04-G001：Jetson只读profile、测点、采集生命周期与开销。',
  '- AE-S0-04-T01：有界初始采集包恢复；不含断电持久性或全新平台验收。',
  '- 现场先填写[实物交接单](HARDWARE_HANDOFF.md)，再按已核实的来源/profile导入已有文件；不能由编号自动授权设备动作。','',
  '全部图/表revision及最新raw/分析/报告路径见[产物索引](inventory/README.md)。[资产PDF](ASSET_REVIEW.pdf)用于初筛，空白评审意见不表示已通过。']
 put('PLAN_BRIEF.md',plan);put('OUTPUT_BRIEF.md',output);put('IMPLEMENTATION.md',impl)

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 out=args.output.resolve();assert out.is_relative_to(EVID/'document_review') and not out.exists()
 out.mkdir(parents=True);(out/'assets').mkdir();(out/'data').mkdir();(out/'inventory').mkdir()
 checkpoint=read(CHECKPOINT/'checkpoint.json')
 assert all(sha(ROOT/name)==digest for name,digest in checkpoint['environment']['source_hashes'].items()),'Runtime source differs from932-test baseline'
 original={str(ROOT/f'AUV-EVID-S0S6_{name}.md'):sha(ROOT/f'AUV-EVID-S0S6_{name}.md') for name in ('PLAN','OUTPUT')}
 assert original==checkpoint['permanent_documents'],'Original records changed after final checkpoint'
 registry=read(ROOT/'configs/auv_evidence/registry.yaml');experiments=registry['experiments'];assert len(experiments)==31
 runs,figures,tables,products=discover();primary=choose_primaries(experiments,runs)
 write_csv(out/'inventory/figures_all_revisions.csv',figures);write_csv(out/'inventory/tables_all_revisions.csv',tables);write_csv(out/'inventory/products_latest.csv',products)
 runrows=[dict(run_id=r['run_id'],experiment_id=r['eid'],source_kind=r['manifest']['source_kind'],session_id=r['manifest']['session_id'],adapter=r['adapter'] or 'default',scenario=r['scenario'],capture_status=r['final'].get('status'),analysis_status=r['analysis_status'],analysis=relative(r['analysis']) if r['analysis'] else '',report=relative(r['report']) if r['report'] else '',root=relative(r['run'])) for r in runs]
 write_csv(out/'inventory/runs.csv',runrows)
 make_documents(out,experiments,primary,runs,{},checkpoint)
 catalog=compile_catalog(out,experiments,primary,runs,figures,tables,checkpoint)
 copy_templates(out)
 assert all(sha(path)==digest for path,digest in original.items())
 source_files={relative(p):sha(p) for p in Path(__file__).parent.rglob('*') if p.is_file() and p.suffix in ('.py','.md','.tex','.lua','.in') and '__pycache__' not in p.parts}
 manifest=dict(created_utc=datetime.now(timezone.utc).isoformat(),client_date=REVIEW_DATE,scope='Presentation only; original records and runtime sources preserved; no new experiment/test/physical result',original_documents=original,runtime_source_hashes=checkpoint['environment']['source_hashes'],baseline_checkpoint=relative(CHECKPOINT/'checkpoint.json'),baseline_checkpoint_sha256=sha(CHECKPOINT/'checkpoint.json'),baseline_tests=932,generator_sources=source_files,registry_contract_revision=registry['contract_revision'],runs=len(runs),all_figure_revisions=len(figures),all_table_revisions=len(tables),selected=catalog,inventory_verification='Full inventory records existing revision-seal hashes; only copied review artifacts freshly rehashed against those seals',field_release_authorized=False,physical_trials=0)
 manifest['generated_files']={p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}
 (out/'BUILD_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(output=str(out),runs=len(runs),figure_revisions=len(figures),table_revisions=len(tables),selected=len(catalog)),ensure_ascii=False),flush=True)


def table_preview(content):
 if not content:return ['（原表为空，未补造记录。）']
 fields=set(k for row in content for k in row)
 preferred=[('record_kind','记录类型'),('frame_kind','帧方向'),('field','字段'),('feature','项目'),('capability','责任'),('check','检查'),('check_status','检查状态'),('new_system_status','源码状态'),('physical_qualified','物理资格'),('window_id','窗口'),('group_id','分组'),('attempt_id','试次'),('time_s','时间/s'),('relative_z','相对垂距/m'),('height','测高/m'),('axis_depth','轴深/m'),('cover','覆盖厚度/m'),('axis_reason','轴深原因'),('source_id','来源'),('stream_received','接收声明'),('received','接收声明'),('recorded_rows','记录数'),('status','状态')]
 preferred += [('original_system_status','原系统状态'),('responsibility','责任域'),('description','说明'),
  ('planned_test_scans','计划TEST数'),('recorded_test_scans','实录TEST数'),('paired_eligible_test_scans','合格配对数'),('primary_mae_delta_m','配对差/m')]
 chosen=[(k,title) for k,title in preferred if k in fields][:5]
 if len(chosen)<3:
  already={k for k,_ in chosen}
  chosen += [(k,short(k,18).replace('_','_ ')) for k in content[0] if k not in already][:5-len(chosen)]
 chosen=chosen[:5]
 translate={'DECLARED_OBSERVATION':'输入声明','SOURCE_CAPABILITY':'源码责任','ARCHIVE_CHECK':'档案检查','DECLARED_GROUP_SUMMARY':'声明汇总','EFFECTIVE_DEPLOYMENT_UNKNOWN':'部署待核','SOURCE_PRESENT_NOT_DEPLOYMENT_PROOF':'有源码/未证部署','UNVERIFIED_DEVICE_OR_FIRMWARE':'待核设备/固件','SOURCE_CONTRACT_MISSING':'源码成员缺失','WIRE_FIELD':'线字段','PARAMETER_SLOT':'参数槽','EXTERNAL_CLOCK_OR_EVIDENCE':'外部时钟/证据',
 'NOT_MODIFIED_BY_EVIDENCE_TOOL':'证据工具未改动','UNVERIFIED_LOW_LEVEL_IMPLEMENTATION':'底层实现待核','low_level_PID_and_force_allocation':'原PID/推力分配待核','protocol_modes':'协议模式','command_ownership':'指令归属','autonomy_guard':'自主保护','mission_publication':'任务发布'}
 def cell(value):
  text=translate.get(str(value),str(value))
  if text=='':return '（空）'
  if len(text)>10 and re.fullmatch(r'[+-]?\d+\.\d+(?:[eE][+-]?\d+)?',text):text=f'{float(text):.6g}'
  # This is an explicitly shortened reading preview, never a replacement CSV.
  return short(text,24).replace('`','').replace('_','_ ')
 preview=content if len(content)<=12 else [*content[:5],*content[-3:]]
 result=['| '+' | '.join(title for _,title in chosen)+' |','|'+'---|'*len(chosen)]
 for row in preview:result.append('| '+' | '.join(cell(row.get(k,'')) for k,_ in chosen)+' |')
 if len(preview)!=len(content):result += ['',f'仅列前5和后3行（全表{len(content)}行）；完整原表保留全部条件、失败、空值与分母。']
 return result

# The review selects existing exports and makes byte-identical copies.
def compile_catalog(out,experiments,primary,runs,figures,tables,checkpoint):
 selected=[];copied={}
 def copy(run,path,folder):
  path=Path(path);key=str(path)
  if key in copied:return copied[key]
  expected=sealed_digest(run,path);assert expected,('Selected file lacks revision seal',path)
  assert sha(path)==expected,('Selected file changed after seal',path)
  stem=path.stem+'--'+run.name.rsplit('__',1)[-1]+'--'+path.parent.name+path.suffix
  target=out/folder/stem
  shutil.copyfile(path,target);assert sha(target)==expected
  result=dict(original=relative(path),copy=target.relative_to(out).as_posix(),sha256=expected,bytes=path.stat().st_size)
  copied[key]=result;return result
 def metric_copy(r,revision=None):
  d=revision or r['analysis'];return copy(r['run'],d/'metrics.json','data') if d and (d/'metrics.json').is_file() else None
 def page_asset(r,asset,scope,first=False):
  aid=asset['id'];kind=asset['kind'];isfigure=kind=='F';path=ROOT/(r['figures'][aid]['path'] if isfigure else r['tables'][aid]['path'])
  payload=copy(r['run'],path,'assets' if isfigure else 'data');meta_path=path.with_suffix('.json');meta=read(meta_path)
  sidecar=copy(r['run'],meta_path,'data');metrics=metric_copy(r)
  ref='R-'+str(len(selected)+1).zfill(3)
  item=dict(review_id=ref,asset_id=aid,kind=kind,role=scope,run_id=r['run_id'],session_id=r['manifest']['session_id'],
   source_kind=r['manifest']['source_kind'],adapter=r['adapter'] or 'default',scenario=r['scenario'],
   analysis_status=r['analysis_status'],source=payload,sidecar=sidecar,metrics=metrics,
   original_artifact_status=meta.get('artifact_status','UNRECORDED'),review_decision='PENDING_HUMAN_REVIEW',physical_qualified=False)
  selected.append(item)
  lines=[] if first else ['<!-- review-page -->','']
  lines += ['### '+aid+' '+asset['title'],'',
   f"**{ref} / {scope}**。来源：{r['manifest']['source_kind']}；分析：{r['analysis_status']}。",'',
   '场景：`'+short(r['scenario'],52)+'`。','']
  if isfigure:
   with Image.open(path) as image:w,h=image.size
   inches=min(6.8,5.95*w/h)
   lines += ['!['+aid+' '+asset['title']+']('+payload['copy']+'){width='+f'{inches:.2f}'+'in}','']
   revision=meta.get('analysis_revision');bound=r['run']/'derived'/str(revision)
   bound_metric=metric_copy(r,bound) if revision and (bound/'metrics.json').is_file() else None
   item['figure_bound_metrics']=bound_metric
   item['render_overflows']=meta.get('render_check',{}).get('text_outside_canvas',[])
   item['export_dpi']=meta.get('export_dpi','UNRECORDED');item['formats']=meta.get('export_formats',[])
   item['companions']=[copy(r['run'],path.with_suffix(ext),'assets') for ext in ('.svg','.pdf') if path.with_suffix(ext).is_file()]
   lines += ['图绑定派生：`'+str(revision or '未单列')+'`；当前派生：`'+r['analysis'].name+'`。两者不同时不能自动视为同版。原导出DPI：'+str(item['export_dpi'])+'。','']
   if item['render_overflows']:lines += ['**原sidecar含越界记录：'+short('；'.join(item['render_overflows']),100)+'。保持待审，不通过本汇编自动消除。**','']
   if bound_metric:lines += ['图所绑定的[指标与分母]('+bound_metric['copy']+')；','']
   if item['companions']:lines += [' · '.join('[原'+Path(p['copy']).suffix.upper()[1:]+']('+p['copy']+')' for p in item['companions'])+'。','']
  else:
   content=rows(path);item['rows']=len(content);preview=table_preview(content)
   lines += [f'完整原表共{len(content)}行；下列仅为阅读预览。列名/状态作中文释义、长值截短、长小数按6位有效数字显示；CSV原字节未改。','']+preview+['']
  lines += ['判读边界：'+NOTES[r['eid']][1],'',
   '证据入口：[原样数据]('+payload['copy']+') · [元数据]('+sidecar['copy']+') · '+('[全部指标]('+metrics['copy']+') · ' if metrics else '')+link(r['run']/'manifest.initial.yaml','原始run身份')+'。',
   '', '初筛结论：'+('可作为本机记录开销示例；不能外推Jetson/艇载性能。' if r['manifest']['source_kind']=='REAL' else '可作为所列离线接口/模型/文件流程示例；不能支撑实物结论。')+' 内容、版面和论文用途仍待人工确认。','',
   '人工意见：□保留作软件说明　□需要真实原件替换　□版面/口径需修改　□不采用。','']
  return lines
 lines=['---','title: "AUV S0–S6 软件证据与资产评审汇编"','subtitle: "已有产物初筛 · 不构成现场或论文发布批准"',f'date: "{REVIEW_DATE}（验收快照：2026-11-11）"','lang: zh-CN','---','',
  '# 阅读方法与证据边界','',
  '本汇编从已有封口产物选择可定位的完整样例与关键反例，原图/原表按字节复制，不重跑实验，不改曲线、指标或空值。正文覆盖43个逻辑F、16个T；7项真实照片/视频保持缺数据。补充页用于显示文件适配、空间/路线反例、磁标定与源时间问题。全部历史revision通过附录和CSV索引可定位。','',
  '它用于先判断“有哪些资产、能说明什么、还缺什么”。勾选框均未预先勾选；NEEDS_REVIEW保持待审。图像实际看图、内容审查、论文页审查与现场验收分开，不由PDF构建成功替代。','',
  '**SYNTHETIC**是合成输入；**SIMULATION**保持仿真/模型/历史回放范围；唯一**REAL**为本机计时/资源记录。没有本次真实艇载/水域数据，physical_trials=0，field_release_authorized=false。','',
  '主要记录源码的完整验收为932 passed / 0 failed / 0 skipped；本次仅汇编文档。相关81与独立checkout45是重叠范围，不相加。源码、命令、日志见[精简结果](OUTPUT_BRIEF.md)及[原始完整OUTPUT](../../AUV-EVID-S0S6_OUTPUT.md)。','',
  '软件用例通过不等于每份输入的科学量都可评价：例如进程采集缺原生采样/求解关联时仍为PARTIAL，对应能量/延迟继续为空；本汇编保留这些状态。','',
  '## 先看哪些资产','',
  '| 用途 | 编号 | 初筛重点 |','|---|---|---|',
  '| 软件记录基础 | S0-01/02/03/04的T01 | 源码责任/固件未知、时钟角色、初始采集包实际恢复 |',
  '| 撤权证据 | AE-S3-02-F01/F02与G003补充页 | 接收新鲜与采样新鲜、零命令与物理停止分开 |',
  '| 空间/路线评价 | AE-S4-03、AE-S5-01 | 独立参考、分量资格、完整分母与歧义 |',
  '| 磁感知与任务 | AE-S6-01至06 | 标定反号、几何条件、缓存/假峰、独立TEST |','',
  '## 文件与复制策略','',
  'assets/保存所选PNG与已有SVG/PDF原导出，data/保存原样CSV/JSON和指标。它们能随本目录一起阅读；完整raw、报告和源码仍在仓库对应artifacts及已生成源码覆盖包中。索引的原件链接依赖完整本地仓库，单独PDF不包含全部原始数据。','',
  '复制项逐文件重新计算SHA并匹配既有revision seal；完整版本索引记录原seal摘要，不声称本次再次审核全部原始数据。旧诊断PNG/SVG不因收入PDF变为600dpi论文图。','',
  '## 评审目录','', '| 阶段/编号 | 功能 | 当前代表来源 |','|---|---|---|']
 for e in experiments:lines+=['| ['+e['id']+'](#'+e['id'].lower()+') | '+e['title']+' | '+primary[e['id']]['manifest']['source_kind']+' |']
 for stage,title in STAGES.items():
  first_experiment=True
  for e in experiments:
   if e['stage']!=stage:continue
   eid=e['id'];r=primary[eid]
   lines += ['<!-- review-page -->','']
   if first_experiment:lines += ['# '+stage+' '+title,''];first_experiment=False
   lines += ['<a id="'+eid.lower()+'"></a>','', '## '+eid+' '+e['title'],'', NOTES[eid][0],'']
   relevant=[a for a in e['assets'] if a['kind'] in ('F','T')]
   for i,a in enumerate(relevant):lines+=page_asset(r,a,'主要样例',first=i==0)
   missing=[a for a in e['assets'] if a['kind'] in ('P','V')]
   if missing:lines += ['实拍缺项：'+', '.join(a['id'] for a in missing)+'。本汇编不以合成照片/视频替代。','']
 lines += ['<!-- review-page -->','','# 重要变种与反例','','以下复用已有同编号的其他run，不增加实验编号或物理重复。正文样例和反例必须按各自来源、配置与分母分别判断。','']
 for eid,adapter,scenario,title,reason in SUPPLEMENTS:
  candidates=[r for r in runs if r['eid']==eid and r['adapter']==adapter and (scenario is None or r['scenario']==scenario) and r['final'].get('status')=='COMPLETE' and r['analysis_status'] in ('PASS','PARTIAL') and r['figures']]
  assert candidates,('Missing promised supplement',eid,adapter,scenario)
  r=max(candidates,key=lambda r:r['run_id']);e=next(e for e in experiments if e['id']==eid)
  available=[a for a in e['assets'] if a['kind']=='F' and a['id'] in r['figures']]
  # One existing figure per supplement; the full set remains linked in inventory.
  a=available[0]
  lines += ['<!-- review-page -->','','## '+title,'',reason+'。','']+page_asset(r,a,'补充反例/适配样例',first=True)
 freshness=EVID/'freshness_chain/scope__20261108T131716749378Z__ec929d743ca9'
 fdir=latest(freshness,'figures','figure_manifest.json');assert fdir
 for path in sorted(fdir.glob('g003-*.png')):
  payload=copy(freshness,path,'assets');meta=copy(freshness,path.with_suffix('.json'),'data')
  with Image.open(path) as image:w,h=image.size
  width=min(6.8,6.8*w/h)
  ref='SUP-G003-'+str(len([s for s in selected if s['kind']=='SUP'])+1).zfill(2)
  companion=copy(freshness,path.with_suffix('.pdf'),'assets') if path.with_suffix('.pdf').exists() else None
  selected.append(dict(review_id=ref,asset_id=None,kind='SUP',role='Unregistered source-time audit illustration',source_kind='SYNTHETIC',source=payload,sidecar=meta,companion=companion,review_decision='PENDING_HUMAN_REVIEW',physical_qualified=False))
  lines += ['<!-- review-page -->','','## G003源时间补充：'+path.stem,'',
   ref+'；15条件、选定原方法体与内存替身。不是新的预登记F，不构成ROS/DDS或实物验收。','',
   '!['+path.stem+']('+payload['copy']+'){width='+f'{width:.2f}'+'in}','',
   '关注旧消息头、接收新鲜与测量重打消息头的差异；纯guard许可不等于下游命令有效，零选择不等于物理停稳。G003仍OPEN。','',
   '[冻结图元数据]('+meta['copy']+') · '+('[原矢量PDF，适合放大](%s) · '%companion['copy'] if companion else '')+link(freshness/'scope.json','原审计范围')+' · [完整方法边界](../../tools/auv_evidence/FRESHNESS_CHAIN.md)。','']
 lines += ['<!-- review-page -->','','# 全部run与相关产物索引','',
  f'共{len(runs)}个文件run、{len(figures)}份有PNG的图revision、{len(tables)}份表revision。完整版本含历史/失败/部分结果；它们仍保留，不因本次选择而被删除或升格。场景名在下表只作短名，完整值及路径见CSV。','',
  '[所有图版本](inventory/figures_all_revisions.csv) · [所有表版本](inventory/tables_all_revisions.csv) · [最新raw/分析/报告文件](inventory/products_latest.csv) · [run完整身份](inventory/runs.csv) · [所选复制项及SHA](BUILD_MANIFEST.json)。','',
  '| 实验 | 场景短名 | 来源 | 采集/分析 | 原件与产物 |','|---|---|---|---|---|']
 for r in runs:
  source={'SYNTHETIC':'合成','SIMULATION':'仿真/模型','REAL':'本机测量'}[r['manifest']['source_kind']]
  links=link(r['run']/'manifest.initial.yaml',r['run_id'].rsplit('__',1)[-1])
  if r['analysis']:links+=' · '+link(r['analysis']/'analysis_manifest.json','分析')
  if r['report']:links+=' · '+link(r['report']/'paper.md','报告')
  lines += ['| '+r['eid']+' | '+short(r['scenario'],22).replace('_','_ ')+' | '+source+' | '+str(r['final'].get('status','NOT_FINALIZED'))+' / '+r['analysis_status']+' | '+links+' |']
 (out/'ASSET_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 index=['# 产物索引说明','','- figures_all_revisions.csv：全部已有PNG及sidecar版本；摘要取自原revision seal，未封口项明确标记。',
  '- tables_all_revisions.csv：全部已有T表revision；不把旧表当当前指标版本。',
  '- products_latest.csv：每个run的全部raw文件、config顶层文件及最新完成分析/双报告路径；config/source和派生源码快照不逐份重复展开。',
  '- runs.csv：来源、session、适配器、完整场景、采集/分析状态。',
  '- BUILD_MANIFEST.json位于上级：记录选中资产的原路径、复制路径、SHA、绑定指标、源状态与未决人工意见。',
  '', '索引path相对于仓库根，不相对于本目录。原件依赖完整本地仓库；portable评审内容在上级assets/data中。原数据/旧revision不删除；数量不等于独立物理试次。']
 (out/'inventory/README.md').write_text('\n'.join(index)+'\n',encoding='utf-8')
 assert Counter(s['kind'] for s in selected if s['role']=='主要样例')==Counter(F=43,T=16)
 return selected

def copy_templates(out):
 for name in ('README.md','HARDWARE_HANDOFF.md','HARDWARE_SESSION_TEMPLATE.md'):
  source=Path(__file__).parent/'templates'/(name+'.in')
  (out/name).write_text(source.read_text(encoding='utf-8').replace('@REVIEW_DATE@',REVIEW_DATE),encoding='utf-8')

if __name__=='__main__':main()
