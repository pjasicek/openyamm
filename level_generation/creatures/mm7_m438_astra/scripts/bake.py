"""Bake normals by nearest high surface of the same part and cosine hemisphere occlusion on the full figure."""
from guides import *
from bvh import Tree
from scipy.ndimage import distance_transform_edt,gaussian_filter
from scipy.spatial import cKDTree
def lookup(uv,size):
    v=np.c_[uv.reshape(-1,2)*size,np.ones(uv.size//2)].astype('d')
    f=np.arange(len(v),dtype='i').reshape(-1,3)
    ids=np.full((size,size),-1,'i4')
    bc=np.empty((size,size,2),'f4')
    depth=np.zeros((size,size),'f4')
    raster(size,len(f),*[x.ctypes.data for x in (f,v,ids,bc,depth)],True)
    y,x=np.where(ids>=0)
    bc=bc[y,x]
    return y,x,ids[y,x],np.c_[bc,1-bc.sum(1)]
def pixels(name):
    q=np.load(W/'frozen'/(name+'.npz'))
    uv=q['uv']
    f=tri[q['fid']+(len(a_faces) if name=='Arm' else 0)]
    size=int(q['size'])
    y,x,ids,bary=lookup(uv,size)
    vert=f[ids]
    def blend(arr):return np.einsum('ij,ijk->ik',bary,arr[vert])
    p=blend(bind);N=unit(blend(normals))
    return size,y,x,p,N,blend(colors)**(1/2.2)*255,parts[vert[:,0]],uv,f,ids
a_faces=geometry(g)[1]
def gutter(size,y,x):
    mask=np.ones((size,size),bool)
    mask[y,x]=0
    return tuple(distance_transform_edt(mask,return_distances=False,return_indices=True))
def transfer(name):
    size,y,x,p,N,col,label,uv,f,ids=pixels(name)
    high=N.copy()
    for part,labels in [('pants','Seat|L trouser|R trouser'),('footL','L toes|L foot|L heel'),('footR','R toes|R foot|R heel'),
               ('skin','Torso|Skull|L arm|R arm|Thumb|Palm|Digit1|Digit2|Digit3|Digit4'),('rope','Rope')]:
        k=np.isin(label,labels.split('|'))
        if not k.any():continue
        hi=np.load(W/(part+'_high.npz'))
        tree=Tree(hi['v'],hi['f'])
        d,i,_,w,_=tree.near(p[k],.025)
        nn=unit((hi['n'][hi['f'][i]]*w[...,None]).sum(1))
        ok=(i>=0)&((nn*N[k]).sum(1)>.38)
        high[np.flatnonzero(k)[ok]]=nn[ok]
        print(part,k.sum(),'hit',round(ok.mean(),4),flush=True)
    # glTF UV v increases down, tangent-space green points up.
    delta=bind[f[:,1:]]-bind[f[:,:1]]
    T,B=(np.linalg.inv(uv[:,1:]-uv[:,:1])@delta).transpose(1,0,2)
    T=unit(T[ids]);T=unit(T-N*(T*N).sum(1,keepdims=True))
    bit=unit(np.cross(N,T))
    bit*=np.sign((bit*B[ids]).sum(1,keepdims=True))
    tangent=np.column_stack([(high*T).sum(1),(high*bit).sum(1),(high*N).sum(1)])
    # Sample in 3D so a UV boundary does not change the shading.
    tree=Tree(bind,tri[(club[tri] if name=='Arm' else ~club[tri]).all(1)])
    sel=np.arange(0,len(p),6)
    vertex=p[sel];nrm=N[sel]
    rng=np.random.default_rng(438)
    shade=np.zeros(len(sel))
    for k in range(18):
        direction=unit(nrm+unit(rng.normal(size=vertex.shape)))
        d,_,_=tree.ray(vertex+.0006*nrm,direction,.105)
        shade+=np.nan_to_num(d/.105,nan=1)**.55
    shade/=18
    order=cKDTree(vertex).query(p,k=5,workers=3)[1]
    ao=shade[order].mean(1)
    np.savez(W/(name+'_bake.npz'),normal=tangent.astype('f'),ao=ao.astype('f'))
    print(name,len(p),'mean AO',ao.mean(),flush=True)
if __name__=='__main__':
    for name in ['Head','Body','Arm']:transfer(name)
