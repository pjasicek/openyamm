"""World-space performance transfer. All channels start at a sampled donor take.
Distances in mm. Fit constraints in a chest frame before baking locals."""
from bind import *
import grip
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
        src[[0,-1]]=src[[0,-1]].mean(0)
    samples=gaussian_filter1d(src,.84,axis=0,mode='nearest')
    if role=='Hit':
        # The return from the throw changes shoulder direction abruptly in the nobleman take.
        weight=window(grid,.32,.41,.54,.66)
        samples=mix(samples,gaussian_filter1d(src,3.8,axis=0),weight[:,None,None])
    return CubicSpline(grid,samples)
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
    stride=1330 if w else 2650*roles['Jog']/30
    start=(.756 if w else .222) if alt==0 else strike(role,alt)
    u=(t-start+n*.5)%1
    stance=.522 if w else .405
    # Match the push and swing to the donor toe height and ankle rollout.
    f=p[a+'Foot']
    toe=p[a+'Toe0']
    f0=take(role,alt)(np.linspace(0,1,121))[:,core.index(a+'Foot'),:3]
    height=(f[2]-f0[:,2].min())/np.ptp(f0[:,2])
    rise=window(u,stance,stance+.185,.775,1)
    lift=(61 if w else 221)*rise*(.19+.81*height)*(.40+.60*sat((f[1]+138)/247))
    tilt=np.arctan2(toe[1]-f[1],f[2]-toe[2])
    pitch=(-.18 if w else -.21)*(1-ramp(u,0,.076))
    pitch+=(.33 if w else .44)*ramp(u,stance-.128,stance)
    toeup=np.clip(tilt+.55,-.15,.56 if w else .82)*sat((f[1]+160)/340)
    pitch=mix(pitch,toeup,ramp(u,stance,stance+.12))
    pitch=mix(pitch,-.18 if w else -.21,ramp(u,.735,.963))
    R=axis(Z,-s*3.5)@rot(pitch*X)
    neutral=axis(Z,-s*3.5)
    q=V[shoes[n]]-foot
    z=-(q@R.T)[:,2].min()+lift
    def track(v,b):
        pivot=q[np.argmin((q@b.T)[:,2])]
        return 37+stride*(v-stance*.5)+((neutral-b)@pivot)[1]
    y=track(u,R)
    if u>stance:
        # Cubic takeoff and heel approach with the same world velocity on each side.
        y0=track(stance,neutral@rot(X*(.33 if w else .44)))
        y1=track(0,neutral@rot(X*(-.18 if w else -.21)))
        h=(u-stance)/(1-stance)
        y=mix(y0,y1,ease(h))+stride*(1-stance)*h*(1-h)*(1-2*h)
        y+=rise*(f[1]-f0[:,1].mean())*.084
    return np.array([s*(100+rise*(f[0]-f0[:,0].mean())*.48),y,z]),R

@lru_cache(None)
def strike(role,alt):
    q=take(role,alt)(np.linspace(0,1,121))[:,core.index('L Foot')]
    return q[:,1].argmin()/120

def knee(hip,ankle,a):
    # The pole lies in the foot's sagittal plane, including during toe-off.
    l1=norm(H[a+'Calf']-H[a+'Thigh'])
    l2=norm(H[a+'Foot']-H[a+'Calf'])
    d=ankle-hip
    h=norm(d)
    f=np.clip((l1*l1-l2*l2+h*h)/(2*h),0,l1)
    pole=unit(-Y+d*d[1]/(h*h))
    return mix(hip,ankle,l1/(l1+l2) if h>=l1+l2 else f/h)+pole*np.sqrt(max(0,l1*l1-f*f))
def legs(x,r,role,t,p,q,alt,land):
    for n,a in enumerate(sides):
        s=1-2*n
        A,B,F,T0=[a+k for k in ('Thigh','Calf','Foot','Toe0')]
        hip=follow(x,r,A,'Spine')
        ankle=H[F]+np.array([-s*79,0,0])
        R=axis(Z,-s*2)
        if role in ('Walking','Jog'):ankle,R=foot(role,t,n,p,alt)
        if role=='Standing':
            hip[2]=ankle[2]+820.9
        k=knee(hip,ankle,a)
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
            aim=hip+thigh*376+shin*450
            aim[0]=s*max(s*aim[0],110)
            aim[2]=max(z,aim[2])
            ankle=mix(ankle,mix(aim,[s*157,hip[1]-808,z],ramp(t,.89,1)),u)
            ankle[2]=max(ankle[2],z)
            bend=mix(hip+thigh*376,(hip+ankle)*.5+Z*14,ramp(t,.87,1))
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
            r[key]=blend(r[A],r[B],(.25,.58,.68)[j])

def cloth(x,r,role,t,land):
    # The centre seam averages both thighs. Lateral and back panels follow the nearer leg.
    for a in sides:
        A=a+'Thigh'
        for part in 'FSB':
            k='Skirt'+part+a[0]
            for j in range(2):
                b=k+'2'*j
                base=r['Spine']
                swing_x=log(base.T@r[A])[0]
                other=log(base.T@r[('R ' if a=='L ' else 'L ')+'Thigh'])[0]
                tilt=np.clip((swing_x+other)*.5+np.clip((swing_x-other)*.43,-.205,.205),-1.15,.57)
                frac=(0,.35)[j]
                turn=base@rot(X*tilt*frac)
                anchor=H[A]
                x[b]=rel(x,r,'Spine',anchor)+turn@(H[b]-anchor)
                r[b]=turn
                if j and part in 'FB':
                    # Give the leading and trailing edges clearance as the centre seam opens.
                    bulge=abs(tilt)*(1 if part=='B' else -1)
                    x[b]+=base@Y*(bulge*18+(1 if part=='B' else -1)*abs(other-swing_x)*10)
    for part in 'LBR':
        for j in range(2):
            b='Hair'+part+str(j)
            x[b]=follow(x,r,b,'Head')
            r[b]=r['Head']
    b='Belt hanger'
    x[b]=follow(x,r,b,'Spine')
    r[b]=r['Spine']
    if role=='Death':
        # The hanging scabbard swings away from the back as it comes down to the ground.
        u=ramp(t,.28,.7)
        r[b]=r[b]@axis(X,-19*u)@axis(Y,-28*u)
        x[b]+=r['Spine']@np.array([53,34,0])*u
        x[b][2]-=36.1*ramp(t,.73,1)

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
        root[2]+=3 if role=='Walking' else -39
    if role=='Standing':
        root+=.27*(p['Spine2']-take(role,alt)(0)[core.index('Spine2'),:3])
        yaw-=np.arctan2(*(take(role,alt)(0)[core.index('L UpperArm'),:2]-take(role,alt)(0)[core.index('R UpperArm'),:2])[::-1])
    if role=='Hit':
        yaw*=1.53
        origin=take(role,alt)(0)[core.index('Spine2'),:3] if alt else [0,12,1250]
        root+=(p['Spine2']-origin)*[.69,.13,1.52]
        root[2]-=26*window(t,.08,.27,.27,.56)
    if role=='Fidget':
        yaw*=1.24
        root+=.22*(p['Spine2']-take(role,alt)(0)[core.index('Spine2'),:3])
    if role=='Death':
        root[1]*=1.6
        root[2]=mix(root[2],139,land)
        yaw*=2.95
        root[1]+=848*ramp(t,.28,.707)
    for i,k in enumerate(spine):
        R=q[k]
        if role!='Death' and i==0:
            R=rot(log(R)*[.32,.42,.68])
        if role=='Standing':
            R=q[k]@read('Standing',0,alt)[1][k].T
        if role=='Fidget' and i>=4:R=rot(log(R)*[.75,.9,1.26])
        if role=='Hit':R=rot(log(R)*np.array([1.37,1,1.15]))
        if role in ('Walking','Jog') and i==5:R=axis(X,-9)@R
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
            if role=='Standing':v=unit(r[prev]@Z)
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
    x['Neck']=follow(x,r,'Neck','Spine3')+base@Z*min(24,angle*51)
    r['Neck']=blend(base,r['Head'],.43)
    x['Head']=follow(x,r,'Head','Spine3')+base@Z*min(49,angle*92)
    if role in ('Hit','Death'):
        lean=log(base.T@r['Head'])
        x['Head']+=base@Z*max(0,-lean[0])*42
    x['Scene Root']=follow(x,r,'Scene Root','Spine')
    r['Scene Root']=r['Spine']
    if role=='Death':
        x['Neck']+=base@np.array([0,-19,8])*norm(relhead)
        r['Head']=r['Head']@axis(Z,7*ramp(t,.655,.96))
        x['Head']+=base@Z*land*11
        r['Neck']=blend(base,r['Head'],.43)
    # Resolve the animation around the skull base, with game look pivots lower in the throat.
    x['Neck']+=(r['Neck']-base)@np.array([0,-5,39])-r['Neck']@Z*15
    x['Head']+=(r['Head']-base)@np.array([0,-5,-20])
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

def arms(x,r,role,t,p,q,land,alt,audition):
    body=r['Spine3']
    for n,a in enumerate(sides):
        s=1-2*n
        A,B,F,D=[a+k for k in ('Clavicle','UpperArm','Forearm','Hand')]
        x[A]=follow(x,r,A,'Spine3')
        r[A]=body
        x[B]=follow(x,r,B,'Spine3')
        # Scale the clavicle's vertical motion, keeping the relaxed stance level.
        sh=p[B]-(p['L UpperArm']+p['R UpperArm'])*.5
        if role=='Standing':
            rest=take('Standing',alt)(0)[core.index(B),:3]
            x[B]+=np.array([s*16,0,0])+(p[B]-rest)*[.56,.62,.65]
            x[B][2]=x['Spine3'][2]+7+(p[B][2]-rest[2])*.34
        else:
            x[B][2]+=sh[2]*.55*(1-land)
            x[B]+=body@np.array([s*16,0,0])
        u=unit(p[F]-p[B])
        f=unit(p[D]-p[F])
        if role=='Standing':
            u=unit([s*.155,.106,u[2]])
            f=unit([s*.165,-.175,f[2]])
        if role in ('Walking','Jog'):
            u[0]=s*max(.175,u[0]*s)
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
        if role!='Death' or land<.5:
            # Give the bare arm room past the hips during the backswing.
            for k,reach in [(F,289 if s==1 else 267),(D,326 if s==1 else 254)]:
                if role=="Standing":continue
                dist=x[k]-x['Spine']
                weight=sat((410-abs(dist[1]))/135)*sat((1250-x[k][2])/120)
                if dist[0]*s<reach:
                    x[k][0]+=s*weight*(reach-dist[0]*s)
        if role in ('Walking','Hit') and s==1:
            edge=rel(x,r,'Spine',np.array([194,-86,1040]))
            for k in (F,D):
                x[k][0]+=max(0,edge[0]+142-x[k][0])*ease((325-abs(x[k][1]-edge[1]))/150)*ease((1320-x[k][2])/180)
        if role!='Standing':
            arm=unit(x[F]-x[B])
            v=unit(x[D]-x[F])
            bend=np.arccos(np.clip(v@arm,-1,1))
            if bend<.235:
                x[D]=x[F]+rot(unit(np.cross(arm,v))*(.235-bend))@(x[D]-x[F])
        hold=role=='Fidget' and s==1 and alt==3 and not audition
        if hold:
            # Segments of the guard take with the wrist level with the belt.
            align=window(t,.09,.28,.785,.945)
            close=window(t,.23,.405,.68,.85)
            wrist,grasp=grip.fit(45.76,81.71,73.54,48.06)
            grasp=r['Spine']@rot(np.radians([-5.4,.75,-8.17]))@grasp
            origin=rel(x,r,'Spine',wrist)
            target=origin+r['Spine']@np.array([76,-23,18])*(1-close)
            x[D]=mix(x[D],target,align)
            # Solve on the outer side of the shoulder-to-wrist line.
            vec=x[D]-x[B]
            direction=unit(vec)
            length=norm(vec)
            radius=norm(H[F]-H[B])
            chord=(radius**2-norm(H[D]-H[F])**2+length**2)/(2*length)
            pole=r['Spine']@np.array([1.,1.24,.16])
            elbow=x[B]+direction*chord+unit(pole-direction*(pole@direction))*np.sqrt(max(0,radius**2-chord**2))
            x[F]=mix(x[F],elbow,align)
        r[B]=swing(body@(H[F]-H[B]),x[F]-x[B])@body
        r[F]=swing(body@(H[D]-H[F]),x[D]-x[F])@body
        r[D]=swing(r[F]@(H[a+'Middle1']-H[D]),x[D]-x[F])@r[F]
        if hold:
            R=swing(grasp@grip.long_axis,x[D]-x[F])@grasp
            r[F]=blend(r[F],R@swing(H[D]-H[F],grip.long_axis),align)
            r[D]=blend(r[D],blend(R,grasp,.48+.52*close),align)
        for j in range(2):
            k=a+'Twist'+str(j)
            x[k]=follow(x,r,k,F)
            r[k]=r[F]
        k=a+'UpperArmCuff'
        x[k]=x[F].copy()
        r[k]=r[F]
        for j,w in enumerate((0,.48,.92)):
            k=a+'Puff'+str(j)
            x[k]=x[F]-Z*9*norm(np.cross(u,Z))
            if j==0:x[k]=mix(follow(x,r,F,"Spine3"),x[F],.765)
            r[k]=blend(body,r[B],.69) if j==0 else blend(r[B],r[F],w)
        # Graduated cap and weighted armhole, continuing into the moving yoke.
        k=a+'UpperArmSeam'
        x[k]=follow(x,r,k,'Spine3')
        r[k]=body
        if role=='Death':
            settle=window(t,0,.043,.09,.16)
            x[k]+=body@np.array([0,-8,0])*settle
        for j,frac in enumerate([.015,.066,.148,.25,.40]):
            k=a+'UpperArmCap'+str(j)
            x[k]=mix(follow(x,r,k,'Spine3'),follow(x,r,k,B),frac)
            r[k]=blend(body,r[B],frac)
            if j<4:
                inner=a+'UpperArmInside'+str(j)
                h=(.035,.10,.20,.295)[j]
                if role in ('Hit','Death'):h=(.05,.085,.173,.28)[j]
                x[inner]=mix(follow(x,r,inner,'Spine3'),x[B],h)
                r[inner]=blend(body,r[B],h)
        curl={'Standing':.39,'Walking':.38,'Jog':.43,'Hit':.19,'Death':.18,'Fidget':.27}[role]
        if hold:curl=mix(curl,.7,align)
        fingers(x,r,a,s,curl)

def transfer(role,t,alt=0,audition=False):
    p,q=read(role,t,alt)
    land=ramp(t,.55,.78) if role=='Death' else 0
    x,r={},{}
    trunk(role,t,p,q,x,r,land,alt)
    legs(x,r,role,t,p,q,alt,land)
    arms(x,r,role,t,p,q,land,alt,audition)
    cloth(x,r,role,t,land)
    return np.array([x[k] for k in keys]),np.array([r[k] for k in keys])

def poses(role,alt=0,steps=None):
    if role=='Dead':
        x,r=poses('Death')
        return [np.repeat(q[-1:],61,0) for q in (x,r)]
    t=np.linspace(0,1,steps or roles[role]*2+1)
    x,r=map(np.array,zip(*(transfer(role,u,alt,steps is not None) for u in t)))
    if role in ('Standing','Walking','Jog'):
        x[-1],r[-1]=x[0],r[0]
    else:
        a,b=transfer('Standing',0)
        fade=ramp(t,0,.094 if role!='Fidget' else .17)
        if role!='Death':fade-=ramp(t,.84,1)
        x=mix(a,x,fade[:,None,None])
        r=blend(b,r,fade[:,None])
        # Rebuild rigid appendages down their parent chains after transition blending.
        for j,k in enumerate(keys):
            if any(u in k for u in digits):
                h=parent[j]
                x[:,j]=x[:,h]+mv(r[:,h],H[k]-heads[h])
    # Drag is relative to the body, so it remains periodic and cannot accumulate.
    if role in ('Jog','Walking','Hit','Fidget','Death'):
        for name,travel,lag in [('HairB1',.033,2),('HairR1',.025,1),('HairL1',.025,1)]:
            j=keys.index(name)
            loop=role in ('Walking','Jog')
            delta=x[(np.arange(len(t))-lag)%(len(t)-1) if loop else np.maximum(0,np.arange(len(t))-lag),j]-x[:,j]
            delta*=1 if loop else window(t,0,.2,.76,.98)[:,None]
            x[:,j]+=travel*np.clip(delta,-40,40)
    # Resolve the rigid assembly after crossfades. A small delayed rotation is about the hanger.
    i,j=map(keys.index,['Belt hanger','Spine'])
    if role!='Death':
        x[:,i]=x[:,j]+mv(r[:,j],H['Belt hanger']-H['Spine'])
        phase=gaussian_filter1d(log(r[:,j])[:,2],2,mode='wrap' if role in ('Walking','Jog') else 'nearest')
        delay=np.roll(phase,3)-phase
        if role in ('Walking','Jog','Standing'):delay[-1]=delay[0]
        else:delay*=window(t,0,.2,.77,.99)
        r[:,i]=r[:,j]@rot(np.clip(delay,-.16,.16)[:,None]*X*(0 if role=="Fidget" else .18))
    # Keep the short fall at the nape in the same frame as the moving head.
    for j,k in enumerate(keys):
        if k.startswith('Hair'):
            a=keys.index('Head')
            anchor=x[:,a]+mv(r[:,a],H[k]-H['Head'])
            x[:,j]=anchor+.22*(x[:,j]-anchor)
            r[:,j]=r[:,a]
    v=skin(*transfer('Standing',0))
    scale=1700-v[:,2].max()
    x[:,:,2]+=scale*sat((heads[:,2]-1040)/350)
    if role=='Death':
        # The loose cuffs land first. Set the weight of the torso and occiput down between the arms.
        for j,k in enumerate(keys):
            if k.startswith('Hair') or k=='Head':drop=98
            elif k=='Neck':drop=73
            elif k.startswith('Spine'):drop=[32,36,39,41][spine.index(k)]
            elif k=='Belt hanger':drop=0
            elif k.endswith(('Thigh','Calf','Foot','Toe0')) or 'Knee' in k:drop=25
            elif k.endswith(('Clavicle','UpperArm','UpperArmSeam')) or k.startswith('Skirt'):drop=32
            elif 'UpperArmCap' in k or 'UpperArmInside' in k:drop=28
            else:continue
            x[:,j,2]-=ramp(t,.72,1)*drop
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
        save(role,*poses(role,3 if role=="Fidget" else 0))
    pack()
