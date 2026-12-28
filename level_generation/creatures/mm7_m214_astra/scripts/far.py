"""Reduce complete welded pieces first. Unwrap only after every collapse."""
from pieces import *
import pymeshlab as ml
from scipy.spatial import cKDTree
import xatlas,sys
D=P/'work/lod'
D.mkdir(exist_ok=True)
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
def reduce(i,n,radius=96):
    ids,t=np.unique(T[groups_==i],return_inverse=True)
    t=t.reshape(-1,3)
    if n>=len(t):return ids[t]
    p=V[ids]*1000
    ms=ml.MeshSet()
    # Keep rings across the sharp bend as the drawing arm takes the arrow.
    guard=i==0 and 600<=n<1200
    d=np.linalg.norm(p-[-247,10,1187],axis=1)
    quality=(d<radius).astype('d')
    ms.add_mesh(ml.Mesh(p.astype('d'),t.astype('i'),v_scalar_array=quality))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=n,preservetopology=True,
        preservenormal=True,qualityweight=guard,qualitythr=.18,optimalplacement=False,autoclean=True)
    o=ms.current_mesh()
    dist,ix=cKDTree(p).query(o.vertex_matrix())
    assert dist.max()<.001
    return ids[ix[o.face_matrix()]]
def atlas(t,size):
    v,ix=np.unique(t,return_inverse=True)
    a=xatlas.Atlas()
    a.add_mesh((V[v]*1000).astype('f'),ix.reshape(-1,3).astype('u4'))
    opts=xatlas.PackOptions()
    opts.resolution=size
    opts.padding=3
    a.generate(pack_options=opts)
    vs,idx,u=a[0]
    assert np.array_equal(v[vs[idx]],t)
    uv=u[idx]
    du,dv=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
    assert np.all(np.abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])>1e-14)
    print('charts',a.chart_count,'fill',a.utilization)
    return uv
def limits(level):
    k=level-1
    keep={}
    def add(ids,a,b,c):keep.update(dict.fromkeys(ids,[a,b,c][k]))
    add([1,2,6,7,11],52,0,0)
    add([3,8],32,20,0)
    add([4,9],20,0,0)
    add(range(12,19),12,0,0)
    add([19],60,30,0)
    add([20,25],18,0,0)
    add([21,23,26,28],10,0,0)
    add([30,32],24,12,0)
    add([34,35,36,37],8,0,0)
    add([38,39],270,74,34)
    add([40],94,42,42)
    add([49,52,55,58],10,8,0)
    add([50,51,53,54,56,57,59,60],10,0,0)
    add([50,54,56],10,8,0)
    add([49,50],10,8,8)
    add([61,62,63],16,8,0)
    add([64],284,132,56)
    add([65],36,18,8)
    add([66],10,8,0)
    add([67,68,69],8,0,0)
    add([70],26,26,26)
    return keep
def make(level,shadow=False):
    if shadow:
        cap=[1200,1000,600,350][level]
        keep={38:[50,36,22,10][level],39:[50,36,22,10][level],40:[34,28,28,28][level],64:[80,66,34,34][level]}
        if level<2:keep.update({49:8,50:8,65:10})
    else:
        cap=[0,3998,1590,896][level]
        keep=limits(level)
    lst={i:reduce(i,n) for i,n in keep.items() if n}
    # Give the drawing elbow one more ring on the last colour mesh for Fidget.
    lst[0]=reduce(0,cap-sum(map(len,lst.values())),102 if level==3 and not shadow else 96)
    src=np.vstack(list(lst.values()))
    lab=np.repeat(list(lst),list(map(len,lst.values())))
    vi,f=np.unique(src,return_inverse=True)
    f=f.reshape(-1,3)
    print('shadow' if shadow else 'color',level,len(f),'held',sum((lab>=64)&(lab<=70)),'core',len(lst[0]),'hands',len(lst[38]),len(lst[39]),flush=True)
    if not shadow:
        assert len(lst[70])==26 and np.array_equal(lst[70],T[groups_==70])
    edges=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    key=edges[:,0]*len(vi)+edges[:,1]
    assert np.array_equal(np.sort(key),np.sort(edges[:,1]*len(vi)+edges[:,0])) and len(np.unique(key))==len(key)
    assert len(f)<=cap
    z=dict(v=V[vi],f=f,w=g['w'][vi],src=vi,piece=lab)
    name=('shadow' if shadow else 'lod')+str(level)
    if not shadow:
        # Keep a continuous surface across the two texture sets.
        head=np.isin(tags[src],['Head','Neck']).sum(1)>=2
        a,b,c=V[src].transpose(1,0,2)
        n=np.zeros_like(V)
        for i in src.T:np.add.at(n,i,unit(np.cross(b-a,c-a)))
        n=unit(.64*g['n'][vi]+.36*unit(n[vi]))
        uv=np.empty((*f.shape,2),'f')
        for h in [0,1]:uv[head==h]=atlas(src[head==h],max(256,2048>>level>>h))
        z.update(uv=uv,n=n,head=head)
    np.savez(D/(name+'.npz'),**z)
if __name__=='__main__':
    for i in (3,2,1):make(i)
    for i in range(4):make(i,True)
