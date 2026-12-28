"""far.py: colour, material, region mask, alpha (and normals for LOD1) of the far levels, taken from the finished maps of the near model -> work/claude/maps/far<l>_*.png. One atlas per level: 1024, 512, 256.
A texel looks for the near model's texels of the same part near it that face the same way; alpha comes from the cut maps, as on the near model."""
import sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from paint import *
from gutter_fill import pad,coverage
SIZE={1:1024,2:512,3:256};SRC={1:2048,2:1024,3:512};NB={1:6,2:8,3:8}
FACE=('Skull','Ear','Socket','Nose','Mouth')
LIKE={'Skull':FACE,'LDigit':('LDigit','LNail'),'RDigit':('RDigit','RNail')}
def basis(q,fa,nor):
    t3=q['v'][q['f']];u3=q['uv'];e1,e2=t3[:,1]-t3[:,0],t3[:,2]-t3[:,0];d1,d2=u3[:,1]-u3[:,0],u3[:,2]-u3[:,0];dt=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];dt=np.where(abs(dt)<1e-14,1e-14,dt);Tu=unit((e1*d2[:,1:]-e2*d1[:,1:])/dt[:,None]);Bv=unit((e2*d1[:,:1]-e1*d2[:,:1])/dt[:,None])
    n=nor.astype(float);tu=Tu[fa];tu=unit(tu-n*(tu*n).sum(1)[:,None]);bv=Bv[fa];return tu,unit(bv-n*(bv*n).sum(1)[:,None]),n
def rast(q,N):
    uv=q['uv']*[N,-N]+[0,N];fa=np.full((N,N),-1,'i4');ba=np.zeros((N,N,3))
    for i,t in enumerate(uv):
        x0,y0=np.maximum(np.floor(t.min(0)-.5).astype(int),0);x1,y1=np.minimum(np.ceil(t.max(0)-.5).astype(int)+1,N);x,y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));a,b,c=t;d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9 or not x.size:continue
        px,py=x+.5,y+.5;w1=((px-a[0])*(c[1]-a[1])-(py-a[1])*(c[0]-a[0]))/d;w2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))/d;k=(w1>=-1e-4)&(w2>=-1e-4)&(w1+w2<=1.0001);fa[y[k],x[k]]=i;ba[y[k],x[k]]=np.c_[1-w1[k]-w2[k],w1[k],w2[k]]
    o=fa>=0;at=lambda a:np.einsum('nk,nkj->nj',ba[o],a[fa[o]]);return fa,o,at(q['v'][q['f']]),unit(at(q['n'])),at(q['cut'])
def source(S):
    P_,Nr,C,O,Mk,L,X=[],[],[],[],[],[],[]
    for w in ('Head','Body'):
        r,q=raster(w),geo(w);st=N//S;im=lambda k,s=S:np.asarray(Image.open(W/f'maps/{w.lower()}_{k}.png').resize((s,s),Image.BOX),'f4')/255
        fa=r['face'][st//2::st,st//2::st];o=(fa>=0)&(r['alpha'][st//2::st,st//2::st]>.5);f=fa[o];n=r['nor'][st//2::st,st//2::st][o];nb=im('normal')[o]*2-1;tu,bv,nn=basis(q,f,n);P_.append(r['pos'][st//2::st,st//2::st][o]);Nr.append(n);X.append(unit(tu*nb[:,:1]+bv*nb[:,1:2]+nn*nb[:,2:3]))
        C.append(im('basecolor')[o][:,:3]);O.append(im('orm')[o][:,:3]);Mk.append(im('mask')[o].reshape(o.sum(),-1)[:,0] if w=='Body' else np.zeros(o.sum()));L.append(q['m'][f])
    return [np.concatenate(x) for x in (P_,Nr,C,O,Mk,L,X)]
def level(l):
    S=SIZE[l];K=S*2;q=dict(np.load(W/f'geo_far{l}.npz'));q['m']=q['m'].astype(str);q['map']=q['map'].astype(str);fa,o,pos,nor,cut=rast(q,K);lab=q['m'][fa[o]];p,n,c,r,k,sl,x=source(SRC[l]);A={'c':np.zeros((o.sum(),3)),'r':np.zeros((o.sum(),3)),'k':np.zeros((o.sum(),1)),'x':np.zeros((o.sum(),3))};wn=.012*l
    for m in np.unique(lab):
        t=lab==m;s=np.isin(sl,LIKE.get(m,(m,)));assert s.sum()>20,m;d,i=cKDTree(np.c_[p[s],n[s]*wn]).query(np.c_[pos[t],nor[t]*wn],k=NB[l],workers=6);w=1/(d+.0012*l)**2;w/=w.sum(1,keepdims=True)
        for a,b in (('c',c),('r',r),('k',k[:,None]),('x',x)):A[a][t]=(b[s][i]*w[...,None]).sum(1)
    al=cut_at(q['map'][fa[o]],cut)[0];tu,bv,nn=basis(q,fa[o],nor);y=unit(A['x']);nb=unit(np.stack([(y*tu).sum(1),(y*bv).sum(1),np.maximum((y*nn).sum(1),.2)],1));cov=coverage(q['uv']*[1,-1]+[0,1],S,S)
    from scipy import ndimage
    ix=tuple(ndimage.distance_transform_edt(~o,return_distances=False,return_indices=True))
    def put(a,name,size=S):
        g=np.zeros((K,K,a.shape[1]),'f4');g[o]=a;g=g[ix];g=np.stack([np.asarray(Image.fromarray(g[...,j]).resize((S,S),Image.BOX)) for j in range(g.shape[2])],-1);g=pad((np.clip(g,0,1)*255+.5).astype('u1'),cov);h=[Image.fromarray(g[...,j]).resize((size,size),Image.BOX) for j in range(g.shape[2])];Image.merge({3:'RGB',4:'RGBA'}[len(h)],h).save(W/f'maps/far{l}_{name}.png')
    put(np.c_[A['c'],al],'basecolor');put(A['r'],'orm',S//2);put(np.c_[A['k'],A['k']*0,A['k']*0],'mask',S//2 if l==1 else S)
    if l==1:put(nb*.5+.5,'normal')
    print('far',l,S,'covered',round(float(o.mean()),3),'mean colour',(A['c'].mean(0)*255).round())
if __name__=='__main__':
    for l in map(int,sys.argv[1:] or '123'):level(l)
