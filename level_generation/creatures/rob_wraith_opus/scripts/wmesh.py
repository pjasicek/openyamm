"""wmesh.py [levels]: far levels 1-3 (work/claude/wmesh<l>.npz) and shadows 4-7 (wshadow<l>.npz) of the wraiths: the wight's far meshes without rope, waist and V as on the near model (parts.py), plus reduced new parts.
wear (per face): the looks that show it."""
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from parts import W,vdist,ss,unit
from reduce import reduce
WEAR=dict(Hair='ac',Underhair='ac',Chest='ab',ChestC='c',CollarA='a',CollarB='b',StandB='b',CollarC='c',Crown='c',Eyes='bc')
#        Chest CollarA CollarB StandB CollarC band spikes(knee) eyes
PLAN={1:dict(Chest=44,CollarA=76,CollarB=96,StandB=90,CollarC=96,band=72,spikes=18,Eyes=16),2:dict(Chest=16,CollarA=34,CollarB=44,StandB=36,CollarC=44,band=40,spikes=8,Eyes=12),3:dict(Chest=8,CollarA=16,CollarB=22,StandB=20,CollarC=22,band=32,spikes=5,Eyes=4),
 4:dict(CollarA=30,CollarB=44,StandB=36,CollarC=44,band=32,spikes=9),5:dict(CollarA=24,CollarB=36,StandB=30,CollarC=36,band=24,spikes=9),6:dict(CollarB=22,StandB=20,CollarC=22,band=20,spikes=5),7:dict(CollarB=16,StandB=14,CollarC=16,band=12,spikes=4)}
def weld(v,f):
    _,i,inv=np.unique(np.round(v*1e5),axis=0,return_index=True,return_inverse=True);g=inv.ravel()[f];ok=(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,2]!=g[:,0]);return i,g[ok]
def normals(v,f,crease):
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);fu=unit(fn);u=f.ravel();fc=np.repeat(np.arange(len(f)),3);n=np.zeros((len(u),3));c=np.cos(np.radians(crease))
    for g in np.unique(u):i=np.flatnonzero(u==g);n[i]=((fu[fc[i]]@fu[fc[i]].T)>c)@fn[fc[i]]
    return unit(n)
def crown(X,k,band,ns):
    i,f=weld(X['v'],X['f'][k]);v=X['v'][i];n,l=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),len(v))),False);sz=np.bincount(l);b=l==sz.argmax();V,F=[],[];off=0
    bf=f[b[f[:,0]]]
    if ns>9:rv,rf,_,_=reduce(v,bf,np.full(len(bf),'Crown'),band)
    else:      # a plain ring, outside and inside
        n_=band//4;p=v[b]-[0,-.040,0];a=np.arctan2(p[:,0],-p[:,1]);R=np.hypot(p[:,0],p[:,1]);o=[];
        for x in np.arange(n_)*2*np.pi/n_:
            k_=abs(np.angle(np.exp(1j*(a-x))))<.2;rr=R[k_].max()*1.02;z=v[b][k_][:,2];o+=[[np.sin(x)*rr,-np.cos(x)*rr-.040,z.min()],[np.sin(x)*rr,-np.cos(x)*rr-.040,z.max()]]
        rv=np.array(o);g=[];
        for x in range(n_):i0,i1,j0,j1=2*x,2*x+1,2*((x+1)%n_),2*((x+1)%n_)+1;g+=[(i0,j0,j1),(i0,j1,i1),(j0,i0,j1),(j1,i0,i1)]
        rf=np.array(g)
        c_=np.cross(rv[rf[0,1]]-rv[rf[0,0]],rv[rf[0,2]]-rv[rf[0,0]])
    V.append(rv);F.append(rf);off=len(rv);S=[np.flatnonzero(l==c) for c in range(n) if c!=sz.argmax()];S.sort(key=lambda a:-v[a][:,2].max()+v[a][:,2].min())
    for a in S[:ns]:
        p=v[a];p=p[np.argsort(p[:,2])];e=p[:4];t=p[-1];an=np.arctan2(*(e-e.mean(0))[:,:2].T);e=e[np.argsort(an)]
        if ns<=9:e=e.mean(0)+(e-e.mean(0))*1.25     # fewer thorns, a little wider
        if ns<=5:o=unit(e.mean(0)*[1,1,0]);e=e[np.argsort(e@o)][[0,2,3]];e=e[np.argsort(np.arctan2(*(e-e.mean(0))[:,:2].T))]
        q=np.vstack([e,t]);m=len(e);g=np.array([(x,(x+1)%m,m) for x in range(m)]);c=np.cross(q[g[:,1]]-q[g[:,0]],q[g[:,2]]-q[g[:,0]]);g=g if (c*(q[g].mean(1)-q.mean(0))).sum()>0 else g[:,::-1];V.append(q);F.append(g+off);off+=len(q)
    return np.vstack(V),np.vstack(F)
def level(l):
    q=np.load(W/f'mesh{l}.npz');X=np.load(W/'extra.npz');v,n,f,m=q['v'].astype(float).copy(),q['n'].astype(float).copy(),q['f'],q['m'].astype(str);mp=q['map'].astype('U10');keep=~np.isin(m,['Belt','Knot','Ends','Tuft','VFray'])
    az=lambda p:np.arctan2(p[:,0],-p[:,1]);wr=np.unique(f[m=='Wrap']);s=np.load(W/'near.npz')['v'][np.unique(np.load(W/'mesh0.npz')['f'][np.load(W/'mesh0.npz')['m'].astype(str)=='Skirt'])];top=s[s[:,2]>1.02];g=np.linspace(-np.pi,np.pi,73);ta=np.concatenate([az(top)+k*2*np.pi for k in(-1,0,1)]);tr=np.tile(np.hypot(top[:,0],top[:,1]),3);rs=np.array([tr[abs(ta-x)<.12].max() for x in g])
    p=v[wr];z=p[:,2];r=np.hypot(p[:,0],p[:,1]);outer=((n[wr][:,:2]*p[:,:2]).sum(1)>0)&(r>.105);t=ss(1.125,1.05,z)*(z<1.13)*outer;want=np.interp(az(p),g,rs)+.0025+.002*(l>1);nr=r+(want-r)*t;v[wr]=np.c_[p[:,:2]*(nr/np.maximum(r,1e-6))[:,None],z]
    wrap=m=='Wrap';fd=vdist(v)[f];vee=np.zeros(len(f),bool)
    if l<4:keep&=~(wrap&(fd.min(1)>.004));vee=wrap&keep&(fd.max(1)>-.006);c=v[f];mid=(c+np.roll(c,1,1))/2;vee|=wrap&keep&(vdist(mid).max(1)>-.004)|wrap&keep&(vdist(c.mean(1))>-.004)
    J,U=q['j'],q['w'];cut=q['uv'][f].copy();cut[vee]=v[f[vee]][:,:,[0,2]];mp[vee]='vee';B=dict(v=v,n=n[f],f=f[keep],m=m[keep],map=mp[keep],cut=cut[keep],j=J,w=U);B['n']=B['n'][keep]
    V,Nn,F,Mm,Mp,Cu,Jj,Ww=[v],[B['n']],[B['f']],[B['m']],[B['map']],[B['cut']],[J],[U];off=len(v);xm=X['m'].astype(str)
    for part,t in PLAN[l].items():
        if part=='spikes':continue
        for lab in dict(Chest=['Chest','ChestC'],band=['Crown']).get(part,[part]):
            k=xm==lab
            if part=='band':rv,rf=crown(X,k,t,PLAN[l]['spikes']);src=None
            else:
                i,g_=weld(X['v'],X['f'][k]);xv=X['v'][i].astype(float);u,iv=np.unique(g_,return_inverse=True);xv=xv[u];g_=iv.reshape(-1,3)
                if part=='Eyes':
                    if l==3:   # two triangles an eye
                        rv,rf=[],[]
                        for s_ in(1,-1):
                            e=xv[xv[:,0]*s_>0];c=e.mean(0);rv.append(np.array([c+[-.0175,0,0],c+[0,0,-.011],c+[.0175,0,0],c+[0,0,.011]])-[0,.002,0]);rf.append(np.array([[0,1,2],[0,2,3]])+4*len(rf))
                        rv,rf=np.vstack(rv),np.vstack(rf)
                    else:rv,rf,_,_=reduce(xv,g_,np.full(len(g_),lab),t,border=2.)
                else:rv,rf,_,_=reduce(xv,g_,np.full(len(g_),lab),t)
            from bvh import Tree
            if part=='CollarA':      # coarse cloth and a coarse collar: a little more room
                TR=Tree(v,f[keep&np.isin(m,['Wrap','LSleeve','RSleeve'])]);gap=.004+.004*min(l,3)
                for _ in range(3):
                    mid=rv[rf].mean(1);
                    for pts,own in((rv,np.arange(len(rv))[:,None]),(mid,rf)):
                        d_,_,qq,_,nq=TR.near(pts,.3);nq=unit(nq);sd=((pts-qq)*nq).sum(1);need=np.where((sd<gap)&(d_<.06),gap-sd,0);mv=np.zeros_like(rv);w_=np.zeros(len(rv))
                        for c_ in range(own.shape[1]):b_=need>w_[own[:,c_]];w_[own[b_,c_]]=need[b_];mv[own[b_,c_]]=nq[b_]*need[b_][:,None]
                        rv=rv+mv*.7
            TX=Tree(X['v'].astype(float),X['f'][k]);_,fi,_,bw,_=TX.near(rv,.2);D=np.zeros((len(rv),256));c=X['f'][k][fi]
            for a in range(3):
                for b in range(4):np.add.at(D,(np.arange(len(rv)),X['j'][c[:,a],b].astype(int)),X['w'][c[:,a],b]*bw[:,a])
            jj=np.argsort(-D,1)[:,:4];ww=np.take_along_axis(D,jj,1);V.append(rv);Nn.append(normals(rv,rf,30 if lab=='Crown' else 60).reshape(-1,3,3));F.append(rf+off);off+=len(rv);Mm.append(np.full(len(rf),lab));Mp.append(np.full(len(rf),''));Cu.append(np.zeros((len(rf),3,2)));Jj.append(jj.astype('u1'));Ww.append(ww/ww.sum(1,keepdims=True))
    v,f,m,mp,cut=np.vstack(V),np.vstack(F),np.concatenate(Mm),np.concatenate(Mp),np.concatenate(Cu);nn=np.concatenate(Nn);j,w=np.vstack(Jj),np.vstack(Ww).astype('f4');wear=np.array([WEAR.get(x,'abc') for x in m]);print('level',l,{t:int(sum(t in x for x in wear)) for t in 'abc'},{k:int((m==k).sum()) for k in WEAR if (m==k).any()})
    # corners as vertices of their own, welded again where everything agrees
    u=f.ravel();row=np.c_[u,nn.reshape(-1,3).round(4)];_,i,inv=np.unique(row,axis=0,return_index=True,return_inverse=True);np.savez(W/(f'wmesh{l}.npz' if l<4 else f'wshadow{l}.npz'),v=v[u[i]],n=nn.reshape(-1,3)[i],j=j[u[i]],w=w[u[i]],f=inv.reshape(-1,3),m=m,map=mp,cut=cut,wear=wear)
if __name__=='__main__':
    for l in map(int,sys.argv[1:] or '1234567'):level(l)
