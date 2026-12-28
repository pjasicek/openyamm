"""Visible triangle and barycentric coordinates, in texture or camera space."""
import ctypes as ct
from pathlib import Path
import numpy as np
import subprocess
P=Path(__file__).resolve().parents[1]
src=P/'scripts/coverage.c'
lib=P/'work/coverage.so'
if not lib.exists() or lib.stat().st_mtime<src.stat().st_mtime:
    subprocess.run(['gcc','-O3','-shared','-fPIC','-o',lib,src,'-lm'],check=True)
coverage=ct.CDLL(str(lib)).coverage
def ptr(q):return ct.c_void_p(q.ctypes.data)
def raster(x,h,cull=False,depth=False):
    x=np.ascontiguousarray(x,dtype='f4')
    assert x.shape==(len(x),3,3)
    z=np.full((h,h),1e9,'f4')
    face=np.full((h,h),-1,'i4')
    uv=None if depth else np.empty((h,h,2),'f4')
    coverage(len(x),ptr(x),h,h,ptr(z),None if depth else ptr(uv),ptr(face),int(cull))
    if depth:return z
    y,x=np.nonzero(face>=0)
    a=uv[y,x]
    return y,x,face[y,x],np.c_[a,1-a.sum(1)]
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def samples(tri,h):
    q=np.zeros((len(tri),3,3),'f4')
    q[:,:,:2]=tri*h
    return raster(q,h)
def interp(q,w):
    return np.einsum('ij,ijk->ik',w,q)
