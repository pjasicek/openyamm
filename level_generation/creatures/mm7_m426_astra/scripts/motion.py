"""Phase align MM9 world trajectories. Convert pitch, twist, reach and support to the measured bind."""
from bind import *
from scipy.interpolate import PchipInterpolator
frames=dict(Standing=90,Walking=20,Jog=16,Attack=40,Cast=48,Hit=23,Death=48,Dead=3,Fidget=100,
            Ebora=20,Evil=20,King=20,Fall=48)
gaits=('Walking','Jog','Ebora','Evil','King')
loops=(*gaits,'Standing','Fidget')
falls=('Death','Fall','Dead')
sources['Ebora']=sources['Walking']
def smooth(t):
    x=clamp(t)
    return x*x*(3-2*x)
def curve(x,y,t):return PchipInterpolator(x,y)(t)
def span(x):return (x-x.min())/max(1e-5,np.ptp(x))
def delta(x):return x-x[0]
def orient(yaw,pitch,bank=0):
    return rot(X,pitch)@rot(Y,bank)@rot(Z,yaw)
def phase(name,t):
    if name=='Attack':return curve([0,.21,.36,.50,.61,1],[0,.105,.31,.525,.64,1],t)
    if name=='Cast':return curve([0,.375,.5,.58,1],[0,.057,.27,.39,1],t)
    if name=='Hit':return curve([0,.18,.60,1],[0,.20,.50,.84],t)
    if name=='King':return (t+.50)%1
    if name=='Dead':return t*0+1
    return t
def tracks(name):
    t=np.linspace(0,1,frames[name]+1)
    u=phase(name,t)
    d=sample(*sources[name],u)
    if name=='Walking':
        other=sample(*sources['Evil'],t)
        d={k:mix(v,other[k],.43) for k,v in d.items()}
    if name in loops:
        for v in d.values():
            v-=np.outer(t,v[-1]-v[0]).reshape(v.shape)
    p=d['Pelvis']
    chest=d['Spine2']
    travel=delta(chest-p)
    hip=delta(p)
    yaw=delta(d['yaw'])
    roll=delta(d['roll'])
    rise=hip[:,2]
    x,y=hip[:,0],hip[:,1]
    bank=-travel[:,0]*.15
    bend=-travel[:,1]*.162
    z=t*0
    lift=coil=reach=fall=thrust=breath=step=z
    if name in ('Standing','Fidget'):
        breath=sample(*sources['Standing'],t)
        stance=sample(*sources['Stance'],t)
        b=span(breath['Spine2'][:,1])
        x=24-30*b+delta(stance['Pelvis'])[:,0]*.32
        y=-3+10*b
        rise=z+5
        yaw+=-5+4*b+.25*delta(stance['yaw'])
        breath=b*11
        bend+=-b*3.1
        if name=='Fidget':
            reach=smooth((t-.155)/.19)*(1-smooth((t-.54)/.17))
            yaw-=reach*22
            x+=travel[:,0]*.8
            y+=travel[:,1]*.45
    elif name in gaits:
        jog=name=='Jog'
        x=p[:,0]-np.mean(p[:-1,0])
        rise=(p[:,2]-max(p[:,2]))*(.79 if jog else .83)+(14 if jog else 0)
        yaw=d['yaw']-np.mean(d['yaw'][:-1])
        roll=d['roll']-np.mean(d['roll'][:-1])
        y=(rise-rise.mean())*(.09 if jog else .22)
        bend=(14 if jog else 3)+np.clip(bend,-2,2)
        bank=travel[:,0]*(.018 if jog else .10)
    elif name=='Attack':
        # The staff is one-handed. Counterwind against the two-handed sweep to bring the left shoulder forward.
        r=sample(*sources['Coil'],curve([0,.22,.395,.5,1],[0,.27,.351,.55,1],t))
        yaw=-.84*yaw-.36*delta(r['yaw'])
        roll=.30*yaw
        coil=clamp((r['Pelvis'][:,0]-r['Pelvis'][0,0])/139)
        lift=span(d['LHand'][:,2]-chest[:,2])
        reach=span(-d['Spine2'][:,1])
        thrust=clamp((-delta(chest)[:,1]-15)/150)
        x=hip[:,0]*1.93+delta(r['Pelvis'])[:,0]*.16
        y=hip[:,1]*2.62+coil*59
        rise=hip[:,2]*1.30-67*coil+4*thrust
        bend=bend*1.52-9*coil
        bank*=.38
    elif name=='Cast':
        r=sample(*sources['Gather'],curve([0,.375,.5,.58,1],[0,.21,.39,.45,1],t))
        coil=clamp(delta(r['Spine2'])[:,1]/179)
        reach=clamp(-delta(chest)[:,1]/100)
        thrust=clamp(-delta(r['Spine2'])[:,1]/270)
        lift=span(d['LHand'][:,2])
        yaw=yaw*1.18+coil*28
        roll=yaw*.33
        x=hip[:,0]+.73*delta(r['Pelvis'])[:,0]
        y=hip[:,1]*2.1+delta(r['Pelvis'])[:,1]*.69
        rise=hip[:,2]*.68-coil*34-thrust*36
        bend+=-10*coil+7*thrust
    elif name=='Hit':
        yaw=yaw*1.44
        roll*=.7
        reach=span(chest[:,1])
        rise*=.38
        bend*=1.39
        y*=1.42
        x*=-.87
        bank*=-1
    elif name in falls:
        # Use the donor's centre of mass and separate the landings of sacrum, chest and skull.
        fall=clamp((935-p[:,2])/710)
        late=smooth((u-(.35 if name=='Death' else .68))/.19)
        fall=np.maximum(fall,late)
        x=hip[:,0]*1.3
        y=hip[:,1]
        rise=np.maximum(-714,p[:,2]-p[0,2]-15*fall)
        rise=mix(rise,-714+np.maximum(0,p[:,2]-245)*.44,late)
        settle=smooth((u-.35)/.19)
        rise-=94*settle
        lean=np.degrees(np.arctan2(chest[:,1]-p[:,1],chest[:,2]-p[:,2]))
        bend=mix(-lean,-91,late)
        bend=np.maximum(bend,-np.degrees(np.arccos(np.clip((213-935-rise-94*settle)/450,-1,1))))
        bend=np.minimum(bend,18)
        bank=bank*(1-fall)
        yaw=yaw*2.39*(1-.83*late)
        roll=yaw*.5
    if name=='Attack':
        from scipy.ndimage import gaussian_filter1d
        def lead(v):
            start=t*frames[name]
            lead=2.25*smooth((t-.18)/.17)+.088*np.exp(-((start-15)/.60)**2)
            return np.interp(start+lead,start,gaussian_filter1d(v,.94,mode='nearest'))
        x,y,yaw,roll,bend,rise=map(lead,[x,y,yaw,roll,bend,rise])
    return locals()
def leg_support(a,i,s,sign,hip):
    name=a['name']
    d=a['d']
    tip=0.
    toe=0.
    y=-7-sign*46.
    x=sign*112.
    h=0.
    side=s[0]
    v=d[side+'Foot']
    if name in gaits:
        jog=name=='Jog'
        speed=3800 if jog else 1900
        # Find the advancing heel and lock the ball over the support interval, in world space.
        left=np.argmin(d['LFoot'][:-1,1])
        phase0=(left/frames[name]+(.0625 if jog else 0))
        ph=(a['t'][i]-phase0-(.5 if sign<0 else 0))%1
        contact=.3125 if jog else .48
        step=speed*frames[name]/30
        flight=clamp((ph-contact)/(1-contact))
        push=smooth((ph-contact+.105)/.115)*(1-smooth(flight))
        # Cubic swing with matching speed at toe-off and heel strike, modulated by donor clearance.
        swing=mix(smooth(flight),flight,.55 if jog else .27)
        y=step*(ph-contact/2-swing)+(28 if jog else -12)
        h=(np.sin(np.pi*flight)**1.55)*((50 if jog else 23)+.32*(v[i,2]-min(v[:,2])))
        x=sign*(71 if jog else 67)+v[i,0]-np.mean(v[:-1,0])
        tip=push*(25 if jog else 14)
        if jog:h=h*(.41-.34*smooth((flight-.31)/.36))+28*clamp(11*min(flight,1-flight))
        toe=tip*smooth(flight*1.75)
    if name=='Hit' and sign<0:
        y+=150*smooth((i-1)/5)*(1-smooth((i-9)/12))
    if name in ('Attack','Cast'):
        x=sign*145
        y=-7-sign*(117 if name=='Attack' else 152)
        if name=='Attack':
            if sign<0:tip=14*a['thrust'][i]*(1-smooth((i-20)/10))
        elif sign<0:tip=14*a['thrust'][i]
    if name in falls:
        g=a['fall'][i]
        late=a['late'][i]
        ankle=v[i]-d['Pelvis'][i]
        kick=clamp((v[i,2]-v[0,2])/430)
        settle=a["settle"][i]
        tip=-82*g
        toe=tip
        h=g*(kick*242+9)*(1-settle)+settle*14+14*4*settle*(1-settle)
        x=sign*(111-2*g)
        y=mix(v[i,1]-v[0,1]+y,hip[1]-np.sqrt(max(0,834**2-(hip[2]-89-h)**2))+65*g,g)
        y+=.18*ankle[1]*(1-g)
        x=mix(x,sign*(165 if sign>0 else 174),settle)
        y=mix(y,hip[1]-(832 if sign>0 else 830),settle)
    R=rot(X,tip)
    if name in falls:R=rot(Y,sign*(16 if sign>0 else 42)*settle)@R
    U=R if name in falls else rot(X,toe)
    foot=base[s+'Foot']
    ball=base[s+'Toe0']
    ankle=np.array([x,y,89.])+(I-R)@(ball-foot)
    if name in falls:ankle-=(I-R)@(ball-foot)*settle
    # Calculate the planted height from actual sole samples, including toe articulation.
    points=sec['legs'][0 if sign==1 else 1]
    points=np.array(points)[V[points,2]<80]
    w=clamp((-V[points,1]-136)/35)[:,None]
    posed=(V[points]-foot)@R.T+w*((V[points]-ball)@(U-R).T)
    ankle[2]=h-posed[:,2].min()+.45
    return ankle,R,U
def pose(a,i):
    name=a['name']
    d=a['d']
    yaw,roll,bend,bank,rise,x,y,lift,reach,coil,thrust,fall,breath=(a[k][i] for k in
        'yaw roll bend bank rise x y lift reach coil thrust fall breath'.split())
    hip=base[root]+[x,y,rise]
    pr=orient(roll,bend*(.16+.84*fall+.77*fall*(1-fall)))
    if name in falls:pr=lerp(pr,rot(X,-90),smooth((a['u'][i]-.304)/.084))
    feet=[leg_support(a,i,s,sign,hip) for s,sign in sides]
    if name not in falls:
        ceilings=[]
        for (s,sign),(ankle,_,_) in zip(sides,feet):
            offset=pr@(base[s+'Thigh']-base[root])
            lateral=norm((hip+offset-ankle)[:2])
            ceilings.append(ankle[2]+np.sqrt(850**2-lateral**2)-offset[2])
        hip[2]=min(hip[2],min(ceilings))
        if name=='Standing':hip[2]=max(ceilings)+.35
    chest=orient(yaw,bend,bank)
    face=orient(np.clip(yaw*.24,-12,12),np.clip(bend*.24,-8,8),bank*.17)
    if name=='Fidget':face=orient(-10*reach,4*reach,-10*reach)
    if name=='Hit':face=orient(yaw*.54,bend*.78,bank*.65)
    if name in falls:face=orient(yaw+16*a['settle'][i],bend+12*fall*(1-a['late'][i]),bank)
    p={root:hip}
    r={root:pr}
    for j,k in enumerate(trunk[1:]):
        par=parent[k]
        amount=([.66,.94,1,1,1,1] if name=='Jog' else [.27,.65,.95,1,1,1])[j]
        r[k]=lerp(pr,chest,amount)
        if k=='Neck':r[k]=lerp(chest,face,.49)
        if k=='Head':r[k]=face
        p[k]=p[par]+lerp(r[par],r[k],.58)@(base[k]-base[par])
        if k=='Spine2':p[k]+=Z*breath
        if name in falls:p[k]+=Z*a['settle'][i]*[86,8,0,0,0,0][j]
        if k=='Head':
            angle=norm(Rotation.from_matrix(chest.T@face).as_rotvec())
            p[k]+=chest@Z*angle*49*(1-fall)
            if name in falls:p[k][2]-=47*a['late'][i]
    for (s,sign),(ankle,R,U) in zip(sides,feet):
        start=hip+pr@(base[s+'Thigh']-base[root])
        v=ankle-start
        forward=unit((mix(-Y,Z,fall)+sign*(.04 if name in gaits else .10)*X))
        if name in falls:forward=unit(mix(forward,unit([sign,0,1.28 if sign>0 else .88]),a['settle'][i]))
        pole=unit(forward-unit(v)*(forward@unit(v)))
        L=norm(base[s+'Calf']-base[s+'Thigh'])
        M=norm(base[s+'Foot']-base[s+'Calf'])
        mid=.5+(L**2-M**2)/(2*v.dot(v))
        knee=start+mid*v+pole*np.sqrt(max(0,L**2-(mid*norm(v))**2))
        for k,pos,rot_ in [('Thigh',start,swing(base[s+'Calf']-base[s+'Thigh'],knee-start)),
                ('Calf',knee,swing(base[s+'Foot']-base[s+'Calf'],ankle-knee)),
                ('Foot',ankle,R),('Toe0',ankle+R@(base[s+'Toe0']-base[s+'Foot']),U)]:
            p[s+k],r[s+k]=pos,rot_
        arm(a,i,s,sign,p,r)
    return p,r

def arm(a,i,s,sign,p,r):
    name=a['name']
    d=a['d']
    L=sign>0
    M=np.diag([sign,1,1])
    chest=r['Spine3']
    pivot=p['Spine3']
    u,e,h=s+'UpperArm',s+'Forearm',s+'Hand'
    up0=base[e]-base[u]
    low0=base[h]-base[e]
    A=chest@M
    side=s[0]
    q=d[side+'Hand']-d[side+'UpperArm']
    q0=d[side+'Forearm']-d[side+'UpperArm']
    du=unit(q0[i])-unit(q0[0])
    dl=unit(q[i]-q0[i])-unit(q[0]-q0[0])
    lift,reach,coil,thrust,fall,breath=(a[k][i] for k in 'lift reach coil thrust fall breath'.split())
    upper=A@unit([.43,-.14,-1])
    lower=A@unit([.06,-.93,-.62] if L else [-.025,-.49,-1])
    shaft=A@unit([-.48,-.41,.91] if L else [-.21,-.97,.30])
    curl=1
    adjust=0.
    if name in ('Standing','Fidget'):
        if L:
            lower=A@unit([.06,-.93,-.49])
            shaft=A@unit([-.31+.15*reach,-.42,.91])
        upper+=A@np.array([.03,.095,0])*breath/11
        lower+=A@np.array([.015,.043,-.055])*breath/11
    if name in gaits:
        swing_=(q[i,1]-q[:-1,1].mean())/435
        jog=name=='Jog'
        upper=A@unit([.59,.66*swing_-.14,-1])
        lower=A@unit([-.13,-.96+.61*swing_,-.58] if L else [.18,-.62+.54*swing_,-1])
        if jog:
            upper=A@unit([.72,.60*swing_-.24,-1])
            lower=A@unit([-.16,-1,-.12-.93*swing_])
        shaft=A@unit([.24 if jog else -.29,-.29,.91] if L else [-.26,-1,.19])
    elif name=='Attack':
        d0=d['LHand']-d['LUpperArm']
        # Extract elevation and downstroke from the moving hand. Its return is the donor recovery.
        high=span(d0[:,2])[i]
        pull=clamp(-delta(d0)[i,1]/460)
        strike=thrust
        if L:
            # Keep both arcs of the King's mirrored arm. Measure pitch relative to gravity
            # and retime the downswing along the donor curves to lead with the shoulder.
            def arc(v,delay):
                pitch=np.degrees(np.unwrap(np.arctan2(-v[:,1],-v[:,2])))
                apex=np.argmax(pitch)
                rise=clamp((pitch[i]-pitch[0])/(pitch[apex]-pitch[0]))
                down=1-clamp((pitch-pitch[20])/(pitch[apex]-pitch[20]))
                down[:apex]=0
                sweep=np.interp(i-delay*(1-smooth((i-18)/2)),np.arange(len(q)),down)
                return rise if i<apex else 1,sweep
            up,send=arc(q0,.43)
            fore,drive=arc(q-q0,.13)
            _,whip=arc(q-q0,.90)
            ret=clamp((q[i,1]-q[0,1])/350) if i>=20 else 0
            finish=smooth((i-20)/6)*ret
            recovery=smooth((i-26)/14)
            wind=coil*(1-up)
            def throw(pitch,x):return unit(rot(X,-pitch)@[x,0,-1])
            upper=throw(8+152*up-72*send-38*wind-54*finish,.43+.25*wind-.35*send-.53*finish)
            upper=unit(mix(upper,rot(Z,a["yaw"][i])@upper,1-send))
            upper=unit(upper+A@X*.27*up*(1-send))
            lower=throw(57+138*fore-120*drive-51*wind-32*finish,.06+.2*wind-.55*drive-.16*finish)
            # Supinate through the crest and pronate as the tip travels past the hip.
            guide=unit(mix(unit([-.48,-.41,.91]),unit([.81,.405,.95]),up))
            guide=unit(mix(guide,unit([.025,-1,-.054]),whip)+(X*.42+Z*.13)*np.sin(whip*np.pi))
            guide=unit(guide+(X*.34-Z*.18)*np.exp(-((i-15.55)/.99)**2)-X*.31*np.exp(-((i-13.5)/1.25)**2))
            guide=unit(mix(guide,unit([-.80,-.60,-.48]),finish))
            shaft=unit(mix(guide,shaft,recovery))
            upper=unit(mix(upper,A@unit([.43,-.14,-1]),recovery))
            lower=unit(mix(lower,A@unit([.06,-.93,-.62]),recovery))
            adjust=send*(1-recovery)
        else:
            amount=clamp(coil+.3*pull)*(1-.47*smooth((i-13)/3))
            upper=unit(mix(upper,unit([-.39,-1,-.075]),amount))
            lower=unit(mix(lower,unit([.13,-1,.20]),amount))
            upper=unit(mix(upper,unit([-1.38,.35,-.65]),strike))
            lower=unit(mix(lower,unit([-.89,.11,-.19]),strike))
            shaft=unit(mix(shaft,Z,amount))
            curl=1-clamp(amount+strike)
    elif name=='Cast':
        if L:
            # Map the resurrection's elbow upswing to the upward thrust.
            motion=span(d['LForearm'][:,2]-d['LUpperArm'][:,2])
            send=mix(smooth((motion[i]-.16)/.81),smooth((i-17)/7),.76) if i<=24 else smooth((43-i)/15)
            send=mix(send,1.,smooth((i-22)/2)*(1-smooth((i-27)/7)))
            send*=1-.063*np.exp(-((i-26)/1.4)**2)
            pull=coil*(1-send)
            upper=unit(upper+.22*du+A@[.24*pull,.24*pull,0])
            lower=unit(lower+.16*dl+A@[-.41*pull,.10*pull,.91*pull])
            upper=unit(mix(upper,unit([.23,-1,.085]),send))
            lower=unit(mix(lower,unit([-.247,-1,.07]),send))
            shaft=unit(mix(shaft+X*.55*pull,unit([.28,-1,.46]),send))
        else:
            upper=unit(upper+.52*du+A@[reach*.81,-coil*.5,0])
            lower=unit(lower+.52*dl+A@[reach*.92,-coil*.54,reach*.74])
            curl=1-clamp(reach+coil)
    elif name=='Hit':
        upper=unit(upper+.87*du+.48*reach*M@X)
        lower=unit(lower+.84*dl+.31*reach*M@X)
        if not L:curl=1-reach
        else:
            wide=smooth((i-1)/4)*(1-smooth((i-13)/10))
            upper=unit(mix(upper,unit([1,.08,-.93]),wide))
            lower=unit(mix(lower,unit([.88,-.28,-1]),wide))
            shaft=unit(mix(shaft,unit([.85,-.65,.18]),wide))
    elif name in falls:
        # Keep the staff on the outer side as she lands, both palms free of the floor.
        upper=unit(mix(upper,unit(q0[i]),.72)+M@[.36,-.25,0])
        lower=unit(mix(lower,unit(q[i]-q0[i]),.72)+M@[.18,-.34,0])
        settle=clamp(1.13*fall)
        upper=unit(mix(upper,unit(M@[1,-.28,-.45]),settle))
        lower=unit(mix(lower,unit(M@[1,-.56,-.25]),settle))
        shaft=unit(mix(shaft,unit(M@[.56,1,0]),settle))
    elif name=='Fidget' and not L:
        # A low elbow with the palm beside the cheek. Sweep the open hand out on the way down.
        t=a['t'][i]
        touch=smooth((t-.038)/.31)*(1-smooth((t-.569)/.238))
        stroke=smooth((t-.305)/.233)
        open_=smooth((t-.55)/.18)*(1-smooth((t-.72)/.18))
        rise=smooth((t-.18)/.16)*(1-smooth((t-.565)/.155))
        elbow=unit([-.60-.47*stroke,-1,-.61-.147*stroke])*norm(up0)
        lower0=unit([.147+.289*stroke,.104+.132*stroke,1])
        upper=unit(mix(upper,unit([-.64,-.49,-1]),open_))
        lower=unit(mix(lower,unit([-.85,-.64,.52]),open_))
        upper=unit(mix(upper,unit(elbow),touch))
        lower=unit(mix(lower,lower0,touch)-Y*.46*np.sin(touch*np.pi))
        shaft=unit(mix(shaft,X,touch))
        curl=1-.60*touch-open_*(1-touch)
    if name=='Hit' and not L:upper-=.35*X
    upper=unit(upper)
    lower=unit(lower)
    angle=np.degrees(np.arccos(np.clip(upper@lower,-1,1)))
    lim=np.clip(angle,16 if name=="Attack" and L else 26 if L or name not in loops else 6,139 if name=="Fidget" else 108-7*np.sin(adjust*np.pi))
    if lim!=angle:
        lower=rot(np.cross(upper,lower),lim-angle)@lower
    overhead=clamp((upper@chest@Z-.1)/.8)
    wind=coil*(1-lift) if name=='Attack' and L else 0
    k=s+'Roll'
    r[k]=chest
    p[k]=pivot+chest@(base[k]-base['Spine3'])+A@[0,20,19]*overhead+A@[-4,29,39]*adjust+A@[-11,13,16]*fall
    p[u]=pivot+chest@(base[u]-base['Spine3'])+A@[28*overhead+22*adjust+19*fall,-42*overhead-38*wind-23*adjust,23*overhead+12*adjust]
    p[e]=p[u]+upper*norm(up0)
    p[h]=p[e]+lower*norm(low0)
    if name=='Fidget' and not L:
        for joint in (u,e,h):p[joint]+=Z*(55-56*stroke)*rise-X*11*rise+Y*(23*stroke)*rise+X*6*stroke*rise
        p[k]+=Z*22*rise
    if name in falls:
        bounce=max(0,(q[i,2]-q[-1,2])*.35)
        p[e][2]=max(p[e][2]-32*a['late'][i],52+bounce)
        p[h][2]=max(p[h][2]-28*a['late'][i],(58 if L else 39)+bounce)
        lower=unit(p[h]-p[e])
        upper=unit(p[e]-p[u])
    # Palm plane and axial twist are solved separately. Forearm twist cannot swing the cuff.
    sideAxis=unit(shaft-lower*(lower@shaft))
    sideAngle=np.clip(np.arcsin(np.clip(lower@shaft,-1,1))-np.radians(grip_lean),np.radians(-18),np.radians(29)) if L else np.arcsin(np.clip(lower@shaft,-.21,.29))
    axis=lower*np.cos(sideAngle)-sideAxis*np.sin(sideAngle)
    across=-sideAxis*np.cos(sideAngle)-lower*np.sin(sideAngle)
    palm=np.column_stack((across,np.cross(axis,across)*sign,axis))
    if name=='Fidget' and not L:
        aim=p['Head']+r['Head']@[-70,30+66*stroke,80-132*stroke]
        A0=unit(aim-p[h])
        # Flex around the knuckle line as the index and middle fingers comb behind the ear.
        tilt=min(48,np.degrees(np.arccos(np.clip(lower@A0,-1,1))))
        across=unit(np.cross(lower,A0))
        across=unit(mix(unit([-.9,.43,.01]),across,smooth((t-.255)/.075)))
        aim=rot(across,tilt)@lower
        comb=np.column_stack((across,sign*np.cross(aim,across),aim))
        palm=lerp(palm@M,comb@M,touch*smooth((t-.24)/.09))@M
    r[h]=palm@basis.T@M
    r[u]=swing(chest@up0,upper)@chest
    c=s+'Clavicle'
    p[c]=pivot+chest@(base[c]-base['Spine3'])
    r[c]=chest
    neutral=swing(r[u]@low0,lower)@r[u]
    rolled=swing(r[h]@low0,lower)@r[h]
    # Distribute axial roll along the arm without rotating a single span through a half turn.
    twist=Rotation.from_matrix(rolled@neutral.T).as_rotvec()@lower
    if L and name in ("Attack","Cast") and twist>.35:twist-=2*np.pi
    r[u]=rot(upper,np.degrees(twist)*.19)@r[u]
    r[e]=rot(lower,np.degrees(twist)*.48)@neutral
    for k,joint,rotation in [(s+'UpperArmTwist',u,lerp(chest,r[u],.46)),
                            (s+'ForearmTwist',e,rolled)]:
        r[k]=rotation
        p[k]=p[joint]+rotation@(base[k]-base[joint])
    if not L:
        r['R_Crease']=r[e]
        p['R_Crease']=p[e]+unit(upper+lower)*clamp((lim-115)/24)*29
    for digit in range(5):
        for j in range(3):
            k=s+'Finger'+str(digit)+('' if not j else str(j))
            par=parent[k]
            p[k]=p[par]+r[par]@(base[k]-base[par])
            flex=(0 if L or digit==0 else (curl*(6+digit*1.35)-(1-curl)*3))
            spread=0 if L or j or digit==0 else (1-curl)*(digit-2.5)*5.5
            r[k]=r[par]@M@basis@rot(Y,spread)@rot(X,flex)@basis.T@M
