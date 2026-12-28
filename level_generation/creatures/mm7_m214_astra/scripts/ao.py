"""Trace from the detailed surface. Isolate moving parts, retain local contact shadows."""
from pathlib import Path
import pymeshlab as ml
import numpy as np
P=Path(__file__).resolve().parents[1]
g=dict(np.load(P/'work/rig.npz'))
h=dict(np.load(P/'work/detailed.npz'))
t=g['f']
labels=g['parts'][g['part']][t[:,0]]
group=np.zeros(len(t),'i')
for i,names in enumerate([['Quiver','Arrows','Fletching','Feather'],['Arrow.live'],['Bow','String'],['Hand.L'],['Hand.R']],1):
    group[np.isin(labels,names)]=i
ao=np.zeros(len(h['v']),'f')
for i in np.unique(group):
    tri=h['f'][group[h['source']]==i]
    ids,f=np.unique(tri,return_inverse=True)
    s=ml.MeshSet()
    s.add_mesh(ml.Mesh(h['v'][ids].astype('d'),f.reshape(-1,3).astype('i')))
    s.compute_scalar_ambient_occlusion(rays=64)
    a=s.current_mesh().vertex_scalar_array()
    print(i,len(ids),np.percentile(a,[0,10,50,90,100]))
    ao[ids]=a
assert np.isfinite(ao).all() and np.ptp(ao)>.2
np.save(P/'work/ao.npy',ao)
