"""Orthographic projection of actual posed surfaces, fixed per body throughout the bite."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
models=[(P.parent/'mm9_eye_claude/source/tier1/orbus1.glb','HattackAir1'),
        (P/'work/before_rework/mm6_bh.glb','Attack'),(P/'export/mm6_bh.glb','Attack')]
native=P.parent/'mm6_bh/native'; phases=[0,.16,.32,.471,.72,1]
target=np.interp(phases,[0,.471,1],[0,.421,.75])
W,H=215,174
out=Image.new('RGB',(W*len(phases),4*(H+30)),(28,32,38));draw=ImageDraw.Draw(out)
cam=np.array([.88,.08,.54]);cam/=np.linalg.norm(cam);right=np.cross([0,1,0],cam);right/=np.linalg.norm(right);up=np.cross(cam,right)
def xy(pts):return np.stack([pts@right,-(pts@up)],axis=-1)
for k,(t,frame) in enumerate(zip(target,'abcdef')):
    im=Image.open(native/f'bhatk{frame}0.png').convert('RGBA')
    im.thumbnail((165,155),Image.Resampling.NEAREST); im=im.resize((int(im.width*1.1),int(im.height*1.1)),Image.Resampling.NEAREST)
    out.paste(im,(k*W+(W-im.width)//2,(H-im.height)//2),im);draw.text((k*W+5,H+2),f'MM6 sprite   {frame.upper()}',font=font)
for row,(path,clip) in enumerate(models,1):
    m=Model(Glb(path)); cache=[]; tipidx=[i for i,n in enumerate(m.glb.json['nodes']) if n.get('extras',{}).get('mm9_joint')]
    if row==1: tipidx=[1,8,2,3,10,11,15,16,17,20,21,22,25,26,30,31]
    if row==2:tipidx=m.joints
    for t in (phases if row==1 else target):
        w=m.world(m.sample(clip,t)); posed=m.skinned_positions(w); tris=np.concatenate([p[tri] for p,tri in posed])
        cache.append((t,w,tris))
    bounds=np.concatenate([xy(v.reshape(-1,3)) for _,_,v in cache]);span=bounds.max(0)-bounds.min(0)
    if row==1: scalar=min((W-14)/span[0],(H-10)/span[1]); center=(bounds.max(0)+bounds.min(0))/2
    if row==2: scalar=120; center=np.array([-.05,-.56])
    for k,(t,w,v) in enumerate(cache):
        x,y=k*W,row*(H+30); norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
        shade=(.30+.68*abs(norm@np.array([.45,.65,.60])))[:,None]*([161,184,199] if row==1 else [170,154,134])
        screen=(xy(v)-center)*scalar+[x+W/2,y+H/2]
        for j in np.argsort(v.mean(1)@cam):draw.polygon([tuple(pt) for pt in screen[j]],fill=tuple(shade[j].astype(int)))
        points=(xy(w[:,:3,3])-center)*scalar+[x+W/2,y+H/2]
        for i in tipidx:
            parent=m.parent[i]
            if parent in tipidx:draw.line([tuple(points[i]),tuple(points[parent])],fill='#ffd281',width=1)
            u,vv=points[i]; draw.ellipse((u-1.6,vv-1.6,u+1.6,vv+1.6),fill='#ffc465')
        label=['','EVILEYETERROR','Approved','Candidate'][row];draw.text((x+5,y+H+2),f'{label}   {t:.3f} s',font=font)
out.save(P/'review/donor_motion.jpg',quality=93)
