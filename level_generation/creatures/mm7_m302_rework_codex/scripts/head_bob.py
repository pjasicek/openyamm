"""Measure the actual world-space head trajectory with uniform samples and cyclic derivatives."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
rows=[]
for version,folder in [('source','work/before_rework'),('v1','work/review1_before/export'),('round1','work/walk_review2_before/export'),('round2','export')]:
    m=Model(Glb(P/folder/'mm7_m302.glb'));i=next(i for i,n in enumerate(m.glb.json['nodes']) if n['name']=='B_Head')
    for clip in ['Walking','Jog']:
        dur=max(m.clip_times(clip));n=round(48*dur);dt=dur/n
        w=np.array([m.world(m.sample(clip,t*dt))[i] for t in range(n)])
        y=w[:,1,3];velocity=(np.roll(y,-1)-y)/dt;acc=(np.roll(velocity,-1)-velocity)/dt
        az=Rotation.from_matrix(np.roll(w[:,:3,:3],-1,axis=0)@w[:,:3,:3].transpose(0,2,1)).magnitude()
        rows.append(dict(version=version,clip=clip,frames=n,period_s=dur,vertical_range_mm=round(1000*np.ptp(y),2),
            vertical_step_max_mm=round(1000*max(abs(velocity))*dt,2),vertical_accel_max=round(max(abs(acc)),2),
            vertical_jerk_p95=round(np.quantile(abs((np.roll(acc,-1)-acc)/dt),.95),2),
            vertical_jerk_max=round(max(abs((np.roll(acc,-1)-acc)/dt)),2),angular_step_max_deg=round(np.rad2deg(max(az)),2),heights_mm=np.round(y*1000,2).tolist()))
(P/'review/head_bob.json').write_text(json.dumps(rows,indent=2))
for r in rows:print({k:v for k,v in r.items() if k!='heights_mm'})

from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(960,440),'#fcfcfa');d=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
colors={'source':'#686868','v1':'#9a552f','round1':'#1768a3','round2':'#008438'}
d.text((20,12),'Head height relative to cycle mean (mm)',font=font,fill='#111')
for i,name in enumerate(colors):d.text((510+106*i,12),name,font=font,fill=colors[name])
for i,clip in enumerate(('Walking','Jog')):
    x=62+470*i;y=230
    for mm in range(-80,81,40):
        level=y-1.6*mm;d.line((x,level,x+380,level),fill='#ddd')
        d.text((x-42,level-8),str(mm),font=font,fill='#444')
    for r in rows:
        if r['clip']!=clip:continue
        h=np.array(r['heights_mm']);h=np.r_[h,h[0]]-h.mean()
        points=[(x+k*380/(len(h)-1),y-1.6*value) for k,value in enumerate(h)]
        d.line(points,fill=colors[r['version']],width=3)
    d.text((x,58),clip,font=font,fill='#111');d.text((x,382),'0%',font=font,fill='#444');d.text((x+342,382),'100%',font=font,fill='#444')
im.save(P/'review/head_bob.png')
