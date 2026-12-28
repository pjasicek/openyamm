"""High-detail normals and occlusion, matched separately by closed skin."""
from layout import *
from bvh import Tree
from scipy.ndimage import distance_transform_edt
labels=tags.copy()
for side in 'RL':
    labels[np.char.startswith(tags,side+'digit')|(tags==side+'palm')]=side+'hand'
def raster(uv,size):
    tri=np.full((size,size),-1,int)
    bary=np.zeros((size,size,3),'f')
    for i,coords in enumerate(uv*size-.5):
        x,y=np.ceil(coords.min(0)).astype(int)
        X,Y=np.floor(coords.max(0)).astype(int)
        if x>X or y>Y:continue
        pos=np.mgrid[y:Y+1,x:X+1].reshape(2,-1)[::-1].T
        a,b=((pos-coords[0])@np.linalg.inv(coords[1:]-coords[0])).T
        m=(a>=0)&(b>=0)&(a+b<=1)
        ix=tuple(pos[m,::-1].T)
        tri[ix]=i
        bary[ix]=np.c_[1-a[m]-b[m],a[m],b[m]]
    rows=np.where(tri>=0)
    return rows,tri[rows],bary[rows]
def fill(arr,idx,size,gutter=True):
    dst=np.zeros((size,size,*arr.shape[1:]),arr.dtype)
    dst[idx]=arr
    if not gutter:return dst
    missing=np.ones((size,size),bool)
    missing[idx]=False
    return dst[tuple(distance_transform_edt(missing,return_distances=False,return_indices=True))]
def interp(arr,faces,bary):
    return np.einsum('va,vab->vb',bary,arr[faces])
def frame_axes(p,uv,norm):
    ax=np.linalg.solve(uv[:,1:]-uv[:,:1],p[:,1:]-p[:,:1])
    tang=unit(ax[:,0]-norm*(ax[:,0]*norm).sum(1,keepdims=True))
    bit=unit(np.cross(norm,tang))
    bit*=np.where((bit*ax[:,1]).sum(1,keepdims=True)<0,-1.,1.)
    return tang,bit
def bake(name):
    hi=np.load(W/'tmp/sculpt.npz')
    tri,uv=frozen(name)
    size=1024
    idx,face,bary=raster(uv,size)
    px=tri[face]
    pos=interp(v,px,bary)
    norm=unit(interp(n,px,bary))
    tangent,bit=frame_axes(v[px],uv[face],norm)
    out=np.zeros_like(pos)
    ao=np.zeros(len(pos))
    crease=np.zeros(len(pos))
    lab=labels[px[:,0]]
    low=Tree(v,f)
    cache=W/'tmp'/(name+'_bake.npz')
    prior=np.load(cache) if cache.exists() else None
    if prior is not None:
        assert np.array_equal(prior['idx'],idx) and np.array_equal(prior['face'],face)
        out[:]=prior['normal']
        ao[:]=prior['ao']
        crease[:]=prior['crevice']
        prior.close()
    for k in np.unique(lab):
        if prior is not None and k not in ('beard','hook'):continue
        sel=lab==k
        tree=Tree(hi[k+'_v'][:,:3],hi[k+'_f'])
        p=pos[sel];z=norm[sel]
        distance,hit,q,bc,h=tree.near(p)
        assert np.all(hit>=0)
        h=unit(h)
        # Reject the far wall of a thin section. Limit slope across smooth low-poly creases.
        dot=(z*h).sum(1)
        scale=np.clip((dot-.04)/.45,0,1)*(.46 if k in ['lid','eye','nose','pupil','face','iris'] else .81)
        if k in ('edge','Larmhole','Rarmhole','Lcuff','Rcuff','beard','burn','nape','brow'):scale*=.46
        if k=='hook':scale*=.55
        h=unit(z+(h-z)*scale[:,None])
        out[sel]=np.stack([(h*axis).sum(1) for axis in (tangent[sel],-bit[sel],z)],1)
        short=long=0
        for j in range(20):
            phi=2.399963*j
            r=np.sqrt((j+.5)/20)
            d=r*(np.cos(phi)*tangent[sel]+np.sin(phi)*bit[sel])+np.sqrt(1-r*r)*z
            d=unit(d+np.maximum(0,.12-(d*h).sum(1,keepdims=True))*h)
            dist=tree.ray(q+h*.00028,d,.026)[0]
            short+=np.nan_to_num(1-dist/.026,nan=0.)
            if j%2==0:
                dist=low.ray(p+z*.001,d,.084)[0]
                long+=np.nan_to_num(1-dist/.084,nan=0.)
        ao[sel]=np.clip(1-short/20-.58*long/10,.18,1)
        crease[sel]=short/20
        print(name,k,len(p),'high offset mm',round(float(np.percentile(distance,95)*1000),2),'AO',round(float(ao[sel].mean()),3),flush=True)
    assert np.isfinite(out).all() and (out[:,2]>0).all()
    np.savez(W/'tmp'/(name+'_bake.npz'),idx=idx,face=face,bary=bary,ao=ao,crevice=crease,normal=out)
    Image.fromarray(fill(np.rint(127.5*(1+out)).astype('uint8'),idx,size)).save(T/(name+'_normal.png'))
    Image.fromarray(fill(np.rint(255*ao).astype('uint8'),idx,size,False)).save(B/(name+'_ao.png'))
if __name__=='__main__':
    for name in order:bake(name)
