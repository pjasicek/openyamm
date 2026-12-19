"""Close the four fingers on the shaft and measure the thumb against the index and middle pads."""
import numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
work=p/'work'
out=p/'review/s3'
bound=np.load(work/'bound.npz')
t=bound['tri']
staff=len(bound['names'])+1
paths=json.loads((work/'sections.json').read_text())['paths'][:5]
digits=[np.concatenate(path[1:]) for path in paths]
ix=np.concatenate(digits)
motion={}
for name in json.loads((out/'contacts.json').read_text()):
    q=np.load(work/(name+'.npz'))
    local=(q['v'][:,ix]-q['p'][:,staff,None])@q['r'][:,staff]
    if not motion:
        v=np.zeros_like(bound['v'],dtype=float)
        v[ix]=local[0]
    motion[name]=float(np.max(abs(local-v[ix])))
assert len(motion)==9 and max(motion.values())<.001
gaps=[]
pads=[]
for j,idx in enumerate(digits):
    tree=BVHTree.FromPolygons(v.tolist(),t[np.isin(t,idx).all(1)].tolist(),all_triangles=True)
    if j==0:
        thumb=tree
        continue
    gaps.append(min(tree.find_nearest([0,0,z])[3] for z in np.arange(-50,50,.25))-12)
    if j<=2:
        assert not tree.overlap(thumb)
        pads.append(min(tree.find_nearest(v[k])[3] for k in np.concatenate(paths[0][2:])))
assert min(gaps)>=-2 and max(gaps+pads)<=1
data=dict(index_to_little_mm=gaps,thumb_to_index_middle_mm=pads,max_drift_mm=motion)
print(data)
(out/'grip.json').write_text(json.dumps(data,indent=2))
