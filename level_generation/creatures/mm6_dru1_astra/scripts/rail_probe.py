from pathlib import Path
import numpy as np,json
from mathutils.bvhtree import BVHTree
w=Path(__file__).resolve().parents[1]/'work'
s=json.loads((w/'s3a/sections.json').read_text())
d=np.load(w/'surface.npz')
v,t,g=d['v']*1000,d['tri'],d['tag']
rail=np.array(s['rails'])
body=t[np.isin(g,['Arm','Skin','Bodice','Neck','Leather edge'])]
tree=BVHTree.FromPolygons(v.tolist(),body.tolist(),all_triangles=True)
report=[]
for j,a in enumerate(rail.reshape(-1,11)):
    gaps=np.array([tree.find_nearest(v[k])[3] for k in a[:4]])
    if j%2:assert gaps.min()>=3 and gaps.max()<=6
    x,y,z=v[a[:6]],v[a[1:7]],v[a[2:8]]
    norm=lambda x:np.linalg.norm(x,axis=1)
    radii=norm(x-y)*norm(y-z)*norm(x-z)/(2*norm(np.cross(x-y,y-z)))
    assert min(radii)>=30
    report.append(dict(side=['R','L'][j//2],layer=['outer','inner'][j%2],gap_mm=gaps.tolist(),radius_mm=radii.tolist()))
(w.parent/'review/s2c/edge.json').write_text(json.dumps(report,indent=2))
