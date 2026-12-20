"""Blender BVH narrow phase over the welded posed body and the complete read-only staff."""
from mathutils.bvhtree import BVHTree
import numpy as np
from pathlib import Path
import json,sys
W=Path(__file__).resolve().parents[1]/'work'
d=np.load(W/'tris.npz')
tri,tags=d['tri'],d['tags']
faces=tri.tolist()
sets=list(map(set,faces))
report={}
for name in ['Standing','Walking','Jog','Fidget','Hit','Death','Dead','Look']:
    frames=np.load(W/(name+'_combined.npy'),mmap_mode='r')
    records={}
    for j,p in enumerate(frames):
        b=BVHTree.FromPolygons((p*.001).tolist(),faces,all_triangles=True)
        for i,k in b.overlap(b):
            if k<=i or not sets[k].isdisjoint(sets[i]):continue
            key='/'.join(sorted((tags[i],tags[k])))
            q=records.setdefault(key,dict(frames={},sample=[]))
            q['frames'][j]=q['frames'].get(j,0)+1
            if not q['sample'] or j!=q['sample'][-1][0]:
                q['sample'].append([j,*faces[i],*faces[k],p[tri[i]].mean(0).round().astype(int).tolist()])
    print(name,len(frames),flush=True)
    for k,q in sorted(records.items()):
        g=q['frames']
        print(' ',k,len(g),min(g),max(g),max(g.values()),q['sample'][len(q['sample'])//2],flush=True)
    report[name]=dict(count=len(frames),hits=records)
(W/'contacts.json').write_text(json.dumps(report))
if 'quick' not in sys.argv:assert not any(r['hits'] for r in report.values())
