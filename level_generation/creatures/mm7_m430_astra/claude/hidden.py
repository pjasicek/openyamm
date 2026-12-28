"""Faces of LOD0 that nobody can see in any clip or head turn -> work/claude/hidden0.npy (index over kept(0)). Cloth with alpha does not count as cover."""
import numpy as np,mesh
from posed import *
from bvh import Tree,vnorm
(mesh.OUT/'hidden0.npy').unlink(missing_ok=True);mesh.build(0)
base=mesh.kept(0);p=Pose(0);n=len(base[1]);order=np.argsort(base[2],kind='stable')
# mesh 0 lists the kept parts label by label, in the order of np.unique
assert (p.m[:n]==base[2][order]).all()
cand=np.flatnonzero(np.isin(p.m[:n],'Throat Ribs Tendon LWrist RWrist LInside RInside Wrap LSleeve RSleeve Skull LPalm RPalm'.split()));seen=np.zeros(len(cand),bool)
rng=np.random.default_rng(1);k=np.arange(110)+.5;ph=np.arccos(1-2*k/110);th=pi_=np.pi*(1+5**.5)*k;D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)
B=np.array([[1/3,1/3,1/3],[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]]);opaque=np.isin(p.map,['','rope','strand'])
jobs=[(c,l) for c in CLIPS for l in ([None,(-45,-25),(45,-25),(-45,25),(45,25)] if c in ('Standing','Attack','Fidget','Walking') else [None])]
for c,l in jobs:
    t,get=p.clip(c,l)
    for i in np.unique(np.linspace(0,len(t)-1,2 if c=='Dead' else 9 if l is None else 5).astype(int)):
        v=get(i);tr=Tree(v,p.f[opaque]);todo=np.flatnonzero(~seen)
        if not len(todo):break
        T=v[p.f[cand[todo]]];fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12;o=np.einsum('bk,nkj->nbj',B,T)+fn[:,None]*2e-4
        a,b=np.nonzero(fn@D.T>.03);oo=o[a].reshape(-1,3);dd=np.repeat(D[b],4,0);hit=tr.ray(oo,dd,6.)[1];free=(hit.reshape(-1,4)<0).any(1);seen[todo[np.unique(a[free])]]=True
    print(c,l,'hidden so far',int((~seen).sum()),flush=True)
h=np.zeros(n,bool);h[order[cand[~seen]]]=True
# sampled rays miss slits: a triangle that touches a visible one stays (dark slits in the corpse's throat)
key=np.unique(np.round(base[0]*1e4).astype(int),axis=0,return_inverse=True)[1].ravel()[base[1]];ps=np.isin(base[2],['Throat','Tendon','Ribs','Skull','Wrap','LSleeve','RSleeve']);vis=np.zeros(key.max()+1,bool);vis[key[ps&~h]]=True;h&=~(ps&vis[key].any(1));np.save(mesh.OUT/'hidden0.npy',h);u,c=np.unique(base[2][h],return_counts=True);print(dict(zip(u,c)));mesh.build(0)
