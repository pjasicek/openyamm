from pathlib import Path
import numpy as np,json
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
w=P/'work'
result={}
for level in range(1,4):
    a=np.load(w/f'cuts{level}.npz')
    groups={k:a[k].tolist() for k in ('cape','feet','skirt')}
    result[level]={}
    for clip in 'Standing Walking Jog Attack Cast Hit Death Dead Fidget'.split():
        hits={}
        for i,v in enumerate(np.load(w/(clip+'.npz'))['v']):
            points=v.tolist()
            g={k:BVHTree.FromPolygons(points,t,all_triangles=True) for k,t in groups.items()}
            for other in ['feet','skirt']:
                pairs=g['cape'].overlap(g[other])
                if pairs:
                    hits.setdefault(other,[]).append([i,len(pairs),*pairs[0]])
        result[level][clip]=hits
        print(level,clip,[(k,len(v),v[0],max(v,key=lambda x:x[1])) for k,v in hits.items()],flush=True)
(P/'review/s6/through.json').write_text(json.dumps(result,indent=1))
