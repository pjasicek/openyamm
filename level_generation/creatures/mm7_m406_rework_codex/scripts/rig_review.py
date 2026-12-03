"""Orthographic anatomical check of the final fitted chains and grip, plus donor segment lengths in metres."""
from common import *
from PIL import Image,ImageDraw,ImageFont
import json
m=Model(Glb(EXPORT)); d=Model(Glb(DONOR)); n=names(m.glb); orig=names(d.glb)
bind=m.world({}); donor=d.world({}); P=m.primitives[0]; tri=P['triangles']; V=P['positions']
names0=[q['name'] for q in m.glb.json['nodes']]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
out=Image.new('RGB',(1400,540),(23,29,33)); draw=ImageDraw.Draw(out)
sizes={}
for s in ('R','L'):
 for a,b in [('UpperArm','Forearm'),('Forearm','Hand'),('Thigh','Calf'),('Calf','Foot')]:
    k,l=('Bip01 '+s+' '+x for x in (a,b))
    sizes[k]=[round(float(np.linalg.norm(w[ids[k],:3,3]-w[ids[l],:3,3])),4) for w,ids in [(donor,orig),(bind,n)]]
for pane,(title,xaxis,yaxis,kind) in enumerate([('Front · bind',0,1,'body'),('Side · bind',2,1,'body'),('Sword hand · bind',2,1,'R'),('Free hand · bind',2,1,'L')]):
 if kind=='body': chosen=np.arange(len(V)); joints=m.joints
 else:
    chosen=np.where((V[:,0]*(-1 if kind=='R' else 1)>.32)&(V[:,1]<.87))[0]
    joints=[i for i in m.joints if ' '+kind+' Finger' in names0[i] or names0[i]=='Bip01 '+kind+' Hand']
 plane=V[chosen][:,[xaxis,yaxis]]; center=(plane.min(0)+plane.max(0))/2; scale=min(315/max(.001,np.ptp(plane[:,0])),437/max(.001,np.ptp(plane[:,1])))
 def screen(x): return (int(pane*350+175+(x[xaxis]-center[0])*scale),int(282-(x[yaxis]-center[1])*scale))
 edges=np.unique(np.sort(tri[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0); visible=np.isin(edges,chosen).all(1)
 for a,b in edges[visible]: draw.line([screen(V[a]),screen(V[b])], fill=(61,75,78),width=1)
 for i in joints:
    j=m.parent[i]
    if j in joints: draw.line([screen(bind[i,:3,3]),screen(bind[j,:3,3])],fill=(235,175,79),width=2)
    xx,yy=screen(bind[i,:3,3]); draw.ellipse((xx-2,yy-2,xx+2,yy+2),fill=(255,213,147))
 if kind=='R':
    sw=bind[n['Sword']]; a=screen(sw[:3,3]-.08*sw[:3,1]); b=screen(sw[:3,3]+.10*sw[:3,1]); draw.line([a,b],fill=(73,165,184),width=3)
 draw.text((pane*350+12,12),title,font=font,fill='white')
out.save(ROOT/'review/rig.png')
(ROOT/'review/gates/segments.json').write_text(json.dumps({'order':['Clan Soldier','MM7 fitted'],'segments_m':sizes},indent=2))
