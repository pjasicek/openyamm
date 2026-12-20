"""Contact and floor checks on actual retained corners of the reduced meshes."""
import json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
p=Path(__file__).resolve().parents[1]
w=p/'work'
surface=np.load(w/'surface.npz')
tags=surface['tags']
t=surface['tri']
label=np.full(len(surface['v']),'',dtype='U12')
for name in sorted(set(tags),key=lambda n:-(tags==n).sum()):
    label[t[tags==name]]=name
stats={}
for l in (1,2,3):
    f=np.load(w/f's4/level{l}.npy')
    ids,inv=np.unique(f,return_inverse=True)
    faces=inv.reshape(-1,3).tolist()
    sets=[set(row) for row in f]
    stats[l]={}
    for clip in ['Standing','Walking','Jog','Hit','Fidget','Death','Dead']:
        v=np.load(w/(clip+'_actual.npy'),mmap_mode='r')[:,ids]
        counts=Counter()
        hits=0
        for k,pos in enumerate(v):
            tree=BVHTree.FromPolygons(pos.tolist(),faces,all_triangles=True)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and sets[i].isdisjoint(sets[j])]
            if pairs:hits+=1
            for i,j in pairs:
                names=[Counter(label[r]).most_common(1)[0][0] for r in f[[i,j]]]
                key='-'.join(sorted(names))
                counts[key]+=1
        floor=v[:,:,2].min(1)
        stats[l][clip]=dict(samples=len(v),frames_with_crossings=hits,pairs=counts,
            min_mm=float(floor.min()),max_mm=float(floor.max()))
        if clip=='Dead':
            stats[l][clip]['rest_mm']={s:round(float(v[0,np.isin(ids,t[tags==s]),2].min()),3)
                for s in ('Arm','Vest','Tail','Hair','Hand','Sole')}
        print(l,clip,hits,counts.most_common(5),round(float(floor.min()),3),round(float(floor.max()),3),flush=True)
(p/'review/s4/far_contacts.json').write_text(json.dumps(stats,indent=2))
for group in stats.values():
    assert sum(r['samples'] for r in group.values())==647
    assert not any(r['frames_with_crossings'] for r in group.values())
