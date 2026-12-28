"""Death: the front cloth falls as a chain of eleven stiff rows with weight, body, floor and shield under it,
and the fur of the hips lies down on body and floor (joints B_Pelt1..10)."""
from geo import *
from scipy.spatial.transform import Rotation as Ro
G=np.array([0,0,-9.81])
def rigid(x,o):
    """best rotation and place of every row: x (n,k,3) from the offsets o (n,k,3)"""
    c=x.mean(1); oc=o.mean(1); H=np.einsum('nki,nkj->nij',o-oc[:,None],x-c[:,None])
    U,_,Vt=np.linalg.svd(H); d=np.sign(np.linalg.det(np.einsum('nji,nkj->nik',Vt,U)))
    D=np.tile(np.eye(3),(len(x),1,1)); D[:,2,2]=d
    R=np.einsum('nji,njk,nlk->nil',Vt,D,U); return R,c-np.einsum('nij,nj->ni',R,oc)
def cloth(t,R,p,ids,off,body,faces,extra,start,margin=.0085,sub=10,its=14):
    """R,p: joints of all frames, changed in place for ids from the frame at 'start' on. off (n,k,3): the cloth's middle layer in joint space."""
    n,k=off.shape[:2]; k0=int(np.searchsorted(t,start)); dt=(t[1]-t[0])/sub
    at=lambda i: p[i,ids][:,None]+np.einsum('nij,nkj->nki',R[i,ids],off)
    x=at(k0); v=(x-at(k0-1))/(t[1]-t[0]); rest=lambda a,b: np.linalg.norm(a-b,axis=-1)
    r0=p[0,ids][:,None]+np.einsum('nij,nkj->nki',R[0,ids],off)                         # lengths of the hanging cloth
    links=[(1,0),(1,2),(1,-2)]
    L=[rest(r0[s:,max(0,-d):k-max(0,d)],r0[:n-s,max(0,d):k-max(0,-d)]) for s,d in links]; L2=rest(r0[2:],r0[:-2])
    for i in range(k0,len(t)-1+30):
        a,b=min(i,len(t)-1),min(i+1,len(t)-1); xa,xb=at(a)[:1],at(b)[:1]
        for h in range(sub):
            u=(h+1)/sub; B=body[a]*(1-u)+body[b]*u; tree=Tree(np.vstack([B,extra[a]*(1-u)+extra[b]*u]),faces); vb=(np.vstack([body[b],extra[b]])-np.vstack([body[a],extra[a]]))/(t[1]-t[0])
            old=x.copy(); x=x+v*dt+G*dt*dt; x[0]=(xa*(1-u)+xb*u)[0]; touch=np.zeros((n,k),bool); vs=np.zeros((n,k,3))
            for it in range(its):
                for (s,d),l in zip(links,L):
                    A=x[s:,max(0,-d):k-max(0,d)]; C=x[:n-s,max(0,d):k-max(0,-d)]; e=A-C; m=np.linalg.norm(e,axis=-1); g=(e/m[...,None])*((m-l)*.5)[...,None]*(.9 if d==0 else .45)
                    w=np.ones((n-1,1,1)); w[0]=0
                    A-=g*(2-w); C+=g*w
                e=x[2:]-x[:-2]; m=np.linalg.norm(e,axis=-1); g=(e/m[...,None])*(np.minimum(m-.80*L2,0)*.25)[...,None]; x[2:]-=g; x[1:-2]+=g[1:]
                q=np.concatenate([x,.5*(x[1:]+x[:-1])]); dd,f_,qq,ww,nn=tree.near(q.reshape(-1,3),1.); sd=((q.reshape(-1,3)-qq)*nn).sum(1)
                near=np.where(sd<0,-dd,dd); near=np.where((near<0)&(dd>.09),1.,near)
                push=np.where(near<margin,margin-near,0)[:,None]*nn; zz=q.reshape(-1,3)[:,2]+push[:,2]; push[:,2]+=np.maximum(margin*.7-zz,0); push=push.reshape(q.shape)
                hit=(near<margin+.002).reshape(q.shape[:2]); touch|=hit[:n]|(x[...,2]<margin*.7+.002)
                vs=np.where(hit[:n,:,None],(vb[tree.f[f_]]*ww[...,None]).sum(1).reshape(q.shape)[:n],0)
                pm=push[n:]; x+=push[:n]; x[1:]+=.5*pm; x[:-1]+=.5*pm
                Q,c=rigid(x,off); y=c[:,None]+np.einsum('nij,nkj->nki',Q,off); y[0]=(xa*(1-u)+xb*u)[0]; x=y
            v=(x-old)/dt; v*=.985; v=np.where(touch[...,None],vs+(v-vs)*.72,v); sp=np.linalg.norm(v,axis=-1,keepdims=True); v*=np.minimum(1,5/np.maximum(sp,1e-9))
        if i+1<len(t):
            Q,c=rigid(x,off); R[i+1,ids[1:]]=Q[1:]; p[i+1,ids[1:]]=c[1:]
    # what still slides after the last frame is brought in over the last tenth of a second
    Q,c=rigid(x,off); m=6
    for i in range(len(t)-m,len(t)):
        w=ss(0,1,(i-(len(t)-m)+1)/m); p[i,ids[1:]]+=w*(c[1:]-p[i,ids[1:]])
        R[i,ids[1:]]=(Ro.from_rotvec(w*(Ro.from_matrix(Q[1:])*Ro.from_matrix(R[i,ids[1:]]).inv()).as_rotvec())*Ro.from_matrix(R[i,ids[1:]])).as_matrix()
    dd,_,qq,_,nn=tree.near(x.reshape(-1,3),1.); print('cloth at rest: above body or floor mm',np.round(np.minimum(dd.reshape(n,k),x[...,2]).min(1)*1e3).astype(int).tolist(),'last speed mm/s',int(np.linalg.norm(v,axis=-1).max()*1e3))
def fur(R,p,ids,W,V0,B0,F_,tree,want):
    """Turns of the fur joints with which strands lie on body and floor. W: weights of the fur points on all joints; want: distance from the skin per point."""
    n=len(ids); has=W[:,ids].sum(1)>.05; wv=W[has]; v0=V0[has]; tgt=want[has]
    base=np.einsum('vj,jab,vjb->va',wv,R,v0[:,None]-B0[None])+wv@p
    lev=np.einsum('jab,vjb->vja',R[ids],v0[:,None]-B0[None,ids]); wi=wv[:,ids]; th=np.zeros((n,3))
    def pos(th): Q=Ro.from_rotvec(th).as_matrix(); return base+(wi[...,None]*(np.einsum('jab,vjb->vja',Q,lev)-lev)).sum(1)
    def res(th):
        x=pos(th); d,_,q,_,nn=tree.near(x,1.); s=np.where(((x-q)*nn).sum(1)<0,-d,d); s=np.where((s<0)&(d>.09),d,s); e=s-tgt
        return np.concatenate([np.where(e<0,2.5*e,np.minimum(e,.07)),3*np.minimum(x[:,2]-.004,0),.022*th.ravel()]),s,x
    e,s,x=res(th); print('fur: above the skin mm before',np.round(np.percentile(s,[2,25,50,75,95])*1e3).astype(int),'floor',int(x[:,2].min()*1e3)); mu=1e-3
    for it in range(45):
        J=np.stack([(res(th+d.reshape(n,3))[0]-e)/2e-3 for d in np.eye(3*n)*2e-3],1); g=np.linalg.solve(J.T@J+mu*np.eye(3*n),-J.T@e).reshape(n,3); g*=min(1,.25/max(np.linalg.norm(g,axis=1).max(),1e-9)); q=np.clip(th+g,-1.5,1.5); eq=res(q)[0]
        if (eq**2).sum()<(e**2).sum(): th,e=q,eq; mu=max(mu*.5,1e-6)
        else: mu*=5
        if mu>10: break
    e,s,x=res(th); print('fur: above the skin mm after ',np.round(np.percentile(s,[2,25,50,75,95])*1e3).astype(int),'floor',int(x[:,2].min()*1e3),'turns deg',np.degrees(np.linalg.norm(th,axis=1)).astype(int).tolist()); return th
