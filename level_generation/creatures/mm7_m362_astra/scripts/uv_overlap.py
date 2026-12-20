"""Audit the packed float32 coordinates before attaching them to the rig."""
from pathlib import Path
import numpy as np,shapely,json
P=Path(__file__).resolve().parents[1]
w=P/'work'
assert not (w/'uv.blend').exists()
T=np.load(w/'surface.npz')['tri']
for part in ['body','head']:
    data=dict(np.load(w/('cut_head.npz' if part=='head' else 'base_body.npz')))
    uv=np.load(w/f'packed_{part}.npz')['uv'].astype('f').astype(float)
    assert np.isfinite(uv).all() and uv.min()>0 and uv.max()<1
    t=T[data['which']]
    islands=data['island']
    tags=data['tags']
    # Audit actual UV continuity across edges, including internal cuts in a single chart.
    pairs={}
    seams=[]
    for f,face in enumerate(t):
        for a,b in zip(face,np.roll(face,1)):
            k=tuple(sorted((a,b)))
            u=uv[f,[(face==v).argmax() for v in k]]
            if k in pairs:
                j,v=pairs.pop(k)
                if not np.array_equal(u,v):seams.append((j,f,k))
            else:pairs[k]=f,u
    p=shapely.polygons(uv)
    i,j=shapely.STRtree(p).query(p)
    k=i<j
    overlaps=shapely.area(shapely.intersection(p[i[k]],p[j[k]]))
    d=np.linalg.det(uv[:,1:]-uv[:,:1])/2
    print(part,len(p),d.min(),(d<0).sum(),overlaps.max(),(overlaps>1e-14).sum(),d.sum(),d[tags=='Face'].sum())
    if overlaps.max()>1e-14:
        b=overlaps>1e-14
        for ix in [i[k][b],j[k][b]]: print(tags[ix][:10],t[ix][:10])
    assert d.min()>0 and overlaps.max()<1e-14 and d.sum()>=.65
    report=dict(triangles=len(d),reversed=0,overlaps=0,area=float(d.sum()),uv_cuts=len(seams))
    if part=='head':
        report['face_pct']=float(100*d[tags=='Face'].sum())
        face=data['group']==1
        assert report['face_pct']>=30 and np.unique(islands[face]).size==1
        assert not any(face[i] and face[j] for i,j,k in seams)

    data['uv']=uv
    np.savez(w/f'{part}_uv.npz',**data)
    (P/f'review/{part}_overlap.json').write_text(json.dumps(report,indent=2))
