"""Which triangles of the body can never be seen: rays from every triangle, in every second frame of every clip, against body, blade and shield."""
import sys
from stage import *
from geo import Tree
src=Path(sys.argv[1]) if len(sys.argv)>1 else P/'export'
s=Stage(src/'mm6_natf.glb',{})
n=len(s.f); hid=np.ones(n,bool); g=np.arange(96); z=1-2*(g+.5)/96; a=g*2.39996323
D0=np.c_[np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z]
B=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4.]]); B/=B.sum(1)[:,None]
CL=['Standing','Fidget','Walk2','Jog','Sprint','Attack','Hit','Cast','Death','Dead']
for c in CL:
    s.load(c)
    for i in range(0,len(s.t),2 if c in ('Standing','Fidget') else 1):
        D=D0@Rotation.from_euler('zyx',[i*.7,i*1.9,i*.3]).as_matrix()          # other directions in every frame
        v=np.asarray(s.pose(i),float); t=Tree(v,s.f); q=np.flatnonzero(hid)
        w=v[s.f[q]]; nn=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]
        o=np.einsum('bk,nkd->nbd',B,w)+nn[:,None]*4e-4
        ok=np.einsum('nd,kd->nk',nn,D)>.06
        I,K=np.nonzero(ok); J=np.repeat(np.arange(4),len(I)); I=np.tile(I,4); K=np.tile(K,4)
        d=t.ray(o[I,J],D[K])[0]; free=~np.isfinite(d)|(d>5)
        hid[q[np.unique(I[free])]]=False
    print(c,'still hidden',int(hid.sum()),flush=True)
lab=s.labels[s.f[:,0]]
print({k:(int((hid&(lab==k)).sum()),int((lab==k).sum())) for k in np.unique(lab)})
# Skin keeps a margin of one ring of triangles; feathers, fur and cloth lose the hidden underside only.
rig=dict(np.load(P/'work/rig.npz',allow_pickle=True)); assert len(rig['f'])==n
A=lambda v,f: np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)
order=np.argsort(rig['part'][rig['f'][:,0]],kind='stable'); assert np.allclose(np.sort(A(rig['v'],rig['f'])),np.sort(A(np.asarray(s.v,float)[:,:3],s.f)/A(np.asarray(s.v,float)[:,:3],s.f).sum()*A(rig['v'],rig['f']).sum()),atol=2e-7)
np.savez(P/'work/hidden.npz',hid=hid,lab=lab)
