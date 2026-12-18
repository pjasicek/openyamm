import json,sys
from pathlib import Path
import numpy as np
import shapely
w=Path(__file__).resolve().parents[1]/'work'
for part in [a for a in sys.argv[1:] if a!='open'] or ['body','head']:
    a=np.load(w/f'{part}_uv.npz')
    uv=a['uv']
    p=shapely.polygons(uv)
    i,j=shapely.STRtree(p).query(p)
    k=i<j
    overlaps=shapely.area(shapely.intersection(p[i[k]],p[j[k]]))
    d=np.linalg.det(uv[:,1:]-uv[:,:1])
    print(part,len(p),d.min(),(d<0).sum(),len(overlaps),overlaps.max(),(overlaps>1e-14).sum(),overlaps.sum())
    assert d.min()>0 and overlaps.max()<1e-14
    report=dict(triangles=len(d),reversed=0,overlaps=0,area=float(d.sum()/2))
    (w.parent/f'review/s3b/{part}_overlap.json').write_text(json.dumps(report,indent=2))
