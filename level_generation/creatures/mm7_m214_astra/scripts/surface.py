"""Map a texel to its own detailed triangle by descending the four Loop splits."""
from raster import *
from scipy.sparse import csr_matrix
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)
def subtriangle(i,b):
    for _ in range(4):
        k=np.where(b.max(1)>=.5,b.argmax(1),3)
        i=i*4+k
        # The central child is ordered ab,bc,ca.
        b=np.where(k[:,None]==3,1-2*b[:,[2,0,1]],2*b-(k[:,None]==np.arange(3)))
    assert np.abs(b.sum(1)-1).max()<2e-5
    return i,b
def prep():
    h=dict(np.load(P/'work/detailed.npz'))
    v,t=h['v'],h['f']
    a,b,c=v[t].transpose(1,0,2)
    normal=unit(np.cross(b-a,c-a))
    n=np.zeros_like(v)
    for i in t.T: np.add.at(n,i,normal)
    n=unit(n)
    idx=t.ravel()
    adj=csr_matrix(((1/np.bincount(idx)[idx]).astype('f'),(idx,t[:,[1,2,0]].ravel())),shape=(len(v),len(v)))
    ao=np.load(P/'work/ao.npy')
    # MeshLab sums visible cosine weights over 64 directions (~16 on an open surface).
    ao=np.clip(ao/np.percentile(ao,99.95),0,1)
    for _ in range(4):ao=.48*ao+.52*(adj@ao)
    # Multiscale concavity of the high mesh, normalised for the local edge length.
    lap=adj@v-v
    size=np.zeros(len(v),'f')
    for i,j in zip(t.T,np.roll(t.T,1,axis=0)):np.add.at(size,i,np.linalg.norm(v[i]-v[j],axis=1))
    cv=-(lap*n).sum(1)*np.bincount(idx)/np.maximum(size,1e-9)
    for _ in range(2):cv=adj@cv
    return t,np.c_[v*1000,n,ao,cv].astype('f')
def sample(which,N,surface):
    high,data=surface
    q=dict(np.load(P/f'work/geo_{which}.npz'))
    uv=q['uv']
    ids=np.full((N,N),-1,'i')
    coord=np.empty((N,N,3),'f')
    for i,r,c,b in tri_raster((uv*[1,-1]+[0,1])*N,N,N,0):
        ids[r,c]=i
        coord[r,c]=b
    mask=ids>=0
    j=ids[mask]
    bar=coord[mask]
    src=q['tri'][j]
    result=np.empty((len(j),8),'f')
    for k in range(0,len(j),250000):
        z=slice(k,k+250000)
        i,b=subtriangle(src[z],bar[z].astype('d'))
        result[z]=np.einsum('ij,ijk->ik',b,data[high[i]])
    return mask,src,result
def frames(q):
    tri=q['v'][q['f']]
    a,b=np.linalg.solve(q['uv'][:,1:]-q['uv'][:,:1],tri[:,1:]-tri[:,:1]).transpose(1,0,2)
    n=q['n']
    t=unit(a[:,None]-n*(a[:,None]*n).sum(2,keepdims=True))
    c=np.cross(n,t)
    sign=np.sign((c*b[:,None]).sum(2,keepdims=True))
    return np.stack((t,sign*c,n),axis=2)
def relief(which,mask,high):
    q=dict(np.load(P/f'work/geo_{which}.npz'))
    N=mask.shape[0]
    tang=frames(q)
    out=np.zeros((N,N,3),'f')
    for i,r,c,b in tri_raster((q['uv']*[1,-1]+[0,1])*N,N,N,0):
        out[r,c]=unit(np.einsum('ij,jkl,il->ik',b,tang[i],high[r,c]))
    return out
