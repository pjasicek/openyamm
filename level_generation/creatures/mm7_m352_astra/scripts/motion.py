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
        src[[0,-1]]=src[[0,-1]].mean(0)
    return CubicSpline(grid,gaussian_filter1d(src,.84,axis=0,mode='nearest'))
def read(role,t,alt=0):
    phase=t
    if role=='Hit':
        # Leave time for the wide arm throw, compress the tail of the recovery.
        phase=np.interp(t,[0,.27,.54,1],[0,.23,.42,1])
        if alt==1:phase*=.6/2.533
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
    stride=1250 if w else 2500*roles['Jog']/30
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
        ankle=H[F]+np.array([-s*40,-13,0])
        R=axis(Z,-s*3)
        if role in ('Walking','Jog'):ankle,R=foot(role,t,n,p,alt)
        if role=='Standing':
            hip[2]=ankle[2]+775.99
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
            aim=hip+thigh*387+shin*394
            aim[0]=s*max(s*aim[0],110)
            aim[2]=max(z,aim[2])
            ankle=mix(ankle,mix(aim,[s*157,hip[1]-765,z],ramp(t,.89,1)),u)
            ankle[2]=max(ankle[2],z)
            bend=mix(hip+thigh*387,(hip+ankle)*.5+Z*14,ramp(t,.87,1))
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
                frac=(.04,.91)[j]
                turn=base@rot(X*tilt*frac)
                anchor=H[A]
                x[b]=rel(x,r,'Spine',anchor)+turn@(H[b]-anchor)
                r[b]=turn
                if j and part in 'FB':
                    # Give the leading and trailing edges clearance as the centre seam opens.
                    bulge=abs(tilt)*(1 if part=='B' else -1)
                    x[b]+=base@Y*(bulge*8+(1 if part=='B' else -1)*abs(other-swing_x)*10)
    x['Strap']=follow(x,r,'Strap','Spine')
    r['Strap']=r['Spine']
    x['Strap2']=follow(x,r,'Strap2','Strap')
    v=log(r['Spine'].T@r['SkirtFL2'])
    r['Strap2']=r['Spine']@rot(X*min(0,v[0]*1.17))
    x['Strap2']+=r['Spine']@np.array([18,-47,0])*abs(v[0])
    for part in 'LBR':
        for j,f in enumerate([.88,.5,0]):
            b='Hair'+part+str(j)
            x[b]=mix(follow(x,r,b,'Spine3'),follow(x,r,b,'Head'),f)
            x[b]+=r['Spine3']@Y*(f*(1-f)*75*norm(log(r['Spine3'].T@r['Head'])))
            r[b]=blend(r['Spine3'],r['Head'],f)
            if role in ('Hit','Death'):
                x[b]+=r['Spine3']@Y*(1-f)*max(0,-log(r['Spine3'].T@r['Head'])[0])*65
            if role=='Death':
                x[b][0]+=land*{'L':34,'R':-34,'B':0}[part]*(1-f)
    # Recoil lifts the ends off the tunic. Spread them out as the shoulders land.
    for sign,k in [(1,'L'),(-1,'R')]:
        b='Drape'+k
        r[b]=r['Spine3']
        x[b]=follow(x,r,b,'Spine3')
        if role=='Fidget':x[b]+=r[b]@Y*(5*window(t,.02,.08,.89,.98))
        if role=='Death':x[b]+=r[b]@np.array([sign*32,9.0,0])*land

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
        root+=.12*(p['Spine2']-take(role,alt)(0)[core.index('Spine2'),:3])
        yaw-=np.arctan2(*(take(role,alt)(0)[core.index('L UpperArm'),:2]-take(role,alt)(0)[core.index('R UpperArm'),:2])[::-1])
    if role=='Hit':
        yaw*=1.53
        origin=take(role,alt)(0)[core.index('Spine2'),:3] if alt else [0,12,1250]
        root+=(p['Spine2']-origin)*[.69,.13,1.52]
        root[2]-=26*window(t,.08,.27,.27,.56)
    if role=='Fidget':yaw+=np.radians(20)
    if role=='Death':
        root[1]*=1.6
        root[2]=mix(root[2],139,land)
        yaw*=2.6
        root[1]+=848*ramp(t,.28,.707)
    for i,k in enumerate(spine):
        R=q[k]
        if role!='Death' and i==0:
            R=rot(log(R)*[.32,.42,.68])
        if role=='Standing':
            R=q[k]@read('Standing',0,alt)[1][k].T
        if role=='Fidget':
            if i<5:R=axis(Z,20)@R
            else:
                down=read('Fidget',t,1)[1][k]
                R=axis(X,np.degrees(log(down)[0])*.19)@R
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
    x['Neck']=follow(x,r,'Neck','Spine3')+base@Z*min(17,angle*29)
    r['Neck']=blend(base,r['Head'],.43)
    x['Head']=follow(x,r,'Head','Spine3')+base@Z*min(36,angle*63)
    x['Scene Root']=follow(x,r,'Scene Root','Spine')
    r['Scene Root']=r['Spine']
    if role=='Death':
        x['Neck']+=base@np.array([0,-19,8])*norm(relhead)
        r['Head']=r['Head']@axis(Z,19*ramp(t,.655,.96))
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
        # Scale the clavicle's vertical motion, keeping the relaxed stance level.
        sh=p[B]-(p['L UpperArm']+p['R UpperArm'])*.5
        if role=='Standing':
            rest=take('Standing',alt)(0)[core.index(B),:3]
            x[B]+=np.array([s*22,0,0])+(p[B]-rest)*[.56,.62,.65]
            x[B][2]=x['Spine3'][2]-34+(p[B][2]-rest[2])*.34
        else:
            x[B][2]+=sh[2]*.55*(1-land)
            x[B]+=body@np.array([s*25,0,0])
        u=unit(p[F]-p[B])
        f=unit(p[D]-p[F])
        if role=='Standing':
            u=unit([s*.155,u[1],u[2]])
            f=unit([s*.13,f[1]*.44,f[2]])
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
        if role=='Fidget' and not alt:
            w=window(t,.25,.49,.69,.935)
            x[B][1]-=78*w
            if s==1:
                u=unit(mix(u,[-.14,-.70,-.82],.65*w))
                f=unit(mix(f,[-.30,-.85,-.54],.62*w))
            else:
                u=unit(mix(u,[.15,-.75,-.68],.83*w))
                f=unit(mix(f,[.93,-.35,.04],.79*w))
        x[F]=x[B]+u*norm(H[F]-H[B])
        x[D]=x[F]+f*norm(H[D]-H[F])
        if role=='Death':
            x[F][2]=max(x[F][2],116)-ramp(t,.73,.96)*22
            x[D][2]=max(x[D][2],102)-ramp(t,.73,.96)*29
        if role!='Death' or land<.5:
            # Give the bare arm room past the hips during the backswing.
            for k,reach in [(F,240),(D,244)]:
                if role=='Fidget' and x[k][1]<-182:continue
                dist=x[k]-x['Spine']
                weight=sat((270-abs(dist[1]))/124)*sat((1250-x[k][2])/120)
                if dist[0]*s<reach:
                    x[k][0]+=s*weight*(reach-dist[0]*s)
        if role=='Fidget' and not alt:
            x[B][0]+=s*w*30
            x[F][0]+=s*w*25
            x[D][0]+=s*w*25
            if s==1:
                x[D][0]+=63*(window(t,.818,.9,.937,.99)+window(t,.02,.074,.117,.19))
            else:
                x[D][2]+=17*w
                x[F][2]+=17*w
        if role=='Hit' or (role=='Fidget' and s==1):
            arm=unit(x[F]-x[B])
            v=unit(x[D]-x[F])
            bend=np.arccos(np.clip(v@arm,-1,1))
            if bend<.235:
                x[D]=x[F]+rot(unit(np.cross(arm,v))*(.235-bend))@(x[D]-x[F])
        r[B]=swing(body@(H[F]-H[B]),x[F]-x[B])@body
        r[F]=swing(body@(H[D]-H[F]),x[D]-x[F])@body
        r[D]=swing(r[F]@(H[a+'Middle1']-H[D]),x[D]-x[F])@r[F]
        for j in range(2):
            k=a+'Twist'+str(j)
            x[k]=follow(x,r,k,F)
            r[k]=r[F]
        k=a+'UpperArmCuff'
        x[k]=x[F].copy()
        r[k]=r[F]
        # Graduated cap and weighted armhole, continuing into the moving yoke.
        k=a+'UpperArmSeam'
        x[k]=mix(follow(x,r,k,'Spine3'),x[B],.26)
        r[k]=blend(body,r[B],.11)
        if role=='Death':
            settle=window(t,0,.043,.09,.16)
            x[k]+=body@np.array([0,-8,0])*settle
        for j,frac in enumerate([.19,.4,.65,.82,.96]):
            k=a+'UpperArmCap'+str(j)
            x[k]=mix(follow(x,r,k,'Spine3'),follow(x,r,k,B),frac)
            r[k]=blend(body,r[B],frac)
            if j>=3:
                weight=(.17,.46)[j-3]
                if role=='Death':
                    weight+=(.025,.075)[j-3]*sat((norm(log(r[B].T@r[F]))-.7)/.73)
                x[k]=mix(x[k],follow(x,r,k,F),weight)
                r[k]=blend(r[k],r[F],weight)
            if j<4:
                inner=a+'UpperArmInside'+str(j)
                h=(.131,.22,.316,.586)[j]
                x[inner]=mix(follow(x,r,inner,'Spine3'),x[B],h)
                r[inner]=blend(body,r[B],h)
                x[inner]+=body@np.array([s*(3+5*norm(log(body.T@r[B]))),0,-7-12*abs((body.T@u)[1])])*[.42,1.07,1.60,2.63][j]
                push=abs((body.T@(x[B]-follow(x,r,B,'Spine3')))[1])
                x[inner]+=body@X*s*push*[.16,.19,.20,.095][j]
                if role=='Fidget':
                    x[inner]-=body@Y*push*[.02,.08,.19,.27][j]
                    if s==-1 and j==3:
                        amount=window(t,.30,.405,.68,.78)
                        x[inner]+=body@np.array([0,-6,9])*amount
                        r[inner]=blend(r[inner],r[k],amount*.105)
                    if s==1 and j==3:
                        amount=.82*window(t,.19,.315,.38,.46)+.65*window(t,.38,.46,.79,.87)
                        x[inner]+=body@np.array([-9,-17,18])*amount
                        r[inner]=blend(r[inner],r[k],amount*.35)
                if role=='Standing':x[k][0]-=s*[0,8,28,21][j]
        curl={'Standing':1,'Walking':.98,'Jog':1,'Hit':.32,'Death':.22,'Fidget':.40}[role]
        fingers(x,r,a,s,curl)

def transfer(role,t,alt=0):
    p,q=read(role,t,alt)
    land=ramp(t,.55,.78) if role=='Death' else 0
    x,r={},{}
    trunk(role,t,p,q,x,r,land,alt)
    legs(x,r,role,t,p,q,alt,land)
    arms(x,r,role,t,p,q,land,alt)
    cloth(x,r,role,t,land)
    return np.array([x[k] for k in keys]),np.array([r[k] for k in keys])
def contact(x,r,t):
    # Bring the fingertips onto the rolled edge. Query the actual triangles, then distribute
    # the small reaching correction up the forearm and cap.
    sys.path.insert(0,str(P.parent/'claude_shared'))
    from detached_parts_audit import closest_on_triangles
    ids=np.array(sorted(k for k in parts('Hand','Nail') if V[k,0]<0))
    cuff=T[(tags=='Cuff')&(V[T[:,0],0]>0)]
    u=window(t,.384,.486,.703,.794)
    for j in np.flatnonzero(u):
        v=skin(x[j],r[j])
        pts=v[ids]
        face=v[cuff]
        # Seat the pads on the broad face of the cuff, clear of the lip of its lining.
        axis=unit(v[sleeves[7]].mean(0)-v[sleeves[8]].mean(0))
        delta=43*axis
        for rep in range(5):
            d=np.linalg.norm(pts+delta-face.mean((0,1)),axis=1)
            q=pts[d<d.min()+34]+delta
            q=np.repeat(q,len(face),axis=0)
            a,b,c=np.tile(face,(len(q)//len(face),1,1)).transpose(1,0,2)
            offset=closest_on_triangles(q,a,b,c)[0]-q
            dist=norm(offset,axis=1)
            k=dist.argmin()
            if dist[k]<3.2:break
            delta+=offset[k]*(1-3/dist[k])
        for i,k in enumerate(keys):
            if k.startswith('R '):
                if any(z in k for z in ('Thigh','Calf','Knee','Foot','Toe0')):continue
                factor=.12 if 'Clavicle' in k or 'Seam' in k else .24 if k=='R UpperArm' else (
                    .15 if 'Inside' in k else .16+.16*int(k[-1]) if 'Cap' in k else 1.)
                x[j,i]+=factor*u[j]*delta

def poses(role,alt=0,steps=None):
    if role=='Dead':
        x,r=poses('Death')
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
        # While blending into the fall, follow the shoulder arc instead of the chord
        # through the tunic. Leave the landing and the splayed ends as authored.
        if role=='Death':
            for key in ('DrapeL','DrapeR'):
                i,j=map(keys.index,[key,'Spine3'])
                on=x[:,j]+mv(r[:,j],heads[i]-heads[j])
                x[fade<1,i]=on[fade<1]
        # Lift the thumb clear of the index while opening or closing the fist.
        for side,sign in zip(sides,(1,-1)):
            wrist=r[:,keys.index(side+'Hand')]
            bow=(fade*(1-fade)*4)[:,None]
            open_thumb=rot(np.radians([-20,sign*10,0])*bow)
            for segment in (1,2,3):
                j=keys.index(side+digits[0]+str(segment))
                r[:,j]=wrist@open_thumb@trans(wrist)@r[:,j]
        # Rebuild rigid appendages down their parent chains after transition blending.
        for j,k in enumerate(keys):
            if k=='Strap' or any(u in k for u in digits):
                h=parent[j]
                x[:,j]=x[:,h]+mv(r[:,h],H[k]-heads[h])
    # Drag is relative to the body, so it remains periodic and cannot accumulate.
    if role in ('Jog','Walking','Hit','Fidget','Death'):
        for name,travel,lag in [('Strap2',.09,2),('HairB2',.08,2),('HairR2',.065,1),('HairL2',.065,1)]:
            j=keys.index(name)
            loop=role in ('Walking','Jog')
            delta=x[(np.arange(len(t))-lag)%(len(t)-1) if loop else np.maximum(0,np.arange(len(t))-lag),j]-x[:,j]
            delta*=1 if loop else window(t,0,.2,.76,.98)[:,None]
            x[:,j]+=travel*np.clip(delta,-40,40)
    if role=='Hit':
        shoulder=keys.index('Spine3')
        pitch=log(r[:,shoulder])[:,0]
        throw=gaussian_filter1d(np.maximum(0,-pitch),2.2)
        throw=throw[np.maximum(0,np.arange(len(t))-4)]*window(t,.05,.22,.71,.96)
        for k in ('DrapeL','DrapeR'):
            x[:,keys.index(k)]+=mv(r[:,shoulder],Y*68+Z*14)*throw[:,None]
    if role=='Fidget' and not alt:contact(x,r,t)
    v=skin(*transfer('Standing',0))
    scale=1650-v[:,2].max()
    x[:,:,2]+=scale*sat((heads[:,2]-1040)/350)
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
