"""Blender triangle contact test on the evaluated mesh and the attached staff."""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
import json,sys
from collections import defaultdict
P=Path(__file__).resolve().parents[1]
import os
work=P/'work'
if os.getenv('ASTRA3A'):work=work/'s3a'
folder=P/'review'/('s3a' if os.getenv('ASTRA3A') else 's2')
surface=np.load(work/'bind.npz')
args=sys.argv[sys.argv.index('--')+1:]
suffix,step=args[:2]
data=np.load(work/'motion.npz')
roles=args[2:] or [k[:-1] for k in data if k.endswith('X')]
T=surface['tri']
wood=np.load(work/'pole.npz')['tri']
tags=surface['tags']
tri=T.tolist()
pl=wood.tolist()
sets=list(map(set,tri))
result={}
for role in roles:
    v=np.load(work/(role+'_'+suffix+'.npy'),mmap_mode='r')
    shaft=np.load(work/(role+'_stick.npy'),mmap_mode='r')
    frames={}
    pairs=defaultdict(list)
    sample={}
    for k in range(0,len(v),int(step)):
        tree=BVHTree.FromPolygons((v[k]/1000).tolist(),tri,all_triangles=True)
        other=BVHTree.FromPolygons((shaft[k]/1000).tolist(),pl,all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and sets[i].isdisjoint(sets[j])]
        hits.extend((i,-1) for i,j in tree.overlap(other))
        if hits:frames[k]=hits
        for i,j in hits:
            key=tags[i]+'/'+(tags[j] if j>=0 else 'Staff')
            if not pairs[key] or pairs[key][-1]!=k:pairs[key].append(k)
            if key not in sample:sample[key]=(tri[i][0],tri[j][0] if j>=0 else -1)
    result[role]=dict(hits=frames,frames=len(range(0,len(v),int(step))))
    print(role,len(frames),{n:[sample[n],k[0],k[-1],len(k)] for n,k in pairs.items()},flush=True)
(folder/('contact_'+suffix+'.json')).write_text(json.dumps(result,indent=1))
if suffix=='actual':assert not any(f['hits'] for f in result.values())
