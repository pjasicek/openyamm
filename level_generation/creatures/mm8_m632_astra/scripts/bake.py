"""Sample each sculpt on its own subdivided UVs. No nearest-surface transfer across overlapping parts."""
from detail import *
from rast import _l,ptr
import read,hashlib
tmp=P/'work/tmp'
folder=P/'work/uv'
def raster(p,f,n):
    p=np.ascontiguousarray(p,'f4');f=np.ascontiguousarray(f,'i4')
    z=np.empty(n*n,'f4');i=np.empty(n*n,'i4');bc=np.empty((n*n,3),'f4')
    _l.rast(ptr(p),ptr(f),len(f),n,n,ptr(z),ptr(i),ptr(bc))
    return z,i,bc
def ao(v,f,n,size=1584,count=48):
    # Orthographic visibility on a Fibonacci sphere. Offset by less than a texel.
    v=v.astype('f4')
    center=(v.min(0)+v.max(0))/2
    v-=center
    scale=(size*.495)/np.linalg.norm(v,axis=1).max()
    hit=np.zeros(len(v));tot=hit.copy()
    for i in range(count):
        z=2*(i+.5)/count-1
        t=i*2.39996323
        d=a([np.sqrt(1-z*z)*cos(t),np.sqrt(1-z*z)*sin(t),z])
        u=a([-sin(t),cos(t),0])
        p=v@np.array([u,np.cross(d,u),-d],'f4').T*scale+size*.5
        buf,_,_=raster(p,f,size)
        loc=p[:,0].astype(int)+p[:,1].astype(int)*size
        w=np.maximum(n@d,0)
        tot+=w
        hit+=w*(buf[loc]+1.7>=p[:,2])
    return hit/tot
def bake():
    for line in (folder/'FROZEN').read_text().splitlines():
        check,file=line.split()
        assert hashlib.sha256((folder/file).read_bytes()).hexdigest()==check
    fields=[]
    parts=sculpt(fields)
    v,f,c=flatten(parts,0)
    print('detail',len(v),len(f),flush=True)
    np.savez(tmp/'detail.npz',v=v.astype('f4'),f=f.astype('i4'),
        info=a([(name,col,prop,len(surfaces[0]),len(f)) for name,col,prop,surfaces,f in parts]))
    n=vnorm(v,f)
    visibility=np.zeros(len(v))
    prop=np.repeat([p[2] for p in parts],[len(p[3][0]) for p in parts])
    for k in (0,1):
        ids=np.flatnonzero(prop==k)
        tris=f[prop[f[:,0]]==k]
        base=np.zeros(len(v),int);base[ids]=np.arange(len(ids))
        visibility[ids]=ao(v[ids],base[tris],n[ids])
        print('ao',k,np.percentile(visibility[ids],[10,50,90]),flush=True)
    curvature=normalized(v-round_edges(v,f,.5))
    cavity=(n*curvature).sum(1)*np.minimum(np.linalg.norm(v-round_edges(v,f,.5),axis=1)*4500,1)
    uv=np.zeros((len(read.F),3,2))
    qset=np.empty(len(uv),dtype='U4')
    for q in ('Body','Head','Bow'):
        data=np.load(folder/(q+'.npz'))
        uv[data['ix']]=data['uv'][:,::-1];qset[data['ix']]=q
        assert np.array_equal(read.F[data['ix']],data['f'])
    cursor=[0,len(F)];iv=0;rows={k:[] for k in set(qset)}
    for j,((name,col,k,x,t,w),(_,_,pr,surfaces,hf),data) in enumerate(zip(pieces,parts,fields)):
        i=cursor[pr];cursor[pr]+=len(t)
        q=qset[i];st=uv[i:i+len(t)]
        assert (qset[i:i+len(t)]==q).all()
        tan=np.linalg.inv(st[:,1:]-st[:,:1])@(x[t[:,1:]]-x[t[:,:1]])
        for _ in range(depth(name)):
            a0,a1,a2=st.transpose(1,0,2)
            b0,b1,b2=(st+st[:,[1,2,0]]).transpose(1,0,2)*.5
            st=np.vstack([np.stack(l,1) for l in [(a0,b0,b2),(b0,a1,b1),(b2,b1,a2),(b0,b1,b2)]])
        sl=slice(iv,iv+len(data));iv+=len(data)
        rows[q].append((j,st,tan,np.c_[data,n[sl],visibility[sl],cavity[sl]],hf,len(t)))
    for q,groups in rows.items():
        size=1024
        poly=np.vstack([g[1] for g in groups]).reshape(-1,2)
        _,ix,bc=raster(np.c_[poly*size,np.zeros(len(poly))],np.arange(len(poly)).reshape(-1,3),size)
        pixels=np.flatnonzero(ix>=0)
        order=pixels[np.argsort(ix[pixels])]
        ids=ix[order]
        out=[]
        start=0
        for j,st,tan,high,hf,nt in groups:
            a0,b0=np.searchsorted(ids,[start,start+len(hf)])
            f1=ids[a0:b0]-start;start+=len(hf)
            if not len(f1):continue
            val=np.einsum('ijk,ij->ik',high[hf[f1]],bc[order[a0:b0]])
            gn=normalized(val[:,6:9]);sn=normalized(val[:,10:13])
            tn,bn=tan[f1%nt].transpose(1,0,2)
            bit=normalized(np.cross(gn,tn))
            tang=np.cross(bit,gn)
            bit*=np.sign((bit*bn).sum(1))[:,None]
            # Bake the displacement relative to the original smooth field, with a bound on grazing slopes.
            norm=normalized(np.stack([(sn*tang).sum(1),(sn*bit).sum(1),np.maximum((sn*gn).sum(1),.47)],1))
            out.append(np.c_[np.full(len(val),j),val[:,:6],val[:,9],val[:,13:],norm].astype('f4'))
        out=np.vstack(out)
        assert np.isfinite(out).all() and len(out)==len(order)
        np.savez(tmp/(q+'Bake.npz'),field=out,pixels=order.astype('i4'),size=size)
        print(q,len(order),np.percentile(out[:,8],[5,95]),flush=True)
if __name__=='__main__':bake()
