"""Verify the frozen trouser/boot join and replay all pose samples on the reduced legs."""
import json,sys
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree

P=Path(__file__).resolve().parents[1]
work=P/'work'
m=np.load(work/'bound.npz')
z=m['v'][:,2]
tags=m['tag']
ring=m['tri'][np.isin(tags,['Turn','Lining'])&(z[m['tri']].max(1)<.20)]
assert len(ring)==124
results={}
trim=sys.argv[-1]=='trim'
for l in ((1,) if trim else (1,2)):
    t=np.load(work/'trim/faces.npy' if trim else work/f's4b/faces{l}_0.npy')
    triangles={tuple(sorted(f)) for f in t}
    assert all(tuple(sorted(row)) in triangles for row in ring)
    t=t[z[t].min(1)<.25]
    idx,local=np.unique(t,return_inverse=True)
    faces=local.reshape(-1,3).tolist()
    sets=[set(q) for q in faces]
    results[l]={}
    for clip in 'Standing Walking Jog Hit Death Dead Fidget'.split():
        frames=np.load(work/'trim'/f'{clip}.npy' if trim else work/f'{clip}_actual.npy',mmap_mode='r')
        total=0
        for n,pts in enumerate(frames):
            tree=BVHTree.FromPolygons(pts[idx].tolist(),faces,all_triangles=True)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and sets[i].isdisjoint(sets[j])]
            if pairs and total==0:print(l,clip,n,len(pairs),t[list(pairs[0])],z[t[list(pairs[0])]],flush=True)
            total+=len(pairs)
        results[l][clip]=dict(samples=len(frames),crossings=total)
print(results)
assert all(sum(r['samples'] for r in c.values())==611 and not sum(r['crossings'] for r in c.values()) for c in results.values())
(work/'trim/ankles.json' if trim else P/'review/s4/ankles.json').write_text(json.dumps(results,indent=2))
