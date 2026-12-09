"""One checked sheet per native tier using the closest measured capture on each side of the switch."""
import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from trace_scores import captures
p=Path(__file__).resolve().parents[2];out=p/'review/review1';root=out/'game'
summary=json.loads((out/'results.json').read_text())
assert not summary['bracket_exceptions']
refined={(str(r['tier']),r['threshold']):r for r in summary['refined_crossings']}
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
records=[]
for tier in ('556','557','558'):
    sheet=Image.new('RGB',(5*190,6*229),(30,34,40));ink=ImageDraw.Draw(sheet)
    for i,(direction,px,k) in enumerate([('down',450,0),('down',180,1),('down',72,2),('up',88,2),('up',220,1),('up',550,0)]):
        prefix=f'{direction}-{px}';run=f'after-{tier}-q2-final'
        labels=[prefix+'-pre-auto',prefix+'-post-auto',prefix+f'-post-L{k}',prefix+f'-post-L{k+1}']
        if direction=='down' and (tier,px) in refined:
            r=refined[tier,px];run=r['run'];labels=r['auto']+r['forced']
        folder=root/run;frames=dict(captures(folder));ref=frames[labels[1]][-1];cells=[]
        for j,label in enumerate(labels):
            row=frames[label][-1];im=Image.open(folder/(label+'.png')).convert('RGB');w,h=im.size
            center=row if j==0 else ref
            dy=center['center_y']-center['camera_y'];f=center['focal']
            u=w/2+f*(center['center_x']-center['camera_x'])/dy;v=h/2-f*(center['center_z']-center['camera_z'])/dy
            side=max(36,round(center['diameter_px']*.82))
            left,top=round(u-side/2),round(v-side/2)
            cell=im.crop((left,top,left+side,top+side));cells.append(cell)
            caption=['auto before','auto after','forced near','forced far'][j]
            ink.text((j*190+3,i*229+2),f'{caption}   L{row["selected"]}',font=font)
            ink.text((j*190+3,i*229+18),f'{direction} {px}   {row["diameter_px"]:.1f} px',font=font)
            sheet.paste(cell.resize((190,190),Image.Resampling.NEAREST if side<190 else Image.Resampling.LANCZOS),(j*190,i*229+37))
        delta=np.abs(np.asarray(cells[2],dtype=float)-np.asarray(cells[3],dtype=float))
        noise=np.abs(np.asarray(cells[1],dtype=float)-np.asarray(cells[2 if ref['selected']==k else 3],dtype=float))
        vis=Image.fromarray(np.minimum(delta*3,255).astype('u1'))
        ink.text((4*190+3,i*229+3),'RGB difference x3',font=font)
        sheet.paste(vis.resize((190,190),Image.Resampling.NEAREST if side<190 else Image.Resampling.LANCZOS),(4*190,i*229+37))
        records.append([tier,summary['source'],summary['cook'],direction,px,run,*labels,*[frames[l][-1]['diameter_px'] for l in labels],float(delta.mean()),float(noise.mean())])
    sheet.save(out/f'natural-{tier}.jpg')
with (out/'accepted-crossings.csv').open('w') as stream:
    writer=csv.writer(stream);writer.writerow(['tier','source','cook','direction','boundary','game_run','pre_auto','post_auto','forced_near','forced_far','pre_px','post_px','forced_near_px','forced_far_px','rgb_difference_roi','auto_noise_roi']);writer.writerows(records)
