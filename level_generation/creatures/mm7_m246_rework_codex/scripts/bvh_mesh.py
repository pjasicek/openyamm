import numpy as np
from mathutils.bvhtree import BVHTree
def subset(face,mask):
    return face[mask[face].all(1)]
def overlap(pts,faces,other,faces2):
    if not len(faces) or not len(faces2):return ()
    # Restrict the large body's triangle AABBs to the small feature's swept box before constructing either tree.
    a=pts[faces];b=other[faces2];lo=b.min((0,1));hi=b.max((0,1))
    take=((a.min(1)<=hi)&(a.max(1)>=lo)).all(1)
    if not take.any():return ()
    ia,inv=np.unique(faces[take],return_inverse=True)
    t1=BVHTree.FromPolygons(pts[ia].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
    ib,inv=np.unique(faces2,return_inverse=True)
    t2=BVHTree.FromPolygons(other[ib].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
    return t1.overlap(t2)
def add(rec,key,t,n):
    if n==0:return
    q=rec.setdefault(key,dict(samples=0,peak_pairs=0,first_s=t))
    q['samples']+=1;q['last_s']=t
    if n>q['peak_pairs']:q.update(peak_pairs=n,peak_s=t)
