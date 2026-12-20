"""Audit the packed float32 coordinates before attaching them to the rig."""
from pathlib import Path
import numpy as np,shapely,json
P=Path(__file__).resolve().parents[1]
w=P/'work'
assert not (w/'uv.blend').exists()
T=np.load(w/'surface.npz')['tri']
for part in ['head']:
    data=dict(np.load(w/f'cut_{part}.npz'))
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
    if part=='head':
        face=np.isin(tags,'Face Brow Lip Lash Eye Iris Pupil'.split())
        assert len(np.unique(islands[face]))==1 and not any(face[i] and face[j] for i,j,k in seams)
    else:
        assert len(np.unique(islands[tags=='Skirt']))==1
    p=shapely.polygons(uv)
    i,j=shapely.STRtree(p).query(p)
    k=i<j
    overlaps=shapely.area(shapely.intersection(p[i[k]],p[j[k]]))
    d=np.linalg.det(uv[:,1:]-uv[:,:1])/2
    print(part,len(p),d.min(),(d<0).sum(),overlaps.max(),(overlaps>1e-14).sum(),d.sum(),d[tags=='Face'].sum())
    assert d.min()>0 and overlaps.max()<1e-14 and d.sum()>=.65
    report=dict(triangles=len(d),reversed=0,overlaps=0,area=float(d.sum()),uv_cuts=len(seams))
    if part=='head':
        report['face_pct']=float(100*d[tags=='Face'].sum())
        assert report['face_pct']>=20
    report['islands']=int(len(np.unique(islands)))
    area3=np.linalg.norm(np.cross(*(data['positions'][:,1:]-data['positions'][:,:1]).transpose(1,0,2)),axis=1)*.5
    report['texels_per_metre']={}
    for tag in ('Face','Ear','Hair','Hoop','Hand','Cord','Grommet','Skirt','Sleeve'):
        sel=tags==tag
        if sel.any():
            density=np.sqrt(d[sel].sum()/area3[sel].sum())
            report['texels_per_metre'][tag]=round(density*(1024 if part=='head' else 2048))
    density=report['texels_per_metre']
    if part=='head':
        assert min(density['Face'],density['Hoop'])>density['Hair']
    else:
        assert min(density['Hand'],density['Cord'],density['Grommet'])>density['Skirt']
    data['uv']=uv
    np.savez(w/f'{part}_uv.npz',**data)
    (P/f'review/s2c/{part}_overlap.json').write_text(json.dumps(report,indent=2))
