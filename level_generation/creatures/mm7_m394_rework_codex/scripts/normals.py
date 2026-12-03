"""Smooth the curved shark shell across UV seams. Keep the lip, fin edges and separate teeth sharp."""
import sys
import numpy as np
from common import REPO, P, save
sys.path.insert(0,str(REPO/'level_generation/decorations/mm8_3d/animated/scripts'))
from check_winding import components

def smooth_shell(g):
    stats={}
    for m in g.json['meshes']:
        prim=m['primitives'][0]
        attrs=prim['attributes']
        v=g.accessor(attrs['POSITION']).astype(float)
        base=g.accessor(attrs['NORMAL']).astype(float)
        faces=g.accessor(prim['indices']).astype(int).reshape(-1,3)
        _,weld=np.unique(v.round(6),axis=0,return_inverse=True)
        body=faces[max(components(faces,weld),key=len)]
        coords=v[body]
        cross=np.cross(coords[:,1]-coords[:,0],coords[:,2]-coords[:,0])
        fn=cross/np.maximum(np.linalg.norm(cross,axis=1,keepdims=True),1e-14)
        # Angle-weighted face normals at the same welded point. Opposite sides of thin fins never share a fan.
        around={}
        for k in range(3):
            a=coords[:,(k+1)%3]-coords[:,k]; b=coords[:,(k+2)%3]-coords[:,k]
            ang=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.sum(a*b,axis=1))
            for vi,normal,weight in zip(body[:,k],fn,ang):
                around.setdefault(weld[vi],[]).append((normal,weight))
        new=base.copy()
        for vi in np.unique(body):
            group=around[weld[vi]]
            avg=sum((n*wt for n,wt in group if n@base[vi]>.57),start=np.zeros(3))
            if np.linalg.norm(avg)>1e-9: new[vi]=avg/np.linalg.norm(avg)
        def flat(normals):
            return float(np.mean(np.min(np.sum(normals[body]*fn[:,None,:],axis=2),axis=1)>.999))
        stats[m['name']]=dict(shell_faces=len(body),shell_flat_before=flat(base),shell_flat_after=flat(new))
        attrs['NORMAL']=g.append_accessor(new,'VEC3')
    assert stats['M394']['shell_flat_after']<.015
    save(P/'review/after/normals.json',stats)
