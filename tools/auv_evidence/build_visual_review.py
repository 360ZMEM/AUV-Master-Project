"""Build contact sheets from existing plots; never edits original artifacts."""
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,pipeline


def main():
    from PIL import Image,ImageDraw
    latest={}
    for run in pipeline.runs():
        if (run/'manifest.final.yaml').is_file() and core.read_json(run/'manifest.final.yaml')['status']=='COMPLETE':
            latest[core.read_json(run/'manifest.initial.yaml')['experiment_id']]=run
    assets=[]
    for eid,run in sorted(latest.items()):
        figures={}
        for path in sorted((run/'figures').glob('r*/*.png')):
            figures[path.stem]=path
        assets.extend(figures.values())
    destination=core.data_root()/'visual_review'/core.uid('review')
    destination.mkdir(parents=True)
    index=[]
    for start in range(0,len(assets),6):
        sheet=Image.new('RGB',(1800,1800),'#dddddd')
        draw=ImageDraw.Draw(sheet)
        for slot,path in enumerate(assets[start:start+6]):
            with Image.open(path) as image:
                size=image.size
                image=image.convert('RGB')
                image.thumbnail((880,560))
                x,y=(slot%2)*900,(slot//2)*600
                sheet.paste(image,(x+(900-image.width)//2,y+30))
            draw.text((x+10,y+10),f'{path.stem}  {path.parent.name}',fill='black')
            index.append({'figure':path.stem,'path':str(path),'sha256':core.digest(path),'size_px':list(size),'sheet':f'{start//6:02d}.png'})
        sheet.save(destination/f'{start//6:02d}.png')
    core.write_json(destination/'index.json',{'command':sys.argv,'assets':index,'visual_review':'NOT_RUN; inspect contact sheets and original plots before recording a decision'})
    print(json.dumps({'output':str(destination),'images':len(assets),'sheets':(len(assets)+5)//6}))


if __name__=='__main__':
    main()
