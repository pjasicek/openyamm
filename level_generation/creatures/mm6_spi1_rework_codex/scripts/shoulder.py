"""Anchor the proximal L1 shell to the L2-weighted shoulder piece it actually meets. Preserve the distal hinge."""
from common import P
from glb import Glb
import numpy as np
import sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);g=Glb(src)
names=[g.doc['nodes'][i]['name'] for i in g.doc['skins'][0]['joints']]
donor=names.index('Femur_L1');holder=names.index('Femur_L2')
prox=np.array([.205,.451,.150]);dist=np.array([.237,.316,.308]);axis=dist-prox
for mesh in g.doc['meshes']:
    pr=mesh['primitives'][0];a=pr['attributes'];xyz=g.accessor(a['POSITION'])
    jk=[a[k] for k in ('JOINTS_0','JOINTS_1') if k in a];wk=[a[k] for k in ('WEIGHTS_0','WEIGHTS_1') if k in a]
    j=np.hstack([g.accessor(k) for k in jk]);w=np.hstack([g.accessor(k) for k in wk]);maxw=w.shape[1]
    u=np.clip((((xyz-prox)@axis)/(axis@axis)-.14)/.65,0,1)
    amount=(1-u*u*(3-2*u))
    changed=0
    for i in np.flatnonzero((((j==donor)&(w>0)).any(1))&(amount>0)):
        weights=np.bincount(j[i],weights=w[i],minlength=len(names))
        transfer=weights[donor]*amount[i];weights[holder]+=transfer;weights[donor]-=transfer
        ids=np.argsort(-weights)[:maxw];j[i]=ids;w[i]=weights[ids]/weights[ids].sum()
        changed+=1
    assert changed>0
    for n,(ji,wi) in enumerate(zip(jk,wk)):
        g.set_accessor(ji,j[:,4*n:4*n+4]);g.set_accessor(wi,w[:,4*n:4*n+4])
    print(mesh['name'],changed)
g.save(dst)
