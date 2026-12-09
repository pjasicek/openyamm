"""Cross-check every recorded renderer choice with ModelLod.h, then export matched game crops and frame receipts."""
from pathlib import Path
import csv
import hashlib
import json
import re
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from trace_scores import captures,names
p=Path(__file__).resolve().parents[2];review=p/'review/review1';root=review/'game'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
def get_crop(path,row):
    im=Image.open(path).convert('RGB');w,h=im.size
    f=row['focal'];dy=row['center_y']-row['camera_y']
    x=w/2+f*(row['center_x']-row['camera_x'])/dy
    y=h/2-f*(row['center_z']-row['camera_z'])/dy
    side=min(w,h,max(48,round(row['diameter_px']*.88)))
    left=max(0,min(w-side,round(x-side/2)));top=max(0,min(h-side,round(y-side/2)))
    return im.crop((left,top,left+side,top+side))
def expected(row):
    cascade=row['cascade']
    levels=[256,192,64] if cascade>=0 else [500,200,80]
    d=row['diameter_px'];n=row['previous']
    while n<3 and d<levels[n]*.9:n+=1
    while n>0 and d>levels[n-1]*1.1:n-=1
    return row['forced'] if cascade==-1 and row['forced']>=0 else n
data={};records=[];events=[];folders={};switches=[]
for folder in sorted(root.iterdir()):
    receipt=folder/'input.json'
    if not receipt.exists() or not (folder/'game.log').exists():continue
    checked=0;bad=0;cross=0;states=set();thresholds=set();previous_draw={};step=''
    meta=json.loads(receipt.read_text())
    for line in (folder/'game.log').open():
        if line.startswith('Menu tour:') and ' console ' in line:step=line.strip()
        if not line.startswith('HRP_DRAW '):continue
        row=dict(zip(names,map(float,line.split()[1:]),strict=True))
        for key in names[:6]:row[key]=int(row[key])
        key=(row['handle'],row['cascade'])
        last=previous_draw.get(key)
        if last and row['selected']!=last['selected'] and (row['cascade']>=0 or max(row['forced'],last['forced'])<0):
            switches.append([folder.name,meta['source'],row['handle'],row['variant'],row['cascade'],last['selected'],row['selected'],
                             last['diameter_px'],row['diameter_px'],step])
        previous_draw[key]=row
        bad+=int(expected(row)!=row['selected']);checked+=1
        if row['cascade']>=0:
            states.add((row['cascade'],row['selected']))
            if row['previous']!=row['selected']:
                events.append([folder.name,meta['source'],*row.values()])
                thresholds.add((row['previous'],row['selected']))
    frames=dict(captures(folder))
    for label,layers in frames.items():
        natural=re.match(r'(down|up)-(\d+)-(pre|post)-auto',label)
        result=''
        if natural:
            dir,px,side=natural.groups()
            near={'450':0,'180':1,'72':2,'550':0,'220':1,'88':2}[px]
            required=near+int((dir=='down')==(side=='post'))
            row=layers[-1];delta=row['diameter_px']-int(px)
            result='pass' if row['selected']==required and (delta>0)==((dir=='down')==(side=='pre')) else 'outside bracket'
            if result!='pass':cross+=1
        for cascade,row in layers.items():
            records.append([folder.name,meta['source'],meta['cook'],label,folder.name.split('-')[1],result if cascade==-1 else '',*row.values()])
    assert checked and frames,(folder,checked)
    data[folder.name]=dict(draws=checked,selector_mismatches=bad,crossing_bracket_misses=cross,
      shadow_levels=sorted(states),shadow_changes=sorted(thresholds),captures=len(frames))
    folders[folder.name]=(folder,frames)
with (review/'game-captures.csv').open('w') as stream:
    writer=csv.writer(stream);writer.writerow(['run','source_sha','cook_sha','frame','actor_id','hysteresis',*names]);writer.writerows(records)
with (review/'measured-switches.csv').open('w') as stream:
    writer=csv.writer(stream);writer.writerow(['run','source_sha','handle','variant','cascade','previous','selected','last_px_or_texels','current_px_or_texels','active_tour_step']);writer.writerows(switches)
with (review/'shadow-transitions.csv').open('w') as stream:
    writer=csv.writer(stream);writer.writerow(['run','source_sha',*names]);writer.writerows(events)
(review/'renderer-check.json').write_text(json.dumps(data,indent=2))
for tier in [556,557,558]:
 def make(name,rows):
    cell=218;sheet=Image.new('RGB',(len(rows[0])*cell,len(rows)*(cell+34)),(30,34,40));ink=ImageDraw.Draw(sheet)
    for i,cols in enumerate(rows):
        for j,(run,label,caption) in enumerate(cols):
            folder,frames=folders[run]
            layer=frames[label];r=layer[-1]
            im=get_crop(folder/(label+'.png'),r)
            im=im.resize((cell,cell),Image.Resampling.NEAREST if im.width<cell else Image.Resampling.LANCZOS)
            x=j*cell;y=i*(cell+34)
            sheet.paste(im,(x,y+34))
            ink.text((x+3,y+1),f'{caption}   {r["diameter_px"]:.1f}px   L{r["selected"]}',font=font)
            ink.text((x+3,y+17),'  '.join(f'C{c}: L{v["selected"]}/{v["diameter_px"]:.0f}tx' for c,v in layer.items() if c>=0),font=font)
    sheet.save(review/name)
 now=f'after-{tier}-q2-final';old=f'before-{tier}-q2-matched'
 if now in folders and old in folders:
    rows=[]
    for dir,px,k in [('down',450,0),('down',180,1),('down',72,2),('up',88,2),('up',220,1),('up',550,0)]:
        base=f'{dir}-{px}'
        rows.append([(old,base+'-post-auto','December'),(now,base+'-pre-auto','approach' if dir=='up' else 'recede'),
                 (now,base+'-post-auto','crossed'),(now,base+f'-post-L{k}','forced'),(now,base+f'-post-L{k+1}','forced')])
    make(f'crossings-{tier}.jpg',rows)
 modes=[f'after-{tier}-q1-shadow-final',f'after-{tier}-q3-shadow-final',f'mobile-{tier}-q2-shadow-final']
 if all(run in folders for run in modes):
    rows=[[(run,label,caption) for run,caption in zip(modes,['low','high','Android maps'])] for label in ('Walking-back-420','Attack-front-420','Cast-front-1050','Dead-back-420','Walking-back-2300','Dead-back-2300')]
    make(f'lighting-{tier}.jpg',rows)
# Keep the crop rectangle identical across all three versions. RGB differences include any
# environmental motion. The auto/forced same-level difference records that capture noise separately.
image_rows=[]
for tier in [556,557,558]:
    runs=[f'before-{tier}-q2-matched',f'signed-{tier}-q2-matched',f'after-{tier}-q2-final']
    if not all(name in folders for name in runs):continue
    canvas=Image.new('RGB',(6*194,3*226),(30,34,40));ink=ImageDraw.Draw(canvas)
    for i,(px,level) in enumerate([(450,0),(180,1),(72,2)]):
        prefix=f'down-{px}-post-';sides={}
        ref=folders[runs[-1]][1][prefix+'auto'][-1]
        for j,run in enumerate(runs):
            folder,frames=folders[run]
            a,b,auto=[np.asarray(get_crop(folder/(prefix+label+'.png'),ref),dtype=float) for label in [f'L{level}',f'L{level+1}','auto']]
            mate=frames[prefix+'auto'][-1]
            noise=np.abs(auto-(b if mate['selected']==level+1 else a))
            diff=np.abs(a-b)
            meta=json.loads((folder/'input.json').read_text())
            image_rows.append([run,meta['source'],meta['cook'],tier,'Standing',ref['camera_x'],ref['camera_y'],ref['camera_z'],
                level,level+1,px,mate['diameter_px'],a.shape[0],diff.mean(),np.percentile(diff,95),noise.mean()])
            sides[run]=(a,b,diff)
        items=[(sides[runs[0]][1],'December'),(sides[runs[1]][1],'signed v1'),(sides[runs[2]][1],'candidate'),
               (sides[runs[2]][0],f'candidate L{level}'),(sides[runs[2]][1],f'candidate L{level+1}'),(sides[runs[2]][2]*3,'RGB difference x3')]
        for j,(rgb,title) in enumerate(items):
            im=Image.fromarray(np.clip(rgb,0,255).astype('u1'))
            im=im.resize((194,194),Image.Resampling.NEAREST if im.width<194 else Image.Resampling.LANCZOS)
            canvas.paste(im,(j*194,i*226+32));ink.text((j*194+3,i*226+4),title,font=font)
            ink.text((j*194+3,i*226+18),f'{px}px switch / L{level+1}' if j<3 else f'{ref["diameter_px"]:.1f}px measured',font=font)
    canvas.save(review/f'game-material-{tier}.png')
with (review/'game-rgb-pairs.csv').open('w') as stream:
    writer=csv.writer(stream);writer.writerow(['run','source_sha','cook_sha','actor_id','role','camera_x','camera_y','camera_z','mate','level','target_px','projected_px','fixed_roi_side_px','rgb_mae_including_background','p95_channel_difference','same_level_capture_noise']);writer.writerows(image_rows)
for tier in [556,557,558]:
    runs=[f'after-{tier}-q{q}-final-contact' for q in (1,3)]
    if not all(name in folders for name in runs):continue
    canvas=Image.new('RGB',(716,4*299),(30,34,40));ink=ImageDraw.Draw(canvas)
    for i,role in enumerate(['Walking','Attack','Cast','Dead']):
        label=role+'-grounded'
        for j,run in enumerate(runs):
            folder,frames=folders[run];row=frames[label][-1];im=get_crop(folder/(label+'.png'),row)
            im.thumbnail((355,273),Image.Resampling.LANCZOS)
            x=j*358;y=i*299;canvas.paste(im,(x+(358-im.width)//2,y+25))
            ink.text((x+4,y+3),f'{tier}  {role}   {["low","high"][j]}   colour L{row["selected"]}',font=font)
    canvas.save(review/f'floor-contact-{tier}.jpg')
