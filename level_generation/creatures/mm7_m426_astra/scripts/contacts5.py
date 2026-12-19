"""Count nonadjacent pairs on every cut in the baked poses. Keep offending indices for repair."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np,sys,json
from collections import Counter
p=Path(__file__).resolve().parents[1]
w=p/'work'
args=sys.argv[sys.argv.index('--')+1:]
out=p/'review/s6'
names='Standing Walking Jog Attack Cast Hit Death Dead Fidget'.split()
src=np.load(w/'bound.npz')
for l in map(int,args or range(4)):
    if l:
        a=dict(np.load(w/f'cuts{l}.npz'))
        t=np.vstack([q if k!='wand' else q+len(src['v']) for k,q in a.items()])
        labels=np.concatenate([np.repeat(k,len(v)) for k,v in a.items()])
    else:
        t=np.vstack([src['tri'],np.load(w/'wand.npz')['tri']+len(src['v'])])
        labels=np.r_[np.load(w/'parts.npy'),np.repeat('wand',692)]
    tri=t.tolist()
    report={}
    for name in names:
        z=np.load(w/(name+'.npz'))
        q=Counter()
        records=[]
        for i,(v,s) in enumerate(zip(z['v'],z['staff'])):
            b=BVHTree.FromPolygons(np.vstack([v,s]).tolist(),tri,all_triangles=True)
            keys=set()
            for j,k in b.overlap(b):
                if j>=k or set(tri[j])&set(tri[k]):continue
                keys.add('/'.join(sorted((labels[j],labels[k]))))
                records.append([i,j,k])
            q.update(keys)
        report[name]=dict(frames=len(z['v']),counts=q,pairs=records)
        print(l,name,dict(q),len(records),flush=True)
    (out/f'contacts{l}.json').write_text(json.dumps(report))
