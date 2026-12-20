"""Sample cloth-to-leg distances on the actual Blender poses, away from the top join."""
import json,sys
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
w=p/'work'
s6=sys.argv[-1]=='s6'
if s6:w=w/'s6'
src=np.load(w/'surface.npz')
V,T,tags=src['v'],src['tri'],src['tags']
# Keep all 20 mid-thigh probes when sampling the reduced drape.
original=np.load(p/'work/surface.npz')
leg=np.unique(original['tri'][original['tags']=='Stocking'])
thigh=leg[(V[leg,2]>661)&(V[leg,2]<710)]
layers={'outer':['Skirt','Return','Petticoat'],'lining':['Lining']}
assert len(thigh)==20
results={}
for role in ('Walking','Walk2','Jog'):
    frames=np.load(w/(role+('_reimport.npy' if s6 else '_actual.npy')))
    probes=np.load(p/'work'/(role+'_actual.npy')) if s6 else frames
    results[role]={}
    for name,labels in layers.items():
        panels=T[np.isin(tags,labels)].tolist()
        distances=[]
        for q,ref in zip(frames,probes,strict=True):
            surface=BVHTree.FromPolygons(q.tolist(),panels,all_triangles=True)
            distances.append([min(surface.find_nearest(ref[k])[3] for k in thigh if V[k,0]*s>0) for s in [1,-1]])
        results[role][name]=distances
        print(role,name,'nearest drape to each mid-thigh ring, max over time (mm)',np.max(distances,axis=0))
(p/'review'/('s6' if s6 else '')/'cloth_gap.json').write_text(json.dumps(results))
assert all(np.max(values)<=50 for role in results.values() for values in role.values())
