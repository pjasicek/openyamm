from pathlib import Path
import numpy as np
import shapely
P=Path(__file__).resolve().parents[1]
for name in ['head','body','wand']:
    uv=np.load(P/f'work/{name}_uv.npz')['uv']
    polys=shapely.polygons(uv)
    union=shapely.union_all(polys)
    delta=shapely.area(polys).sum()-union.area
    print(name,len(union.geoms),delta)
    assert abs(delta)<1e-8
