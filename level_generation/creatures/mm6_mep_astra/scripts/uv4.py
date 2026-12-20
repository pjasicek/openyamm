"""Exact per-primitive UV coverage, including sliver intersections that raster tests miss."""
import numpy as np,shapely,json,sys
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work/s4'
for name in sys.argv[1:]:
    results={}
    for file in sorted((w/name).glob('mesh?.npz')):
        a=np.load(file)
        for part in [0,1]:
            uv=a['uv'][a['tri'][a['parts']==part]]
            p=shapely.polygons(uv)
            i,j=shapely.STRtree(p).query(p)
            k=i<j
            overlap=shapely.area(shapely.intersection(p[i[k]],p[j[k]]))
            d=np.linalg.det(uv[:,1:]-uv[:,:1])
            assert uv.min()>=0 and uv.max()<=1
            r=dict(area=float(abs(d).sum()/2),mirrored=int((d<0).sum()),degenerate=int((abs(d)<1e-14).sum()),
                   overlaps=int((overlap>1e-14).sum()),overlap_area=float(overlap.sum()),
                   margin=float(min(uv.min(),1-uv.max())))
            print(name,file.stem,part,*(round(v,8) for v in r.values()))
            results[file.stem+'_'+str(part)]=r
    (w/name/'uv.json').write_text(json.dumps(results,indent=2))
    assert not any(r['degenerate'] or r['overlaps'] for r in results.values())
