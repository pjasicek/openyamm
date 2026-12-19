"""Sample the motion sources, retime to the engine beats and solve the extremities in Blender axes."""
from bind import *
from scipy.interpolate import CubicHermiteSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from math import pi,sin,cos,sqrt,atan2,degrees
def rx(t):return rot('x',t)
def ry(t):return rot('y',t)
def rz(t):return rot('z',t)
def ease(t):
    x=np.clip(t,0.,1.)
    return x*x*(3-2*x)
def mix(a,b,x):return np.array(a)*(1-x)+np.array(b)*x
def curve(z,t,*values):return PchipInterpolator(t,values)(z)
def library(name):
    d=np.load(work/(name+'.npz'))
    n=d['names'].tolist()
    a=d['frames'][:,:,:,3]
    rest=d['rest'][:,:,3]
    l=rest[n.index('LeftUpLeg')]-rest[n.index('RightUpLeg')]
    a=a@rz(-degrees(atan2(l[1],l[0]))).T
    return dict(zip(n,a.transpose(1,0,2)))
spell={k:gaussian_filter1d(v,1.05,axis=0) for k,v in library('spell').items()}
fall=library('fall')
old=np.load(work/'old.npz')
reach=spell['LeftHand']-spell['Spine']
release=np.argmax(np.linalg.norm(reach[:,:2],axis=1))
aim=rz(degrees(atan2(-reach[release,0],-reach[release,1])))
settle=np.flatnonzero(abs(fall['Hips'][:,2]-fall['Hips'][-1,2])>.01)[-1]+1
def track(a,u):
    t=min(len(a)-1.00001,max(0.,u))
    j=int(t)
    return mix(a[j],a[j+1],t-j)
def gait(t,run):
    stance=.31 if run else .447
    stride=(2.128 if run else 1.224)*1000/scale
    a=stride*stance/2
    s=max(0,(t-stance)/(1-stance))
    y=(t-.5*stance)*stride if t<stance else CubicHermiteSpline([0,1],[a,-a],[stride*(1-stance)]*2)(s)
    lift=(141 if run else 76)*sin(pi*s)**2*(1+.46*cos(pi*s))
    roll=(42 if run else 24)*sin(2*pi*s)*sin(pi*s)+(15 if run else 7)*sin(pi*s)**2
    if not run:
        # Rock from heel through the flat plant and roll onto the toe before the leg passes through.
        roll=float(curve(t,[0,.065,.37,.45,.56,.73,.89,1],-8,0,0,8,23,11,-4,-8))
        lift=48*sin(pi*s)**2
        y-=31*np.sin(2*pi*s)
    return float(y),lift,roll
footsets=[]
for sign in [1,-1]:
    shoe=np.unique(T[np.isin(tags,['Shoe','Sole'])])
    footsets.append(V[shoe[sign*V[shoe,0]>0]])
def leg_pose(l,pelvis,hiprot,ankle,foot,put):
    side=sides[l]
    a,b,c=[H[side+k] for k in ('UpLeg','Knee','Foot')]
    hip=pelvis+hiprot@(a-H['Hips'])
    d=ankle-hip
    L=np.linalg.norm(d)
    m,n=np.linalg.norm(b-a),np.linalg.norm(c-b)
    along=(m*m-n*n+L*L)/(2*L)
    bend=foot@np.array([.055*(1-2*l),-1,0])
    axis=unit(d)
    knee=hip+along*axis+unit(bend-axis*(axis@bend))*sqrt(max(130,m*m-along**2))
    r=swing(b-a,knee-hip)
    q=swing(c-b,ankle-knee)
    put(side+'UpLeg',hip,r)
    put(side+'Knee',knee,blend(r,q,.5))
    put(side+'Leg',knee,q)
    put(side+'Foot',ankle,foot)
    put(side+'ToeBase',ankle+foot@(H[side+'ToeBase']-c),foot)

def body(role,j,look=(0,0)):
    frames=roles[role]
    u=j/frames
    t=j/60
    phase=u*2*pi
    X=heads.copy()
    R=np.tile(I,(len(keys),1,1))
    def put(k,x,r):
        i=keys.index(k)
        X[i],R[i]=x,r
    attack=role=='Attack'
    cast=role=='Cast'
    death=role=='Death'
    walking=role in ('Walking','Jog')
    run=role=='Jog'
    breath=sin(phase*2) if role=='Standing' else 0
    shift=sin(phase) if role=='Standing' else 0
    hit=bow=power=turn=lean=drop=0.
    sway=0.
    yaw=belly=hipPitch=0.
    drift=3.4*shift
    lookDown=1.5*breath
    root=H['Hips']+np.array([17*shift,0.,-4.])
    if walking:
        yaw=(7 if run else 5)*cos(phase-.19)
        belly=-yaw*.74
        lean=8 if run else 2
        drift=-yaw*.85
        root[0]=(18 if run else 28)*sin(phase)
        root[2]-=(44 if run else 2)+(26 if run else 15)*cos(phase*2-(1.4 if run else 0))
    if attack or cast:
        # Match the source peak to half-frame 32. Keep foot targets fixed through the whole turn.
        f=np.interp(j,[0,32,frames],[0,release,len(reach)-1])
        q=lambda k:aim@track(spell[k],f)
        e=ease(t/.22)*ease((frames-j)/18.)
        side=1 if attack else -1
        travel=q('Hips')-aim@spell['Hips'][0]
        root+=travel*[side,1,1]*.35*870*e
        arms=q('LeftArm')-q('RightArm')
        thighs=q('LeftUpLeg')-q('RightUpLeg')
        yaw=side*degrees(atan2(arms[1],arms[0]))*.76*e
        belly=side*degrees(atan2(thighs[1],thighs[0]))*.35*e
        hand=q('LeftHand')-q('Spine')
        power=e*np.clip((-hand[1]+.025)/1.29,0,1)
        turn=e*np.exp(-.5*((j-32)/15)**2)
        lean=(5+5*power)*e
        drift=-.82*yaw
        lookDown=-.6*lean
        root[2]-=e*17
    if role=='Hit':
        hit=float(curve(u,[0,.12,.26,.38,.68,1],0,.37,1,.86,.24,0))
        yaw=14*hit
        lean=-10*hit
        belly=4*hit
        root+=np.array([-18,32,-28])*hit
        drift=10*hit
        lookDown=-8*hit
    if role=='Fidget':
        bow=sin(pi*u)**2
        drift=-10*bow
        lookDown=14*bow
        lean=5*bow
        yaw=-6*bow
        root+=[-17*bow,0,-6*bow]
    if death:
        # Dying (7) drives the stagger, buckle, forward pitch and settle.
        u=float(fall_time(j))/frames
        f=u*settle
        hips=track(fall['Hips'],f)
        k=ease(t/.22)
        vec=track(fall['Head'],f)-hips
        sway=k*(1-ease((u-.56)/.24))
        drop=ease((u-.63)/.25)
        root+=k*(hips-fall['Hips'][0])*[870,930,850]
        root[2]=mix(root[2],188,drop)
        root[:2]=mix(root[:2],[-21,-826],ease((u-.73)/.15))
        hipPitch=float(curve(u,[0,.4,.59,.68,.78,.91,1],0,-6,9,38,72,90,90))
        lean=mix(np.clip(degrees(atan2(-vec[1],vec[2]))*.92,-19,94)*k,94,ease((u-.80)/.095))
        yaw=7*sway*sin(u*13)
        drift=-9*sway-59*drop
        lookDown=10*sway+3*drop
    foot_targets=[]
    for l,sign in enumerate([1,-1]):
        y=8.
        lift=roll=0.
        x=138
        if walking:
            y,lift,roll=gait((u+l*.5)%1,run)
            x=128
        if death:
            roll=float(curve(u,[0,.48,.64,.78,.9,1],0,0,24,52,80,80))
            x+=sign*28*sway+drop*4
            y+=sway*(-48*sign)
            y=mix(y,root[1]+curve(u,[.50,.58,.63,.67,.7,.73,.77,.9,1],90,235,425,617,706,747,754,754,754),ease((u-.49)/.135))
        q=rx(roll)
        if death:
            spread=ease((u-.71)/.2)
            q=rx(roll+10*spread)@rz([74,-82][l]*spread)
        a=H[sides[l]+'Foot']
        z=lift-((footsets[l]-a)@q[2]).min()
        foot_targets.append((np.array([sign*x,y,z]),q))
    pelvis=rz(belly)@rx(hipPitch)
    plant=1-ease(t/.22) if death else 1.
    if plant:
        for i,(ankle,_) in enumerate(foot_targets):
            offset=pelvis@(H[sides[i]+'UpLeg']-H['Hips'])
            delta=root+offset-ankle
            limit=ankle[2]-offset[2]+sqrt(max(0,759**2-delta[:2]@delta[:2]))
            root[2]-=np.logaddexp(0.,(root[2]-limit)/8)*8*plant
    if not walking:
        # Rise to a neutral stance at the entry and exit of each action.
        upright=1 if role=='Standing' else 1-ease((j if death else min(j,frames-j))/10)
        root[2]=mix(root[2],881.5,upright)
    put('Hips',root,pelvis)
    for i,(ankle,q) in enumerate(foot_targets):leg_pose(i,root,pelvis,ankle,q,put)
    chest=rx(lean)@rz(yaw)
    waist=root+pelvis@(H['Spine02']-H['Hips'])
    put('Spine02',waist,pelvis)
    mid=blend(pelvis,chest,.52)
    put('Spine01',waist+mid@(H['Spine01']-H['Spine02']),mid)
    p=waist+mid@[0,0,115]+[0,-3*breath,4*breath]
    def upper(v):return p+chest@(np.array(v)-[0,0,1163])
    put('Spine',upper(H['Spine']),chest)
    drift+=look[0]
    lookDown+=look[1]
    cheek=ease((u-.784)/.116) if death else 0.
    put('neck',upper(H['neck'])-[0,0,3*cheek],chest@rz(.88*drift)@rx(.035*lookDown))
    offset=np.array([0,-60 if lookDown>0 else 83,0])
    tilt=rx(lookDown)
    shiftHead=rz(drift)@(offset-tilt@offset+[0,min(0,lookDown/7),0])+[0,0,abs(lookDown)*.345]
    put('Head',upper(H['Head']+shiftHead)-[0,0,56*cheek],rx(-10*cheek)@chest@rz(drift+6*cheek)@tilt)
    # In the grip frame the shaft runs from little finger to index. Set the
    # elbow and distal direction first, then carry the grip as one rigid unit.
    for l,side in enumerate(sides):
        sign=1-2*l
        rootArm=H[side+'Shoulder']
        a=upper(rootArm)
        lower=H[side+'Hand']-H[side+'ForeArm']
        if not l:
            elbow=upper([324,-25,1169])
            staff=np.array([606.,-205,1082/scale])
            axis=I[2].copy()
            az=-29
            if hit:
                staff+=[0,-44*hit,41*hit]
                elbow=mix(elbow,a+[161,-116,-79],hit)
                axis=ry(6*hit)@axis
            if cast:
                staff=mix(staff,upper([605,-172,1257]),e)
                elbow=mix(elbow,upper([329,-23,1194]),e)
                az+=yaw
                axis=ry(-6*power)@axis
            along=rz(az)@I[0]
            if walking or attack or death:
                # Sweep the arm in a plane while the fist and shaft turn together.
                # A pole carried with no lateral bend is perpendicular to the forearm.
                fore=unit([215,-106,31])
                offset=-3.
                if walking:
                    c=cos(phase)
                    elbow=a+chest@([148,-59+31*c,-114] if run else [145,-36+10*c,-135])
                    fore=unit(chest@([.75,-.65,.19] if run else [.84,-.53,.145]))
                    axis=unit([-.43,-.29+.05*c,1] if run else [-.235,-.07,1])
                    offset=6.
                if attack:
                    push=ease((j-4)/28)*ease((frames-j-4)/32)
                    span=mix(np.linalg.norm(elbow-a),205,push)
                    elbow=a+span*unit(mix(unit([138,-25,-156]),[.70,-.66,.25],push)+[1.2*push*(1-push),0,0])
                    fore=unit(mix(fore,[.16,-.935,-.31],push)+[-.59*push*(1-push),0,0])
                    axis=unit(mix(axis,[-.32,-.715,.635],push))
                    offset+=10*push
                if death:
                    falloff=ease((u-.39)/.49)
                    elbow=mix(elbow,a+[140,139,-36],falloff)
                    elbow+=np.array([22,-86,-34])*sin(pi*falloff)**2
                    fore=unit(mix(fore,[.98,-.10,-.18],falloff))
                    axis=unit(rx(88.3*ease((u-.335)/.508)+12*sway)@axis-[.24*sway,0,0])
                    offset+=9*falloff
                along=Rotation.from_rotvec(axis*np.radians(offset)).apply(fore)
                back=unit(np.cross(axis,along))
                tip=np.cross(-axis,back)
                staff=elbow+fore*246+tip*grip[2]+back*grip[1]
                if not walking:
                    staff=mix([606,-205,1082/scale],staff,ease(j/9)*(1 if death else ease((frames-j)/10)))
                    along=mix(rz(-29)@I[0],along,ease(j/9)*(1 if death else ease((frames-j)/10)))
            poleR=swing(I[2],axis)@rz(30.363)
            staff[2]=max(staff[2],-(pole@poleR[2]).min())
            back=unit(np.cross(axis,along))
            handFrame=np.stack([-axis,back,np.cross(-axis,back)],axis=1)
            goal=staff-handFrame@grip
            orient=handFrame@basis.T
            put('Staff',staff,poleR)
            put('Socket_Staff_Head',staff+axis*(470.5/scale),poleR)
        else:
            # Humerus and forearm controls in chest space. Lift before the push.
            upperDir=chest@unit([-85,-5,-187])
            fore=chest@unit([-82,-82,-219])
            roll,ext,dev=0.,-5.,7.
            if walking:
                c=cos(phase)
                upperDir=chest@unit([-93,-25-(47 if run else 39)*c,-178])
                fore=chest@unit([-68,-(164 if run else 90)-59*c,-171 if run else -215])
                ext-=3*sin(phase)
            if attack:
                upperDir=mix(upperDir,chest@unit([-133,-46,-156]),e)
                fore=mix(fore,chest@unit([-94,-165,-147]),e)
            if bow or hit:
                upperDir=mix(upperDir,chest@unit([-128,-77,-137]),bow)
                fore=mix(fore,chest@unit([71,-227,12]),bow)
                upperDir=mix(upperDir,chest@unit([-95,-171,-52]),hit)
                if hit:
                    lift=ease(j/13)*ease((frames-j)/32)
                    fore=blend(I,swing(fore,chest@[83,-90,208]),lift)@fore
                roll+=27*bow-19*hit
            if cast:
                rise=ease(j/13)*ease((frames-j)/17)
                push=ease((j-11)/21)*ease((frames-j-11)/22)
                a[1]-=16*np.exp(-((j-34)/6)**2)*push
                upperDir=mix(upperDir,unit([-.45,-.20,-.87]),rise)
                upperDir=mix(upperDir,unit([-.015,-.99,-.12]),push)
                fore=mix(fore,unit([.24,-.91,.34]),rise)
                fore=mix(fore,unit([.19,-.96,.21]),push)
                roll=19*ease((j-2)/18)*ease((frames-j-2)/22)
                ext+=49*ease((j-5)/16)*ease((frames-j-5)/21)
                dev+=2*rise
            if death:
                upperDir=mix(upperDir,chest@unit([-.68,-.22,-.7]),sway)
                fore=mix(fore,chest@unit([-.27,-.82,-.5]),sway)
                upperDir=mix(upperDir,unit([-.75,.66,-.208]),drop)
                fore=mix(fore,unit([-.4,.82,-.40]),drop)
                roll+=77*drop
                ext-=12.0*drop
            elbow=a+unit(upperDir)*205
            fore=unit(fore)
            goal=elbow+fore*246
        fore=unit(goal-elbow)
        startR=chest@swing(H[side+'Elbow']-rootArm,chest.T@(elbow-a))
        lowerR=swing(startR@lower,fore)@startR
        if l:
            d=unit(H['RightMiddle1']-H['RightHand'])
            n=unit(np.cross(H['RightIndex1']-H['RightPinky1'],d))
            handAxes=np.stack([np.cross(d,n),n,d],1)
            carried=lowerR@swing(d,lower)@handAxes
            orient=carried@rz(roll)@ry(dev)@rx(ext)@handAxes.T
        # Both roll joints keep their axes collinear with the forearm.
        final=swing(orient@lower,fore)@orient
        # Transport part of the roll above the elbow so the short puff stays full.
        elbowR=blend(startR,lowerR,.52)
        spin=Rotation.from_matrix(final@lowerR.T).as_rotvec()@fore
        axis=unit(elbow-a)
        if not l:
            elbowR=Rotation.from_rotvec(unit(axis+fore)*spin*.36).as_matrix()@elbowR
            startR=Rotation.from_rotvec(axis*spin*.17).as_matrix()@startR
        elong=ease(np.linalg.norm(chest-startR)/1.8)
        put(side+'Shoulder',a+chest@[sign*9*elong,0,0],blend(chest,startR,.23))
        put(side+'Arm',mix(a,elbow,.13)+chest@[sign*24*elong,0,11*elong],blend(chest,startR,.92))
        put(side+'Elbow',elbow,elbowR)
        # One continuous turn for each stroke. The elbow side takes the
        # residual rotation while the cuff tracks the distal radius.
        if l:
            distal=-.59*roll if not cast else -.30*roll
        else:
            distal=-28+8*hit-4*bow
            if walking:distal=(-19.5-3*c) if run else (-25-c)
            if attack:distal-=4*push
            if cast:distal-=6*e
            if death:distal+=20*ease(j/46)-24*ease((j-46)/39)
        radius=Rotation.from_rotvec(-fore*np.radians(distal)).as_matrix()@final
        put(side+'ForeArm',elbow+.09*(goal-elbow),radius)
        gap=np.linalg.norm(final-orient)*6.
        put(side+'Twist',goal-fore*gap+final@(H[side+'Twist']-H[side+'Hand']),final)
        put(side+'Hand',goal,orient)
        lift=np.clip(((elbow-a)@chest[:,2]+184)/157,0,1)
        mantle=H[side+'Mantle']
        put(side+'Mantle',upper(mantle+[sign*20*lift,-9*lift,59*lift]),chest@ry(-sign*9*lift))
        if l:put('Socket_Palm_R',goal+orient@(H['Socket_Palm_R']-H[side+'Hand']),orient)
        for id,digit in enumerate(digits):
            parentKey=side+'Hand'
            for link in range(3):
                key=side+digit+str(link+1)
                i=keys.index(parentKey)
                r=R[i]
                angle=(ease((j-11)/15)*ease((frames-j-4)/25) if cast and l else 0)*([[12,9,7],[13,15,7],[16,25,9],[19,30,11],[21,35,13]][id][link])
                axis=np.diag([-1,1,1])@basis[:,0]
                delta=Rotation.from_rotvec(axis*np.deg2rad(angle if id else -angle*.5)).as_matrix()
                put(key,X[i]+r@(H[key]-H[parentKey]),r@delta)
                parentKey=key
    return X,R
