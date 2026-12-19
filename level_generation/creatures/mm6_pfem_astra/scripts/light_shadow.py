"""Inset each shadow against its own receiver and every finer one, including between vertices."""
import sys
import numpy as np
from light import P,folder,Glb,attr,norm,unit
from light_views import meshdata
from light import interior
sys.path.insert(0,str(P.parent/'audit_mm678_20261111/lod_audit'))
from lod_static import signed_outside
from build_actor_lods import write_glb

path=folder/sys.argv[1]
src=path/'reduced.glb'
g=Glb(src)
def position(mi):return attr(g,g.json['meshes'][mi],'POSITION').astype(float)
buf=bytearray(g.bin)
for level in (1,2,3):
    base=position(level)
    v,first,ix=np.unique(position(level+4),axis=0,return_index=True,return_inverse=True)
    ix=ix.ravel()
    t=ix[meshdata(g,level+4)[0]]
    outside=base[first]
    # The long triangles around the calves need denser sampling than the cuff and hair.
    n=[0,4,8,14][level]
    calf=(outside[:,1]<.37)&(np.abs(outside[:,0])<.19)&(np.abs(outside[:,2])<.1)
    limit=np.where(calf & (level==3),.024,.015)
    bary=np.array([[a,b,n-a-b] for a in range(n+1) for b in range(n+1-a)])/n
    surfaces=[(position(i),meshdata(g,i)[0]) for i in range(level+1)]
    active=np.arange(len(t))
    for step in range(32):
        x=np.einsum('ij,kjl->kil',bary,v[t[active]])
        worst=0.
        moved=np.zeros(len(v),bool)
        for ref,f in surfaces:
            d=signed_outside(x.reshape(-1,3),ref,f).reshape(len(active),-1)
            high=d>.0078
            if high.any():d[high]=np.where(interior(x[high],ref,f),0,d[high])
            worst=max(worst,d.max())
            rows=np.flatnonzero(d.max(1)>.0078)
            if not len(rows):continue
            j=d[rows].argmax(1)
            # Project the offending faces inward along the local signed-distance gradient.
            hit=x[rows,j]
            gap=d[rows,j]
            rows=active[rows]
            moved[t[rows]]=True
            normal=np.stack([signed_outside(hit+eps,ref,f)-gap for eps in np.eye(3)*.00001],axis=1)
            correction=.32*(gap-.0055)[:,None]*unit(normal)
            move=np.zeros_like(v)
            np.add.at(move,t[rows],correction[:,None,:]*bary[j,:,None]*2)
            v-=move/np.maximum(np.bincount(t[rows].ravel(),minlength=len(v)),1)[:,None]
            v=outside+unit(v-outside)*np.minimum(limit,norm(v-outside))[:,None]
        print('Caster',level,step,worst,flush=True)
        if not moved.any():break
        active=np.flatnonzero(moved[t].any(1))
    accessor=g.json['accessors'][g.json['meshes'][level+4]['primitives'][0]['attributes']['POSITION']]
    start=g.json['bufferViews'][accessor['bufferView']]['byteOffset']
    p=v[ix].astype('<f4')
    buf[start:start+p.nbytes]=p.tobytes()
    accessor.update(min=p.min(0).tolist(),max=p.max(0).tolist())
write_glb(path/'shadow.glb',g.json,buf)
