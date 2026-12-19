"""Only triangles change. Repeat the BVH tests on the exact round 6b samples with new indices."""
import sys,json
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
p=Path(__file__).resolve().parents[1]
w=p/'work/s7'
b=p/'work/s6b'
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
step=int(args[1])
trial=np.load(w/f'trial{key}.npz')
faces=trial['tri'].tolist()
tags=trial['tags']
sets=list(map(set,faces))
prop=np.load(p/'work/s3a/pole.npz')['tri'].tolist()
roles=list(json.loads((p/'review/s6b/reimport.json').read_text()))+['Look']
extra='extra' in args
if extra:
    roles=['Look']
    b=w
all_hits={}
for k in roles:
    v=np.load(b/f'{k}_glb.npy',mmap_mode='r')
    pole=np.load(b/f'{k}_stick.npy',mmap_mode='r')
    hits={};counts=Counter()
    ticks=list(range(0,len(v),step)) if k!='Look' else [n for n in range(len(v)) if (n//8)%step==0]
    for n in ticks:
        tree=BVHTree.FromPolygons((v[n]/1000).tolist(),faces,all_triangles=True)
        other=BVHTree.FromPolygons((pole[n]/1000).tolist(),prop,all_triangles=True)
        pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and sets[i].isdisjoint(sets[j])]
        pairs.extend((i,-1) for i,j in tree.overlap(other))
        if pairs:hits[n]=pairs
        counts.update((str(tags[i]),str(tags[j]) if j>=0 else 'Staff') for i,j in pairs)
    print(k,len(ticks),len(hits),counts.most_common(10),flush=True)
    all_hits[k]=dict(frames=len(ticks),hits=hits)
name='extra' if extra else 'contacts'
(w/f'{name}{key}.json').write_text(json.dumps(all_hits))
if step==1:
    (p/f'review/s7/{name}.json').write_text(json.dumps(all_hits,indent=2))
    assert not any(row['hits'] for row in all_hits.values())
