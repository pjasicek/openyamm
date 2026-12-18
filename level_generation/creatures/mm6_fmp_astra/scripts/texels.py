"""Sample bind coordinates and part labels at texel centres, then extend to nearest chart edge."""
from pathlib import Path
import numpy as np

P=Path(__file__).resolve().parents[1]
def sample(part,size):
    from scipy import ndimage as nd
    source=P/f'work/{part}_uv.npz'
    cache=P/f'work/{part}_{size}_samples.npz'
    if cache.exists() and cache.stat().st_mtime>source.stat().st_mtime:
        a=np.load(cache)
        return a['face'],a['xyz'],a['inside']
    a=np.load(source)
    uv=a['uv'].copy()
    uv[:,:,1]=1-uv[:,:,1]
    uv*=size
    pos=a['positions']*1000
    face=np.full((size,size),-1,dtype='i')
    xyz=np.zeros((size,size,3),'f')
    for i,tri in enumerate(uv):
        (x0,y0),(x1,y1)=np.array([np.floor(tri.min(0)),np.ceil(tri.max(0))],int)
        y,x=np.mgrid[y0:y1,x0:x1]
        ab=(np.stack([x,y],-1)+.5-tri[0])@np.linalg.inv(tri[1:]-tri[0])
        ok=(ab>=0).all(-1)&(ab.sum(-1)<=1)
        y,x=y[ok],x[ok]
        xyz[y,x]=pos[i,0]+ab[ok]@(pos[i,1:]-pos[i,0])
        face[y,x]=i
    inside=face>=0
    iy,ix=nd.distance_transform_edt(~inside,return_distances=False,return_indices=True)
    face=face[iy,ix]
    xyz=xyz[iy,ix]
    assert inside.mean()>.62 and face.min()>=0 and np.isfinite(xyz).all()
    np.savez(cache,face=face,xyz=xyz,inside=inside)
    return face,xyz,inside

tier=['Sash','Sash edge','Bow','Bow loop','Tails','Tail edge','Apron','Apron back','Apron edge','Band','Crown']
def regions(a):return a['tags']
def boundary(a,left,right):
    from scipy.spatial import cKDTree
    labels=regions(a)
    tri=a['positions']*1000
    def edges(tags):
        v=tri[np.isin(labels,tags.split() if isinstance(tags,str) else tags)]
        return {tuple(sorted((tuple(p),tuple(q)))) for t in v for p,q in zip(t,t[[1,2,0]])}
    line=np.array(sorted(edges(left)&edges(right)))
    points=[np.linspace(p,q,int(np.linalg.norm(p-q)*3)+2) for p,q in line]
    return cKDTree(np.concatenate(points))

def neck_distance(xyz):
    import json
    from scipy.spatial import cKDTree
    ring=json.loads((P/'work/sections.json').read_text())['neck'][1]
    p=np.load(P/'work/bound.npz')['v'][ring]*1000
    points=np.linspace(p,np.roll(p,1,axis=0),160).reshape(-1,3)
    return cKDTree(points).query(xyz,distance_upper_bound=14)[0]
