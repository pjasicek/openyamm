"""Measure each fastener against its actual supporting triangle through all seven clips."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles
from glb_pose import Model,Glb
D=np.load(P/'work/04_mesh.npz');t=D['tri'];n=len(D['p'])
_,shell=connected_components(coo_matrix((np.ones(t.size),(t.ravel(),np.roll(t,1,1).ravel())),shape=(n,n)),directed=False)
live=(~D['head']) & (~np.isin(shell[t[:,0]],[1,4,64,68]))
keys=np.unique(np.c_[t[live].ravel(),D['uv'][live].reshape(-1,2)],axis=0)
labels=shell[keys[:,0].astype(int)];m=Model(Glb(P/'export/mm7_m352.glb'))
rest,tris=m.skinned_positions(m.world({}))[0]
assert len(rest)==len(keys)
cloth=tris[(labels[tris]==0).all(1)];a,b,c=rest[cloth].transpose(1,0,2)
anchors=[];labels_test=[]
for k in np.unique(labels):
    orig=np.sum(shell==k)
    if orig>=36 or k in (1,4,34,39,47,64,68):continue
    ix=np.flatnonzero(labels==k);dist=[]
    for j in ix:
        q,bc=closest_on_triangles(np.repeat(rest[j:j+1],len(cloth),axis=0),a,b,c)
        ds=np.linalg.norm(q-rest[j],axis=1);i=ds.argmin();dist.append((ds[i],j,cloth[i],bc[i]))
    # Its base is where the stud comes closest to the cloth, instead of its raised tip.
    anchor=min(dist,key=lambda r:r[0]);anchors.append(anchor);labels_test.append(int(k))
v=np.array([r[1] for r in anchors]);f=np.array([r[2] for r in anchors]);b=np.array([r[3] for r in anchors]);initial=np.array([r[0] for r in anchors])
report={}
for clip in m.clips:
    worst=(0,0,0)
    for t0 in m.clip_times(clip):
        pts=m.skinned_positions(m.world(m.sample(clip,t0)))[0][0]
        gap=np.linalg.norm(pts[v]-np.einsum('ijk,ij->ik',pts[f],b),axis=1)
        extra=gap-initial;i=extra.argmax()
        if extra[i]>worst[0]:worst=(float(extra[i]),float(t0),labels_test[i])
    report[clip]=dict(max_additional_gap_mm=round(worst[0]*1000,3),seconds=worst[1],part=worst[2])
(P/'review/gates/14_fasteners.json').write_text(json.dumps(dict(fasteners=len(v),clips=report),indent=2)+'\n')
print(report)
