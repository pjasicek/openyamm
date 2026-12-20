"""World-space performance transfer. All channels start at a sampled donor take.
Distances in mm. Fit constraints in a chest frame before baking locals."""
from bind import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from functools import lru_cache

X,Y,Z=I
norm=np.linalg.norm
def axis(v,deg):return rot(v*np.radians(deg))
def ramp(x,a,b):return ease((x-a)/(b-a))
def window(x,a,b,c,d):return ramp(x,a,b)-ramp(x,c,d)
def rel(x,r,k,v):return x[k]+r[k]@(v-H[k])
def follow(x,r,k,p):return rel(x,r,p,H[k])
def frame(a,b):
    x=unit(a)
    z=unit(np.cross(x,b))
    return np.array([x,np.cross(z,x),z]).T

@lru_cache(None)
def take(role,alt=0):
    d=dict(np.load(work/f'{role}{alt}.npz'))
    grid=np.linspace(0,1,121)
    channels=[]
    for k in core:channels.append(np.c_[d[k],d['r'+k].reshape(121,-1)])
    src=np.stack(channels,1)
    if role in ('Standing','Walking','Jog'):
        smooth=gaussian_filter1d(src[:-1],3.5 if role!='Standing' else 1.5,axis=0,mode='wrap')
        return CubicSpline(grid,np.concatenate([smooth,smooth[:1]]),bc_type='periodic')
    return CubicSpline(grid,gaussian_filter1d(src,.84,axis=0,mode='nearest'))
def read(role,t,alt=0):
    phase=t
    if role=='Hit':
        # Leave time for the wide arm throw, compress the tail of the recovery.
        phase=np.interp(t,[0,.27,.54,1],[0,.23,.42,1])
    q=take(role,alt)(phase)
    p=dict(zip(core,q[:,:3]))
    r=dict(zip(core,Rotation.from_matrix(q[:,3:].reshape(-1,3,3)).as_matrix()))
    return p,r

# Support phase relative to the measured donor heel strikes. Lock the heel, sole then toe.
shoes=[np.array(sorted(i for i in feet if V[i,0]*s>0)) for s in (1,-1)]
def foot(role,t,n,p,alt):
    s=1-2*n
    a=sides[n]
    foot=H[a+'Foot']
    w=role=='Walking'
    stride=(1360 if w else 2730)*roles[role]/30
    start=(.764 if w else .245)
    u=(t-start+n*.5)%1
    stance=.546 if w else .366
    # Match the push and swing to the donor toe height and ankle rollout.
    f=p[a+'Foot']
    toe=p[a+'Toe0']
    f0=take(role,alt)(np.linspace(0,1,121))[:,core.index(a+'Foot'),:3]
    height=(f[2]-f0[:,2].min())/np.ptp(f0[:,2])
    rise=window(u,stance,stance+.185,.775,1)
    lift=(61 if w else 221)*rise*(.19+.81*height)*(.40+.60*sat((f[1]+138)/247))
    # Periodic heel-to-toe roll. Anchor at the measured pitch extrema but discard the
    # one-frame reversals of the imported foot. Keep all derivatives continuous across 0.
    pitch=roll(w)(u)
    R=axis(Z,-s*5)@rot(pitch*X)
    neutral=axis(Z,-s*5)
    q=V[shoes[n]]-foot
    z=-(q@R.T)[:,2].min()+lift
    def track(v,b):
        pivot=mix(np.array([0,72,-112]),np.array([28,-186,-103]),ease((b[2,1]+.06)/.13))
        return 23+stride*(v-stance*.5)+((neutral-b)@pivot)[1]
    y=track(u,R)
    if u>stance:
        # Cubic takeoff and heel approach with the same world velocity on each side.
        y0=track(stance,neutral@rot(X*roll(w)(stance)))
        y1=track(0,neutral@rot(X*roll(w)(0.)))
        h=(u-stance)/(1-stance)
        y=mix(y0,y1,ease(h))+stride*(1-stance)*h*(1-h)*(1-2*h)
        y+=rise*(f[1]-f0[:,1].mean())*.084
    return np.array([s*(105+rise*(f[0]-f0[:,0].mean())*.48),y,z]),R

@lru_cache(None)
def roll(w):
    if w:
        return CubicSpline([0,.12,.31,.43,.546,.68,.79,.911,1],[-.139,0,0,.045,.36,.605,.40,-.083,-.139],bc_type='periodic')
    return CubicSpline([0,.113,.21,.366,.52,.65,.82,.962,1],[-.145,0,.02,.43,.95,.71,.105,-.18,-.145],bc_type='periodic')

def knee(hip,ankle,a):
    # The pole lies in the foot's sagittal plane, including during toe-off.
    l1=norm(H[a+'Calf']-H[a+'Thigh'])
    l2=norm(H[a+'Foot']-H[a+'Calf'])
    d=ankle-hip
    h=norm(d)
    f=np.clip((l1*l1-l2*l2+h*h)/(2*h),0,l1)
    pole=unit(-Y+d*d[1]/(h*h))
    # A soft reach limit prevents a knee snap as the ankle crosses full extension.
    slack=l1+l2-h
    reach=l1+l2-10*np.logaddexp(0.,slack/10)
    bend=np.sqrt(max(0,l1*l1-((l1*l1-l2*l2+reach*reach)/(2*reach))**2))
    return mix(hip,ankle,l1/(l1+l2) if h>=l1+l2 else f/h)+pole*bend
def legs(x,r,role,t,p,q,alt,land):
    for n,a in enumerate(sides):
        s=1-2*n
        A,B,F,T0=[a+k for k in ('Thigh','Calf','Foot','Toe0')]
        hip=follow(x,r,A,'Spine')
        ankle=H[F]+np.array([-s*69,-13,0])
        R=axis(Z,-s*3)
        if role in ('Walking','Jog'):ankle,R=foot(role,t,n,p,alt)
        k=knee(hip,ankle,a)
        if role in ('Standing','Fidget'):
            k=mix((hip+ankle)*.5,k,.33)
        if role=='Death':
            u=ramp(t,.19,.44)
            thigh=unit(p[B]-p[A])
            shin=unit(p[F]-p[B])
            # Use the take's second kick. Settle the heels, with a little outward roll.
            ground=axis(Z,0)@axis(X,-90)
            fall=axis(Y,-s*12)@ground
            R=blend(R,blend(q[F],fall,ramp(t,.72,1)),u)
            low=-(V[shoes[n]]-H[F])@R.T
            z=low[:,2].max()+1
            aim=hip+thigh*373+shin*418
            aim[0]=s*max(s*aim[0],110)
            aim[2]=max(z,aim[2])
            ankle=mix(ankle,mix(aim,[s*157,hip[1]-786,z],ramp(t,.89,1)),u)
            ankle[2]=max(ankle[2],z)
            R=blend(R,fall,.36*window(t,.59,.72,.765,.856))
            ankle[2]=max(ankle[2],-((V[shoes[n]]-H[F])@R.T)[:,2].min())
            bend=mix(hip+thigh*373,(hip+ankle)*.5+Z*31,ramp(t,.87,1))
            k=mix(k,bend,u)
            k[0]=(hip[0]+ankle[0])/2
            k[2]=max(k[2],83)
        x[A],x[B],x[F]=hip,k,ankle
        base=r['Spine'] if role=='Death' else axis(Z,np.degrees(log(r['Spine'])[2])*.63)
        def aim(a,b):return swing(base@(H[b]-H[a]),x[b]-x[a])@base
        r[A],r[B],r[F]=aim(A,B),aim(B,F),R
        x[T0],r[T0]=follow(x,r,T0,F),R
        for j in range(3):
            key=a+'Knee'+str(j)
            x[key]=k
            r[key]=blend(r[A],r[B],(.12,.50,.88)[j])

def fall(x,r,role,t,land):
    for k,parent in [('Placket','Spine'),('PlacketTop','Spine3')]:
        x[k]=follow(x,r,k,parent)
        r[k]=r['Spine'] if role!='Hit' else blend(r['Spine'],r['Spine3'],.32)
    # Sweep back from the moving knot. Below it blend onto chest-space controls.
    base=r['Spine3']
    b=x['Spine3']
    motion=log(base.T@r['Head'])
    for j in range(10):
        k='Fall'+str(j)
        u=sat(j/5)
        offset=H[k]-H['Spine3']
        offset[2]-=[13,47,63,46,22,10,9,8,7,6][j]
        offset[0]+=(motion[2]*-38+motion[1]*-26)*u
        offset[1]+=[110,111,85,59,38,25,19,17,14,12][j]+(35*max(0,motion[0])+15*norm(motion))
        # Sweep the tail to one side as the back lands.
        if role=='Death':
            settle=ramp(t,.42,.71)
            offset[0]+=settle*(78+u*167+max(0,j-5)*22)
            offset[1]=mix(offset[1],98+u*19,settle)
            offset[1]-=ramp(t,.67,.825)*[7,22,32,17,10,9,7,5,4,3][j]
            offset[2]+=settle*(42+u*110+max(0,j-5)*13)
        x[k]=b+base@offset
        r[k]=base@axis(Y,-settle*[0,27,46,57,62,55,43,41,38,33][j]) if role=='Death' else base

def trunk(role,t,p,q,x,r,land,alt):
    # Match shoulder azimuth separately from the pelvis, including clavicle travel.
    sh=p['L UpperArm']-p['R UpperArm']
    yaw=np.arctan2(sh[1],sh[0])
    pitch=np.arctan2((p['Spine2']-p['Spine'])[1],(p['Spine2']-p['Spine'])[2])
    ref=take(role,alt)(0)[core.index('Spine'),:3]
    root=H['Spine']+1.09*(p['Spine']-ref)
    if role in ('Walking','Jog'):
        root=H['Spine']+1.06*(p['Spine']-[0,-5,944 if role=='Walking' else 986])
        if role=='Walking':
            root[0]+=(p['L Foot'][1]-p['R Foot'][1])*.062
            root[1]+=.31*(p['Spine2'][1]+49)
        else:
            root[1]+=.25*(p['Spine2'][1]+100)
            root[2]+=.19*(p['Spine2'][2]-1251)
        root[2]+=-10 if role=='Walking' else -58
    if role=='Standing':
        root+=.12*(p['Spine2']-take(role,alt)(0)[core.index('Spine2'),:3])
        yaw-=np.arctan2(*(take(role,alt)(0)[core.index('L UpperArm'),:2]-take(role,alt)(0)[core.index('R UpperArm'),:2])[::-1])
    if role=='Hit':
        yaw*=1.53
        origin=take(role,alt)(0)[core.index('Spine2'),:3] if alt else [0,12,1250]
        root+=(p['Spine2']-origin)*[.69,.13,1.52]
        root[2]-=26*window(t,.08,.27,.27,.56)
    if role=='Fidget':yaw=(yaw-np.radians(15))*.48
    if role=='Death':
        root[1]*=1.6
        root[2] =mix(root[2],139,land)
        yaw*=2.6
        root[1]+=848*ramp(t,.28,.707)
    for i,k in enumerate(spine):
        R=q[k]
        if role!='Death' and i==0:
            R=rot(log(R)*[.32,.42,.68])
        if role=='Standing':
            R=q[k]@read('Standing',0,alt)[1][k].T
        if role=='Fidget':
            R=R@read('Fidget',0,alt)[1][k].T
            if i<5:R=rot(log(R)*[.34,.23,.36])
            else:
                down=max(0,log(R)[0])
                R=rot(log(R)*[.53,.145,.16]+Z*(-.47*down))
        if role=='Hit':R=rot(log(R)*np.array([1.37,1,1.15]))
        if role=='Jog' and i==5:R=axis(X,-9)@R
        if role=='Walking' and i==5:R=blend(axis(X,-6)@R,r['Spine3'],.18)
        if role=='Death':R=blend(R,rot(Z*yaw)@axis(X,-90),land)
        if k=='Spine3':
            angle=np.arctan2(R[1,0],R[0,0])
            R=rot(Z*(yaw-angle))@R
        r[k]=R
        if i==0:x[k]=root
        else:
            prev=spine[i-1]
            link=H[k]-H[prev]
            q0=unit(p[k]-p[prev])
            if norm(q0)<.1:q0=r[prev]@Z
            v=unit(mix(q0,r[prev]@Z,.30))
            if role in ('Standing','Fidget'):v=unit(r[prev]@Z)
            if role=='Death':v=unit(mix(v,r[prev]@Z,land))
            x[k]=x[prev]+norm(link)*v
    if role=='Hit':
        kick=window(t,.052,.261,.261,.433)
        for k in spine[1:]:
            x[k]=root+axis(X,-17*(window(t,.05,.251,.251,.465)+.044*window(t,.217,.271,.271,.309)))@(x[k]-root)
            r[k]=axis(X,-13.1*kick)@r[k]
        head=log(r['Head'])
        head[0]=mix(head[0],np.radians(-50.35),window(t,.16,.272,.272,.34))
        r['Head']=rot(head)
    # Turn at the atlanto-occipital joint. The throat stretches under the moving jaw.
    base=r['Spine3']
    relhead=log(base.T@r['Head'])
    angle=norm(relhead)
    r['Head']=base@rot(relhead*min(1,.58/max(angle,1e-6)))
    x['Neck']=follow(x,r,'Neck','Spine3')+base@Z*min(6,angle*12)
    r['Neck']=blend(base,r['Head'],.43)
    x['Head']=follow(x,r,'Head','Spine3')+base@Z*min(11,angle*19)
    x['Scene Root']=follow(x,r,'Scene Root','Spine')
    r['Scene Root']=r['Spine']
    if role=='Death':
        x['Neck']+=base@np.array([0,-19,8])*norm(relhead)
        # Follow the landing through the neck until the knot rests just above the ground.
        rest=ramp(t,.76,.95)
        x['Neck']-=Z*20*rest
        x['Head']-=Z*31*rest
        r['Head']=r['Head']@axis(Z,-18*ramp(t,.655,.96))@axis(X,-9*rest)
        r['Neck']=blend(base,r['Head'],.43)
    return yaw

def fingers(x,r,a,s,curl):
    line=unit(H[a+'Pinky1']-H[a+'Index1'])
    for j,digit in enumerate(digits):
        prev=a+'Hand'
        for i,k in enumerate([a+digit+str(i) for i in (1,2,3)]):
            x[k]=follow(x,r,k,prev)
            if j:
                angle=mix((43,55,26)[i],(53,56,48)[i],ramp(curl,.5,.95))*(.95+.025*j)
                R=axis(line,s*angle*curl)
            else:
                R=axis(unit([-.05,s*.37,.65]),s*(-5,3,7)[i]*curl)
                target=rot(np.radians([(3,6,21)[i],s*(-20,38,-4)[i],s*(43,10,8)[i]]))
                R=blend(R,target,ramp(curl,.5,.95))
            r[k]=r[prev]@R
            prev=k

def arms(x,r,role,t,p,q,land,alt):
    body=r['Spine3']
    for n,a in enumerate(sides):
        s=1-2*n
        A,B,F,D=[a+k for k in ('Clavicle','UpperArm','Forearm','Hand')]
        x[A]=follow(x,r,A,'Spine3')
        r[A]=body
        x[B]=follow(x,r,B,'Spine3')
        x[B]+=body@np.array([s*(12 if role in ('Standing','Fidget') else 24),0,0])
        sh=p[B]-(p['L UpperArm']+p['R UpperArm'])*.5
        u=unit(p[F]-p[B])
        f=unit(p[D]-p[F])
        if role in ('Standing','Fidget'):
            rest=take(role,alt)(0)[core.index(B),:3]
            x[B]+=(p[B]-rest)*[.18,.18,.17]
            x[B][2]=x['Spine3'][2]+(p[B][2]-rest[2])*.086
            u=unit([s*.278,.034+.35*u[1],-.96])
            f=unit([s*.158,-.15+.36*f[1] if s>0 else -.15+.23*f[1],-.88])
        else:
            x[B][2]+=sh[2]*.24*(1-land)
        if role in ('Walking','Jog'):
            u[0]=s*max(.25,u[0]*s)
            u=unit(u)
            f=unit(f)
        if role=='Hit':
            spread=sat((s*p[D][0]-340)/251)
            u=unit(mix(u,[s,0,.08],.78*spread))
            f=unit(mix(f,[s,0,.025],.65*spread))
        if role=='Death':
            u=unit(mix(u,[s,-.1,-.17],land*.67))
            f=unit(mix(f,[s,.29,-.06],land*.75))
            settle=ramp(t,.69,.97)
            tilt=19 if s>0 else 13
            u=unit(mix(u,body@axis(Y,s*tilt)@[s,.19,0],settle))
            reach=tilt-(31 if s>0 else 15)
            f=unit(mix(f,body@axis(Y,s*reach)@[s,.06,0],settle))
        x[F]=x[B]+u*norm(H[F]-H[B])
        x[D]=x[F]+f*norm(H[D]-H[F])
        if role=='Death':
            x[F][2]=max(x[F][2],116)-ramp(t,.73,.96)*22
            x[D][2]=max(x[D][2],102)-ramp(t,.73,.96)*29
            x[D][2]+=(11 if s>0 else 10)*ramp(t,.794,.949)
        # Ease the donor's raised wrist toward the outward side of the hilt.
        if role=='Fidget' and n:
            rise=sat((p[D][2]-take(role,alt)(0)[core.index(D),2])/314)
            reach=ease(rise)
            goal=rel(x,r,'Spine',[-252,-222,1115])
            x[D]=mix(x[D],goal,reach)
            x[F]=mix(x[F],x[B]+body@[-153,30,-195],reach)
        # Pass outside the dagger on both the inward and outward swings.
        for k,radius in [(F,240),(D,304 if n else 253)]:
            dist=x[k]-x['Spine']
            weight=sat((368-abs(dist[1]))/135)*sat((1320-x[k][2])/183)
            if role=='Fidget' and n:weight*=1-reach
            x[k][0]+=s*weight*max(0,radius-dist[0]*s)
        # Bring the shoulder joint under its deltoid, leaving the donor's elbow and hand targets intact.
        low=ease((.84-s*(body.T@u)[0])/.59)
        x[B]+=body@X*s*low*(26 if role in ('Standing','Fidget') else 17)
        upper=unit(x[F]-x[B])
        fore=unit(x[D]-x[F])
        bend=np.arccos(np.clip(dot(upper,fore),-1,1))
        if bend<.235 or bend>1.41:
            x[D]=x[F]+rot(unit(np.cross(upper,fore))*(np.clip(bend,.235,1.41)-bend))@(x[D]-x[F])
        r[B]=swing(body@(H[F]-H[B]),x[F]-x[B])@body
        r[F]=swing(body@(H[D]-H[F]),x[D]-x[F])@body
        r[D]=swing(r[F]@(H[a+'Middle1']-H[D]),x[D]-x[F])@r[F]
        twist=unit(x[D]-x[F])
        spin=np.clip(log(q[D]@q[F].T)@twist,-.44,.44)*.42
        r[D]=rot(twist*spin)@r[D]
        for j in range(2):
            k=a+'Twist'+str(j)
            x[k]=mix(x[F],x[D],.4+.4*j)
            r[k]=rot(twist*spin*(.4+.4*j))@r[F]
        # Round the elbow about its own centre. Carry twist through the two bracer rings.
        for j,fraction in enumerate((.21,.56,.88)):
            k=a+'Elbow'+str(j)
            x[k]=x[F]
            r[k]=blend(r[B],r[F],fraction)
        # Keep the band centred on the shaft. Share the upward swing with the lower armhole.
        ux,uy,uz=body.T@upper
        close=ease((.44-s*ux)/.24)
        arm=blend(r[B],body,.12*close)
        raise_arm=ease((uz+.85)/1.22)
        # Lift the outer deltoid and carry the band out as the upper arm passes horizontal.
        lift=ease((uz+.54)/.87)
        k=a+'Bicep'
        x[k]=x[B]-upper*(27*raise_arm)+body@np.array([s*(4*close+20*lift),0,-13*close])
        r[k]=arm
        for j,frac in enumerate([.0,.045,.086,.17,.42,.73]):
            k=a+('Rim' if j==0 else 'Cap'+str(j-1))
            turn=blend(body,arm,frac)
            x[k]=mix(follow(x,r,B,'Spine3'),x[a+'Bicep'],frac)+turn@(H[k]-H[B])
            x[k]+=body@X*s*[0,1.4,2,-3,-9,-4][j]
            if role in ('Standing','Fidget'):x[k]-=body@X*s*[0,1,1,1,4,6][j]
            x[k]+=body@Z*([0,0,0,7,12,10][j]*raise_arm+[6,6,6,9,27,21][j]*lift)
            r[k]=turn
        k=a+'Axilla'
        r[k]=r[a+'Cap1']
        x[k]=follow(x,r,k,a+'Cap1')+body@np.array([s*(.5+45*raise_arm+4*lift),
                                                       uy*(7+33*ease((abs(uy)-.45)/.33)),43*raise_arm+10*lift])
        curl={'Standing':.24,'Walking':.29,'Jog':.58,'Hit':.10,'Death':.16,'Fidget':.23}[role]
        fingers(x,r,a,s,curl)

def transfer(role,t,alt=0):
    p,q=read(role,t,alt)
    land=ramp(t,.55,.78) if role=='Death' else 0
    x,r={},{}
    trunk(role,t,p,q,x,r,land,alt)
    legs(x,r,role,t,p,q,alt,land)
    arms(x,r,role,t,p,q,land,alt)
    fall(x,r,role,t,land)
    return np.array([x[k] for k in keys]),np.array([r[k] for k in keys])
def poses(role,alt=0,steps=None):
    if role=='Dead':
        data=np.load(work/'Death_poses.npz')
        x,r=data['X']*1000,data['R']
        return [np.repeat(q[-1:],61,0) for q in (x,r)]
    t=np.linspace(0,1,steps or roles[role]*2+1)
    x,r=map(np.array,zip(*(transfer(role,u,alt) for u in t)))
    if role in ('Standing','Walking','Jog'):
        x[-1],r[-1]=x[0],r[0]
    else:
        a,b=transfer('Standing',0)
        fade=ramp(t,0,.094 if role!='Fidget' else .17)
        if role!='Death':fade-=ramp(t,.84,1)
        x=mix(a,x,fade[:,None,None])
        r=blend(b,r,fade[:,None])
        for j,k in enumerate(keys):
            if any(u in k for u in digits):
                h=parent[j]
                x[:,j]=x[:,h]+mv(r[:,h],H[k]-heads[h])
    if role=='Death':
        for j in range(len(x)):
            v=skin(x[j],r[j])
            x[j,:,2]+=max(.05-v[:,2].min(),0) if j else 0
    return x,r
def save(role,x,r):
    v=np.array([skin(a,b) for a,b in zip(x,r)],np.float32)
    print(role,'floor',v[:,:,2].min(1).min(),v[:,:,2].min(1).max(),'crown',v[0,:,2].max(),flush=True)
    np.save(work/(role+'_skin.npy'),v)
    np.savez(work/(role+'_poses.npz'),X=x/1000,R=r)
def pack():
    data=dict(names=[full(k) for k in keys],parent=parent,h=heads/1000,basis=axes,weights=W)
    for role in roles:
        for key,d in np.load(work/(role+'_poses.npz')).items():data[role+key]=d
    np.savez(work/'motion.npz',**data)
if __name__=='__main__':
    for role in sys.argv[1:] or roles:
        save(role,*poses(role))
    pack()
