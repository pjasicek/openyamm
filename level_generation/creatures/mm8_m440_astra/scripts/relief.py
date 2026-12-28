"""Sample the high mesh locally. Rays for adjacent layers stay in their own part."""
from pathlib import Path
import numpy as np
from math import sqrt,sin,cos
import sys
sys.path.insert(0,str(Path(__file__).parent))
from leather import normals
P=Path(__file__).resolve().parents[1]
def groups(part):
    s=np.repeat('skin',len(part)).astype('<U12')
    for key,start in {
        'hide':('Bicep','Shin','Tuft'),'mail':('Mail','Scale','Edge'),'wrap':('Wrap','Cord'),
        'metal':('Greave','Cuff','Gouge','Rolled'),'horn':('Horn','Tusk'),'steel':('Helmet','Rim','Crest'),
        'eyes':('Eye','Iris','Pupil','Mouth','Nostril'),'vest':('Harness','Stitch','Spurs','Sockets'),
        'belt':('Belt','Rivets','Buckle'),'rag':('Apron','Seam'),'club':('Club','Grain','Knot'),
        'iron':('Spike','Band','Cap')}.items():
        s[np.char.startswith(part,start[0])]=key
        for word in start[1:]:s[np.char.startswith(part,word)]=key
    return s
if __name__=='__main__':
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    for name in ['Detailed','Oak']:
        a=dict(np.load(P/f'work/{name}.npz'))
        v,f=a['v'],a['f']
        n=normals(v,f)
        offsets=np.zeros_like(n)
        count=np.zeros(len(v))
        for i in range(3):
            idx=f[:,i]
            diff=v[f[:,(i+1)%3]]-v[idx]
            np.add.at(offsets,idx,diff/np.maximum(np.linalg.norm(diff,axis=1,keepdims=True),.001))
            np.add.at(count,idx,1)
        bend=(offsets*n).sum(1)/np.maximum(1,count)
        occ=np.zeros(len(n))
        group=groups(a['parts'])
        for key in np.unique(group):
            ids=np.where(group==key)[0]
            use=f[(group[f]==key).all(1)]
            if not len(use):continue
            tree=BVHTree.FromPolygons(v.tolist(),use.tolist(),all_triangles=True)
            steps=24 if key=='skin' else 12
            vec=[]
            for j in range(steps):
                z=sqrt((j+.5)/steps)
                w=sqrt(1-z*z)
                vec.append((w*cos(j*2.39996),w*sin(j*2.39996),z))
            for i in ids:
                axis=Vector(n[i])
                if axis.length<.9:continue
                origin=Vector(v[i])+axis*.6
                x=axis.orthogonal().normalized()
                y=axis.cross(x)
                for u,w,z in vec:
                    hit=tree.ray_cast(origin,x*u+y*w+axis*z,68)[3]
                    if hit is not None:occ[i]+=(1-hit/68)/steps
            print(name,key,len(ids),occ[ids].mean(),flush=True)
        assert np.isfinite(occ).all() and occ.max()>.25
        np.savez(P/f'work/{name}_relief.npz',v=v,n=n,group=group,occ=occ,bend=bend,part=a['parts'])
