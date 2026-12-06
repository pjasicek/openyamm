"""Anchor the inner left shared shoulder plate to the thorax at its bind contact while preserving both outer hinges."""
from glb import Glb
import numpy as np
from pathlib import Path
import sys
src,dst=map(Path,sys.argv[1:]);g=Glb(src)
names=[g.doc['nodes'][i]['name'] for i in g.doc['skins'][0]['joints']]
leg,body=map(names.index,('Femur_L2','Thorax'))
for mesh in g.doc['meshes']:
    a=mesh['primitives'][0]['attributes'];xyz=g.accessor(a['POSITION'])
    jk=[a[k] for k in ('JOINTS_0','JOINTS_1') if k in a];wk=[a[k] for k in ('WEIGHTS_0','WEIGHTS_1') if k in a]
    j=np.hstack([g.accessor(k) for k in jk]);w=np.hstack([g.accessor(k) for k in wk])
    distance=np.linalg.norm(xyz-[.088,.286,.091],axis=1)
    u=np.clip((distance-.040)/.068,0,1);hold=1-u*u*(3-2*u)
    for i in np.flatnonzero((((j==leg)&(w>0)).any(1))&(hold>0)):
        v=np.bincount(j[i],weights=w[i],minlength=len(names))
        amount=v[leg]*hold[i];v[body]+=amount;v[leg]-=amount
        ids=np.argsort(-v)[:j.shape[1]];j[i]=ids;w[i]=v[ids]/v[ids].sum()
    for k,(ji,wi) in enumerate(zip(jk,wk)):
        g.set_accessor(ji,j[:,4*k:4*k+4]);g.set_accessor(wi,w[:,4*k:4*k+4])
g.save(dst)
