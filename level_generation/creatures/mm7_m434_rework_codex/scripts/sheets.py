"""Assemble the actual browser and game captures and draw the donor at the matched flight/bite poses."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import sys
P=Path(__file__).resolve().parents[1]
review=P/'review'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
def contact(rows,out,width,height):
    sheet=Image.new('RGB',(width*len(rows[0]),(height+35)*len(rows)),(26,30,34))
    draw=ImageDraw.Draw(sheet)
    for i,row in enumerate(rows):
        for j,(label,path) in enumerate(row):
            im=Image.open(path).convert('RGB'); im.thumbnail((width,height),Image.Resampling.LANCZOS)
            x,y=j*width,i*(height+35)
            draw.text((x+10,y+6),label,font=font,fill='white')
            sheet.paste(im,(x+(width-im.width)//2,y+35+(height-im.height)//2))
    sheet.save(review/out)
for world,prefix in [('mm7','m434'),('mm8','m560')]:
    rows=[]
    heads=[]
    for tier in 'abc':
        name=f'{prefix}_{tier}'
        row=[]
        for role,angle in [('standing','three-quarter'),('walking','side'),('attack_melee','three-quarter'),('hit','three-quarter')]:
            file,=(review/'shots').glob(f'{name}_{role}_{angle}_*.png')
            row.append((f'{name}   {role.replace("_melee","").title()}',file))
        rows.append(row)
        file,=(review/'shots').glob(f'{name}_attack_melee_head-close-up_*.png')
        heads.append((name,file))
    contact(rows,f'{world}_roles.jpg',600,365)
    contact([[h] for h in heads],f'{world}_heads.jpg',960,582)
extra=sorted((review/'shots').glob('*_dying_*'))+sorted((review/'shots').glob('*_standing_underside*'))+sorted((review/'shots').glob('*_hit_front*'))
contact([[(f.stem.split('_',2)[-1],f)] for f in extra],'flight_and_landing.jpg',750,450)
contact([[(world+' '+v,review/f'game/{world}_{v}/tiers.png') for v in ['before','after']] for world in ['mm7','mm8']],'game/outdoor_comparison.jpg',800,450)
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
m=Model(Glb(P/'work/donor/wyvern.glb'))
poses=[('Fly, raised wings','fly',0),('Fly, downstroke','fly',.233),('Bite event','HattackAir1',.533),
       ('Hit','winceair1',.35),('Falling','fall1',.3),('Landing','falldown1',.8)]
out=Image.new('RGB',(1080,680),(30,35,39))
draw=ImageDraw.Draw(out)
cam=np.array([.78,.40,.65]); cam/=np.linalg.norm(cam)
u=np.cross([0,1,0],cam); u/=np.linalg.norm(u)
v=np.cross(cam,u)
for i,(label,clip,t) in enumerate(poses):
    tris=[];colors=[]
    for j,(pts,idx) in enumerate(m.skinned_positions(m.world(m.sample(clip,t)))):
        tris.extend(pts[idx]); colors.extend([((192,178,132),(148,119,89),(148,119,89),(115,153,154),(115,153,154))[j]]*len(idx))
    tris=np.array(tris);colors=np.array(colors)
    normal=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
    shade=(.48+.52*abs(normal@cam))[:,None]*colors
    depth=tris.mean(1)@cam
    xy=np.stack([tris@u,-(tris@v)],axis=2)*1.62
    xy-=.5*(xy.reshape(-1,2).min(0)+xy.reshape(-1,2).max(0))
    x,y=(i%3)*360,(i//3)*340
    xy+=np.array([x+180,y+175])
    for k in np.argsort(depth): draw.polygon([tuple(pt) for pt in xy[k]],fill=tuple(shade[k].astype(int)))
    draw.text((x+12,y+9),label,font=font,fill='white')
out.save(review/'donor.jpg')

