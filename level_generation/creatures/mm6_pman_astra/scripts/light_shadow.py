"""Pull broad LOD3 shadow faces inside LOD2 at the arm and thigh, including between vertices."""
import sys
import numpy as np
from light import P,folder,Glb,attr,norm,unit
from light_views import meshdata
sys.path.insert(0,str(P.parent/'audit_mm678_20261111/lod_audit'))
from lod_static import signed_outside
from build_actor_lods import write_glb

path=folder/sys.argv[1]
src=path/'reduced.glb'
g=Glb(src)
def position(mi):return attr(g,g.json['meshes'][mi],'POSITION').astype(float)
base=position(3)
v,first,ix=np.unique(position(7),axis=0,return_index=True,return_inverse=True)
ix=ix.ravel()
t=ix[meshdata(g,7)[0]]
outside=base[first]
bary=np.array([[a,b,8-a-b] for a in range(9) for b in range(9-a)])/8
surfaces=[(position(i),meshdata(g,i)[0]) for i in [0,2]]
for step in range(5):
    x=np.einsum('ij,kjl->kil',bary,v[t])
    worst=0.
    for ref,f in surfaces:
        d=signed_outside(x.reshape(-1,3),ref,f).reshape(len(t),-1)
        worst=max(worst,d.max())
        rows=np.flatnonzero(d.max(1)>.0085)
        if not len(rows):continue
        j=d[rows].argmax(1)
        # Project the offending faces inward along the local signed-distance gradient.
        hit=x[rows,j]
        gap=d[rows,j]
        normal=np.stack([signed_outside(hit+eps,ref,f)-gap for eps in np.eye(3)*.00001],axis=1)
        correction=(gap-.0065)[:,None]*unit(normal)
        move=np.zeros_like(v)
        np.add.at(move,t[rows],correction[:,None,:])
        v-=move/np.maximum(np.bincount(t[rows].ravel(),minlength=len(v)),1)[:,None]
        v=outside+unit(v-outside)*np.minimum(.015,norm(v-outside))[:,None]
    print('Caster',step,worst,flush=True)
    if worst<.0085:break
accessor=g.json['accessors'][g.json['meshes'][7]['primitives'][0]['attributes']['POSITION']]
start=g.json['bufferViews'][accessor['bufferView']]['byteOffset']
p=v[ix].astype('<f4')
buf=bytearray(g.bin)
buf[start:start+p.nbytes]=p.tobytes()
accessor.update(min=p.min(0).tolist(),max=p.max(0).tolist())
write_glb(path/'shadow.glb',g.json,buf)
