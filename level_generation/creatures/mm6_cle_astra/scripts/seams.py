"""Separate five pinches in the PartUV arm charts using spare space at the packed scale."""
import numpy as np,shapely
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
assert not (w/'uv.blend').exists()
a=dict(np.load(w/'body_packed.npz'))
uv=a['uv']*2048
# Sleeve turns at the upper arm, cuff return, web, opposite sleeve and wrist binding.
cuts=[[4814,4815,4839],[5050],[5074,5075],[5840],[6370],[6680]]
for ids in cuts:
    row=uv[ids]
    assert len(set(a['tags'][ids]))==1
    shape=shapely.union_all(shapely.polygons(row))
    margin=shape.buffer(4.5)
    keep=np.ones(len(uv),bool)
    keep[ids]=False
    tree=shapely.STRtree(shapely.polygons(uv[keep]))
    from shapely.affinity import translate
    x,y,r,b=margin.bounds
    # Prefer the nearest open rectangle. Moving every corner by the same amount preserves stretch.
    top,left=np.mgrid[0:2048-(b-y):6,0:2048-(r-x):6].reshape(2,-1)
    for k in np.argsort((top-y)**2+(left-x)**2):
        shift=left[k]-x,top[k]-y
        if not len(tree.query(translate(margin,*shift),predicate='intersects')):
            uv[ids]+=shift
            print(ids,shift)
            break
    else: raise ValueError(ids)
a['uv']=(uv/2048).astype('f').astype(float)
np.savez(w/'body_uv.npz',**a)
