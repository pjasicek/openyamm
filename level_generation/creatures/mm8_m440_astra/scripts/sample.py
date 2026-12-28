"""Sample the frozen charts. Transfer detail from the corresponding high-poly surfaces."""
from view import *
from scipy.spatial import cKDTree
from relief import groups
from PIL import Image
import sys,json
work=P/'work'
def raster(uv,size):
    face=np.full((size,size),-1,'i')
    weights=np.zeros((size,size,3),'f')
    for i,tri in enumerate(uv*size):
        a,b,c=tri
        lo=np.floor(tri.min(0)).astype(int)
        hi=np.ceil(tri.max(0)).astype(int)
        y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
        mat=tri[1:]-a
        if abs(np.linalg.det(mat))<1e-10:continue
        u,v=((np.stack([x,y],-1)+.5-a)@np.linalg.inv(mat)).transpose(2,0,1)
        ok=(u>=0)&(v>=0)&(u+v<=1)
        weights[y[ok],x[ok]]=np.stack([1-u[ok]-v[ok],u[ok],v[ok]],1)
        face[y[ok],x[ok]]=i
    pixel=np.flatnonzero(face>=0)
    print('covered',len(pixel)/size**2,flush=True)
    assert len(pixel)>.65*size**2
    return pixel,face.ravel()[pixel],weights.reshape(-1,3)[pixel]

def sample(target):
    a=dict(np.load(work/(target+'_uv.npz')))
    size=2048 if target=='body' else 1024
    club=target=='club'
    label='Club' if club else 'M440'
    m=Model(work/'a4')
    bind=np.linalg.inv(m.ib)
    bind[:,:3,3]-=(bind[:,:3,:3]@np.array([v[1] for v in json.loads((work/'rig.json').read_text()).values()])[...,None])[...,0]
    records=[]
    for i in range(4):
        d=dict(np.load(work/(label+('_LOD'+str(i) if i else '')+'.npz')))
        v,n,f,j,w=(d[k] for k in ('v','n','f','j','w'))
        v=v*1000
        orig=v.copy()
        q=a['idx'][a['level']==i]
        if not club:
            mat=np.einsum('ij,ijkl->ikl',w,bind[j])
            v=(mat[:,:3,:3]@v[...,None])[...,0]+mat[:,:3,3]*1000
            n=unit((mat[:,:3,:3]@n[...,None])[...,0])
        f=f[q]
        records.append([v[f],orig[f],n[f],d['mat'][q],d['parts'][f[:,0]]])
    V,O,N,M,P0=map(np.concatenate,zip(*records))
    duv=a['uv'][:,1:]-a['uv'][:,:1]
    deriv=np.linalg.pinv(duv)@(V[:,1:]-V[:,:1])
    pixel,face,weights=raster(a['uv'],size)
    def blend(x):
        return np.einsum('ij,ijk->ik',weights,x.astype('f')[face])
    pos,rest,n=blend(V),blend(O),unit(blend(N))
    tangent=unit(deriv[:,0].astype('f')[face])
    tangent=unit(tangent-n*(tangent*n).sum(1)[:,None])
    sign=np.sign((np.cross(deriv[:,0],deriv[:,1])*N.mean(1)).sum(1)).astype('f')
    other=np.cross(n,tangent)*sign[face,None]
    source='Oak' if club else 'Detailed'
    hi=dict(np.load(work/(source+'_relief.npz')))
    hi['n']=unit(hi['n'])
    values=np.c_[hi['n'],hi['occ'],hi['bend']].astype('f')
    data=np.zeros((len(pos),5),'f')
    group=groups(P0)
    for name in np.unique(group):
        sel=np.flatnonzero(hi['group']==name)
        if not len(sel):continue
        ids=np.flatnonzero((group==name)[face])
        tree=cKDTree(np.c_[hi['v'][sel],hi['n'][sel]*9])
        for start in range(0,len(ids),80000):
            b=ids[start:start+80000]
            dist,k=tree.query(np.c_[pos[b],n[b]*9],k=5,workers=3)
            w=1/(3+dist**2)
            data[b]=np.einsum('ij,ijk->ik',w/w.sum(1,keepdims=True),values[sel[k]])
    local=unit(data[:,:3])
    normal=np.c_[(local*tangent).sum(1),(local*other).sum(1)]
    normal*=np.clip((local*n).sum(1)*1.4,0,.81)[:,None]
    print('transfer',target,len(face),np.percentile(data[:,3],[5,50,95]),flush=True)
    assert np.isfinite(normal).all()
    np.savez(work/(target+'_samples.npz'),pixel=pixel,face=face,xyz=pos,rest=rest,n=n,
             part=P0,mat=M,level=a['level'],normal=normal,occ=data[:,3],bend=data[:,4],size=size)
if __name__=='__main__':
    for name in sys.argv[1:]:sample(name)
