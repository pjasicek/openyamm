"""Blender triangle contact test on the evaluated mesh and the attached staff."""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
import json,sys
from collections import defaultdict
P=Path(__file__).resolve().parents[1]
work=P/'work'
folder=P/'review/s2'
surface=np.load(work/'surface.npz')
args=sys.argv[sys.argv.index('--')+1:]
suffix,step=args[:2]

wood=np.load(work/'mep_staff.npz')['tri']
roles=args[2:] or 'Standing Walking Walk2 Jog Running Sprint Hit Attack Cast Fidget Death Dead'.split()
T=surface['tri']
tags=surface['tags']
tri=T.tolist()
pl=wood.tolist()
sets=list(map(set,tri))
result={}
for role in roles:
    v=np.load(work/(role+'_'+suffix+'.npy'),mmap_mode='r')
    shaft=np.load(work/(role+('_wood.npy' if suffix=='actual' else '_stick.npy')),mmap_mode='r')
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

if int(step)==1:
    if roles[0].startswith('Look'):
        for role in roles:
            (work/(role[4:]+'.json')).write_text(json.dumps({role:result[role]}))
    elif suffix=='actual':
        (folder/'contact_actual.json').write_text(json.dumps(result,indent=1))
    if suffix=='actual':assert not any(r['hits'] for r in result.values())
