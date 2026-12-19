"""Cross-check the broad sweep using Blender's evaluated skin and its independent BVH."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np
import json
P=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(P/'scripts'))
from contact_zone import surfaces
work=P/'work/s8'
m=np.load(work/'motion.npz')
V,T=m['v'],m['tri']
plate,cloth=surfaces(T)
f=T.tolist()
neighbours=[set(t) for t in f]
r=np.load(P/'work/reference.npz')
shield,axe=(r[k+'_f'].tolist() for k in ('Shield','Axe'))
def bvh(v,t):
    return BVHTree.FromPolygons(v.tolist(),t,all_triangles=True)
def pairs(v,q):
    b=bvh(v,f)
    s=bvh(q[:len(r['Shield'])],shield)
    a=bvh(q[len(r['Shield']):],axe)
    return [sum(i<j and neighbours[i].isdisjoint(neighbours[j]) and not ((plate[i] and cloth[j]) or (plate[j] and cloth[i])) for i,j in b.overlap(b)),
            len(b.overlap(s)),len(b.overlap(a)),len(s.overlap(a))]
out={}
for role in json.loads((P/'work/inputs.json').read_text())['clips_s']:
    actual=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    fixture=np.load(work/(role+'_skin.npy'),mmap_mode='r')
    assert len(actual)==len(fixture)
    results=[pairs(v,q[len(V):]) for v,q in zip(actual,fixture)]
    out[role]=dict(count=len(results),issues={str(i):row for i,row in enumerate(results) if any(row)})
    print(role,len(results),np.sum(results,axis=0),flush=True)
(P/'review/s8/contacts.json').write_text(json.dumps(out,indent=2))
assert not any(rec['issues'] for rec in out.values())
