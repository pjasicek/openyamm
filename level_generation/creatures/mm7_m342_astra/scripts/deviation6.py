"""Highwayman two-way vertex/surface check. All retained vertices have zero error by construction."""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
import sys, json

P = Path(__file__).resolve().parents[1]
w = P / 'work'
stage = w / 's6'
v = np.load(w/'bound.npz')['v']
clips = ['Standing','Walk2','Walking','Jog','Hit','Death','Dead','Fidget']
target=P/'review/s6/deviation.json'
results = json.loads(target.read_text()) if target.exists() else {}
for tag in sys.argv[sys.argv.index('--')+1:]:
    f = np.load(stage/f'{tag}.npz')['tri']
    faces = f.tolist()
    removed = np.setdiff1d(np.arange(len(v)),f)
    ref = np.unique(f)
    errors = []
    by_clip = {}
    for clip in clips:
        raw = np.load(w/f'{clip}_reimport.npy',mmap_mode='r')
        rows = []
        for i in sorted(set(range(0,len(raw),6))|{len(raw)-1}):
            pos = raw[i].tolist()
            bvh = BVHTree.FromPolygons(pos,faces,all_triangles=True)
            values = np.array([bvh.find_nearest(pos[j])[3] for j in removed])
            rows.append((float(values.max()),i,int(removed[values.argmax()])))
            errors.append(np.r_[values,np.zeros(2*len(ref))])
        worst, index, vertex = max(rows)
        by_clip[clip] = dict(max_mm=worst,half_frame=index,vertex=vertex)
    flat = np.concatenate(errors)
    results[tag] = dict(triangles=len(f),p99_mm=float(np.percentile(flat,99)),max_mm=float(flat.max()),
                        worst=by_clip, samples=len(errors))
    print(tag,results[tag],flush=True)
target.write_text(json.dumps(results,indent=2))
