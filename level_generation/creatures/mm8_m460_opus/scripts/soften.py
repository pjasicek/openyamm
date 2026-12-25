import numpy as np, scipy.sparse as sp, fast
from scipy.spatial import cKDTree
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def soften(V,F,W,part,J,N,n=25,r0=.09,r1=.15,under=1.,rim=.02,top=('Top',)):
    """Skin round both shoulders: (1) what lies under the vest moves with the vest above it, (2) outside, the arm's share fades towards the chest over 6 to 8 cm instead of 1, never grows."""
    ix={x:i for i,x in enumerate(N)}; base=np.char.partition(part.astype(str),'.')[:,0]; sk=base=='Skin'; ARM=np.array([any(k in x for k in ('UpperArm','Forearm','Hand','Finger')) for x in N])
    u,inv=np.unique(V.round(5),axis=0,return_inverse=True); inv=inv.ravel(); m=len(u); w=np.zeros((m,W.shape[1])); w[inv[sk]]=W[sk]; used=np.zeros(m,bool); used[inv[sk]]=True
    near=np.zeros(m); front=np.zeros(m)
    for s in 'LR':
        a=J[ix[f'B_{s}_UpperArm']]; b=J[ix[f'B_{s}_Forearm']]; d=(b-a)/np.linalg.norm(b-a); near=np.maximum(near,ss(r1,r0,np.linalg.norm(u-a-d*.03,axis=1)))
    cand=np.flatnonzero(used&(near>0)); tf=F[np.isin(base,top)[F].all(1)]; d,h=fast.nearest(u[cand],V,tf,.05); ok=(h>=0)&(d<-.0003)
    key=np.sort(np.concatenate([inv[tf][:,[0,1]],inv[tf][:,[1,2]],inv[tf][:,[2,0]]]),1); q,c=np.unique(key,axis=0,return_counts=True); rp=u[np.unique(q[c==1])]
    c_=cand[ok]; hh=h[ok]; T=V[tf[hh]]; # barycentric of the nearest place
    n_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A2=(n_*n_).sum(1); p=u[c_]; B=np.stack([np.einsum('ij,ij->i',np.cross(T[:,(i+2)%3]-T[:,(i+1)%3],p-T[:,(i+1)%3]),n_)/A2 for i in range(3)],1).clip(0,1); B/=B.sum(1)[:,None]
    tw=(W[tf[hh]]*B[...,None]).sum(1); k=under*ss(0,rim,cKDTree(rp).query(p)[0])*near[c_]
    f=inv[F[sk[F].all(1)]]; e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); L=np.linalg.norm(u[e[:,0]]-u[e[:,1]],axis=1)+1e-4; A=sp.csr_matrix((1/L,(e[:,0],e[:,1])),(m,m)); A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1e-9))@A
    w0=w.copy(); w[c_]=w[c_]*(1-k[:,None])+tw*k[:,None]; w1=w.copy(); kk=near.copy(); kk[c_]*=1-k
    for _ in range(n): w+=.5*kk[:,None]*(A@w-w)
    a0,a1=w1[:,ARM].sum(1),w[:,ARM].sum(1); a=np.minimum(a0,a1); r=w1.copy(); r[:,ARM]*=(a/np.maximum(a0,1e-9))[:,None]; t=w[:,~ARM]; ts=t.sum(1)[:,None]; r[:,~ARM]=np.where(ts>1e-6,t/np.maximum(ts,1e-9),0)*(1-a)[:,None]; r[a1>=a0]=w1[a1>=a0]
    o=W.copy(); o[sk]=r[inv[sk]]; o[o<.004]=0; o/=np.maximum(o.sum(1),1e-9)[:,None]; return o
