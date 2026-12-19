"""Sweep the game's shared neck and head turn at every half frame against the actual collar."""
from pathlib import Path
import numpy as np,json,sys
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
s=json.loads((P/'work/sections.json').read_text())
d=np.load(P/'work/s2/rig.npz')
tri,v=d['tri'],d['v']
N=d['names'].tolist()
neck,head,collar=[N.index(n) for n in ('Bip01 Neck','Bip01 Head','Collar')]
f=tri[(tri<s['head']).all(1)]
assert np.all(d['joints'][:s['head'],0]==head) and np.all(d['weights'][:s['head'],0]==1)
skull=BVHTree.FromPolygons(v[:s['head']].tolist(),f.tolist(),all_triangles=True)
ids,t=np.unique(tri[np.isin(tri,s['collar']).all(1)],return_inverse=True)
t=t.reshape(-1,3).tolist()
wide='wide' in sys.argv
limits={}
for name in ['Standing','Walking','Attack','Cast','Fidget']:
    G=np.load(P/f'work/s2/{name}_bake.npy')
    pivots=G@d['bind']
    a=pivots[:,neck,:3,3]
    b=pivots[:,head,:3,3]
    V=v[ids]@G[:,collar,:3,:3].transpose(0,2,1)+G[:,None,collar,:3,3]
    results={}
    for yaw in (range(-60,61,15) if wide else range(-15,16,3)):
        for pitch in (range(-35,36,5) if wide else range(-5,16,2)):
            q=Quaternion((0,0,1),np.radians(yaw))@Quaternion((1,0,0),-np.radians(pitch))
            rot=np.array(Quaternion(q.axis,q.angle/2).to_matrix())
            p=(V-a[:,None])@rot+a[:,None]
            p=(p-b[:,None])@rot+b[:,None]
            p=(p-G[:,None,head,:3,3])@G[:,head,:3,:3]
            hits=[i for i,x in enumerate(p) if skull.overlap(BVHTree.FromPolygons(x.tolist(),t,all_triangles=True))]
            if hits:results[f'{yaw},{pitch}']=hits
    print(name,len(results),{k:len(v) for k,v in results.items()},flush=True)
    limits[name]=results
(P/'review/s4'/('turns.json' if wide else 'turns_safe.json')).write_text(json.dumps(limits,indent=2))
