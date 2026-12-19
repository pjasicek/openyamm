"""Pose-by-pose difference from the close model at the largest size each far level is shown (switch size + 10 %)."""
import sys,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]; R=P/'work/s6/poses'
# The engine sizes by the body's bounds diameter; the frame is 2.6 m wide.
sys.path.insert(0,str(P.parents[2]/'tools'))
from build_actor_lods import read_glb
d,_=read_glb(P/'export/mm6_cle.glb'); a=d['accessors'][d['meshes'][0]['primitives'][0]['attributes']['POSITION']]; h=d['accessors'][d['meshes'][0]['primitives'][1]['attributes']['POSITION']]
lo=np.minimum(a['min'],h['min']); hi=np.maximum(a['max'],h['max']); diameter=float(np.linalg.norm(hi-lo))
size={2:round(220/diameter*2.6),3:round(88/diameter*2.6)}
print('bounds diameter',round(diameter,2),'m, frame pixels',size)
shots=sorted(p.name[4:-4] for p in R.glob('ref_*.png')); assert len(shots)==27
def load(label,shot,n):
    im=Image.open(R/f'{label}_{shot}.png').convert('RGBa').resize((n,n),Image.Resampling.BOX); return np.asarray(im).astype(float)
for level in (2,3):
    n=size[level]
    for c in ['lod1','now2','b2','final2'] if level==2 else ['now3','b3']+sys.argv[1:]:
        rows=[]
        for s in shots:
            x,y=load('ref',s,n),load(c,s,n); m,k=x[...,3]>127,y[...,3]>127; u=m|k
            rows.append((100*(m^k).sum()/u.sum(),abs(x-y)[...,:3][u].mean(),s))
        o=max(rows); q=max(rows,key=lambda r:r[1])
        print(f'LOD{level} {c:5} outline mean {np.mean([r[0] for r in rows]):5.2f} worst {o[0]:5.2f} {o[2]:20} colour mean {np.mean([r[1] for r in rows]):5.2f} worst {q[1]:5.2f} {q[2]}')
    show=['Standing000_q34','Walking020_side','Walking060_back','Jog015_side','Attack053_q34','Cast055_side','Hit020_q34','Death095_side','Dead000_q34']
    zoom={2:1,3:2}[level]; w=n*zoom; labels=['ref',f'now{level}',f'final{level}']+(sys.argv[1:] if level==3 else [])
    sheet=Image.new('RGB',(len(show)*w,len(labels)*(w+14)),'#59654a'); dr=ImageDraw.Draw(sheet)
    for j,l in enumerate(labels):
        for i,s in enumerate(show):
            im=Image.open(R/f'{l}_{s}.png').convert('RGBa').resize((n,n),Image.Resampling.BOX).convert('RGBA').resize((w,w),Image.Resampling.NEAREST)
            sheet.paste(im,(i*w,j*(w+14)+14),im)
        dr.text((4,j*(w+14)+1),l,fill='white')
    sheet.save(P/f'work/s6/sheet{level}.png'); print(sheet.size)
