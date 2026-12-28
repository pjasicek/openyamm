"""Upper robe (Wrap, sleeves): Astra's net subdivided, shaped so that it hangs, big folds in the shape itself. Everything in metres, bind pose.
drape.py -> work/claude/drape_mid.npz (dense, big folds only; the bake mesh adds the fine ones) and drape{0..3}.npz (game nets, seam to the cuffs kept)."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'scripts')]
import numpy as np
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from bvh import Tree,vnorm
from reduce import reduce
P=Path(__file__).resolve().parents[1];O=P/'work/claude';A=np.array;pi=np.pi
def ss(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def dense2(p,n):p=A(p,float);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(k,p)(np.linspace(0,k[-1],n))
def fold(u,z,pts,A_,w,ends=(.2,.2),sharp=.75,grow=.5):
    """heavy fold along a curve in the cloth's own plane: round crest, narrow deep valley below it, both ends run out"""
    p=dense2(pts,120);best=np.full(len(u),9.);k=np.zeros(len(u),int)
    for a in range(0,len(u),20000):q=np.c_[u,z][a:a+20000,None]-p[None];r=np.hypot(q[...,0],q[...,1]);k[a:a+20000]=r.argmin(1);best[a:a+20000]=r.min(1)
    t=np.gradient(p,axis=0);side=np.sign(t[k,0]*(z-p[k,1])-t[k,1]*(u-p[k,0]))*np.where(p[-1,0]>p[0,0],1,-1);s=k/(len(p)-1);W_=.75+grow*np.sin(pi*s);x=best*side/(w*W_);fade=ss(0,ends[0],s)*ss(1,1-ends[1],s)
    return A_*fade*(np.exp(-x**2)-sharp*np.exp(-((x+1.25)/.55)**2))
def graph(v,f):e=np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0);g=coo_matrix((np.ones(len(e)),e.T),shape=(len(v),)*2).tocsr();g=g+g.T;return e,g,np.asarray(g.sum(1)).ravel()[:,None]
def split(v,w,f,m,*x):
    a,b,c=f.T;e,rev=np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0,return_inverse=True);i,j,k=np.split(rev.ravel()+len(v),3);up=lambda q:np.vstack((q,q[e].mean(1)))
    return (up(v),up(w),np.vstack([np.c_[a,i,k],np.c_[b,j,i],np.c_[c,k,j],np.c_[i,j,k]]),np.tile(m,4))+tuple(up(q) for q in x)
def smooth(v,f,n,lam=.5,mu=-.53,k=None):
    _,g,d=graph(v,f);k=1 if k is None else k[:,None]
    for i in range(n):
        for l in (lam,mu):v=v+k*l*(g@v/d-v)
    return v
HEM_IN=.095
def slim(v,am=.17):
    """back of robe, rope and skirt between knee and shoulder blades closer to the body (side view was 10-14 % wider than the sprite)"""
    v=np.array(v,float);v[:,1]-=am*np.clip(v[:,1],0,None)*ss(.42,.66,v[:,2])*ss(1.36,1.20,v[:,2]);h=1-HEM_IN*ss(.09,.0,v[:,2]);v[:,0]*=np.where(v[:,0]<0,1-1.9*(1-h),h);v[:,1]=np.where(v[:,1]>0,v[:,1]*h,v[:,1]);return v   # the hem on the floor 40 mm narrower on each side and behind
def tags(v,f,m):
    """per vertex: 'wrap' amount, sleeve side, inner side of collar and hem"""
    vm=np.empty(len(v),'U12');vm[f]=m[:,None];return vm
def shape(v,f,m,far):
    """hang: sleeves lose the balloon behind the elbow and hang below the forearm, trunk narrower above the rope and softer, shoulders slope on into the sleeve"""
    v=v.copy();vm=tags(v,f,m);x,y,z=v.T;wrap=v[vm=='Wrap'];near=cKDTree(wrap)
    for s,g in (('L',1),('R',-1)):
        k=np.flatnonzero(vm==s+'Sleeve');p=v[k]*[g,1,1];fade=ss(.0,.07,near.query(v[k])[0]);cf=ss(0,.045,far[k])[:,None]
        X,Y,Z=p.T;up=ss(1.10,1.27,Z)*ss(-.10,-.02,Y);X0=X.copy()
        # upper arm: fuller to the outside and to the front, not to the back; the elbow hangs instead of swelling
        o=X-.171;X=X+fade*(np.where(o>0,.17,.16)*o*ss(1.42,1.30,Z)*ss(-.150,-.09,Y)+.006*ss(1.35,1.2,Z)*ss(-.13,-.06,Y))
        b=np.clip(Y-.012,0,None);lowb=ss(1.32,1.16,Z);Y=Y-fade*b*(.10+.34*lowb)
        f_=np.clip(-(Y+.02),0,.08);Y=Y-fade*.22*f_*ss(1.12,1.2,Z)*ss(1.40,1.30,Z)
        # the underside of the elbow drops: cloth hangs from the forearm
        dr=ss(1.09,.98,Z)*ss(.12,.02,Y)*ss(-.135,-.08,Y);Z=Z-fade*.040*dr
        v[k]=v[k]*(1-cf)+np.stack([X*g,Y,Z],1)*cf
    k=np.flatnonzero(vm=='Wrap');x,y,z=v[k].T;a=np.arctan2(x,-y);r=1-.055*np.exp(-((z-1.115)/.045)**2)-.02*np.exp(-((z-1.2)/.05)**2);v[k,0]=x*r;v[k,1]=y*(1-.5*(1-r))
    return v
SHOULDER=([1.33,1.385,1.42,1.475,1.52,1.56],[0,.09,.15,.21,.12,0])
def broad(v,f,m):
    vm=tags(v,f,m);k=np.isin(vm,['Wrap','LSleeve','RSleeve']);v=v.copy();x=v[k];v[k,0]=x[:,0]*(1+np.interp(x[:,2],*SHOULDER)*(.5+.5*ss(.05,.12,abs(x[:,0]))));return v
BACKZ=([-180,-135,-90,-60,60,90,135,180],[1.457,1.468,1.464,1.462,1.462,1.464,1.468,1.457]);TIP=(.007,1.345,1.22)   # neckline behind (per angle round the neck), tip of the V (x, z) and rise of its two edges
def neckz(x,y):
    """height of the neckline above the place (x, y): two straight edges that cross in a V in front, level behind"""
    b=np.interp(np.degrees(np.arctan2(x,-(y+.035))),*BACKZ)+2.5*np.clip(np.hypot(x,y+.035)-.108,0,None);d=abs(x-TIP[0]);z=TIP[1]+TIP[2]*(np.sqrt(d*d+.006**2)-.006)+6*np.clip(y+.055,0,None);h=np.clip(.5+.5*(b-z)/.018,0,1);return b+(z-b)*h-.018*h*(1-h)
def cut(v,f,m,w,on):
    """clip the wrap along the neckline and drop everything behind the cut: the old collar with its rolled edge and its inner side"""
    v=v.copy();s=np.where(on,v[:,2]-neckz(v[:,0],v[:,1]),-1.)
    for _ in range(3):k=np.abs(s)<.0011;v[k,2]-=s[k];s=np.where(on,v[:,2]-neckz(v[:,0],v[:,1]),-1.)   # no slivers
    s[np.abs(s)<1e-4]=0;S=s[f];out=(S>=0).all(1);mix=(S>0).any(1)&(S<0).any(1);keep=~out&~mix;F=[f[keep]];M=[m[keep]];new={};nv=[];nw=[]
    def at(a,b):
        if s[a]==0:return a
        if s[b]==0:return b
        q=(min(a,b),max(a,b))
        if q not in new:t=s[q[0]]/(s[q[0]]-s[q[1]]);p=v[q[0]]*(1-t)+v[q[1]]*t;new[q]=len(v)+len(nv);nv.append(p);nw.append(w[q[0]]*(1-t)+w[q[1]]*t)
        return new[q]
    for t,l in zip(f[mix],m[mix]):
        poly=[]
        for i in range(3):
            a,b=t[i],t[(i+1)%3]
            if s[a]<=0:poly.append(a)
            if s[a]*s[b]<0:poly.append(at(a,b))
        for i in range(1,len(poly)-1):F.append(np.array([[poly[0],poly[i],poly[i+1]]]));M.append(np.array([l]))
    v=np.vstack([v]+[np.array(nv)]);w=np.vstack([w]+[np.array(nw)]);f=np.vstack(F);m=np.concatenate(M)
    from scipy.sparse.csgraph import connected_components
    e=np.vstack([f[:,[0,1]],f[:,[1,2]]]);_,l=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(v),)*2),directed=False);big=np.bincount(l[f[:,0]]).argmax();k=l[f[:,0]]==big;return v,f[k],m[k],w
def rim(v,f,m):
    """the neckline as one ordered ring of vertices: the longest open border of the whole cloth above the chest. (Asking for the height of the cut lost the ring as soon as the cloth was laid on the skin.)"""
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);k,i,c=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True);b=e[c[i.ravel()]==1];b=b[(v[b,2]>1.31).all(1)];nx={}
    for p,q in b.tolist():nx.setdefault(p,[]).append(q)
    best=[];length=0
    while nx:
        a=next(iter(nx));r=[a]
        while r[-1] in nx:
            o=nx[r[-1]];q=o.pop()
            if not o:del nx[r[-1]]
            if q in r:                      # a pinched vertex closes a small loop of its own: keep the larger part
                h=r.index(q);loop=r[h:];l=np.linalg.norm(v[loop]-v[np.roll(loop,-1)],axis=1).sum()
                if l>length:best,length=loop,l
                r=r[:h+1]
            else:r.append(q)
    a=np.unwrap(np.arctan2(v[best,0],-(v[best,1]+.035)));turn=abs(a[-1]-a[0]);assert turn>5,('the neckline does not run round the neck',turn,len(best));return np.array(best)
def outward(v):
    """one smooth direction field over the upper trunk (normals of an ellipsoid): forward at the chest, up on the shoulders"""
    n=(v-A([0,-.010,1.27]))/A([.215,.105,.215])**2;return n/np.linalg.norm(n,axis=1)[:,None]
def hug(v,f,m,w):
    """the edge lies on neck and chest, and moves with that skin. The cloth is moved along `outward` only: going to the nearest point of the skin bunched the edge, folded the cloth over beside it and closed the V"""
    q=np.load(O/'skin0.npz');T=Tree(q['v'],q['f']);r=rim(v,f,m);wr=np.unique(f[m=='Wrap']);v=v.copy();n=outward(v);_,g,dg=graph(v,f)
    def over(x,d):   # height over the skin along the direction, nan where there is none
        t,i,_=T.ray(x+d*.16,-d,.40);return np.where(i>=0,np.nan_to_num(t)-.16,np.nan)
    h=over(v[r],n[r]);k=np.isfinite(h)&(np.abs(h)<.11);s_=np.arange(len(r));h=np.interp(s_,np.r_[s_[k]-len(r),s_[k],s_[k]+len(r)],np.r_[h[k],h[k],h[k]]);mv=.0048-h
    from scipy.ndimage import gaussian_filter1d,median_filter
    mv=gaussian_filter1d(median_filter(mv,9,mode='wrap'),3.,mode='wrap');near=cKDTree(v[r]);dd,i=near.query(v[wr],24);c=np.exp(-((dd-dd[:,:1])/.012)**2);c/=c.sum(1,keepdims=True);v[wr]+=n[wr]*((c*mv[i]).sum(1)*ss(.115,.0,dd[:,0]))[:,None]
    fade=np.zeros(len(v));fade[wr]=ss(.085,.040,dd[:,0]);inr=np.zeros(len(v),bool);inr[r]=True
    for it in range(4):
        for _ in range(10):x=.5*(g@v/dg-v);v=v+n*((x*n).sum(1)*fade*~inr)[:,None]   # calm the relief, never the outline
        k=np.zeros(len(v));k[wr]=ss(.045,.015,dd[:,0]);k[inr]=0
        for _ in range(4):v=v+.5*k[:,None]*(g@v/dg-v)     # slivers of the cut beside the edge
        h=over(v[wr],n[wr]);want=np.where(inr[wr],.0048,.0050);low=np.isfinite(h)&(h<want)&(h>-.09)&(dd[:,0]<.10)
        v[wr[low]]+=n[wr[low]]*(want-h)[low][:,None]
    dd=cKDTree(v[r]).query(v[wr])[0];k=wr[dd<.10];di,i=cKDTree(q['v']).query(v[k],4);g_=1/(di+.004)**2;sw=np.einsum('vk,vkj->vj',g_/g_.sum(1,keepdims=True),q['w'][i]);t=ss(.10,.03,dd[dd<.10])[:,None];w[k]=w[k]*(1-t)+sw*t;print('neckline moved mm',(mv*1000).min().round(1),(mv*1000).max().round(1),'rays that met skin',int(np.isfinite(over(v[r],n[r])).sum()),'of',len(r));return v,w
def band(v,f,m,w,deep=(.004,.030,.055),n=None):
    """edge of the cloth 4 mm thick and its inner side, so that one never looks behind the collar into nothing"""
    r=rim(v,f,m);n=(vnorm(v,f) if n is None else n)[r];c=v[r];t=np.roll(c,-1,0)-np.roll(c,1,0);t/=np.linalg.norm(t,axis=1)[:,None];d=np.cross(n,t);d/=np.linalg.norm(d,axis=1)[:,None];a_=np.vstack([f[:,[0,1,2]],f[:,[1,2,0]],f[:,[2,0,1]]]);opp={(int(p),int(q)):int(o_) for p,q,o_ in a_};r2=np.roll(r,-1);o_=np.array([opp.get((int(p),int(q)),opp.get((int(q),int(p)),-1)) for p,q in zip(r,r2)]);assert (o_>=0).all()
    sg=((v[o_]-.5*(c+v[r2]))*d).sum(1);print('band: edges whose own triangle disagrees',int(min((sg<0).sum(),(sg>0).sum())),'of',len(r));sgn=np.sign(np.sign(sg).sum());d=d*sgn    # d runs from the edge into the cloth: one sign for the whole ring, from the triangles at the edge. The nearest cloth points lay across the V on the coarse mesh
    T=Tree(v,f[m=='Wrap']);L=[c-n*.0040-d*.0004]
    for q in deep[1:]:x=c+d*q-n*.004;_,_,p,_,nn=T.near(x,.05);nn=nn/np.linalg.norm(nn,axis=1)[:,None];L.append(p-nn*.0085)   # the coarse cloth sags between its corners: at 5 mm the inner side came through it
    # behind the cloth as it really is: samples of the band that stand in front of it push their corners in
    G_=np.array([(x,y,12-x-y) for x in range(13) for y in range(13-x)],float)/12;nr=len(r);nx=(np.arange(nr)+1)%nr
    for it in range(12):
        far=0
        for i in range(1,len(L)):
            up=np.arange(nr);S=np.zeros((nr,3));C_=np.zeros(nr)
            for tri in (((0,up),(1,up),(1,nx)),((0,up),(1,nx),(0,nx))):     # the triangles as they are built below
                K=np.stack([L[i-1+a_][b_] for a_,b_ in tri],1);x=np.einsum('gk,nkj->ngj',G_,K);w_=outward(x.reshape(-1,3));t0,i0,_=T.ray(x.reshape(-1,3)+w_*.04,-w_,.07);h=np.where(np.asarray(i0)>=0,.04-np.asarray(t0),9.).reshape(nr,-1);h=np.where(h>-.03,h,9.)
                if i==1:h=np.where(G_[None,:,0]>.8,9.,h)
                lack=np.clip(.0012-h,0,None);far=max(far,float(lack.max()));W3=w_.reshape(nr,-1,3)
                for c_,(a_,b_) in enumerate(tri):
                    if a_==0:continue
                    z_=lack*G_[None,:,c_];g_=z_.argmax(1);np.add.at(S,b_,W3[up,g_]*lack[up,g_][:,None]);np.add.at(C_,b_,lack[up,g_]>0)
            L[i]-=1.1*S/np.maximum(C_,1)[:,None]
        if not far:break
    print('band pushed behind the cloth in',it,'rounds, last short by mm',round(far*1000,2))
    k=len(r);o=len(v);V=np.vstack([v]+L);W_=np.vstack([w]+[w[r]]*len(L));F=[f];a=np.arange(k);b=(a+1)%k;ids=[r]+[o+k*i+a for i in range(len(L))]
    for p,q in zip(ids[:-1],ids[1:]):F.append(np.vstack([np.c_[p[a],q[a],q[b]],np.c_[p[a],q[b],p[b]]]))
    g=np.vstack(F[1:]);x=V[g];nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);first=g[:k*2];s=((nn[:2*k]*np.tile(-d,(2,1))).sum(1)).sum()
    if s<0:g=g[:,::-1]
    return V,np.vstack([f,g]),np.r_[m,np.full(len(g),'Wrap')],W_,np.stack([c,d,n])
def is_band(v,f):
    """faces of the collar's inner side in a mesh that holds the near cloth in its bind pose"""
    return cKDTree(np.load(O/'drape0.npz')['band']).query(v[f].mean(1))[0]<2e-5
def inner(v,n,vm):return (vm=='Wrap')&(v[:,2]>1.24)&((n*(v-[0,-.035,0])*[1,1,0]).sum(1)<-.002)
RIM=None
import os;SUF=os.environ.get('SUF','');SEAM=eval(os.environ.get('SEAM','(.12,400,.030)'))   # m of sleeve over which the weights change, rounds, m that move with the cuff
ARM=eval(os.environ.get('ARM','(.11,500)'))   # m round the armhole over which the weights change, rounds
def big(v,f,vm,n):
    """metres along the normal"""
    x,y,z=v.T;d=np.zeros(len(v));wrap=vm=='Wrap';inn=inner(v,n,vm);out=wrap&~inn;R=.172
    a=np.arctan2(x,-y);uf=R*a;ub=R*np.arctan2(x,y);k=np.flatnonzero(out|(np.char.endswith(vm,'Sleeve')&(z>1.20)));sl=np.where(wrap[k],1,ss(1.20,1.32,z[k]));g=np.zeros(len(k))
    # V folds hung from the shoulders: few, unequal, off the middle
    for zc,cx,us,zs,am,wd,l,r in ((1.288,.010,.128,1.448,.0085,.014,1.,.8),(1.234,-.007,.158,1.425,.0110,.018,.8,1.),(1.172,.012,.180,1.380,.0115,.020,1.,.75),(1.112,-.010,.190,1.300,.0080,.018,.75,1.)):
        ts=np.linspace(-1,1,15);p=[(cx+us*t,zc+(zs-zc)*((t*t+.012)**.62-.012**.62)) for t in ts];g+=fold(uf[k],z[k],p,am,wd,(.16,.16),.6,.35)*np.where(uf[k]<cx,l,r)*(.25+.75*ss(.0,.10,abs(uf[k]-cx)))*ss(.34,.27,abs(uf[k]))
    # swags over the back, the upper one from shoulder to shoulder
    for zc,le,am,wd,sag in ((1.392,.020,.0125,.021,.062),(1.300,-.030,.0135,.024,.055),(1.205,.024,.0100,.022,.040)):p=[(.22*t,zc+sag*abs(t)**1.9+le*t) for t in (-1,-.7,-.35,0,.35,.7,1)];g+=fold(ub[k],z[k],p,am,wd,(.22,.22))*ss(.30,.22,abs(ub[k]))
    # cloth pulled out over the rope: uneven pouch
    A2=a[k];pouch=(.55+.30*np.sin(3*A2+.7)+.25*np.sin(5*A2+2.1)+.18*np.sin(8*A2+.4));g+=.0125*pouch*np.exp(-((z[k]-1.086-.010*np.sin(2*A2+1))/.021)**2)*wrap[k]-.0045*np.exp(-((z[k]-1.050)/.012)**2)*wrap[k]
    g+=fold(uf[k],z[k],[(.007,1.345),(.030,1.300),(.058,1.235),(.084,1.160)],.0050,.012,(.05,.45),1.)*wrap[k]    # his right side of the robe lies over the left one
    lies=1-.8*np.exp(-(x[k]/np.interp(z[k],[1.30,1.40,1.48],[.045,.085,.10]))**4)*ss(1.27,1.33,z[k])*ss(.0,.04,y[k]);g*=lies    # the hair presses the cloth flat
    d[k]+=g*sl
    # hemmed edge of the neckline, one soft fold behind it, uneven round the neck
    if RIM is not None:   # the edge stays flat; a broad lapel falls from it and ends in a shallow fold
        q=np.flatnonzero(out);de=cKDTree(RIM).query(v[q])[0];aa=a[q];w2=.048+.010*np.sin(2*aa+.4);d[q]*=ss(.012,.045,de);d[q]+=(1+.2*np.sin(3*aa+.8))*ss(.0,.02,de)*(.0036*np.exp(-((de-w2)/.018)**2)-.0040*np.exp(-((de-w2-.030)/.011)**2))
    for sd,s in (('L',1),('R',-1)):
        k=np.flatnonzero(vm==sd+'Sleeve');X,Y,Z=s*x[k]-.171,y[k],z[k];phi=np.arctan2(X,-Y);bent=ss(.02,-.05,Y)*ss(1.24,1.14,Z);g=np.zeros(len(k));cu=v[vm==sd+'Cuff'];seam=ss(.004,.040,cKDTree(cu).query(v[k])[0]) if len(cu) else 1
        L=((1.275,.35,.0085,.022,.050),(1.165,-.10,.0115,.023,.052),(1.105,2.75,.0150,.019,.050),(1.045,2.35,.0150,.018,.045)) if s>0 else ((1.255,-.10,.0090,.023,.054),(1.150,.40,.0110,.022,.048),(1.120,2.35,.0150,.019,.050),(1.055,2.80,.0150,.018,.045))
        # long folds that hang from the shoulder across the arm to the elbow
        for u0,z1,u1,z2,am,wd in (((-.105,1.375,.030,1.150,.0125,.021),(-.02,1.395,.125,1.195,.0115,.020),(.120,1.36,.215,1.20,.0105,.022),(.175,1.385,.235,1.03,.0150,.019),(.262,1.36,.300,1.02,.0165,.020),(-.215,1.33,-.170,1.05,.0140,.018)) if s>0 else ((-.085,1.385,.055,1.165,.0120,.022),(.030,1.39,.150,1.17,.0120,.020),(-.175,1.385,-.235,1.03,.0150,.019),(.262,1.36,.300,1.02,.0165,.020),(.215,1.33,.170,1.05,.0140,.018))):
            p=[(u0+(u1-u0)*t+.012*np.sin(pi*t),z1+(z2-z1)*t-.018*np.sin(pi*t)) for t in np.linspace(0,1,6)];w_=((.085*phi-u0-.0+pi*.085*.6)%(2*pi*.085))-pi*.085*.6+u0;g+=fold(w_,Z,p,am,wd,(.25,.30))*(1-bent)
        for z0,c,am,wd,sag in L:   # crescents that slid down the arm
            p=[(.085*(c+t),z0+sag*(1-np.cos(t*1.15))) for t in np.linspace(-1.75,1.75,9)];w_=((.085*phi-.085*c+pi*.085)%(2*pi*.085))-pi*.085+.085*c;g+=fold(w_,Z,p,am,wd,(.28,.28))*(1-bent)
        th=np.arctan2(1.125-Z,-(Y-.055));rad=np.hypot(Y-.055,Z-1.125)   # drapes from the elbow to the mouth
        for t0,w0,am,b1,b2 in ((.12,.10,.0110,1,.5),(.52,.12,.0140,.6,1),(.95,.13,.0130,1,.7),(1.38,.13,.0100,.6,1)):u=(th-t0+.10*s*(rad-.12))/w0;g+=am*ss(.05,.14,rad)*(np.exp(-u**2)-.7*np.exp(-((u+1.25)/.55)**2))*bent*np.where(X>0,b1,b2)
        d[k]+=g*seam
    return d
def load(level=0):
    import mesh
    v,f,m,w=mesh.kept_(level);k=np.isin(m,'Wrap LSleeve RSleeve LCuff RCuff LInside RInside'.split());f,m=f[k],m[k];u,first,inv=np.unique(np.round(v,5),axis=0,return_index=True,return_inverse=True);f=inv.ravel()[f];k=np.unique(f);r=np.zeros(len(u),int);r[k]=np.arange(len(k));v=u[k];f=r[f];return mesh.hang(v,np.unique(f[~np.isin(m,['Wrap'])])),f,m,w[first][k]
def collar(v,w,f,m,far,cuff,org):
    """collar down to the sprite's height, cut along the V, laid on the skin"""
    global RIM
    vm=tags(v,f,m);on=(vm=='Wrap')&(v[:,2]>1.28);wr=np.flatnonzero(vm=='Wrap');x,y,z=v[wr].T;v[wr,2]-=.018*ss(1.33,1.47,z)
    # the cloth must stand above the whole line of the cut, else a bridge to the old inner side stays and the border doubles back
    for _ in range(3):
        x,y,z=v[wr].T;a=np.degrees(np.arctan2(x,-(y+.035)));o=z-neckz(x,y);c=np.arange(-180,180,4.);top=A([o[(np.abs((a-i+180)%360-180)<5)&(z>1.30)].max() for i in c]);need=np.clip(.022-top,0,None);need=np.array([max(np.roll(need,j)[i] for j in range(-2,3)) for i in range(len(c))]);need=np.convolve(np.r_[need[-4:],need,need[:4]],np.ones(5)/5,'same')[4:-4];v[wr,2]+=np.interp(a,np.r_[c,180],np.r_[need,need[0]])*ss(-.075,-.005,o)
    n0=len(v);v,f,m,w=cut(v,f,m,w,on);far=np.r_[far,np.full(len(v)-n0,.5)];org=np.r_[org[:,0]>0,np.zeros(len(v)-n0,bool)];u=np.unique(f);r=np.zeros(len(v),int);r[u]=np.arange(len(u));v,w,far,org,f,cuff=v[u],w[u],far[u],org[u],r[f],r[cuff];v,w=hug(v,f,m,w);RIM=v[rim(v,f,m)];return v,w,f,m,tags(v,f,m),far,cuff,org
def mid():
    v,f,m,w=load();o=np.isin(m,['LInside','RInside']);f,m=f[~o],m[~o];k=np.unique(f);r=np.zeros(len(v),int);r[k]=np.arange(len(k));v,w,f=v[k],w[k],r[f];lin=v.copy();org=np.ones((len(v),1))
    for i in range(3):
        n=len(org);v,w,f,m,lin,org=split(v,w,f,m,lin,org);org[n:]=0;v=smooth(v,f,3 if i==0 else 2)
    vm=tags(v,f,m);cuff=np.unique(f[np.char.endswith(m,'Cuff')]);t=ss(.03,.0,cKDTree(lin[cuff]).query(lin)[0])[:,None];v=v*(1-t)+lin*t    # cuffs and their seam stay on Astra's rings
    far=cKDTree(lin[cuff]).query(lin)[0];v=broad(shape(v,f,m,far),f,m);sl=np.char.endswith(vm,'Sleeve').astype(float)*ss(0,.03,far);v=smooth(v,f,14,.5,-.51,sl)
    v,w,f,m,vm,far,cuff,org=collar(v,w,f,m,far,cuff,org);n=vnorm(v,f);d=big(v,f,vm,n)*ss(0,.03,far);v=v+n*d[:,None];keep=np.where(np.isin(np.arange(len(v)),cuff),0,1.);v=smooth(v,f,2,k=keep)
    hole=np.intersect1d(np.unique(f[m=='Wrap']),np.unique(f[np.char.endswith(m,'Sleeve')]));seam=ss(.030,.004,cKDTree(v[hole]).query(v)[0])*keep*(1-ss(.02,.0,cKDTree(v[rim(v,f,m)]).query(v)[0]))
    _,g_,d_=graph(v,f)
    for _ in range(25):v=v+.5*seam[:,None]*(g_@v/d_-v)     # wrap and sleeve got different folds: the seam between them stood up like a zip
    near=ss(ARM[0],.0,cKDTree(v[hole]).query(v)[0])[:,None];_,g,dg=graph(v,f)   # softer weights round the armhole: the seam crumpled into a star under a raised arm
    for i in range(ARM[1]):w=w+.6*near*(g@w/dg-w)
    if SEAM[0]:      # the change from cuff to upper arm is spread over the sleeve; the cuff's own weights stay
        slv=np.unique(f[np.char.endswith(m,'Sleeve')]);on=np.zeros(len(v));js=np.intersect1d(slv,cuff);on[slv]=ss(SEAM[0],.02,cKDTree(v[js]).query(v[slv])[0]);on[cuff]=0;on=on[:,None]
        for i in range(int(SEAM[1])):w=w+.7*on*(g@w/dg-w)
    c=slim(v);c[cuff]=v[cuff];v=c
    # the collar gives way where the chin comes down when the head turns 45 degrees
    k=vm=='Wrap';x,y,z=v[k].T;v[k,2]-=.012*ss(1.38,1.435,z)*ss(-.06,-.11,y)*ss(.055,.09,abs(x))*ss(.20,.15,abs(x))
    v,w=hug(v,f,m,w);return v,f,m,w,org,vm
def main():
    v,f,m,w,org,vm=mid();n=vnorm(v,f);np.savez(O/f'drape_mid{SUF}.npz',v=v,f=f,m=m,w=w);k=~np.char.endswith(m,'Cuff');cu=np.zeros(len(v),bool);cu[f[~k]]=True;f,m=f[k],m[k];seam=cu&np.isin(np.arange(len(v)),f)
    wt=np.ones(len(v));wt[(v[:,2]<1.05)]=.6;wt[(vm=='Wrap')&(v[:,1]>.03)]*=.8;wt[cKDTree(v[rim(v,f,m)]).query(v)[0]<.012]*=5
    for lv,t in ((0,2030),(1,1050),(2,500),(3,240))[:1 if SUF else 4]:
        rr=rim(v,f,m);q=v[rr];cum=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))];tip=q[:,2].argmin();npt=(38,20,10,6)[lv];pin=np.zeros(len(v),bool);pin[rr[np.abs((cum[:-1][None]-(cum[tip]+cum[-1]*np.arange(npt)/npt)[:,None]+cum[-1]/2)%cum[-1]-cum[-1]/2).argmin(1)]]=True   # even points along the neckline, one of them the tip of the V: the edge stays straight
        a,b,c,k=reduce(v,f,m,t,(seam&org)|pin,wt,border=30.,label=.3);ww=w[k];nn=n[k];n0=len(a);from skin import unturn;a,b,c=unturn(a,b,c,nn)   # from the surviving vertex: where a sleeve lies on the trunk the nearest point may belong to the other one
        # sleeve corners next to the cuff move with the cuff: with the upper arm's weights they folded through the seam into the cuff of the corpse
        js=np.flatnonzero(seam);dq,iq=cKDTree(v[js]).query(a);tq=(ss(SEAM[2],SEAM[2]/3,dq)*np.isin(np.arange(len(a)),b[np.char.endswith(c,'Sleeve')]))[:,None];ww=ww*(1-tq)+w[js][iq]*tq
        a,b,c,ww,ring=band(a,b,c,ww,(.004,.050) if lv==0 else (.004,.04),nn);nn=np.vstack([nn,vnorm(a,b)[n0:]])
        np.savez(O/f'drape{lv}{SUF}.npz',v=a,f=b,m=c,w=ww,n=nn,ring=ring,band=a[b[-(ring.shape[1]*2*2):]].mean(1),rw=ww[rim(a[:n0],b[(b<n0).all(1)],c[(b<n0).all(1)])]);print(lv,len(b),dict(zip(*[q.tolist() for q in np.unique(c,return_counts=True)])),'neckline',ring.shape[1],flush=True)
if __name__=='__main__':main()
