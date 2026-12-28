"""Loose cloth that follows the body with weight: second-order chains solved at 240 Hz over the finished body track (t, r, v) of a clip.
robe(): two chains (front, rear) from the rope to the hem, each node a damped spring to 'hanging on in the line of the body', softer and later towards the hem, floor and cloth length as limits.
sleeves(): the hanging curtain of each sleeve is a pendulum on its lip. cords(): the rope ends are pendulums that rest on the robe. hair(): lifts off the back while the back drops away."""
import numpy as np
from clips import names,rest,rx,ry,rz,smooth
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation,Slerp
from scipy.ndimage import gaussian_filter1d
ix=names.index;SUB=8;Zs=np.array([0,.18,.405,.67,.9]);unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def fine(x):n=len(x);u=np.arange((n-1)*SUB+1)/SUB;return CubicSpline(np.arange(n),x)(u)
def ang(M):return np.degrees(np.arctan2(-M[...,1,2],M[...,2,2])),np.degrees(np.arctan2(M[...,1,0],M[...,0,0])),np.degrees(np.arctan2(M[...,0,2],M[...,2,2]))
def ends(n,a=5,b=9):i=np.arange(n);return smooth(i/a)*smooth((n-1-i)/b)
def turn(a,b):
    """smallest turn that takes unit a to unit b"""
    c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-9 else Rotation.from_rotvec(c/s*np.arctan2(s,a@b)).as_matrix()
def robe(t,r,v,line=lambda b,l:.75*b+.45*l,w0=((.0,9.),(1.,34.)),rear=.82,zeta=.62,hem=.405,keep=None,L=None,flat=None,side=1.,drag=0.):
    # drag > 0: the hem lies on the floor. Its two lowest rings are slowed by friction (1/s), stay down and keep level instead of tilting with the line of the cloth above
    n=len(t);dt=1/30/SUB;b,y,_=ang(r[:,0]);l,_,s=ang(r[:,ix('B_Spine2')]);bs,ls=b[0],l[0];y=y*side;s=s*side;b0=np.full(n,0.);L=fine(line(b-bs,l-ls) if L is None else L);Y=fine(y);S=fine(.28*(s-s[0]));B=fine(v[:,0]);up_=np.ones((n,2,5));off0=np.zeros((2,5,3));out_v=v.copy();out_r=r.copy();w=ends(n) if keep is None else keep
    for d in (0,1):
        ids=[ix(f'Skirt{k}{d}') for k in range(5)];q=1-Zs/1.04;om=np.interp(1-q,[0,1],[w0[0][1],w0[1][1]])*(rear if d else 1.);sg=1 if d else -1
        def target(i):M=rz(Y[i])@rx(L[i])@ry(S[i]);return B[i]+np.einsum('ij,kj->ki',M,np.c_[0*Zs,0*Zs,Zs-1.04])
        p=target(0);vel=np.zeros_like(p);T=[p.copy()]
        for i in range(1,len(B)):
            a=om[:,None]**2*(target(i)-p)-2*zeta*om[:,None]*vel;vel=vel+a*dt
            if drag:vel[:2]*=np.exp(-dt*drag*np.array([1.,.35]))[:,None];p[0,2]+=(0-p[0,2])*min(1,dt*30);vel[0,2]=0
            p=p+vel*dt;up=B[i]
            for k in range(4,-1,-1):   # cloth does not stretch: from the rope down
                e=p[k]-up;le=np.linalg.norm(e);m=(1.04 if k==4 else Zs[k+1])-Zs[k]
                if le>m*1.02:g=up+e/le*m*1.02;vel[k]+=(g-p[k])/dt*.6;p[k]=g
                up=p[k]
            T.append(p.copy())
        T=np.array(T)[::SUB]
        for f in range(n):
            c=np.vstack((T[f],v[f,0]));tan=[unit(c[1]-c[0])]+[unit(c[k+1]-c[k-1]) for k in range(1,5)];yy=y[f]
            for k in range(5):
                lv=(.10,.42,.80,1.,1.)[k] if drag else 1.;Mt=turn(np.array([0,0,1.]),tan[k]);Mt=Mt if lv==1. else Rotation.from_rotvec(Rotation.from_matrix(Mt).as_rotvec()*lv).as_matrix();M=Mt@rz(yy*min(1,.35+.65*Zs[k]/1.04));x=c[k].copy()
                rad=np.interp(Zs[k],[0,.18,.405,.67,.9],[hem,.255,.19,.152,.145]);sq=0 if flat is None else flat[f]*float(smooth((.8-tan[k][2])/.6))*(.55+.45*(1-Zs[k]/1.04));x+=M@np.array([0,-sg*sq*rad*.85,0]);up_[f,d,k]=max(0,tan[k][2])
                low=x[2]+(min(M[2,1]*sg*rad,0 if k else 9) if sq<.05 or d else M[2,1]*sg*rad*.9)-abs(M[2,0])*rad*.9
                floor=.0015+Zs[k]*0
                if low<floor:x[2]+=floor-low
                elif drag and k==0:x[2]-=max(0,low-floor-.004)
                i=ids[k]
                if drag:   # the solved chain starts exactly in the pose of frame 0, else the hem jumps when its weight comes in
                    if f==0:off0[d,k]=v[0,i]-x
                    x=x+off0[d,k]
                out_v[f,i]=(1-w[f])*v[f,i]+w[f]*x;out_r[f,i]=Slerp([0,1],Rotation.from_matrix([r[f,i],M]))(w[f]).as_matrix()
    # nodes above must not be lower than the ones below them after the floor lift
    for d in (0,1):
        for k in range(1,5):i,j=ix(f'Skirt{k}{d}'),ix(f'Skirt{k-1}{d}');gap=out_v[:,i,2]-out_v[:,j,2];m=.45*(Zs[k]-Zs[k-1]);out_v[:,i,2]+=np.maximum(0,m-gap)*w*smooth((up_[:,d,k]-.7)/.2)
    return out_r,out_v
def fly(t,r,v,theta,w,az=0.,yawk=.6):
    """the lower robe streams through the air (attack: back and up, hit: forward and up): both rails follow one drawn curve from the rope to the hem. theta (n,5): angle of the five pieces against straight down, degrees, hem first; w (n,5) how much of it counts; az (n) degrees: 0 = to his back, 180 = to the front, 90 = to his left"""
    r,v=r.copy(),v.copy();n=len(t);theta=np.broadcast_to(theta,(n,5));w=np.broadcast_to(w,(n,5));az=np.radians(np.broadcast_to(az,n));_,y,_=ang(r[:,0]);seg=np.diff(np.r_[Zs,1.04])
    for f in range(n):
        if w[f].max()<1e-4:continue
        a=np.radians(theta[f]);D=np.stack([np.sin(az[f])*np.sin(a),np.cos(az[f])*np.sin(a),-np.cos(a)],1)
        for d in (0,1):
            ids=[ix(f'Skirt{k}{d}') for k in range(5)];up=v[f,0].copy();old=v[f,0].copy();dirs=[None]*5;P=[None]*5
            for k in range(4,-1,-1):
                e=v[f,ids[k]]-old;l=np.linalg.norm(e);old=v[f,ids[k]].copy();q=unit(Rotation.from_rotvec(Rotation.from_matrix(turn(e/l,D[k])).as_rotvec()*w[f,k]).as_matrix()@(e/l));up=up+q*(l*(1-w[f,k])+seg[k]*w[f,k]);dirs[k]=q;P[k]=up.copy()
            for k in range(5):
                tn=-unit(dirs[k]+(dirs[k-1] if k else dirs[k]));M=turn(np.array([0,0,1.]),tn)@rz(y[f]*yawk);v[f,ids[k]]=P[k];r[f,ids[k]]=Slerp([0,1],Rotation.from_matrix([r[f,ids[k]],M]))(w[f,k]).as_matrix()
    return r,v
def pendulum(piv,want,om=8.,zeta=.45,l=.24,g=9.8):
    """piv (n,3), want (n,3) unit rest direction at every key; returns the direction of the hanging piece"""
    n=len(piv);Q=fine(piv);A=np.gradient(np.gradient(gaussian_filter1d(Q,SUB*.7,axis=0,mode='nearest'),axis=0),axis=0)*(30*SUB)**2;W=unit(fine(want));dt=1/30/SUB;h=W[0].copy();u=np.zeros(3);out=[h.copy()]
    for i in range(1,len(Q)):
        a=om**2*(W[i]-h)-A[i]/l*.5-2*zeta*om*u;a-=h*(a@h);u=u+a*dt;h=unit(h+u*dt);u-=h*(u@h);out.append(h.copy())
    return np.array(out)[::SUB]
_arc={};SIDEWAYS=.22   # sine of the largest sideways swing against the lip
def lip_pose(r,v,s):
    """where the lip really is on every frame: the arc the tail is sewn to and the ring above it, skinned; returns the arc's middle and the best rigid turn"""
    import mesh
    if s not in _arc:L,w=mesh.lip(s);q=[mesh.periodic(L[i],w[i],4.5+np.linspace(-.5,.5,9)*4.2) for i in (-1,-2)];_arc[s]=(np.vstack([x[0] for x in q]),np.vstack([x[1] for x in q]))
    p,w=_arc[s];j=np.flatnonzero(w.max(0)>1e-4);x=np.einsum('pj,tpja->tpa',w[:,j],v[:,None,j]+np.einsum('tjab,pjb->tpja',r[:,j],p[:,None]-rest[j][None]));K=[]
    for q in x:U,_,V=np.linalg.svd((p-p.mean(0)).T@(q-q.mean(0)));K.append(V.T@np.diag([1,1,np.sign(np.linalg.det(V.T@U.T))])@U.T)
    return x[:,:9].mean(1),np.array(K),p[:9].mean(0)
def pin(r,v,sides='LR'):
    """hanging end of a sleeve: its joint goes where the lip of the cuff is (mean of the arc it is sewn to), whatever its turn. The lip slides and turns with the lower cuff joint; the tail's joint stayed behind by up to 235 mm at the hit and the cloth between them folded"""
    v=v.copy()
    for s in sides:at,_,p=lip_pose(r,v,s);i=ix('Shreds'+s);v[:,i]=at-np.einsum('tab,b->ta',r[:,i],p-rest[i])
    return v
def sleeves(t,r,v,grav=.8,om=9.,zeta=.5,w=None,length=.36,bias=None,hang=0.):
    n=len(t);w=ends(n) if w is None else w;r=r.copy();v0=v.copy();v=pin(r,v)
    for s in 'LR':
        LIP=lip_pose(r,v,s)[1];DIR=__import__('mesh').tail_dir(s);i,f=ix('Shreds'+s),ix(f'B_{s}_Forearm');old=-r[:,i,:,2];cuff=-r[:,f,:,2];want=unit(grav*np.array([0,0,-1.])+(1-grav)*cuff+(0 if bias is None or s not in bias else bias[s]));h=pendulum(v[:,i],want,om,zeta)
        # never through the forearm: the hanging piece stays on the palm side of the cuff
        # hang: an arm that hangs down lets the cloth hang along it
        F=r[:,f];loc=np.einsum('tji,tj->ti',F,h);loc[:,2]=np.minimum(loc[:,2],-.05-.0*loc[:,1]);loc[:,1]=np.maximum(loc[:,1],-.75-hang*smooth((F[:,2,1]-.45)/.4));h=unit(np.einsum('tij,tj->ti',F,loc));lowest=-np.clip((v[:,i,2]-.012)/length,-.6,1);k=h[:,2]<lowest;g=h[k]*[1,1,0];h[k]=np.c_[(unit(g+1e-9*F[k][:,:,1])*np.sqrt(np.maximum(0,1-lowest[k]**2))[:,None])[:,:2],lowest[k]]   # the end rests on the floor
        q=np.einsum('tji,tj->ti',LIP,h);q[:,0]=SIDEWAYS*np.tanh(q[:,0]/SIDEWAYS);q[:,2]=np.minimum(q[:,2],-.35);h=unit(np.einsum('tij,tj->ti',LIP,unit(q)))
        if hang:up=np.maximum(h[:,2],-.60);h=np.where((h[:,2]>-.60)[:,None],np.c_[unit(h[:,:2]+1e-9)*.8,np.full(n,-.60)],h);h=unit(gaussian_filter1d(h,.8,axis=0,mode='nearest'))   # cloth swings out of its plane, hardly within it: sideways the tail stood out level and its root folded
        for k in range(n):
            K=LIP[k]   # the roll comes from the lip as it lies there, not from the forearm
            M=turn(K@DIR,h[k])@K;r[k,i]=Slerp([0,1],Rotation.from_matrix([r[k,i],M]))(w[k]).as_matrix()
    return r,pin(r,v)
def blend(a,b,w,keys):
    """(r,v) a towards (r,v) b for the joints with these name starts"""
    r,v=a[0].copy(),a[1].copy();n=len(r);B=[np.broadcast_to(x,(n,)+x.shape[-(2 if i else 3):]) if len(x)!=n else x for i,x in enumerate(b)]
    for i,k in enumerate(names):
        if k.startswith(keys):
            v[:,i]+=(B[1][:,i]-v[:,i])*w[:,None]
            for f in range(n):r[f,i]=Slerp([0,1],Rotation.from_matrix([r[f,i],B[0][f,i]]))(w[f]).as_matrix()
    return r,v
def cords(t,r,v,lean=0,w=None,om=7.,zeta=.35,clear=6.,low=None):
    n=len(t);w=ends(n) if w is None else w;r=r.copy();_,y,_=ang(r[:,0])
    for s,k in (('R',1.),('L',.86)):
        i=ix('FrontCord'+s);h=pendulum(v[:,i],np.tile([0,0,-1.],(n,1)),om*k,zeta,l=.2);Y=np.stack([rz(a) for a in y]);loc=np.einsum('tji,tj->ti',Y,h);p=np.degrees(np.arctan2(loc[:,1],-loc[:,2]));side=np.degrees(np.arctan2(loc[:,0],-loc[:,2]))
        front=np.degrees(np.arctan2(*(np.einsum('tji,tj->ti',Y,v[:,ix('Skirt20')]-v[:,0])[:,[1,2]]*[1,-1]).T))
        front=np.minimum(front,ang(np.einsum('tji,tjk->tik',Y,r[:,ix('Skirt40')]))[0]);p=np.minimum(p,front-clear) if low is None else np.clip(p,front-low,front-clear)
        for f in range(n):M=Y[f]@rx(p[f])@ry(-np.clip(side[f],-14,14));r[f,i]=Slerp([0,1],Rotation.from_matrix([r[f,i],M]))(w[f]).as_matrix()
    return r,v
def hair(t,r,v,gain=.030,most=20.):
    """degrees of lift from the speed with which the back falls away from the hair, let down again slowly"""
    r=r.copy();l=ang(r[:,ix('B_Spine2')])[0];sp=np.maximum(0,np.gradient(l)*30);x=0.;out=[]
    for q in sp:x=max(x*.74,0)+.45*(min(most,q*gain)-x*.0)*(q*gain>x);out.append(min(x,most))
    x=gaussian_filter1d(out,1.);x=x*ends(len(t),4,6);i=ix('Lock')
    for f in range(len(t)):r[f,i]=r[f,i]@rx(x[f])
    return r,v

def hair_lie(t,r,v,w=1.):
    """hair between head and back: the crown follows the skull, the tail lies on the back as in the bind pose, nape and collar in between"""
    r,v=r.copy(),v.copy();h,s=[int(np.ravel(ix(n))[0]) for n in ('B_Head','B_Spine2')];w=np.broadcast_to(w,len(t))
    for n,a in (('LockCrown',.0),('LockNape',.30),('LockCollar',.72),('Lock',1.)):
        j=int(np.ravel(ix(n))[0])
        for f in range(len(t)):
            q=[r[f,h],r[f,s]];p=[v[f,k]+r[f,k]@(rest[j]-rest[k]) for k in (h,s)]
            R=Slerp([0,1],Rotation.from_matrix(np.stack(q)))(a).as_matrix();x=p[0]*(1-a)+p[1]*a;r[f,j]=Slerp([0,1],Rotation.from_matrix(np.stack([r[f,j],R])))(w[f]).as_matrix();v[f,j]=v[f,j]*(1-w[f])+x*w[f]
    return r,v
def hair_off(t,r,v,loop=False,gap=.004,rounds=4,sigma=.8,hold=False,w=None,cloth=('Wrap',),still=False):
    """the hair lies on the robe: where the back turns or leans into it, the three lower hair joints are moved by the smallest amount that brings every corner back out (as far out as in the bind pose, at most `gap`). Corners that are inside the collar in the bind pose (roots, underside) do not count"""
    from bvh import Tree
    from drape import is_band   # the inner side of the collar looks at the neck: taken as robe it pushed the hair to and fro
    amount=w;v=v.copy();skin(r[:1],v[:1],['Hair']);V,F,m,_=_mesh[0];wf=F[np.isin(m,cloth)];wf=wf[~is_band(V,wf)];wk=np.unique(wf);H=np.unique(F[m=='Hair']);T0=Tree(V,wf);J=[ix('LockNape'),ix('LockCollar'),ix('Lock')]
    J=[int(np.ravel(j)[0]) for j in J];s0=T0.signed(V[H],.12);sel=s0>0;target=np.minimum(s0,gap);remap=np.zeros(len(V),int);remap[wk]=np.arange(len(wk));total=np.zeros((len(t),3,3))
    for it in range(rounds):
        x,w=skin(r,v,['Hair']);y,_=skin(r,v,list(cloth));D=np.zeros((len(t),3,3));worst=0
        for f in range(len(t)):
            d,_,q,_,n=Tree(y[f],remap[wf]).near(x[f],.09);sd=np.where(((x[f]-q)*n).sum(1)<-.6*d,-d,d)   # behind the surface, not beside its open rim: a point over the neckline has a sign too, but its way to the cloth runs along the cloth
            if f==0 and it==0 and not loop and not still:target=np.minimum(target,np.where(d<.085,sd,target))   # never more than in the first key, else the hair jumps from frame 0 to 1
            e=target-sd;k=np.flatnonzero(sel&(d<.085)&(e>.0005)&(w[:,J].sum(1)>.15))
            if not len(k):continue
            worst=max(worst,float((-sd[k]).max()));k=k[np.argsort(-e[k])][:160];A_=(w[k][:,J][:,:,None]*n[k][:,None,:]).reshape(len(k),9);ee=e[k];l=np.zeros(len(k));x9=np.zeros(9);q2=(A_**2).sum(1)+1e-6
            for s in range(60):
                for i in range(len(k)):
                    g=max(-l[i],(ee[i]-A_[i]@x9)/q2[i])
                    if g:l[i]+=g;x9+=g*A_[i]
            D[f]=x9.reshape(3,3)
        if worst<.002:break
        ln=np.linalg.norm(D,axis=2,keepdims=True)
        D=gaussian_filter1d(D,sigma,axis=0,mode='wrap' if loop else 'nearest')*1.12
        if not loop and not still:D[0]=0
        if hold:D[-1]=0
        if amount is not None:D*=amount[:,None,None]
        if loop:D[-1]=D[0]
        for a,j in enumerate(J):v[:,j]+=D[:,a]
        total+=D
    print('hair out of the cloth: moved by up to mm',np.round(np.linalg.norm(total,axis=2).max(0)*1000,1),'left inside mm',round(worst*1000,1));return r,v

_mesh=[]
def knife_v():
    from donor import P
    q=np.load(P/'work/Knife0.npz');v=q['v'].copy();v[np.unique(q['f'][q['m']=='Blade']),0]*=1.30;return v   # dagger.py
def skin(r,v,labels):
    """vertices of the game mesh (LOD0) with the labels, posed by world joints: (T,n,3), and the joint weights (n,J)"""
    if not _mesh:
        from donor import P
        q=np.load(P/'work/claude/mesh0.npz');W=np.zeros((len(q['v']),len(names)));np.add.at(W,(np.arange(len(W))[:,None],q['j']),q['w']);_mesh.append((q['v'],q['f'],q['m'],W/W.sum(1,keepdims=True)))
    V,F,m,W=_mesh[0];k=np.unique(F[np.isin(m,labels)]);w=W[k];x=V[k];T=v-np.einsum('tjab,jb->tja',r,rest);return np.einsum('nj,tjab,nb->tna',w,r,x,optimize=True)+np.einsum('nj,tja->tna',w,T),w
def ground(t,r,v,low=.0008,sigma=.9,rounds=7):
    """lift the lower rails where the real hem would go through the floor; first key stays"""
    v=v.copy();pairs=[[ix(f'Skirt{k}{d}') for k in range(3)] for d in (0,1)]
    for it in range(rounds):
        x,w=skin(r,v,['Skirt','Under','Lining']);z=x[...,2]
        if z.min()>-.0015:break
        for ids in pairs:
            s=w[:,ids].sum(1);k=s>.3;need=np.maximum(0,(low-z[:,k])/np.maximum(s[k],.5)).max(1);need[0]=0;need=np.maximum(need,gaussian_filter1d(need,sigma));need[0]=0
            for i,a in zip(ids,(1.,.65,.2)):v[:,i,2]+=need*a
    print('hem lowest mm',round(z.min()*1000,1),'after',it,'rounds');return r,v

SOFT=('LSleeve','RSleeve','LCuff','RCuff','LInside','RInside')
def sleeve_floor(t,r,v,low=.002,sigma=.9,rounds=8):
    """wide sleeves are soft: where they would go through the floor their own joints are lifted, not the whole body"""
    v=v.copy()
    for s in 'LR':
        ids=[i for i,k in enumerate(names) if k in [f'Bend{s}{j}' for j in range(6)]+['Low'+s,'Cuff'+s]]
        for it in range(rounds):
            x,w=skin(r,v,[s+'Sleeve',s+'Cuff',s+'Inside']);z=x[...,2]
            if z.min()>low-.0006:break
            need=np.stack([np.where(w[:,i]>.12,np.maximum(0,low-z)*np.minimum(1,w[:,i]*1.5),0).max(1) for i in ids],1);need=np.maximum(need,.55*np.stack([need[:,max(0,j-1)] for j in range(len(ids))],1));need=np.maximum(need,.55*np.stack([need[:,min(len(ids)-1,j+1)] for j in range(len(ids))],1))
            if len(t)>1:need=np.maximum(need,gaussian_filter1d(need,sigma,axis=0));need[0]=0
            v[:,ids,2]+=need
        print('sleeve',s,'lowest mm',round(z.min()*1000,1),'after',it)
    return r,v
def tail_floor(t,r,v,low=.003,step=4.,most=30):
    """hanging ends that would go through the floor lie down on it: turned up about the lip, frame by frame, the angle smoothed in time"""
    from scipy.ndimage import maximum_filter1d
    r,v=r.copy(),v.copy()
    for s in 'LR':
        i=ix('Shreds'+s);A=np.zeros(len(t))
        def turned(a):
            R=r.copy()
            for f in np.flatnonzero(a>0):
                h=lip_pose(r[f:f+1],v[f:f+1],s)[0][0];d=skin(r[f:f+1],v[f:f+1],[s+'Tails'])[0][0].mean(0)-h;ax=np.cross(d,[0,0,1.]);n=np.linalg.norm(ax);R[f,i]=Rotation.from_rotvec(ax/(n+1e-9)*np.radians(a[f])).as_matrix()@r[f,i]
            return R,pin(R,v,s)
        for _ in range(most):
            R,V=turned(A);bad=skin(R,V,[s+'Tails'])[0][...,2].min(1)<low;bad[0]=False
            if not bad.any():break
            A[bad]+=step
        S=np.maximum(A,gaussian_filter1d(maximum_filter1d(A,5),1.));S[0]=0;r,v=turned(S);print('tail',s,'turned up by degrees',S.max().round(),'lowest mm',round(float(skin(r,v,[s+'Tails'])[0][...,2].min())*1000,1))
    return r,v
def tail_aside(r,v,f0,step=5.,most=18):
    """a sleeve tail that lies inside the skirt spreads sideways: turned outwards about the lip until it is out, the angle smoothed in time"""
    from bvh import Tree
    from scipy.ndimage import maximum_filter1d
    r,v=r.copy(),v.copy();V,F,m,_=_mesh[0];rf=F[np.isin(m,['Skirt','Wrap'])];rk=np.unique(rf);rm=np.zeros(len(V),int);rm[rk]=np.arange(len(rk));G=rm[rf];n=len(r);fr=np.arange(f0,n)
    Y,_=skin(r,v,['Skirt','Wrap']);TR={f:Tree(Y[f],G) for f in fr}
    for s,sg in (('L',1.),('R',-1.)):
        i=ix('Shreds'+s);A=np.zeros(n)
        def turned(a):
            R=r.copy()
            for f in np.flatnonzero(a>0):R[f,i]=Rotation.from_rotvec([0,0,sg*np.radians(a[f])]).as_matrix()@r[f,i]
            return R,pin(R,v,s)
        def inside(R,W,f):      # share of the tail's corners from which the way outwards meets the inner side of the robe
            x=skin(R[f:f+1],W[f:f+1],[s+'Tails'])[0][0];e=np.tile([sg,0,0.],(len(x),1));t0,j,_=TR[f].ray(x,e,3.);j=np.asarray(j);h=j>=0;y=Y[f];q=G[np.maximum(j,0)];nn=np.cross(y[q[:,1]]-y[q[:,0]],y[q[:,2]]-y[q[:,0]]);return float((h&((nn*e).sum(1)>0)).mean())
        first={f:round(inside(r,v,f),2) for f in fr};todo=[f for f in fr if first[f]>0]
        for _ in range(most):
            if not todo:break
            A[todo]+=step;R,W=turned(A);todo=[f for f in todo if inside(R,W,f)>0]
        S=np.maximum(A,gaussian_filter1d(maximum_filter1d(A,5),1.2));S=np.maximum.accumulate(S);r,v=turned(S);print("tail",s,"inside the robe, share per frame",{int(f):q for f,q in first.items() if q},'turned out by degrees',S.max().round(),'left',{int(f):round(inside(r,v,f),2) for f in fr if inside(r,v,f)>0},'per frame',S[f0:].round().astype(int).tolist())
    return r,v
def tail_lay(r,v,g,low=.002):
    """the tail stood on its edge, only one corner touched the floor: rolled on to its flat side and sloped from the lip down to the floor, its direction over the floor kept. Solved for the last frame, faded in by g"""
    r,v=r.copy(),v.copy();n=len(r);rest_=slice(n-1,n)
    for s in 'LR':
        i=ix('Shreds'+s);h=lip_pose(r[rest_],v[rest_],s)[0][0];x,w=skin(r[rest_],v[rest_],[s+'Tails']);free=w[:,i]>.9;x=x[0];d=unit(x[free].mean(0)-h);side=unit(np.cross([0,0,1.],d));r0=r[-1,i].copy()
        def pose(roll,pitch):
            R=r[rest_].copy();R[0,i]=Rotation.from_rotvec(side*np.radians(pitch)).as_matrix()@Rotation.from_rotvec(d*np.radians(roll)).as_matrix()@r0;return skin(R,pin(R,v[rest_],s),[s+'Tails'])[0][0][:,2],R[0,i]
        best=None
        for roll in range(-90,91,6):
            lo,hi=-40.,60.                         # positive pitch: the end goes down
            if pose(roll,lo)[0].min()<low:continue
            for _ in range(9):
                md=(lo+hi)/2;lo,hi=(md,hi) if pose(roll,md)[0].min()>low else (lo,md)
            z,R=pose(roll,lo);c=z[free].mean()+.00012*abs(roll)
            if best is None or c<best[0]:best=(c,roll,lo,R,z[free])
        print('tail',s,'rolled by',best[1],'sloped by',round(best[2]),'free part mean height mm',round(float(x[free,2].mean())*1000),'->',round(float(best[4].mean())*1000))
        for f in np.flatnonzero(g>0):r[f,i]=Slerp([0,1],Rotation.from_matrix([r[f,i],best[3]]))(g[f]).as_matrix()
    v=pin(r,v);return tail_floor(np.arange(n),r,v,low=low)
def around(r,v,kin,p,R):
    """turn a chain of joints about the point p (one frame)"""
    r[kin]=np.einsum('ab,kbc->kac',R,r[kin]);v[kin]=p+(v[kin]-p)@R.T
FIST=(-10.,-10.)
def settle(t,r,v,when,parent,gap=.0028,rounds=9):
    """lay the body down part by part. Every part is moved by its own joints: upper back, pelvis, skull, each piece of the robe's back; the arms turn about the shoulder until hand, dagger or cuff rests. Then the soft things one by one: sleeves, tails, hair.
    when: part -> (first frame, last frame of the way down). Before, the pose stays as it was. The former step lifted the whole corpse 45 mm because sleeve tails and hair went under the floor"""
    r,v=r.copy(),v.copy();skin(r[:1],v[:1],['Skull']);V,F,m,_=_mesh[0];lab=np.empty(len(V),'U12');lab[F]=m[:,None];n=len(t);fr=np.arange(n)
    def grab(L):return np.unique(F[np.isin(m,L)])
    kid=lambda i,h:i==h or (i>=0 and parent[i]>=0 and kid(parent[i],h));under=lambda h:[i for i in range(len(names)) if kid(i,ix(h))]
    g=lambda k:smooth((fr-when[k][0])/(when[k][1]-when[k][0]));robe_=['Skirt','Under','Lining'];body=['Wrap','Belt']+robe_;kb=grab(body);z=V[kb,2];y=V[kb,1];lb=lab[kb];sk=np.isin(lb,robe_)
    reg={'back':(z>1.20)&(z<1.47)&(y>-.01)&(lb=='Wrap'),'pelvis':(z>.82)&(z<1.04)};
    for k,(a,b) in enumerate(((-.01,.10),(.10,.29),(.29,.54),(.54,.78),(.78,.99))):reg[f'robe{k}']=sk&(z>a)&(z<=b)
    up=[i for i in range(len(names)) if kid(i,ix('B_Spine2'))];head=under('B_Head');locks=[ix('LockNape'),ix('LockCollar'),ix('Lock')];rail=lambda k:[ix(f'Skirt{k}0'),ix(f'Skirt{k}1')]
    low_=[i for i in range(len(names)) if kid(i,ix('B_Pelvis')) and i not in up and 'Skirt' not in names[i] and names[i] not in ('B_Spine','B_Spine1')]
    def shift(ids,d,share=1.):
        for i in ids:v[:,i,2]+=d*share
    total={k:np.zeros(n) for k in [*reg,'skull']};lift=lambda k,h:np.where(g(k)>=1,gap-h,np.maximum(gap-h,0))      # on the way down only what is under the floor counts
    base_=v.copy()
    # the way down of each part, solved for the pose as if all were down and then faded in by its own time
    def lows():
        x,_=skin(r,v,body);o={k:x[:,q,2].min(1) for k,q in reg.items()};x,_=skin(r,v,['Skull','Ear']);o['skull']=x[...,2].min(1);return o
    r0,v0=r.copy(),v.copy()
    for it in range(rounds):
        o=lows();d={k:gap-h for k,h in o.items()}
        if it==0:first=o
        a=d['back']*.9;b=d['pelvis']*.9;c=d['skull']*.9
        for k in total:total[k]+=d[k]*.9
        nb=(a+c)/2;shift([i for i in up if i not in head and i not in locks and i!=ix('B_Neck')],a);shift([ix('B_Neck')],nb);shift(head,c);shift([ix('LockNape')],nb);shift(locks[1:],a);shift(low_,b);shift([ix('B_Spine')],b*.67+a*.33);shift([ix('B_Spine1')],b*.33+a*.67)
        for k in range(5):shift(rail(k),d[f'robe{k}']*.9*(.8 if it else 1))
    full=v-v0;W=np.zeros((n,len(names)))
    for i in up:W[:,i]=g('back')
    for i in head:W[:,i]=g('skull')
    W[:,ix('B_Neck')]=(g('back')+g('skull'))/2;W[:,locks[0]]=(g('back')+g('skull'))/2
    for i in low_:W[:,i]=g('pelvis')
    W[:,ix('B_Spine')]=.67*g('pelvis')+.33*g('back');W[:,ix('B_Spine1')]=.33*g('pelvis')+.67*g('back')
    for k in range(5):
        for i in rail(k):W[:,i]=g(f'robe{k}')
    v=v0+full*W[:,:,None]
    for it in range(rounds):      # on the way down: nothing of the body under the floor
        o=lows();e={k:np.maximum(0,.001-h) for k,h in o.items()}
        if max(x.max() for x in e.values())<3e-4:break
        shift([i for i in up if i not in head],e['back']);shift(head,e['skull']);shift(low_,e['pelvis'])
        for k in range(5):shift(rail(k),e[f'robe{k}'])
    print('body laid down, moved by mm at the end',{k:round(float(q[-1])*1000) for k,q in total.items()})
    # arms: turned about the shoulder until the lowest of hand and dagger rests
    kn=knife_v();ga=g('arms');h=ix('B_R_Hand');kin=under('B_R_Hand')     # the fist lay 24 mm up on its own dagger: rolled and bent by 10 degrees both touch
    for f in np.flatnonzero(ga>0):F_=unit(v[f,h]-v[f,ix('B_R_Forearm')]);S_=unit(np.cross(F_,[0,0,1.]));around(r[f],v[f],kin,v[f,h].copy(),Rotation.from_rotvec(F_*np.radians(FIST[0]*ga[f])).as_matrix()@Rotation.from_rotvec(S_*np.radians(FIST[1]*ga[f])).as_matrix())
    for s in 'LR':
        kin=under(f'B_{s}_UpperArm');h=ix(f'B_{s}_Hand');u=ix(f'B_{s}_UpperArm');A=np.zeros(n)
        for it in range(8):
            x,_=skin(r,v,[s+q for q in ('Palm','Digit','Nail','Wrist')]);lo=x[...,2].min(1)
            if s=='R':dg=ix('Dagger');lo=np.minimum(lo,(kn@r[:,dg].transpose(0,2,1))[...,2].min(1)+v[:,dg,2]+.0015)
            dz=.0025-lo;dz=np.where(dz<0,dz*ga,dz) if it==0 else np.where(ga>=1,dz,np.maximum(dz,0))
            if abs(dz).max()<4e-4:break
            for f in np.flatnonzero(abs(dz)>1e-5):
                if fr[f]<when['arms'][0] and dz[f]<0:continue
                q=v[f,h]-v[f,u];ax=np.cross(q,[0,0,1.]);l=np.linalg.norm(ax);R=Rotation.from_rotvec(ax/(l+1e-9)*np.arctan2(dz[f],max(l,.15))).as_matrix();around(r[f],v[f],kin,v[f,u].copy(),R);A[f]+=np.degrees(np.arctan2(dz[f],max(l,.15)))
        print('arm',s,'turned by degrees at the end',A[-1].round(1),'most',np.abs(A).max().round(1))
    # the rope ends lie down on the robe: when it sank they stayed up in the air
    from bvh import Tree
    rf=F[np.isin(m,['Skirt','Wrap'])];rk=np.unique(rf);rm=np.zeros(len(V),int);rm[rk]=np.arange(len(rk));gc=g('rope')
    for s in 'LR':
        i=ix('FrontCord'+s);A=np.zeros(n);free=deep=0.
        for fr_ in np.flatnonzero(gc>0):
            Y,_=skin(r[fr_:fr_+1],v[fr_:fr_+1],['Skirt','Wrap']);T=Tree(Y[0],rm[rf])
            x0,w=skin(r[fr_:fr_+1],v[fr_:fr_+1],['Ends','Tuft']);x0=x0[0][w[:,i]>.5]-v[fr_,i];ax=unit(np.cross(x0.mean(0),[0,0,-1.]));lo,hi=0.,70.;ln=np.linalg.norm(x0,axis=1)
            def over(a,near=False):   # height over the robe of the lowest point of the free half (near: of the half at the knot)
                x=(x0[(ln>.03)&(ln<.12) if near else ln>.12])@Rotation.from_rotvec(ax*np.radians(a)).as_matrix().T+v[fr_,i];t0,j,_=T.ray(x+[0,0,.15],np.tile([0,0,-1.],(len(x),1)),.6);return float(np.where(np.asarray(j)>=0,np.asarray(t0)-.15,.3).min())
            if over(0.)<.004:continue
            for _ in range(9):
                md=(lo+hi)/2;lo,hi=(md,hi) if over(md)>.0025 else (lo,md)
            A[fr_]=lo;deep=over(lo,True);free=over(0.)
        A=np.maximum(0,gaussian_filter1d(A,.8,mode='nearest'))*gc
        for fr_ in np.flatnonzero(A>.05):x,w=skin(r[fr_:fr_+1],v[fr_:fr_+1],['Ends']);c_=x[0][w[:,i]>.5].mean(0)-v[fr_,i];r[fr_,i]=Rotation.from_rotvec(unit(np.cross(c_,[0,0,-1.]))*np.radians(A[fr_])).as_matrix()@r[fr_,i]
        print('rope end',s,'laid down by degrees',A[-1].round(1),'free half was mm over the robe',round(free*1000,1),'near half lowest mm',round(deep*1000,1))
    # soft things
    f0=min(a for k,(a,_) in when.items() if k!='rope');late=smooth((fr-f0)/3.)
    r1,v1=r,v.copy()
    for s in 'LR':      # the cuffs are cloth: they sink until they lie, the sleeve in front of them follows by its share
        for it in range(6):
            x,_=skin(r1,v1,[s+'Cuff',s+'Inside']);d=np.minimum(0,.002-x[...,2].min(1))
            if d.min()>-4e-4:break
            for i,q in [(ix(k),1.) for k in ('Cuff'+s,'Low'+s)]+[(ix(f'Bend{s}{j}'),j/5.) for j in range(6) if f'Bend{s}{j}' in names]:v1[:,i,2]+=d*q*late*.9
        print('cuff',s,'lies at mm',round(float(x[-1,:,2].min())*1000,1))
    r1,v1=sleeve_floor(t,r1,v1,low=.0015);r1,v1=tail_floor(t,r1,pin(r1,v1),low=.002);r1,v1=tail_aside(r1,v1,f0-2);r1,v1=tail_lay(r1,v1,smooth((fr-f0)/8.))
    r,v=blend((r,v),(r1,v1),late,tuple(names))
    for s in 'LR':      # the fringe of a cuff that lands with its lip down: the cuff waits for it
        x,_=skin(r,v,[s+'Fray']);z_=x[...,2].min(1);up_=np.where(z_<-.002,-z_,0);up_=np.maximum(up_,.4*np.maximum(np.r_[up_[1:],0],np.r_[0,up_[:-1]]));v[:,[ix('Cuff'+s),ix('Low'+s)]+[ix('Shreds'+s)]*(f'Shreds{s}' in names),2]+=up_[:,None]
    H=grab(['Hair','Underhair']);J=locks
    x,_=skin(r,v,['Hair','Underhair']);sink=np.maximum(0,x[...,2].min(1)-.002)*g('skull')
    for j,q in zip(J,(.3,.7,1.)):v[:,j,2]-=sink*q
    for it in range(14):
        x,w=skin(r,v,['Hair','Underhair']);z_=x[...,2]
        if z_.min()>-.001:break
        nd=np.stack([np.where(w[:,j]>.2,np.maximum(0,.001-z_)*np.minimum(1,1.4*w[:,j]),0).max(1) for j in J],1)
        for j,q in zip(J,nd.T):v[:,j,2]+=np.maximum(q,gaussian_filter1d(q,.8))
    print('hair lowest mm',round(float(z_.min())*1000,1),'after',it);return r,v
def body_floor(t,r,v,low=.002,sigma=1.2,skip=('Skirt','Under','Lining','Hair','Underhair','LTails','RTails','LFray','RFray','Ends','Tuft'),knife=True,only=None):
    """raise the whole body where skin, sleeves or dagger would go under the floor"""
    q=_mesh[0][2] if _mesh else (skin(r,v,['Skull']),_mesh[0][2])[1];x,_=skin(r,v,[l for l in np.unique(q) if (l in only if only else l not in skip)]);z=x[...,2].min(1)
    if knife:
        k=knife_v();i=ix('Dagger');z=np.minimum(z,(k@r[:,i].transpose(0,2,1))[...,2].min(1)+v[:,i,2])
    need=np.maximum(0,low-z);up=np.maximum(need,gaussian_filter1d(need,sigma));up[0]=0;print('body lifted by up to mm',round(up.max()*1000,1),'at',up.argmax());v=v.copy();v[...,2]+=up[:,None];return r,v
