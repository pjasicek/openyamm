"""Sample the subdivided relief, including undercuts, in the bind pose."""
from parts import *
from near import Tree
import rast
import sys
from scipy import sparse
from PIL import Image

def high():
    sculpt=np.load(P/'work/sculpt.npz')
    out={}
    for gear in [False,True]:
        vs=[];fs=[];keys=[]
        for k,*_ in parts:
            if (k=='Club')!=gear:continue
            v=sculpt[k+'_v']*.001
            fs.append(sculpt[k+'_f']+sum(map(len,vs)))
            vs.append(v)
            keys.append(k)
        v,f=np.vstack(vs),np.vstack(fs)
        tree=Tree(v,f)
        n=tree.vn
        # Cosine-weighted hemisphere, 36 deterministic directions in each tangent frame.
        x=unit(np.cross(n,np.eye(3)[np.abs(n).argmin(1)]))
        y=np.cross(n,x)
        o=v+n*.00048
        ao=np.zeros(len(v))
        for i in range(36):
            r=np.sqrt((i+.5)/36)
            a=i*2.39996323
            d=x*(r*np.sin(a))+y*(r*np.cos(a))+n*np.sqrt(1-r*r)
            t=tree.ray(o,d,.138)[0]
            ao+=np.nan_to_num((1-t/.138).clip(0,1))/36
        # Signed distance from the local average catches small grooves and raised threads.
        e=np.stack([f,np.roll(f,1,1)],2).reshape(-1,2)
        b=sparse.csr_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v)))
        avg=b.multiply(1/np.maximum(b.sum(1),1)).tocsr()
        rad=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
        scale=np.bincount(e[:,0],rad,minlength=len(v))/np.bincount(e[:,0],minlength=len(v)).clip(1)
        q=v
        for j in range(4):q=avg@q
        cavity=((v-q)*n).sum(1)/scale.clip(.0004)
        start=0
        for k,verts in zip(keys,vs):
            stop=start+len(verts)
            out[k]=np.c_[1-ao,cavity.clip(-.7,.7)][start:stop].astype('f4')
            print(k,len(verts),out[k].mean(0),flush=True)
            start=stop
    np.savez(P/'work/relief.npz',**out)

def samples(data):
    size=int(data['size'])
    uv=data['uv']
    p=np.c_[uv.reshape(-1,2)*size,np.zeros(uv.size//2)].astype('f4')
    tri=np.arange(len(p),dtype='i4').reshape(-1,3)
    z=np.empty(size*size,'f4')
    idx=np.empty(size*size,'i4')
    weights=np.empty((size*size,3),'f4')
    ptr=rast.ptr
    rast._l.rast(ptr(p),ptr(tri),len(tri),size,size,ptr(z),ptr(idx),ptr(weights))
    take=np.flatnonzero(idx>=0)
    return take,idx[take],weights[take]
def outer_robe(data,fi,weights,points):
    # The chords of the reduced skirt can be closer to the lining than the wool.
    # Transfer the ring and angular coordinates to the corresponding outer panel.
    ids=data['original'][data['f'][data['lab']=='Robe']]
    count=18 if np.ptp(ids)==143 else 12
    rings=np.arange(0,15,2) if count==18 else np.array([0,3,5,8,10,13])
    assert np.ptp(ids)+1==count*len(rings)
    ring,col=np.divmod(data['original'][fi]-ids.min(),count)
    row=rings[ring]
    take=(row.max(1)<=10)&(row.max(1)>row.min(1))
    row=row[take]
    col=col[take]
    col=np.where((col==0)&(col.max(1)[:,None]==count-1),count,col)
    r=(row*weights[take]).sum(1).clip(0,10)
    a=((col*weights[take]).sum(1)*(36//count))%36
    i,j=r.astype(int),a.astype(int)
    high=V[lab=='Robe'].reshape(15,36,3)*.001
    def line(k):return high[k,j]+(a-j)[:,None]*(high[k,(j+1)%36]-high[k,j])
    points[take]=line(i)+(r-i)[:,None]*(line(i+1)-line(i))
    return take

def bake(key):
    data=dict(np.load(P/f'work/frozen/{key}.npz'))
    v,f,uv=data['v'],data['f'],data['uv']
    take,idx,w=samples(data)
    mat=data['lab']
    n=rast.vnorm(v,f)
    if key=='Club':
        # The corners at the packing cuts share shading normals.
        sums=np.zeros((data['original'].max()+1,3))
        np.add.at(sums,data['original'],n)
        n=unit(sums[data['original']])
    if key.startswith('Far'):
        n0=n.copy()
        for k in np.unique(mat):
            u=np.unique(f[mat==k])
            lo=np.array([i for i,z in enumerate(parts[:-1]) if z[0]==k])[0]
            src=parts[lo]
            t=Tree(np.array(src[1])*.001,np.array(src[2]))
            nn=t.near(v[u])[4]
            keep=(nn*n[u]).sum(1)>.25
            n0[u[keep]]=unit(nn[keep])
        n=n0
    hi=np.load(P/'work/sculpt.npz')
    relief=np.load(P/'work/relief.npz')
    # Tangent vectors relative to the stored glTF UVs.
    ab=v[f[:,1:]]-v[f[:,:1]]
    delta=uv[:,1:]-uv[:,:1]
    deriv=np.linalg.pinv(delta.astype(float),rcond=1e-6)@ab
    size=int(data['size'])
    normal=np.zeros((size*size,3),'f4')
    surface=np.zeros((size*size,2),'f4')
    for l in np.unique(mat):
        k='Club' if key=='Club' else l
        t=Tree(hi[k+'_v']*.001,hi[k+'_f'])
        ao=relief[k]
        sel=np.flatnonzero(mat[idx]==l)
        for start in range(0,len(sel),65536):
            j=sel[start:start+65536]
            tr=idx[j]
            i=take[j]
            interp=lambda x:np.einsum('ij,ijk->ik',w[j],x[f[tr]])
            pt=interp(v)
            if k=='Robe' and key.startswith('Far'):
                outer_robe(data,f[tr],w[j],pt)
            N=unit(interp(n))
            T=deriv[tr,0]
            T=unit(T-N*(N*T).sum(1)[:,None])
            Y=np.cross(N,T)
            Y*=np.sign((Y*deriv[tr,1]).sum(1))[:,None]
            d,it,fp,bary,hn=t.near(pt)
            hn=unit(hn)
            ok=((hn*N).sum(1)>.38)&(d<.022)
            hn[~ok]=N[~ok]
            normal[i]=unit(np.stack([(hn*a).sum(1) for a in [T,Y,N]],1))
            surface[i]=np.einsum('ij,ijk->ik',bary,ao[t.f[it]])
        print(key,l,len(sel),flush=True)
    assert np.isfinite(normal).all()
    np.savez(P/f'work/{key}_bake.npz',n=n,surface=surface.reshape(size,size,2),normal=normal.reshape(size,size,3))
    im=np.c_[surface[:,0],.5+surface[:,1],normal[:,2]].reshape(size,size,3)
    Image.fromarray((im*255).clip(0,255).astype('uint8')).resize((512,512)).save(P/f'work/tmp/{key}_ao.jpg',quality=94)
if __name__=='__main__':
    for key in sys.argv[1:]:
        if key=='high':high()
        else:bake(key)
