#!/usr/bin/env python3
"""Compile the existing review Markdown using local Pandoc/XeLaTeX only."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,subprocess

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('delivery',type=Path);p.add_argument('--build-dir',type=Path,required=True);a=p.parse_args()
 delivery=a.delivery.resolve();build=a.build_dir.resolve();build.mkdir(parents=True,exist_ok=False)
 commands=[];source=delivery/'ASSET_REVIEW.md';assert source.is_file()
 frozen=json.loads((delivery/'BUILD_MANIFEST.json').read_text(encoding='utf-8'))
 epoch=str(int(datetime.fromisoformat(frozen['created_utc']).timestamp()))
 env=dict(os.environ,LANG='C.UTF-8',LC_ALL='C.UTF-8',SOURCE_DATE_EPOCH=epoch)
 def run(argv,cwd=build):
  i=len(commands);entry={'argv':list(map(str,argv)),'cwd':str(cwd),'started_utc':datetime.now(timezone.utc).isoformat()};commands.append(entry)
  with (build/f'{i:02}.stdout').open('wb') as stdout,(build/f'{i:02}.stderr').open('wb') as stderr:
   r=subprocess.run(entry['argv'],cwd=cwd,env=env,stdout=stdout,stderr=stderr)
  entry['exit_code']=r.returncode;entry['finished_utc']=datetime.now(timezone.utc).isoformat()
  (build/'commands.json').write_text(json.dumps(commands,ensure_ascii=False,indent=2)+'\n')
  assert r.returncode==0,(entry,(build/f'{i:02}.stderr').read_text(errors='replace')[-2000:])
  return (build/f'{i:02}.stdout').read_text(encoding='utf-8',errors='replace')
 tools=ROOT/'tools/auv_review'
 argv=['pandoc',source,'--from=markdown+raw_html+implicit_figures','--standalone','--toc','--toc-depth=2',
  '--lua-filter='+str(tools/'review.lua'),'--include-in-header='+str(tools/'header.tex'),
  '--resource-path='+str(delivery),'-V','documentclass=ctexart','-V','classoption=fontset=none','-V','papersize=a4',
  '-V','geometry:margin=16mm','-V','fontsize=10pt','-V','mainfont=TeX Gyre Pagella',
  '-V','CJKmainfont=Noto Serif CJK SC','-V','CJKsansfont=Noto Sans CJK SC','-V','linestretch=1.1',
  '--output='+str(build/'ASSET_REVIEW.tex')]
 run(argv)
 # Resolve image paths without altering the Markdown or source images.
 text=(build/'ASSET_REVIEW.tex').read_text(encoding='utf-8')
 # Pandoc2.9 maps zh-CN to an empty polyglossia language. ctexart/xeCJK
 # already provides Chinese typesetting; remove only that exact broken block.
 broken='\\ifxetex\n  % Load polyglossia as late as possible: uses bidi with RTL langages (e.g. Hebrew, Arabic)\n  \\usepackage{polyglossia}\n  \\setmainlanguage[]{}\n\\else\n  \\usepackage[shorthands=off,main=]{babel}\n\\fi'
 compatibility_applied=broken in text
 if compatibility_applied:
  assert text.count(broken)==1
  text=text.replace(broken,'% Chinese language handled by ctexart and xeCJK (Pandoc2.9 compatibility).')
 text=text.replace('\\begin{document}','\\graphicspath{{'+delivery.as_posix()+'/}}\n\\begin{document}',1)
 (build/'ASSET_REVIEW.tex').write_text(text,encoding='utf-8')
 previous=None;stable=False
 for iteration in range(4):
  run(['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','ASSET_REVIEW.tex'])
  current={ext:sha(build/('ASSET_REVIEW.'+ext)) for ext in ('aux','toc','out') if (build/('ASSET_REVIEW.'+ext)).exists()}
  if iteration>=1 and current==previous:stable=True;break
  previous=current
 assert stable,'PDF table of contents/cross references did not stabilize'
 pdf=build/'ASSET_REVIEW.pdf';assert pdf.is_file()
 log=(build/'ASSET_REVIEW.log').read_text(encoding='utf-8',errors='replace')
 missing=[line for line in log.splitlines() if 'Missing character:' in line]
 assert not missing,missing
 info=run(['pdfinfo',pdf]);run(['pdftotext','-layout',pdf,build/'text.txt'])
 extracted=(build/'text.txt').read_text(encoding='utf-8');assert '资产评审' in extracted and 'AE-S6-06' in extracted and 'G003' in extracted
 target=delivery/'ASSET_REVIEW.pdf';assert not target.exists();target.write_bytes(pdf.read_bytes())
 record={'created_utc':datetime.now(timezone.utc).isoformat(),'status':'PDF_COMPILE_AND_TEXT_READBACK_PASS','markdown_sha256':sha(source),
  'pdf_sha256':sha(target),'pdf_bytes':target.stat().st_size,'pdfinfo':info,'commands':commands,
  'missing_glyphs':missing,'overfull_lines':[line for line in log.splitlines() if 'Overfull' in line],
  'visual_review':'NOT_RUN','pandoc_zh_cn_compatibility_applied':compatibility_applied,'cross_references_stable':stable,
  'physical_trials':0,'field_release_authorized':False}
 (delivery/'PDF_BUILD.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'pdf':str(target),'bytes':target.stat().st_size,'overfull':len(record['overfull_lines']),'info':info},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
