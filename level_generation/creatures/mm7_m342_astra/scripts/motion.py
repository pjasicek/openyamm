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
        # The arms open fully at 0.45 seconds in the long take. Retain the recoil, then cut the second reaction.
        phase=np.interp(t,[0,.36,.62,1],[0,.17,.285,.44]) if not alt else t*.4
    q=take(role,alt)(phase)
    p=dict(zip(core,q[:,:3]))
    r=dict(zip(core,Rotation.from_matrix(q[:,3:].reshape(-1,3,3)).as_matrix()))
    if alt and casts[role][alt].startswith('lib'):
        m=np.diag([-1,1,1])
        for k in core:p[k]=m@p[k];r[k]=m@r[k]@m
    return p,r
# Support phase relative to the measured donor heel strikes. Lock the heel, sole then toe.
shoes=[np.array(sorted(i for i in feet if V[i,0]*s>0)) for s in (1,-1)]
def foot(role,t,n,p,alt):
    s=1-2*n
    a=sides[n]
    foot=H[a+'Foot']
    w=role=='Walking'
    stride=1280 if w else 2570*roles['Jog']/30
    start=(.0 if w else .19) if alt==0 else strike(role,alt)
    u=(t-start+n*.5)%1
    stance=.525 if w else .39
    # Match the push and swing to the donor toe height and ankle rollout.
    f=p[a+'Foot']
    toe=p[a+'Toe0']
    f0=take(role,alt)(np.linspace(0,1,121))[:,core.index(a+'Foot'),:3]
    height=(f[2]-f0[:,2].min())/np.ptp(f0[:,2])
    rise=window(u,stance,stance+.185,.706,1)
    lift=(145 if w else 153)*rise*(.19+.81*height)*(.40+.60*sat((f[1]+138)/247))
    tilt=np.arctan2(toe[1]-f[1],f[2]-toe[2])
    pitch=(-.18 if w else -.21)*(1-ramp(u,0,.076))
    pitch+=(.33 if w else .44)*ramp(u,stance-.128,stance)
    toeup=np.clip(tilt+.55,-.15,.56 if w else .82)*sat((f[1]+160)/340)
    pitch=mix(pitch,toeup,ramp(u,stance,stance+.12))
    pitch=mix(pitch,-.18 if w else -.21,ramp(u,.65,.927))
    R=axis(Z,-s*1.5)@rot(pitch*X)
    neutral=axis(Z,-s*1.5)
    q=V[shoes[n]]-foot
    z=-(q@R.T)[:,2].min()+lift
    def track(v,b):
        pivot=q[np.argmin((q@b.T)[:,2])]
        return 7+stride*(v-stance*.5)+((neutral-b)@pivot)[1]
    y=track(u,R)
    if u>stance:
        # Cubic takeoff and heel approach with the same world velocity on each side.
        y0=track(stance,neutral@rot(X*(.33 if w else .44)))
        y1=track(0,neutral@rot(X*(-.18 if w else -.21)))
        h=(u-stance)/(1-stance)
        y=mix(y0,y1,ease(h))+stride*(1-stance)*h*(1-h)*(1-2*h)
        y+=rise*(f[1]-f0[:,1].mean())*.084
    return np.array([s*(91+rise*(f[0]-f0[:,0].mean())*.48),y,z]),R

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
    return mix(hip,ankle,.47)+pole*np.sqrt(max(0,l1*l1-f*f))*.8

@lru_cache(2)
def fit(role,t,alt,raw):
    p,q=read(role,t,alt)
    p0,q0=read(role,0,alt)
    gait=role in ('Jog','Walking')
    fall=role=='Death'
    hit=role=='Hit'
    clasp=role=='Fidget' and not alt and not raw
    loop=role=='Standing' or gait
    w=1. if loop else ramp(t,0,.12 if fall else .225 if hit else .24)-(0 if fall else ramp(t,.64 if hit else .79,1))
    land=ramp(t,.42,.64) if fall else 0
    rest=ramp(t,.72,1) if fall else 0
    x,r={},{}
    def setbone(k,p,b):x[k]=p;r[k]=b
    setbone('Scene Root',H['Scene Root'],I)
    # Body travel and shoulder yaw are independent of limb proportions.
    travel=p['Pelvis']-p0['Pelvis']
    if role=='Standing':
        travel[1]+=1.58*(p['Neck'][1]-p0['Neck'][1])
    if gait:
        travel[2]=(p['Pelvis'][2]-take(role,alt)(np.linspace(0,1,121))[:,0,2].max())*(1.52 if role=='Walking' else 1.48)
        travel[2]-=2 if role=='Walking' else 9
    if fall:
        travel[2]*=1.09 if not alt else 1.01
        travel[1]*=.99
    if hit:
        travel[0]+=(p['Neck']-p0['Neck'])[0]*.85
        travel[1]*=1.23
    if role=='Fidget':travel[:2]*=1.55
    # Blend the pitch of pf Wince2 under hof's recoil and arm spread.
    recoil=hit and not alt and not raw
    if recoil:
        wince=read('Hit',t*.68,1)[1]
        lean=window(t,.07,.29,.45,.69)
    pitch=log(q['Pelvis'])
    pitch*=np.array([.54,.46,.56]) if not fall else [1,.6,.74]
    if not loop:pitch=mix(log(read('Standing',0)[1]['Pelvis'])*[.54,.46,.56],pitch,w)
    if recoil:pitch[0]=mix(pitch[0],log(wince['Pelvis'])[0]*1.17,lean)
    if fall:pitch=mix(pitch,[-np.pi/2,0,0],land)
    setbone('Pelvis',H['Pelvis']+travel*w,rot(pitch))
    shoulder=p['L UpperArm']-p['R UpperArm']
    yaw=np.arctan2(shoulder[1],shoulder[0])
    torso=log(q['Spine2'])
    if recoil:torso[0]=mix(torso[0],log(wince['Spine2'])[0]*1.62,lean)
    if role=='Walking':torso[0]*=.51
    if role=='Standing':
        torso+=.3*log(read('Standing',t,1)[1]['Spine2']@read('Standing',0,1)[1]['Spine2'].T)
    if fall:
        torso[0]=mix(torso[0],np.arctan2(p['Pelvis'][1]-p['Neck'][1],p['Neck'][2]-p['Pelvis'][2]),.57)
        torso=mix(torso,[-np.pi/2,0,0],land)
    target=rot(torso)
    if not fall:target=rot(Z*(yaw*1.12-np.arctan2(target[1,0],target[0,0])))@target
    if fall:
        # Keep the lateral recoil as the shoulder line rolls off vertical.
        source_yaw=np.arctan2(shoulder[1],shoulder[0])
        target=axis(Z,np.degrees(source_yaw*3.78-np.arctan2(target[1,0],target[0,0]))*(1-land))@target
    elif hit:target=axis(Z,30*yaw)@target
    chest=blend(read('Standing',0)[1]['Spine2'],target,w)
    for k,parent0,f in [('Spine1','Pelvis',.45),('Spine2','Spine1',.84),('Spine3','Spine2',1)]:
        pos=follow(x,r,k,parent0)
        if k=='Spine1':pos+=w*(p['Spine1']-p['Pelvis']-(p0['Spine1']-p0['Pelvis']))*(.12 if not fall else 0)
        setbone(k,pos,blend(r['Pelvis'],chest,f))
    head=blend(read('Standing',0)[1]['Head'],q['Head'],w)
    if recoil:
        hv=log(head)
        hv[0]=mix(hv[0],log(wince['Head'])[0]*.78,lean)
        head=rot(hv)
    elif hit:head=axis(X,-19*window(t,.14,.35,.48,.66))@head
    # Keep the jaw and nape clear on the most extreme donor head pitches.
    delta=log(chest.T@head)
    head=chest@rot(np.clip(delta,[-.37,-.35,-.65],[.42,.35,.65]))
    # Let the neck take some of the alternating shoulder yaw before game aiming.
    if role=='Walking':head=axis(Z,np.degrees(log(chest@head.T)[2])*.50)@head
    if fall:head=blend(head,axis(X,-84),land)
    setbone('Neck',follow(x,r,'Neck','Spine3'),blend(chest,head,.43))
    setbone('Head',follow(x,r,'Head','Neck')+chest@Z*min(11,norm(delta)*22),head)
    setbone('XhalfHead',x['Head'],r['Neck'])
    for j,ch in enumerate(hairchains):
        for i,k in enumerate(ch):
            pivot=rel(x,r,'Spine3',H[k])
            pivot+=chest@Y*([14,42,79][i]*sat(abs(log(chest)[0]-pitch[0])/.75)+[3,12,8][i]*(w if hit else 0)+[6,1,0][i]*land)
            # Gather the hair at the nape, releasing the lift before she hits the ground.
            lift=1-w if fall else 1
            offset=Y*[43,21,8][i]-X*[0,1,-1][j]*[49,52,15][i]
            pivot+=chest@(offset+lift*(Y*[11,8,0][i]+Z*[29,10,0][i]))*(1-land)
            setbone(k,pivot,blend(chest,head,[.23,.04,0][i]))
    for n,a in enumerate(sides):
        s=1-2*n
        A,B,F,T0=[a+k for k in ('Thigh','Calf','Foot','Toe0')]
        hip=follow(x,r,A,'Pelvis')
        ankle=H[F]-X*s*32
        shoe=I
        if gait:ankle,shoe=foot(role,t,n,p,alt)
        bend=knee(hip,ankle,a)
        if fall:
            u=ramp(t,.16,.37)
            v=p[B]-p['Pelvis']
            shin=unit(p[F]-p[B])
            thigh=unit([0,v[1],v[2]])
            f=hip+thigh*355+shin*397
            f[0]=s*146
            shoe=blend(I,blend(q[F],axis(X,-87),land),u)
            bottom=-((V[shoes[n]]-H[F])@shoe.T)[:,2].min()
            ankle=mix(ankle,mix(f,hip-Y*752+X*78*s,rest),u)
            ankle[2]=max(bottom,mix(ankle[2],bottom+1,rest))
            bend=mix(bend,mix(hip+355*thigh,(hip+ankle)*.5+Z*15,rest),u)
            bend[0]=mix(hip[0],ankle[0],.47)
        base=r['Pelvis']
        if role=='Jog':
            # Keep the heel and cuff below the calf during the compact swing.
            bend[2]=max(bend[2],ankle[2]+258)
        if fall:
            local=base.T@(ankle-hip)
            local[1]=max(-385,local[1])
            local[2]=min(-575,local[2])
            ankle=hip+base@local
            # Rotate into the leg's sagittal plane through the fall.
            shoe=blend(shoe,base,ramp(t,.19,.38)*.86)
            ankle[2]=mix(ankle[2],hip[2]-131,rest)
        # Sagittal pole constraint for high swing and collapse. Guide the knee
        # through the hem instead of letting the two-link solution fold back on itself.
        local=base.T@(bend-hip)
        local[1]=max(-259,local[1])
        local[2]=min(-231 if gait else -269,local[2])
        bend=hip+base@local
        if fall:
            # Keep the lifted shin in its hip plane until the heel is coming to rest.
            align=window(t,.35,.47,.86,.956)
            ankle[0]=mix(ankle[0],hip[0],align)
            bend[0]=mix(bend[0],hip[0],align)
        setbone(A,hip,swing(base@(H[B]-H[A]),bend-hip)@base)
        setbone(B,bend,swing(base@(H[F]-H[B]),ankle-bend)@base)
        setbone(F,ankle,shoe)
        setbone(T0,follow(x,r,T0,F),shoe)
        U,E,D=[a+k for k in ('UpperArm','Forearm','Hand')]
        clav=a+'Clavicle'
        setbone(clav,follow(x,r,clav,'Spine3'),chest)
        root=follow(x,r,U,clav)
        lift=unit(p[E]-p[U])
        fore=unit(p[D]-p[E])
        # Blend toward her own first idle key before fitting arm length and skirt clearance.
        stand=read('Standing',0)[0]
        lift=unit(mix(unit(stand[E]-stand[U]),lift,w))
        fore=unit(mix(unit(stand[D]-stand[E]),fore,w))
        up=chest.T@lift
        fw=chest.T@fore
        if not raw:
            up[0]=s*max(.24,up[0]*s)
            # Keep the elbow on the outside of its cuff during the wring.
            if clasp:
                up=unit(mix(up,[s*.34,-.39,-1],w*.81))
            fw[0]=s*max(-.22,fw[0]*s)
        up,fw=unit(up),unit(fw)
        start=root+chest@(X*s*(24+12*max(0,1+up[2])))
        elbow=start+chest@up*norm(H[E]-H[U])
        wrist=elbow+chest@fw*norm(H[D]-H[E])
        run=role=='Jog' and not raw
        if run:
            # Keep the donor's fore/aft drive and fold the lateral arc in towards the ribs.
            dx=x['Spine2'][0]+s*(207+8*lift[0]*s)-start[0]
            dy=lift[1]*201-11
            elbow=start+np.array([dx,dy,-np.sqrt(norm(H[E]-H[U])**2-dx**2-dy**2)])
            pitch_arm=np.arctan2(-dy,start[2]-elbow[2])+1.45
            wrist=elbow+norm(H[D]-H[E])*unit([s*.40,-np.sin(pitch_arm),-np.cos(pitch_arm)])
        if clasp:
            # Follow the mean hand path and scale the donor's alternating wring around the belt.
            local=p[D]-p['Pelvis']
            goal=x['Pelvis']+np.array([s*130+.09*local[0],-218+.17*local[1],89+.27*local[2]])
            wrist=mix(wrist,goal,w)
        if not raw and not clasp and not run:
            local=chest.T@(wrist-root)
            local[0]=s*max(s*local[0],102-95*sat((-local[1]-100)/200))
            wrist=root+chest@local
        if not loop:
            # Ease into the hanging arm from the actual Standing action.
            idle=fit('Standing',0,0,False)[0]
            elbow=mix(idle[keys.index(E)],elbow,w)
            wrist=mix(idle[keys.index(D)],wrist,w)
        if clasp:
            # Project the donor elbow pole onto the two-link reach circle.
            d=wrist-start
            axis0=unit(d)
            mid=(norm(H[E]-H[U])**2-norm(H[D]-H[E])**2+d@d)/(2*norm(d))
            offset=elbow-start
            pole=unit(offset-axis0*(offset@axis0))
            aim=start+mid*axis0+pole*np.sqrt(max(0,norm(H[E]-H[U])**2-mid**2))
            elbow=mix(elbow,aim,.87*w)+s*X*37*w
        if fall:
            origin_height=x['Pelvis'][2]-130
            elbow[2]=mix(max(elbow[2],85),origin_height,rest)
            wrist[2]=mix(max(wrist[2],70),origin_height-30,rest)
        e=unit(chest.T@(elbow-start));f=unit(chest.T@(wrist-elbow))
        angle=np.arccos(np.clip(e@f,-1,1))
        if not raw and not clasp and angle>1.26:
            f=rot(unit(np.cross(e,f))*1.26)@e
            wrist=elbow+chest@f*norm(H[D]-H[E])
        if not raw and angle<.23:
            b=unit(-Y+e*e[1])
            f=unit(e+.236*b)
            wrist=elbow+chest@f*norm(H[D]-H[E])
        u0=H[E]-H[U]
        f0=H[D]-H[E]
        upper=chest@swing(u0,e)
        lower=swing(upper@f0,chest@f)@upper
        setbone(U,start,upper)
        setbone(E,elbow,lower)
        setbone(D,wrist,lower)
        setbone(a+'Twist',elbow,lower)
        for k,frac in [('UpperArmCap',.14),('XhalfUpperArm',.5),('UpperArmBand',.84)]:
            setbone(a+k,mix(root,start,frac),blend(chest,upper,frac))
        for k,frac in [('UpperArmPuff',.24),('XhalfForearm',.62)]:
            setbone(a+k,elbow,blend(upper,lower,frac))
        for digit in digits:
            for j in [1,2,3]:
                k=a+digit+str(j)
                if run and digit!='Thumb':
                    hinge=unit([.56,.82,.22])*[1,s,s]
                    prev=D if j==1 else a+digit+str(j-1)
                    setbone(k,follow(x,r,k,prev),r[prev]@axis(hinge,[0,32,28][j-1]))
                else:setbone(k,rel(x,r,D,H[k]),r[D])
    drape(x,r,role,t,land)
    return np.array([x[k] for k in keys]),np.array([r[k] for k in keys])

def drape(x,r,role,t,land):
    origin=x['Pelvis']
    base=r['Pelvis']
    set0='XCOM_skirt'
    x[set0],r[set0]=follow(x,r,set0,'Pelvis'),base
    x['Dagger']=follow(x,r,'Dagger','Pelvis')
    r['Dagger']=base@axis(Y,-6)
    x['Dagger']+=base@X*2
    if role=='Jog':
        roll=axis(Z,-37)
        x['Dagger']=origin+base@roll@(H['Dagger']-H['Pelvis']+9*X)
        r['Dagger']=base@roll@axis(Y,-6)
    def track(k):return np.array([base.T@(x[a+k]-origin)+H['Pelvis']-H[a+k] for a in sides])
    knee,foot=track('Calf'),track('Foot')
    gait=role in ('Walking','Jog')
    knee_room=.60 if role=='Walking' else .78
    for j,chain in enumerate(panels):
        a=j*np.pi/4
        sx,sy=np.sin(a),-np.cos(a)
        for l,k in enumerate(reversed(chain)):
            if j in (2,6) and l>=3:continue
            pos=H[k].copy()
            if l<3:
                d=[foot,knee,knee*.12][l]
                q=d.mean(0)
                spread=.5*abs(d[0,1]-d[1,1])
                stride=.5*(d[0,1]-d[1,1])
                shift=q[1]*[1,.9,.35][l]
                opening=spread*([.32,knee_room,.2] if gait else [.92,1.04,.2])[l]+[27,16,2][l]
                if role=='Death':
                    opening+=sat(abs(q[1])/160)*[58,18,0][l]
                opening+=abs(knee.mean(0)[1])*[0,.21,.03][l]
                if l==1:opening+=(.24*knee_room-.06 if gait else .32)*abs(foot[0,1]-foot[1,1])/2
                # Continuous contraction in the sagittal plane as the back reaches the ground.
                scale=opening/[236,125,124][l]-land*[.49,.18,.055][l]
                if role=='Death':
                    closure=ramp(t,.74,1)
                    shift=mix(shift,[67,34,0][l],closure)
                    pos[2]+=closure*[93,16,0][l]
                    scale=mix(scale,[-.53,-.355,-.03][l],closure)
                    if l==1:scale+=.63*window(t,.34,.44,.53,.63)+.25*window(t,.1,.18,.82,.94)
                pos[1]+=shift+np.sign(sy)*335*scale*(j not in (2,6))
                pos[2]+=max(-40,q[2])*.62+.22*spread
                if role=='Hit' and l==0:pos[2]+=max(0,-log(base)[0])*185
                if gait and l==0:
                    pos[2]+=.32*spread
                    if j in (2,6):pos[0]-=sx*(.075*spread+14)
                    if j in (1,7):
                        pos[0]+=sx*.086*spread
                        pos[1]+=.11*sx*stride
                if role=='Death' and l==0:
                    pos[2]+=min(58,max(0,q[2]-.5*abs(q[1])))*sat(abs(q[1])/75)
                pos[0]+=np.sign(sx)*(spread*.065+36*(role=='Death')*window(t,.08,.2,.9,1)*(l==1))*(j in (2,6))
            group=pleats.get(k,[k])
            cinch=(84+.065*spread if l==1 else 15) if len(group)>1 and gait else 0
            for joint,fraction in zip(group,{1:[0],2:[0,1],4:[0,.245,.40,1]}[len(group)]):
                offset=pos-H[k]-np.sign(sx)*X*cinch*fraction
                x[joint]=origin+base@(H[joint]-H['Pelvis']+offset)
                r[joint]=base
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

def poses(role,alt=0,raw=False):
    if role=='Dead':
        a=np.load(work/'Death_poses.npz')
        return [np.repeat(a[k][-1:],61,0)*s for k,s in [('X',1000),('R',1)]]
    if role=='Walk2':role='Walking'
    t=np.linspace(0,1,2*roles[role]+1)
    x,r=map(np.array,zip(*(fit(role,u,alt,raw) for u in t)))
    loop=role in ('Standing','Walking','Jog')
    for j in range(len(keys)):
        if role=='Standing' or keys[j] not in ('Dagger','Ponytail12','xpony2','xpony_a2'):continue
        parent0=keys.index('Pelvis' if keys[j]=='Dagger' else 'Spine3')
        lag=(np.arange(len(t))-3)%(len(t)-1) if loop else np.maximum(0,np.arange(len(t))-3)
        w=1 if loop else window(t,0,.21,.76,.98)[:,None]
        delta=log(r[lag,parent0]@trans(r[:,parent0]))
        if keys[j]=='Dagger':r[:,j]=rot(.35*w*delta.clip(-.13,.13))@r[:,j]
        else:x[:,j]+=.12*w*(x[lag,j]-x[:,j]).clip(-65,65)
    if role=='Fidget' and not raw:
        # Keep a rolling fingertip contact on the wring. Separate opposing
        # pads along the palm-to-palm line and feather the constraint in time.
        from scipy.spatial.distance import cdist
        hands=[np.array(sorted(i for i in parts('Hand','Nail') if V[i,0]*s>0)) for s in (1,-1)]
        adjust=np.zeros(len(t))
        for j in np.flatnonzero((t>.19)&(t<.84)):
            a,b=[skin(x[j],r[j],ids) for ids in hands]
            dy=cdist(a[:,1:],b[:,1:])
            u,v=np.where(dy<9)
            if len(u):
                gap=a[u,0]-b[v,0]
                adjust[j]=max(0,(2-gap.min())*.5)
        adjust=gaussian_filter1d(adjust,.75)
        for side,sign in zip(sides,(1,-1)):
            for k,name in enumerate(keys):
                if name.startswith(side) and ('Hand' in name or any(d in name for d in digits)):
                    x[:,k,0]+=sign*adjust
    if loop:x[-1],r[-1]=x[0],r[0]
    elif not raw:
        x[0],r[0]=fit('Standing',0,0,False)
        if role!='Death':x[-1],r[-1]=x[0],r[0]
    if role=='Death':
        for j in range(1,len(x)):
            q=skin(x[j],r[j])
            x[j,:,2]-=q[:,2].min()
    return x,r
if __name__=='__main__':
    if sys.argv[1:]==['pack']:
        pack()
        sys.exit()
    for role in sys.argv[1:] or roles:
        save(role,*poses(role))
    if len(sys.argv)==1:pack()
