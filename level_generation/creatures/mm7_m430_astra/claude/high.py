"""Detailed garments for the bake: folds that hang from shoulders, elbow and belt, twisted rope, locks with strands. Same generators as the game mesh, only dense.
-> work/claude/high.npz: v (bind, m), f, m, n, x (Standing, key 0), hm = height in the weave-free relief (m), uv, map."""
import numpy as np,mesh,cuts
from mesh import *
from scipy.sparse import coo_matrix
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
rng=np.random.default_rng(12)
def ngrid(seed,n=48):
    return gaussian_filter(np.random.default_rng(seed).normal(size=(n,n,n)),1.,mode='wrap')*4
N1,N2=ngrid(3),ngrid(4)
def noise(p,fr,g=N1):return map_coordinates(g,(p*fr).T,order=1,mode='grid-wrap')
def fold(u,z,pts,A_,w,ends=(.18,.18),sharp=.55):
    """one fold along a curve in the cloth's own plane (metres): round crest, tighter valley on its lower side, both ends run out"""
    p=dense2(pts,90);best=np.full(len(u),9.);k=np.zeros(len(u),int)
    for a in range(0,len(u),20000):q=(np.c_[u,z][a:a+20000,None]-p[None]);r=np.hypot(q[...,0],q[...,1]);k[a:a+20000]=r.argmin(1);best[a:a+20000]=r.min(1)
    t=np.gradient(p,axis=0);side=np.sign(t[k,0]*(z-p[k,1])-t[k,1]*(u-p[k,0]))*np.where(p[-1,0]>p[0,0],1,-1);x=best*side/w;s=k/(len(p)-1);fade=ss(0,ends[0],s)*ss(1,1-ends[1],s);W_=.75+.5*s
    return A_*fade*(np.exp(-(x/W_)**2)-sharp*np.exp(-((x+1.25*W_)/(.62*W_))**2))
def dense2(p,n):
    p=A(p,float);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(k,p)(np.linspace(0,k[-1],n))
def subdivide(v,w,f,m,times=3):
    for _ in range(times):
        a,b,c=f.T;e,rev=np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0,return_inverse=True);i,j,k=np.split(rev.ravel()+len(v),3);n=len(v)
        f=np.vstack([np.c_[a,i,k],np.c_[b,j,i],np.c_[c,k,j],np.c_[i,j,k]]);m=np.tile(m,4);v=np.vstack((v,v[e].mean(1)));w=np.vstack((w,w[e].mean(1)))
        e=np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0);g=coo_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v))).tocsr();g=g+g.T;dg=np.asarray(g.sum(1)).ravel()
        x=v.copy()
        for lam in (.5,-.53,.5,-.53,.5):x=x+lam*(g@x/dg[:,None]-x)
        v=x
    return v,w,f,m
def tone(mp,uv):
    im=Image.open(cuts.OUT/f"cut_{'shell' if mp=='strand' else mp}.png");a=np.asarray(im).astype('f4');x=np.c_[uv[:,1]*a.shape[0]-.5,uv[:,0]*a.shape[1]-.5].T;return map_coordinates(a[:,:,0],x,order=1,mode='nearest'),map_coordinates(a[:,:,3],x,order=1,mode='nearest')
def cloth_disp(v,m):
    """folds of cowl, trunk and sleeves, metres along the normal"""
    x,y,z=v.T;d=np.zeros(len(v));wrap=(m=='Wrap')
    a=np.arctan2(x,-y);uf=.172*a;ub=.172*np.arctan2(x,y);k=np.flatnonzero(wrap|((np.char.endswith(m,'Sleeve'))&(z>1.24)));g=np.zeros(len(k))
    r=np.random.default_rng(5)
    for i in range(6):     # drapes from shoulder to shoulder, one curve each: two arms that met in the middle made lumps there
        zc=1.262-.040*i+r.normal(0,.006);cx=r.normal(0,.010);A_=.0055*r.uniform(.7,1.15);us=.135+.013*i+r.normal(0,.008);zs=1.440-.028*i+r.normal(0,.010);q=[(cx+us*t,zc+(zs-zc)*((t*t+.012)**.62-.012**.62)) for t in np.linspace(-1,1,11)];g+=fold(uf[k],z[k],q,A_,.0125*r.uniform(.85,1.35),(.22,.22))*ss(.30,.24,abs(uf[k]))
    for i in range(6):     # swags across the back
        zc=1.405-.050*i+r.normal(0,.013);A_=.0078*r.uniform(.25,1.2);lean=r.normal(0,.016)
        q=[(r.normal(0,.01)+.21*t,zc+(.075-.006*i)*abs(t)**1.9+lean*t) for t in (-1,-.7,-.35,0,.35,.7,1)];g+=fold(ub[k],z[k],q,A_,.014*r.uniform(.85,1.4),(.3,.3))*ss(.27,.20,abs(ub[k]))
    for i in range(34):    # gathers over the rope: short, different lengths
        u=(-.5+(i+r.uniform(-.35,.35))/34)*2*np.pi*.172;h=r.uniform(.035,.13);lean=r.normal(0,.02);uu=((uf[k]-u+np.pi*.172)%(2*np.pi*.172))-np.pi*.172;q=[(0,1.048),(lean*.4,1.048+h*.5),(lean,1.048+h)];g+=fold(uu,z[k],q,.0052*r.uniform(.6,1.3),.0085*r.uniform(.8,1.4),(.02,.6))
    fade=ss(1.040,1.056,z[k]);collar=ss(1.545,1.47,z[k]-.02*np.cos(a[k])*0);d[k]+=g*fade*collar*np.where(wrap[k],1,ss(1.24,1.34,z[k]))
    for sd,s in (('L',1),('R',-1)):
        k=np.flatnonzero(np.isin(m,[sd+'Sleeve',sd+'Cuff']));X,Y,Z=s*x[k]-.171,y[k],z[k];phi=np.arctan2(X,-Y);r=np.random.default_rng(31 if s>0 else 32);g=np.zeros(len(k));bent=ss(.02,-.05,Y)*ss(1.24,1.16,Z)
        up=.085*phi
        for i in range(7):   # crescents that slide down the upper arm and gather at the elbow
            z0=1.330-.036*i+r.normal(0,.006);c=r.normal(.2,.35);q=[(.085*(c+t),z0+(.030+.004*i)*(1-np.cos(t*1.1))) for t in np.linspace(-1.9,1.9,7)];w_=((up-.085*c+np.pi*.085)%(2*np.pi*.085))-np.pi*.085+.085*c;g+=fold(w_,Z,q,.0068*r.uniform(.7,1.25),.0125*r.uniform(.85,1.35),(.3,.3))*(1-bent)
        # drapes that fan from the elbow to the mouth of the sleeve
        th=np.arctan2(1.125-Z,-(Y-.055));rad=np.hypot(Y-.055,Z-1.125);sgn=np.where(X>0,1,-1)
        for i in range(9):
            t0=-.05+.155*i+r.normal(0,.035);w0=.055*r.uniform(.75,1.3);bow=r.normal(0,.12);u=(th-t0-bow*(rad-.15)*4*(rad-.15))/w0;g+=.0072*r.uniform(.6,1.2)*ss(.05,.13,rad)*(np.exp(-u**2)-.55*np.exp(-((u+1.3)/.65)**2))*bent*(.55+.45*np.where(X*r.choice([-1,1])>0,1,.4))
        lipd=None;d[k]+=g
    d+=.0011*noise(v,38)+.0006*noise(v,90,N2);return d
def main():
    q=np.load(OUT/'drape_mid.npz');v,f,m,w=q['v'],q['f'],q['m'],q['w'];b=mesh.kept(0);k=np.char.endswith(b[2],'Inside');ins_=mesh.clean(b[0],b[1][k],b[2][k],b[3])
    a_,b_,c_=f.T;e_,rev=np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0,return_inverse=True);i,j,k=np.split(rev.ravel()+len(v),3);f=np.vstack([np.c_[a_,i,k],np.c_[b_,j,i],np.c_[c_,k,j],np.c_[i,j,k]]);m=np.tile(m,4);v=np.vstack((v,v[e_].mean(1)));w=np.vstack((w,w[e_].mean(1)));import drape;from scipy.spatial import cKDTree;ri=drape.rim(v,f,m);hold=ss(.0,.03,cKDTree(v[ri]).query(v)[0]);v=drape.smooth(v,f,1,k=np.maximum(hold,.15));vm=np.empty(len(v),'U12');vm[f]=m[:,None];n=vnorm(v,f);inn=drape.inner(v,n,vm);d=.42*cloth_disp(v,vm);d=np.where(inn,.25*d,d)*(.12+.88*hold);v=v+n*d[:,None];v,f,m,w,_=drape.band(v,f,m,w,(.004,.012,.030,.062))
    parts=[(v,f,m,w,np.zeros((len(v),2)),np.array(['']*len(f)))]
    v,f,m,w=ins_;v,w,f,m=subdivide(v,w,f,m,3);v=v+vnorm(v,f)*(.0025*noise(v,22))[:,None];parts.append((v,f,m,w,np.zeros((len(v),2)),np.array(['']*len(f))))
    q=np.load(OUT/'skinhigh.npz');parts.append((q['v'].astype(float),q['f'].astype(int),q['m'].astype('U12'),q['w'].astype(float),np.zeros((len(q['v']),2)),np.array(['']*len(q['f']))))
    M=Mesh();skirt(M,1100,np.r_[np.linspace(0,5,190),np.linspace(5,11,170)[1:]],0,(90,[8,60,130,300,470,610]));i0=0
    l,v,f,w,uv,mp=M.p[0];n=vnorm(v,f);a=uv[:,0]*2*np.pi;z=v[:,2];r=np.random.default_rng(9);d=np.zeros(len(v))
    for i in range(34):      # narrower folds between the big ones; they start at the rope or at random heights and run out below
        c=(i+r.uniform(-.4,.4))/46*2*np.pi;top=r.choice([1.03,r.uniform(.35,.95),r.uniform(.35,.95)]);bot=top-r.uniform(.2,.75);lean=r.normal(0,.05);x=np.angle(np.exp(1j*(a-c-lean*(top-z))))*np.interp(z,[.0,.5,1.04],[.48,.21,.15]);wd=.0095*r.uniform(.8,1.7)*(1+.8*ss(1.0,.2,z));d+=.0052*r.uniform(.5,1.3)*ss(top+.005,top-.05,z)*ss(bot-.05,bot+.12,z)*(np.exp(-(x/wd)**2)-.5*np.exp(-((x+1.3*wd)/(.65*wd))**2))
    for i in range(30):      # limp dents where the hem drags
        c=r.uniform(0,2*np.pi);h=r.uniform(.03,.30);x=np.angle(np.exp(1j*(a-c)))*.36;q=(z-h-x*r.normal(0,.5))/r.uniform(.008,.016);d+=.0024*r.uniform(.4,1.2)*np.exp(-(x/r.uniform(.03,.08))**2)*(np.exp(-q**2)-.5*np.exp(-((q+1.3)/.65)**2))
    d+=.0012*noise(v,30)+.0006*noise(v,80,N2);d*=ss(1.055,1.02,z)*.35+.65
    parts.append((v+n*d[:,None],f,np.array([l]*len(f)),w,uv,mp and np.array([mp]*len(f))))
    l,v,f,w,uv,mp=M.p[1];parts.append((v,f,np.array([l]*len(f)),w,uv,np.array(['']*len(f))))
    M=Mesh()
    for s in 'LR':curtain(M,s,90,np.linspace(0,.305,110),False);fray(M,s,60)
    for l,v,f,w,uv,mp in M.p:
        d=.0022*noise(v,34)+.0016*np.sin(v[:,0]*210+6*noise(v,9)) if 'Tails' in l else 0*v[:,0];parts.append((v+vnorm(v,f)*d[:,None],f,np.array([l]*len(f)),w,uv,np.array([mp]*len(f))))
    M=Mesh();q=np.load(OUT/'skinhigh.npz');vee(M,(q['v'].astype(float),q['f'].astype(int),q['m'].astype('U12'),q['w'].astype(float)),4)
    for l,v,f,w,uv,mp in M.p:parts.append((v,f,np.array([l]*len(f)),w,uv,np.array([mp]*len(f))))
    M=Mesh();rope(M,900,30,(170,24),(90,24),True)
    for l,v,f,w,uv,mp in M.p:
        if mp=='rope':
            R=.0080;ph=2*np.pi*(uv[:,0]+uv[:,1]/.036);strand=abs(np.cos(1.5*ph))**.55;fine=np.sin(3*ph*4+uv[:,1]*900)*.12;v=v+vnorm(v,f)*(R*(.26*strand-.17+.05*fine*strand))[:,None]
        parts.append((v,f,np.array([l]*len(f)),w,uv,np.array([mp]*len(f))))
    M=Mesh();b=mesh.kept(0);hair(M,b,(330,np.linspace(.5,12,320)),[(*q[:6],150,44) for q in LOCKS],2.6,(110,24))
    for l,v,f,w,uv,mp in M.p:
        if mp:t,al=tone(mp,uv);t=np.where(al>40,t,140);v=v+vnorm(v,f)*np.maximum((t-140)/110*(.0026 if mp in ('strand','shell','tail') else .0013),-.0009 if mp in ('strand','shell','tail') else -.0002)[:,None]   # dark strands never deeper than the sheet is thick: its back came through as black slits
        parts.append((v,f,np.array([l]*len(f)),w,uv,np.array([mp]*len(f))))
    from scipy.spatial import cKDTree     # Astra's detailed hands, brought to the new size, weights from the game mesh
    v0,f0,m0,w0=mesh.kept_(0)
    for n_,s in (('Claw','L'),('Fist','R')):
        h=np.load(W/f'{n_}.npz');k=np.unique(f0[np.isin(m0,[s+q for q in ('Wrist','Palm','Digit','Nail')])]);d,i=cKDTree(v0[k]).query(h['v'],4);g=1/(d+1e-4)**2;ww=np.einsum('vk,vkj->vj',g/g.sum(1,keepdims=True),w0[k][i]);parts.append((mesh.bony(h['v'],s),h['f'],np.array([n_]*len(h['f'])),ww,np.zeros((len(h['v']),2)),np.array(['']*len(h['f']))))
    off=0;V=[];F=[];MM=[];Wt=[];U=[];MP=[]
    for v,f,m,w,uv,mp in parts:V.append(v);F.append(f+off);off+=len(v);MM.append(m);Wt.append(w.astype('f4'));U.append(uv);MP.append(mp)
    v,f,m,w,uv,mp=np.vstack(V),np.vstack(F),np.concatenate(MM),np.vstack(Wt),np.vstack(U),np.concatenate(MP);n=vnorm(v,f)
    from fk import G
    import posed
    p=posed.Pose(0);t,_=p.clip('Standing');Mt=(np.stack([p.W[q] for q in p.names],1)@p.ib)[0];X=np.zeros_like(v);C=posed.C
    for i in range(0,len(v),100000):
        T=np.tensordot(w[i:i+100000]/w[i:i+100000].sum(1,keepdims=True),Mt,1);X[i:i+100000]=np.einsum('vij,vj->vi',T,np.c_[v[i:i+100000]@C,np.ones(len(v[i:i+100000]))])[:,:3]@C.T
    np.savez(OUT/'high.npz',v=v.astype('f4'),f=f.astype('i4'),m=m,n=n.astype('f4'),x=X.astype('f4'),uv=uv.astype('f4'),map=mp);print('high',len(v),len(f),dict(zip(*[q.tolist() for q in np.unique(m,return_counts=True)])))
if __name__=='__main__':main()
