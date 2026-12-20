"""Sample bind coordinates and part labels at texel centres, then extend to nearest chart edge."""
from pathlib import Path
from frozen import layout
import numpy as np
from scipy import ndimage as nd
P=Path(__file__).resolve().parents[1]
def sample(part,size):
    source=P/f'work/{part}_uv.npz'
    cache=P/f'work/s3/{part}_{size}_samples.npz'
    a=layout(part)
    mesh=P/'work/surface.npz'
    if cache.exists() and cache.stat().st_mtime>max(mesh.stat().st_mtime,source.stat().st_mtime,Path(__file__).stat().st_mtime):
        a=np.load(cache)
        return a['face'],a['xyz'],a['inside']
    uv=a['uv'].copy()
    uv[:,:,1]=1-uv[:,:,1]
    h=w=size
    uv*=[w,h]
    geo=np.load(mesh)
    pos=geo['v'][geo['tri'][a['which']]]
    face=np.full((h,w),-1,dtype='i')
    xyz=np.zeros((h,w,3),'f')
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
