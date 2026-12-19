import json,sys
from pathlib import Path
import numpy as np
import shapely
w=Path(__file__).resolve().parents[1]/'work'
for part in [a for a in sys.argv[1:] if a!='open'] or ['body','head']:
    a=np.load(w/f'{part}_uv.npz')
    uv=a['uv']
    # Open a pinched seam at the left waist. Move only the split copies, in opposite directions.
    patch=part=='body' and 'open' in sys.argv
    if patch:
        assert not (w/'uv.blend').exists()
        u,v=uv[1049,2].copy(),uv[1050,0].copy()
        assert np.allclose(a['positions'][1049,2],a['positions'][1050,0]) and (u[0]-v[0])*2048<1
        for corner,direction in [(u,1),(v,-1)]:
            uv[(uv==corner).all(-1),0]+=direction*3/2048
    p=shapely.polygons(uv)
    i,j=shapely.STRtree(p).query(p)
    k=i<j
    overlaps=shapely.area(shapely.intersection(p[i[k]],p[j[k]]))
    d=np.linalg.det(uv[:,1:]-uv[:,:1])
    print(part,len(p),d.min(),(d<0).sum(),len(overlaps),overlaps.max(),(overlaps>1e-14).sum(),overlaps.sum())
    assert d.min()>0 and overlaps.max()<1e-14
    if patch:
        data=dict(a)
        data['uv']=uv
        np.savez(w/f'{part}_uv.npz',**data)
    report=dict(triangles=len(d),reversed=0,overlaps=0,area=float(d.sum()/2))
    (w.parent/f'review/s3/{part}_overlap.json').write_text(json.dumps(report,indent=2))
