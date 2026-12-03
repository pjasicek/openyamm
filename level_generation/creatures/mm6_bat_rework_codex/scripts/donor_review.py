"""Filmstrips of the converted BAT body and the actual skinned original/candidate at matched action phases."""
from common import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from surface import palette
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
models=[Model(Glb(x)) for x in [P/'work/donor/bat.glb',OLD,OUT]]
groups=[('Wingbeat','Fly',[0,.115,.25,.375,.52,.67,.75]),('Bite','Attack',[0,.12,.25,.352,.393,.55,.75]),('Recoil','Hit',[0,.09,.18,.30,.45,.61,.75]),('Fall and settle','Death',[0,.16,.32,.44,.60,.78,1])]
def source(c,t):
    if c=='Fly':return 'StandAir',t*.6
    if c=='Hit':return 'WinceAir1',t*1.1/.75
    if c=='Attack':return 'HAttackAir1',np.interp(t,[0,.393,.75],[0,.622,1.2])
    if t<.44:return 'DieAir1',t/.44
    if t<.66:return 'Fall1',(t-.44)*.5/.22
    return 'FallDown1',(t-.66)*.9/.34
def paths(m,c,t):
    w=m.world(m.sample(c,t));data=m.skinned_positions(w);verts=[];faces=[];off=0
    for v,tr in data:verts.append(v);faces.append(tr+off);off+=len(v)
    return np.vstack(verts),np.vstack(faces),w
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
W,H=202,113
view=unit(np.array([.38,.22,1.]));right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
def tile(v,tr,centre,scale):
    im=Image.new('RGB',(W*2,H*2),'#22282e');d=ImageDraw.Draw(im);v=v-centre
    xy=(np.c_[v@right,-v@up]*scale+[W/2,H/2])*2
    surf=v[tr];norm=unit(np.cross(surf[:,1]-surf[:,0],surf[:,2]-surf[:,0]))
    bright=.33+.67*abs(norm@unit(np.array([-.45,.85,.67])))
    for i in np.argsort((surf@view).mean(1)):
        color=tuple((bright[i]*np.array([201,166,135])).astype(int));d.polygon([tuple(p) for p in xy[tr[i]]],fill=color)
    return im.resize((W,H),Image.Resampling.LANCZOS)
out=Image.new('RGB',(W*7+132,52+len(groups)*(H*3+42)),(26,31,36));draw=ImageDraw.Draw(out)
draw.text((10,12),'LoMM BAT · approved MM6 · fitted MM6     |     camera is fixed within each row; units are normalized to wingspan',font=F,fill='white')
metrics=[]
for group,(title,role,times) in enumerate(groups):
    y=50+group*(H*3+42)
    draw.text((10,y),title,font=F,fill='#ffcb84')
    for col,t in enumerate(times):
        clip,s=source(role,t);draw.text((135+col*W,y),f'{s:.3f}s → {t:.3f}s',font=F,fill='white')
        values={}
        for i,m in enumerate(models):
            n,ct=(role,t) if i else (clip,s);v,tr,w=paths(m,n,ct)
            center,scale=([0,0,1],8.25) if i==0 else ([0,.35 if role!='Death' else .34,.01],139)
            out.paste(tile(v,tr,center,scale),(132+col*W,y+26+i*H))
            if col==0:draw.text((8,y+65+i*H),['LoMM','Approved','Candidate'][i],font=F,fill='white')
            ns=[x['name'] for x in m.glb.json['nodes']]
            targets=['Bcenter','Bhead','Bfingerpiv','Bwfina','Bankle'] if i==0 else ['Spine1','Head','Finger1a_L','Finger1b_L','Shin_L']
            values[['donor','approved','candidate'][i]]={k:w[ns.index(k),:3,3].tolist() for k in targets}
        metrics.append(dict(role=role,native_seconds=t,donor_clip=clip,donor_seconds=float(s),landmarks=values))
out.save(P/'review/donor-phases.jpg',quality=92);save(P/'review/phase-landmarks.json',metrics)
# Both the early spread reference and all five gated HD masters are recorded beside the original six flight frames.
from sheets import sheet
native=P.parent/'mm6_bat/native';hd=P.parent/'mm6_bat_claude/references_hd';refs=P.parent/'mm6_bat_claude/references'
rows=[(f'Native · {i*.125:.3f}s',native/f'batwa{a}0.png') for i,a in enumerate('abcdef')]
rows.extend((f.stem,f) for f in sorted(hd.glob('[0-9][0-9]_*.png')))
rows.extend((f'Body reference · {f.stem}',f) for f in sorted(refs.glob('*.png')))
sheet(rows,P/'review/native-and-masters.jpg',220,147,5,'Native flight frames · gated HD masters · original body reference views')
