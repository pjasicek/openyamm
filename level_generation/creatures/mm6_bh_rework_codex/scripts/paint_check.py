"""Measure registered texel samples on the same MM6 surface before and after the UV pass."""
from pathlib import Path
import json
import numpy as np
from glb import Glb
from texlib import bilinear
P=Path(__file__).resolve().parents[1]
a=Glb(P/'work/before_rework/mm6_bh.glb'); b=Glb(P/'export/mm6_bh.glb')
pr=a.doc['meshes'][0]['primitives'][0]; left=pr['attributes']; right=b.doc['meshes'][0]['primitives'][0]['attributes']
tri=a.accessor(pr['indices']).reshape(-1,3)
uv=a.accessor(left['TEXCOORD_0'])[tri]; new=b.accessor(right['TEXCOORD_0'])[tri]
eye=(a.accessor(left['JOINTS_0'])[tri[:,0],0]==2)
v=a.accessor(left['POSITION'])[tri]; area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
rng=np.random.default_rng(15)
def stats(w):
    return {'mean':float(w.mean()),'p99':float(np.quantile(w,.99)),'max':float(w.max())}
record={}
for label,keep in [('whole_surface',np.ones(len(tri),bool)),('ocular_surface',eye)]:
    weights=area*keep
    t=rng.choice(len(tri),200000,p=weights/weights.sum())
    r=rng.random((len(t),2)); r[r.sum(1)>1]=1-r[r.sum(1)>1]; bary=np.c_[1-r.sum(1),r]
    left_uv=(uv[t]*bary[:,:,None]).sum(1);right_uv=(new[t]*bary[:,:,None]).sum(1)
    flip=((uv[t,1]-uv[t,0])*(new[t,1]-new[t,0])).sum(1)<0
    rec={}
    for i in range(4):
        old=bilinear(np.array(a.image(i)).astype(np.float32),left_uv)
        now=bilinear(np.array(b.image(i)).astype(np.float32),right_uv)
        if i==0: now[flip,:2]=255-now[flip,:2]
        rec[a.doc['images'][i]['name']]=stats(abs(old-now).max(1))
    record[label]=rec
(P/'review/after/paint.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
