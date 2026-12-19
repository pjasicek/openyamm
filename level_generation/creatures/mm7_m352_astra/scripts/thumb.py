"""Bound the gap using the distal pad and the PIP band on the actual Blender deformation."""
from pathlib import Path
import numpy as np,json
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
w=P/'work'
T=np.load(w/'surface.npz')['tri']
chains=json.loads((w/'rings.json').read_text())
results={}
for role in ('Standing','Walking','Jog','Hit','Fidget','Death'):
    poses=np.load(w/(role+'_actual.npy'),mmap_mode='r')
    if role in ('Hit','Fidget'):poses=poses[[0,-1]]
    if role=='Death':poses=poses[:1]   # No return to Standing after the fall.
    results[role]={}
    for i,hand in [(0,'left'),(5,'right')]:
        pad=np.ravel(chains[i][6:])
        band=T[np.isin(T,np.ravel(chains[i+1][2:5])).all(1)]
        assert len(band)>0
        ids,faces=np.unique(band,return_inverse=True)
        faces=faces.reshape(-1,3).tolist()
        gaps=[]
        for v in poses:
            tree=BVHTree.FromPolygons(v[ids].tolist(),faces,all_triangles=True)
            gaps.append(min(tree.find_nearest(v[k])[3] for k in pad))
        results[role][hand]=dict(samples=len(gaps),minimum_mm=min(gaps),maximum_mm=max(gaps))
        print(role,hand,min(gaps),max(gaps))
        assert 0<min(gaps)<=max(gaps)<=4
(P/'review/thumb.json').write_text(json.dumps(results,indent=2))
