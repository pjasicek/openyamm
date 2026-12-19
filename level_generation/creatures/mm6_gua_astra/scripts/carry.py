"""Two-arm reach, pole roll and clearance solved together over the installed MM9 trajectories."""
from stance import *
from scipy.linalg import solveh_banded
windows={'Attack':(.20,.27,.47,.54),'Attack2':(.27,.34,.43,.49)}
gaits=['Walking','Walk2','Running','Jog']
def mag(v):return np.sqrt(np.maximum(1e-10,(v*v).sum(-1)))
def norm(v):return v/mag(v)[...,None]
def dot(a,b):return (a*b).sum(-1)
def trans(a):return a.swapaxes(-1,-2)
def mv(R,v):return np.einsum('...ij,...j->...i',R,v)
def negative(x):return np.minimum(x,0.)
def positive(x):return np.maximum(x,0.)
def smooth(X,sigma=1.5):return gaussian_filter1d(X,sigma,axis=0,mode='nearest')

def solve_batch(x,res,smoothing):
    # Independent spatial constraints and a second-difference penalty. The normal equations
    # have two off-diagonal blocks on each side so even a long clip fits one small band.
    n,m=x.shape
    D=np.diff(np.eye(n),2,axis=0)
    cost=D.T@D
    def loss(x):
        return np.sum(res(x)**2)+np.sum(((D@x)*smoothing)**2)
    cur=loss(x)
    damp=.7
    r,c=np.tril_indices(m)
    for it in range(32):
        e=res(x)
        J=np.stack([(res(x+dx)-e)/.05 for dx in .05*np.eye(m)],1)
        M=J@trans(J)+damp*np.eye(m)
        rhs=-mv(J,e)-cost@x*smoothing**2
        band=np.zeros((2*m+1,n*m))
        band[(r-c)[None,:],m*np.arange(n)[:,None]+c]=M[:,r,c]
        for j in range(3):band[j*m,:(n-j)*m]+=(np.diag(cost,j)[:,None]*smoothing**2).ravel()
        dx=solveh_banded(band,rhs.ravel(),lower=True,check_finite=False).reshape(n,m)
        for t in (1,.5,.25,.125,.0625):
            val=loss(x+t*dx)
            if val<cur:break
        else:
            damp*=5
            continue
        x=x+t*dx
        if cur-val<cur*.00001:break
        cur=val
        damp=max(.035,damp*.6) if t>=.5 else damp*2
    return x

def pose_arms(poses):
    role=poses[0].role
    f=np.array([p.f for p in poses])
    n=len(f)
    attack=role in windows
    gait=role in gaits
    death=role in ['Death','Dead']
    def joint(k):return np.stack([p.X[k] for p in poses])
    def old(k):return np.stack([p.old(k)[0] for p in poses])
    def mat(k):return np.stack([p.R[k] for p in poses])
    body=mat('Spine2')
    chest=joint('Spine2')
    S,U=joint('R UpperArm'),joint('L UpperArm')
    E=old('R Forearm')+[0,-35,16]
    L=old('L Forearm')+[0,-35,16]
    Y=old('L Hand')+[30,-33,-14]
    B=np.stack([p.orig[11,:,:3]@propR.T for p in poses])
    B=Rotation.from_matrix(B).as_matrix()
    G=old('Xbase')+B[:, :,2]*860-B@propX
    up=rot([0,0,-1.25])
    down=np.array([p.down for p in poses])
    grip=np.zeros(n)
    height=np.full(n,965.)
    if attack:
        t0,t1,t2,t3=windows[role]
        grip=ease((f/30-t0)/(t1-t0))*ease((t3-f/30)/(t3-t2))
        B=Rotation.from_matrix(smooth(B,1.8)).as_matrix()
        E,L,Y,G=[smooth(q,2.1) for q in (E,L,Y,G)]
    if not gait:
        blendin=ease(f/5)
        if not death:blendin*=ease((roles[role]-f)/5)
        if role in ['Standing','Fidget']:blendin*=0
        if role=='Dead':blendin[:]=1
        if death:
            blendin*=.45
            blendin*=1-ease((f-8)/12)
        for i,t in enumerate(blendin):
            B[i]=blend(up,B[i],t)
            G[i]=mix(np.array([-427,-307,965.]),G[i],t)
    if gait:
        G[:,0]=np.minimum(-377,G[:,0]-33)
        height[:]=860
    else:
        height-=105*blendin
    if attack:
        Y[:,0]+=positive(326-Y[:,0])*(ease((f/30-t3)/.13)+ease((t0-f/30)/.17))
    if not attack:
        Y[:,0]=np.maximum(Y[:,0],325.)
        L[:,0]=np.maximum(L[:,0],288.)
    if death:
        fall=ease((f-18)/17) if role=='Death' else np.ones(n)
        for i,t in enumerate(fall):
            # Axe flats land beside the outstretched arm.
            B[i]=blend(B[i],rot([-1.623,0,0])@rot([0,0,-np.pi]),t)
            G[i]=mix(G[i],np.array([-726.,280,49.5]),t)
            E[i]=mix(E[i],np.array([-450,398,96]),t)
            L[i]=mix(L[i],np.array([380,320,86]),t)
            Y[i]=mix(Y[i],np.array([532,172,37]),t)
    angles=np.full(n,.40)
    if gait:angles[:]=.20
    if attack:angles+=.47*grip
    if death:angles*=1-fall
    gap=np.full(n,302. if role=='Attack' else 185.)
    base=np.column_stack([G,E,Y,L,np.zeros_like(G),angles*100,np.zeros(n),gap])
    # Reference capsules span pelvis, split, sternum, face and the two shoulders.
    hubs=np.stack([joint('Pelvis'),joint('Pelvis')+mat('Pelvis')[:,:,2]*151,chest,
                   chest+body[:,:,2]*94,joint('Head')+mat('Head')[:,:,2]*79,S,U],1)
    radii=np.array([214,189,190,183,165,101,101])
    headSamples=np.array([[-313,0,1450],[-162,0,1450],[0,0,1310],[0,0,1490],[0,0,1635],[125,0,1450],
                          [207,0,1460],[183,0,1260],[155,0,1640]])
    jointK=joint('R Calf')
    def layout(x):
        g,e,y,l=x[:,:3],x[:,3:6],x[:,6:9],x[:,9:12]
        b=rot(x[:,12:15]/160*(blendin[:,None] if not gait else 1))@B
        u=b[:,:,2]
        frames=[]
        for sign,i in [(-1,15),(1,16)]:
            theta=x[:,i,None]/100
            h=np.cos(theta)*b[:,:,0]+np.sin(theta)*b[:,:,1]
            N=sign*np.cross(h,-u)
            frames.append(np.stack([-u,N,h],2))
        qr,ql=frames
        w=g-qr@handle
        ylock=g-u*x[:,17,None]-ql@handle
        if attack:
            # Slide into contact from the palm side, then fold the fingers.
            approach=ease((f/30-t0+.085)/.09)*ease((t3+.085-f/30)/.09)
            offset=np.interp(grip,[0,.15,.5,.75,.9,1],[72,44,19,8,2,0])
            along=np.interp(grip,[0,.15,.5,.75,.9,1],[-22,-11,-1,0,0,0])
            y=mix(y,ylock+ql[:,:,1]*offset[:,None]+ql[:,:,2]*along[:,None],approach[:,None])
        return g,e,w,l,y,b,qr,ql
    def residual(x):
        g,e,w,l,y,b,qr,ql=layout(x)
        u=b[:,:,2]
        energy=[(x-base)*np.array([.85,.85,.85,.58,.58,.58,.6,.6,.6,.58,.58,.58,1.65,1.65,1.65,.85,.48,.54])]
        def limit(a,k):energy.append(a.reshape(n,-1)*k)
        if not gait:
            limit(x[:,12:15]*(1-blendin[:,None]),8)
            limit((g[:,2]-965)*(1-blendin)*(1-fall if death else 1)**4,10)
        if death:
            limit((x-base)*fall[:,None]**4,6)
            # Swing the ferrule outside the kicking right ankle.
            limit(positive(g[:,0]-u[:,0]*height+353)*fall,12)
        for j,(s,z,t,q,weight) in enumerate([(S,e,w,qr,1.),(U,l,y,ql,grip)]):
            arm=z-s
            lower=t-z
            limit(mag(arm)-281,14 if death else 7)
            limit(mag(lower)-230,14 if death else 7)
            limit(negative(dot(norm(arm),norm(lower))+.18),1300)
            limit(negative(dot(norm(lower),q[:,:,2])-.83)*weight,320)
            limit(negative(dot(norm(lower),q[:,:,2])-.71)*weight,1900)
            local=mv(trans(body),arm)
            limit(negative(local[:,0]*(2*j-1)+.06*np.abs(local[:,1])-126),17)
            limit(negative(-local[:,2]+5),9)
            limit(negative(mag(z[:,None]-hubs[:,:5])-radii[:5]-59),5)
            limit(negative(mag(t[:,None]-hubs)-radii-53),6)
            limit(negative(mag((z+t)[:,None]*.5-hubs)-radii-44),5)
            limit(negative(mag(np.cross(z-g,u))-98),4)
            limit(negative(mag(np.cross((z+t)*.5-g,u))-83),5)
            limit(negative(mag(np.cross(t-g,u))-71),4)
        limit(negative(mag(w-y)-121),4)
        limit(negative(mag(w-l)-134),5)
        limit(negative(mag(y-e)-134),5)
        limit(negative(mag((w+e-y-l)*.5)-129),6)
        limit(negative(mag(e-l)-155),3)
        limit(negative(x[:,17]-157),9)
        limit(negative(mag(np.cross(hubs-g[:,None],u[:,None]))-radii-37),5)
        top=g[:,None]+headSamples@trans(b)-u[:,None]*height[:,None,None]
        limit(negative(mag(top[:,:,None]-hubs[:,None])-radii-76),3)
        if role=='Attack2':
            knee=jointK
            limit(negative(mag(np.cross(knee-g,u))-153),10)
            limit(negative(mag(top-hubs[:,4:5])-290),7)
            limit(negative(mag(np.cross(hubs[:,0]-g,u))-282),10)
        limit(negative(top[:,:,2]-8)*(1-down[:,None]),3)
        limit(negative(g[:,2]-height*u[:,2]),8)
        return np.concatenate(energy,1)
    sm=np.array([5]*12+[5]*3+[6]*2+[3])
    x=solve_batch(base,residual,sm)
    g,e,w,l,y,b,qr,ql=layout(x)
    if role in gaits+['Standing']:
        # Equalise the seam over four keys on either side while preserving cyclic velocities.
        for arr in [g,e,w,l,y,b,qr,ql]:
            diff=arr[-1]-arr[0]
            for j in range(5):
                arr[j]+=.5*diff*ease(1-j/5)
                arr[-1-j]-=.5*diff*ease(1-j/5)
        for arr in [b,ql]:arr[:]=Rotation.from_matrix(arr).as_matrix()
        qr[:]=-Rotation.from_matrix(-qr).as_matrix()
        w[:]=g-qr@handle
    for i,p in enumerate(poses):
        if role in ['Standing','Fidget']:
            b[i]=up
            g[i,2]=height[i]
            w[i]=g[i]-qr[i]@handle
        # Roll just Xbase about the shaft line. Its origin is 106 mm off-axis.
        # Fade out before either support hand closes or the falling blade lands.
        weapon=b[i]
        if not gait and role!='Dead':
            t=1.
            if role in ('Attack','Attack2','Hit','Death'):
                # The back spike has to clear the shoulder before it sweeps across.
                start,end={'Attack':(4,8),'Attack2':(.75,5.25),'Hit':(0,8),'Death':(13,25)}[role]
                t=1-ease((f[i]-start)/(end-start))
                if role=='Attack2':
                    t-=.26*ease((f[i]-5)/2.5)*ease((10-f[i])/2.5)
                if not death:t+=ease(1-(roles[role]-f[i])/8)
            weapon=weapon@rot([0,0,(1.25-np.pi)*t])
        p.weapon(weapon,g[i],height[i])
        p.arm(1,e[i],w[i],qr[i],1.)
        natural=swing(body[i]@(H['L Hand']-H['L Forearm']),y[i]-l[i])@body[i]@hands[0]
        if death:natural=blend(natural,rot([-np.pi/2,0,0])@hands[0],fall[i])
        if attack:
            reach=ease((f[i]/30-t0+.12)/.15)*ease((t3+.12-f[i]/30)/.15)
            natural=blend(natural,ql[i],reach)
        if role=='Attack2':
            y[i,1]-=82*np.exp(-((f[i]-16)/.94)**2)*ease((f[i]/30-t3)/.025)
        if role in ['Attack','Hit']:
            extra=35*ease((5-f[i])/4)
            if role=='Attack':extra+=45*ease((f[i]-18)/4)
            y[i,0]+=extra
            l[i,0]+=extra*.42
        p.arm(0,l[i],y[i],natural,grip[i])
    return x
