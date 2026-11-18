#!/usr/bin/env python3
"""Check review copies, original preservation, links and the actual compiled PDF."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
from urllib.parse import urlsplit,unquote
import argparse,hashlib,json,subprocess,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
PUBLIC=ROOT/'docs/auv-evidence-review'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for data in iter(lambda:f.read(1024*1024),b''):h.update(data)
 return h.hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('delivery',type=Path);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 delivery=args.delivery.resolve();m=read(delivery/'BUILD_MANIFEST.json');pdfbuild=read(delivery/'PDF_BUILD.json')
 assert all(sha(path)==digest for path,digest in m['original_documents'].items()),'Original PLAN/OUTPUT changed'
 assert all(sha(ROOT/path)==digest for path,digest in m['runtime_source_hashes'].items()),'Runtime source changed'
 assert all(sha(delivery/path)==digest for path,digest in m['generated_files'].items()),'Generated document/copy changed'
 assert all(sha(ROOT/path)==digest for path,digest in m['generator_sources'].items()),'Generator source changed since build'
 selected=m['selected'];assert Counter(s['kind'] for s in selected if s['role']=='主要样例')==Counter(F=43,T=16)
 assert all(s['review_decision']=='PENDING_HUMAN_REVIEW' and s['physical_qualified'] is False for s in selected)
 copies={}
 for item in selected:
  for value in [item.get(k) for k in ('source','sidecar','metrics','figure_bound_metrics','companion')]+item.get('companions',[]):
   if not value:continue
   path=ROOT/value['original'];target=delivery/value['copy']
   assert path.resolve().is_relative_to((ROOT/'artifacts/auv-evidence').resolve())
   assert sha(path)==sha(target)==value['sha256'],('Copy mismatch',path,target)
   copies[value['copy']]=value['sha256']
 parsed={};links=[];external=[]
 def parse(path):
  if path not in parsed:
   r=subprocess.run(['pandoc',str(path),'--from=markdown+raw_html+implicit_figures','--to=json'],capture_output=True,text=True,check=True)
   parsed[path]=json.loads(r.stdout)
  return parsed[path]
 def visit(node):
  if isinstance(node,list):
   for value in node:yield from visit(value)
  elif isinstance(node,dict):
   yield node
   for value in node.values():yield from visit(value)
 def stage_path(path):return delivery/path.relative_to(PUBLIC) if path.is_relative_to(PUBLIC) else path
 for path in sorted(delivery.glob('*.md'))+list((delivery/'inventory').glob('*.md')):
  published=PUBLIC/path.relative_to(delivery)
  for node in visit(parse(path)):
   if node.get('t') not in ('Link','Image'):continue
   url=node['c'][-1][0];parts=urlsplit(url)
   if parts.scheme or parts.netloc:external.append(url);continue
   target=(published.parent/unquote(parts.path)).resolve() if parts.path else published
   actual=stage_path(target)
   assert actual.exists(),('Broken review link',path,url,actual)
   if parts.fragment and actual.suffix=='.md':
    anchors={n['c'][1][0] for n in visit(parse(actual)) if n.get('t')=='Header'}
    import re
    anchors.update(re.findall(r'<a id="([^"]+)"',actual.read_text(encoding='utf-8')))
    assert unquote(parts.fragment) in anchors,('Broken fragment',path,url)
   links.append(dict(document=path.relative_to(delivery).as_posix(),url=url))
 pdf=delivery/'ASSET_REVIEW.pdf'
 assert sha(pdf)==pdfbuild['pdf_sha256'] and sha(delivery/'ASSET_REVIEW.md')==pdfbuild['markdown_sha256']
 assert not pdfbuild['missing_glyphs'] and pdfbuild['cross_references_stable']
 assert not pdfbuild['overfull_lines'],pdfbuild['overfull_lines']
 text=subprocess.run(['pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
 for marker in ('AE-S0-01','AE-S3-02','AE-S6-06','SUP-G003-01','G003','932','PARTIAL'):
  assert marker in text,('PDF text lacks required content',marker)
 for item in selected:
  assert item['review_id'] in text,('Review page missing',item['review_id'])
 orphan_reviews=[i+1 for i,page in enumerate(text.split('\f')) if '人工意见' in page and 'R-' not in page and len(page.strip())<200]
 assert not orphan_reviews,('Review checkbox orphaned onto another page',orphan_reviews)
 bbox=subprocess.run(['pdftotext','-bbox-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
 xml=ET.fromstring(bbox);outside=[];pages=0;words=0
 for page in xml.iter():
  if page.tag.rsplit('}',1)[-1]!='page':continue
  pages+=1;width=float(page.get('width'));height=float(page.get('height'))
  for word in page.iter():
   if word.tag.rsplit('}',1)[-1]!='word':continue
   words+=1
   x0,y0,x1,y1=[float(word.get(k)) for k in ('xMin','yMin','xMax','yMax')]
   if x0< -2 or y0< -2 or x1>width+2 or y1>height+2:outside.append(dict(page=pages,text=word.text,bounds=[x0,y0,x1,y1]))
 assert not outside,('PDF text outside paper',outside[:10])
 result=dict(created_utc=datetime.now(timezone.utc).isoformat(),status='REVIEW_COPIES_LINKS_AND_PDF_VERIFIED',delivery=str(delivery),pdf_sha256=sha(pdf),
  original_documents_unchanged=m['original_documents'],runtime_sources_unchanged=len(m['runtime_source_hashes']),copied_files_freshly_verified=len(copies),selected=len(selected),
  registered_figures=43,registered_tables=16,partial_selections=sum(s.get('analysis_status')=='PARTIAL' for s in selected),local_links_checked=len(links),external_links=external,
  pdf_pages=pages,pdf_words_checked=words,text_outside_paper=outside,orphan_review_pages=orphan_reviews,overfull_lines=pdfbuild['overfull_lines'],missing_glyphs=pdfbuild['missing_glyphs'],
  visual_review='Separate actual PDF-page observation required; this check does not inspect raster labels or approve science/publication',
  validator_sha256=sha(Path(__file__)),physical_trials=0,field_release_authorized=False)
 args.output.parent.mkdir(parents=True,exist_ok=True);assert not args.output.exists();args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
