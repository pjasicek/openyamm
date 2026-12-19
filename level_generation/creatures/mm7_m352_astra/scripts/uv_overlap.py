"""Audit the packed float32 coordinates before attaching them to the rig."""
from pathlib import Path
import numpy as np,shapely,json
P=Path(__file__).resolve().parents[1]
w=P/'work'
assert not (w/'uv.blend').exists()
T=np.load(w/'surface.npz')['tri']
for part in ['body','head']:
    data=dict(np.load(w/f'cut_{part}.npz'))
    uv=np.load(w/f'packed_{part}.npz')['uv'].astype('f').astype(float)
    assert np.isfinite(uv).all() and uv.min()>0 and uv.max()<1
    t=T[data['which']]
    if part=='body':
        # The inside corner of the buckle unfolds onto the edge of its own rim.
        # Pull the free UV corner inward along the lip so the cuts have clearance.
        face,=np.where(np.isin(t,[3335,3341,3336]).all(1))[0]
        k=(t[face]==3341).argmax()
        uv[face,k]=(.90*uv[face,k]+.10*uv[face,(t[face]==3336).argmax()]).astype('f')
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
        face=np.isin(tags,'Face Brow Lip Beard Lash Limbus Eye Iris Pupil'.split())
        outer=(data['group']==4)
        counts=np.bincount(islands[outer])
        back=islands==counts.argmax()
        assert back.sum()>=1500 and len(np.unique(islands[face]))==1
        assert not any(face[i] and face[j] or back[i] and back[j] for i,j,k in seams)
    else:
        for label in ('Tunic','Skirt','Sleeve','Trousers','Cuff'):
            assert len(np.unique(islands[tags==label]))==2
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
        assert report['face_pct']>=35
    data['uv']=uv
    np.savez(w/f'{part}_uv.npz',**data)
    (P/f'review/{part}_overlap.json').write_text(json.dumps(report,indent=2))
