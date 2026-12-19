"""Sample donor channels, remove their stance bias, then solve contacts in world space."""
from rig import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
clips={'Standing':('Standing',90),'Walking':('Walking',25),'Jog':('Running',18),
       'Attack':('AttackRanged',45),'Strike':('AttackMelee',34),'Cast':('ResurrectSpell',54),
       'Hit':('Hit2',23),'Death':('Death2',48),'Dead':('Death2',3),'Fidget':('Standing',90)}
loops=['Standing','Walking','Jog','Fidget']
walks=['Walking','Jog']
evil=actor('evilsorcerer')
zero,neutral=read(king,'Standing')
def saturate(x):return np.clip(x,0.,1.)
def ease(x):
    v=saturate(x)
    return v*v*(3-2*v)
def window(t,a,b,c,d):return ease((t-a)/(b-a))*ease((d-t)/(d-c))
def phase_clock(role,t):
    # Times in 60 Hz samples. Retain the donor bounce and the original impact.
    if role=='Strike':
        return PchipInterpolator([0,5,9,14,20,25,29,31,34,36,39,68],
            [0,5,8,11,16,23,28.5,32,34.4,36,39,68])(t*68)/68
    if role=='Death':
        return PchipInterpolator([0,8,16,24,31,36,40,47,51,58,66,73,76,84,96],
            [0,7,13,19,26,31,39,49,56,66,78,87,91,97,108])(t*96)/108
    return t
def times(role,sub=1):
    name,count=clips[role]
    t=phase_clock(role,np.linspace(0,1,sub*count+1))
    if role=='Cast':
        t=PchipInterpolator([0,.247,.47,.56,.78,1],[0,.115,.39,.50,.74,1])(t)
    if role=='Hit':
        t=PchipInterpolator([0,.27,.54,.87,1],[0,.145,.42,.81,1])(t)
    if role=='Death':
        # Spread the last drop over the adjoining frames, preserving the bounce.
        t=PchipInterpolator(np.array([0,.2,.39,.55,.72,.92,1.08,1.24,1.43,1.55,1.68,1.8])/1.8,
          [0,.101,.21,.43,.603,.67,.706,.739,.754,.77,.897,1])(t)
    if role=='Dead':t[:]=1
    return t*king.clip_times(name)[-1]
def sample(role):
    clip,n=clips[role]
    data=W/(clip+str(n)+'.npz')
    ts=times(role,2)
    if data.exists():
        d=np.load(data)
        if np.array_equal(d['t'],ts):return d['p'],d['a'],d['e']
    p,a=map(np.array,zip(*(read(king,clip,t) for t in ts)))
    e=np.zeros_like(p)
    if role=='Cast':
        u=evil.clip_times('AttackRanged')[-1]
        q,_=read(evil,'AttackRanged',0)
        for k,t in enumerate(np.linspace(0,1,2*n+1)):
            x,_=read(evil,'AttackRanged',u*t)
            e[k,:len(x)]=x-q
    np.savez(data,t=ts,p=p,a=a,e=e)
    return p,a,e
def put(g,n,r,q):
    k=index[n]
    g[k]=at(r,bind[k,:3,3],q)
def anchor(g,n):
    k=index[n]
    return apply(g[k],bind[k,:3,3])
def elbow(a,w,pole,u=239,v=212):
    d=unit(w-a)
    length=np.linalg.norm(w-a)
    r=np.clip(length,np.sqrt(u*u+v*v-2*u*v*.72),.988*(u+v))
    x=(r*r+u*u-v*v)/(2*r)
    return a+d*x+unit(pole-d*(pole@d))*np.sqrt(max(0,u*u-x*x)),a+r*d
def aim(d,hint,sign):
    f=unit(d)
    n=unit(np.cross(f,hint))*sign
    return np.array([np.cross(n,f)*sign,n,f]).T
def hand_at(a,gr,axis,pole,i,preferred=0.):
    # The elbow belongs to a circle normal to the staff. Intersect with the upper arm sphere.
    sign=signs[i][0]
    dist=gr-a
    along=dist@axis
    away=dist-along*axis
    vec=unit(away)
    tangent=np.cross(axis,vec)
    radius=np.linalg.norm(grip+[0,0,212])
    natural=elbow(a,gr,pole,239,296)[0]
    lift=mix(np.clip(along-np.clip(along,-195,163),-91,124),np.clip((gr-natural)@axis,-81,62),preferred)
    tilt=np.arcsin(lift/(212+grip[2]))
    rad=np.sqrt(radius**2-lift**2)
    proj=(dist@dist+radius**2-239**2-2*lift*along)/(2*rad*max(1,np.linalg.norm(away)))
    phi=np.arccos(np.clip(proj,-.999,1.))
    optimal=np.arctan2(-pole@tangent,unit(gr-natural)@vec)
    az=mix(-phi*sign,np.sign(optimal)*phi,preferred)
    ray=turn(axis,np.degrees(az))@vec
    h=turn(axis,sign*np.degrees(np.arctan2(-grip[1],212+grip[2])))@ray
    F=aim(h,-axis,sign)
    w=gr-F@grip
    return w-(h*cos(tilt)+axis*sin(tilt))*212,w,aim(h,-axis,sign)
def bisect(x,y):return relative(y@x.T,.5)@x
def retarget(role,k,p,r,ev):
    count=clips[role][1]
    t=phase_clock(role,k/count)
    walk=role in walks
    dying=role=='Death'
    fidget=role=='Fidget'
    attack=role=='Attack'
    hit=role=='Hit'
    strike=role=='Strike'
    cast=role=='Cast'
    g=np.repeat(np.eye(4)[None],len(names),0)
    d=p-zero
    yaw=lambda a:np.degrees(np.arctan2(a[1],a[0]))
    twist=yaw(p[9]-p[14])-yaw(zero[9]-zero[14])
    if walk:twist-=11 if role=='Walking' else 24
    if dying:twist*=2.9
    if role=='Standing':twist+=.14*d[7,1]
    if fidget:twist+=.25*d[7,1]
    if hit:twist*=1.13
    if cast:
        thrust=window(t, .245,.472,.554,.891)
        gather=window(t,0,.24,.25,.46)
        pulse=window(t,.46,.49,.55,.61)*sin(2*pi*(1.8*t-.85)*7)
        twist+=ev[9,1]*.03-22*gather+7*thrust
    if strike:
        winding=window(k*2,7,20,20,31)
        twist+=22*winding-7*window(t,.07,.17,.37,.45)
    R=turn(Z,twist)
    # Shoulder line and base of the neck carry the action. Remove the donor's fixed stoop.
    up=p[6]-p[1]
    pivot=zero[6]-zero[1]
    lean=swing(pivot,up)
    if walk:lean=relative(lean,.72)
    if dying:lean=swing(Z,up)
    if cast:lean=turn(X,14*thrust-8*gather)@lean
    if dying:
        # Keep the direction of fall and carry some shoulder turn down to the floor.
        lean=turn(Y,15*ease(-d[1,2]/540)-9*ease((-d[1,2]-378)/170))@lean
    if strike:lean=turn(X,-3*winding)@lean
    if dying:
        sway=window(k*2,24,35,35,49)
        lean=turn(Y,11*sway)@lean
    body=lean@R
    if dying:body=turn(Z,-44*ease((-d[1,1]-50)/273)*(1-ease((-d[1,2]-305)/236)))@body
    delta=d[1]*1.12
    if walk:
        delta[1]=0
        delta[2]-=42 if role=='Walking' else 4
        run=role=='Jog'
        phase=(t-(.238 if run else .479))%1
        delta[0]*=.76
    if attack:delta[1]*=2.48
    if hit:delta[1]*=1.6
    if cast:delta+=np.array([-18,-144,-43])*thrust+Y*95*gather
    if dying:
        delta[2]=d[1,2]*1.07
        delta[0]+=d[1,1]*.23
    if fidget:delta[0]+=.82*d[7,1]
    if role in ('Standing','Fidget'):delta[1]*=2.8 if fidget else 1.53
    root=pel+delta
    if role in ('Standing','Fidget'):root[2]=860+d[1,2]*1.25
    # Ground IK uses measured shoe support. Walking and running retain the ankle paths.
    bend=ease((-d[1,1]-130)/245) if dying else 0
    fall=ease((-d[1,2]-150)/382) if dying else 0
    bottom=relative(lean,.31 if not dying else .88)@turn(Z,twist*(.14 if not dying else .62))
    if strike:bottom=bottom@turn(Z,4*winding)
    if walk:
        bottom=turn(Z,-(13 if run else 10)*cos(2*pi*phase))@relative(lean,.28)
    if dying:
        root[2]=max(162,root[2]-252*bend*(1-fall))
    if dying:
        # Keep the second bounce, but settle the nearer shoulder and cheek on the floor.
        landed=ease((t-.797)/.062)
        root[2]-=landed*max(0,root[2]-184)*.72
        root[2]=max(root[2],200*landed)
        height=min((body@v)[2] for v in ([93,-134,565],[-93,-134,565],[0,-133,643]))
        pitch=np.degrees(np.arcsin(np.clip((height+root[2]-19)/580,-.1,.37)))
        body=turn(X,pitch*landed)@body
        roll=np.degrees(np.arctan2(body[2,0],body[2,1]))
        body=turn(Y,landed*max(0,roll-31.4))@body
    g[index['Pelvis']]=at(bottom,pel,root)
    spine=mix(root+Z*268,root+body@(Z*268),.54)
    if dying:spine=root+body@(Z*268)
    beltrot=bisect(bottom,body)
    if strike:beltrot=turn(Z,-10*winding)@beltrot
    g[index['Spine1']]=at(beltrot,[0,0,1128],spine)
    # Chest and fittings move as one high section.
    chest=at(body,[0,0,1128],spine)
    for n in ('Spine2','Spine3','Collar'):g[index[n]]=chest
    g[index['Spine']]=at(bottom,pel,root)
    focus=r[7]@neutral[7].T
    if walk:focus=relative(focus,.55)
    local=Rot.from_matrix(body.T@focus).as_rotvec()
    local=np.clip(local,[-.32,-.24,-.67],[.29,.24,.67])
    gesture=window(t,.045,.36,.68,.982) if fidget else 0
    if fidget:
        local+=gesture*np.array([.22+.09*cos(t*4*pi),.04,.18])
    if dying:
        local*=.52
        local+=np.array([.27,0,.62])*landed
    neck=Rot.from_rotvec(local).as_matrix()
    rise=np.linalg.norm(local)*38
    g[index['Head']]=chest@at(neck,head,head+rise*Z-abs(local[0])*26*Y)
    if dying:
        # Let the cheek, rather than the edge of the collar, take the last few cm.
        palm=g[index['Head']]
        palm[2,3]+=landed*(2-apply(palm,V[:s['head']])[:,2].min())
    g[index['Neck']]=chest@at(relative(neck,.37),head,head+rise*.37*Z)
    for i,side in enumerate(sides):
        n=20+i*7
        sign=signs[i]
        thigh,knee,foot,khelp=[side+' '+j for j in ('Thigh','Calf','Foot','XhalfCalf')]
        ha=bind[index[thigh],:3,3]
        ka=bind[index[knee],:3,3]
        fa=bind[index[foot],:3,3]
        hip=apply(g[index['Pelvis']],ha)
        shoe=legs[i][V[legs[i],2]<105]
        rf=relative(r[n+2]@neutral[n+2].T,.73 if walk else .38)
        rf=turn(Z,sign[0]*2)@rf
        pos=sign*[79.,-25 if not i else 35,0.]
        lift=0.
        if walk:
            phase_i=(phase+i*.5)%1
            stance=.355 if run else .51
            stride=2280 if run else 1560
            u=saturate((phase_i-stance)/(1-stance))
            # Roll into contact on the heel, pivot around the toe at push-off.
            toe=window(phase_i,stance-.102,stance+.038,stance+.07,stance+.36)
            heel=1-ease(phase_i/.091)+ease((phase_i-.89)/.11)
            pitch=(34 if run else 26)*toe-12*heel
            rf=turn(X,pitch)
            pivot=np.array([0.,-180 if pitch>0 else 69,-98])
            pos[1]=stride*(phase_i-stance*.5-ease(u))+(pivot-rf@pivot)[1]-(46 if run else 75)
            pos[0]=sign[0]*(94 if run else 86)+root[0]*sin(pi*u)**2
            lift=(167 if run else 94)*sin(pi*u)**1.43*(1+.48*cos(pi*u))
        elif cast:
            pos[1]+=(-337 if i else 115)*window(t,.184,.435,.633,.933)
            if i:lift=66*(window(t,.19,.29,.315,.45)+window(t,.632,.779,.802,.935))
        elif role not in ('Standing','Fidget'):
            pos[1]+=sign[0]*(-81)*ease(abs(twist)/24)+d[n+2,1]*.4
        if dying:
            rf=turn(X,86*bend)@relative(rf,.05)
            pos[:2]=mix(pos[:2],root[:2]+[sign[0]*110,337+52*(i-.5)],bend)
        floor=-(V[shoe]-fa)@rf[2]
        pos[2]=floor.max()+lift+.9
        if dying:
            pos[2]+=40*bend*(1-fall)*max(0,(i*2-1)*sin(2*pi*t))
        # Two-link projection in the donor knee plane.
        pole=unit([.035*sign[0],-1,.04])
        if dying:pole=unit(mix(pole,[sign[0]*.16,-.5,-1],bend))
        length=np.linalg.norm(pos-hip)
        reach=max(761.,length+.25)
        mid=elbow(hip,pos,pole,reach*.506,reach*.494)[0]
        if role in ('Standing','Fidget'):
            mid=mix(hip,pos,.506)+pole*18
        if dying:
            target=root+[sign[0]*(94+fall*60),-51+365*fall,0]
            target[2]=max(113.,root[2]-375)+fall*33
            target[1]+=(-1 if i else 1)*(22+54*fall)
            if i==0:target[0]+=28*fall
            target[2]+=24*window(t,.48,.573,.66,.734)
            target[2]+=(1-2*i)*34*window(t,.072,.135,.18,.27)
            mid=mix(mid,target,bend)
            pos[1]+=fall*(388-67*i)
            pos[0]+=fall*sign[0]*22
        thighR=swing(ka-ha,mid-hip)
        calfR=swing(fa-ka,pos-mid)
        put(g,thigh,thighR,hip+.33*(mid-hip-thighR@(ka-ha)))
        put(g,knee,calfR,mid+.32*(pos-mid-calfR@(fa-ka)))
        put(g,foot,rf,pos)
        put(g,khelp,bisect(thighR,calfR)*max(.55,.96-.41*(1-unit(mid-hip)@unit(pos-mid))),mid)
    # Transfer the donor's hand arcs in the upright frame. Derive the staff bearing from
    # the donor's stroke rather than interpolating a library of key poses.
    lift=saturate(d[11,2]/765)
    reach=saturate(-d[11,1]/612)
    hold=window(k/count,.005,.146,.724,.97) if strike else 0
    spacing=191.
    load=saturate(-d[16,1]/678)
    origin=np.array([-342.,-352.,1050])
    gr=origin+delta+[min(0,d[16,0]*.27),d[16,1]*.26,d[16,2]*.22]
    axis=Z.copy()
    if role in ('Standing','Fidget'):gr=origin
    if walk:
        gr[0]-=44
        gr[1]=delta[1]-300+.46*(p[16,1]+(150 if role=='Walking' else 405))
        gr[2]=1092+d[16,2]*.53+delta[2]*.4
        axis=unit([-.06,(.00039 if run else .00054)*(p[16,1]+(447 if run else spacing)),1])
        gr[0]-=21
    if attack:
        gr[0]-=106*lift+37*reach
        gr[1]=-313+delta[1]*.7+d[16,1]*.26
        wind=window(t,.0,.286,.335,.518)
        follow=window(t,.328,.522,.634,.96)
        axis=unit([-.185*wind,.202*follow,1])
        gr[2]=1050+max(0,d[16,2])*.27+92*wind+73*follow
        gr[0]-=50*follow+95*wind
    if strike:
        # Lift with the donor wrists, pass above the brow, then take the gem into the blow.
        mid=(d[11]+d[16])*.5
        lift_arc=ease((mid[2]-70)/677)
        behind=ease((mid[1]+126)/435)*lift_arc
        blow=window(t,.365,.534,.67,.842)
        down=window(t,.525,.624,.665,.843)
        spacing+=131*lift_arc+84*blow
        local_axis=unit([1,-.016-.34*blow-.198*lift_arc,.093*lift_arc+.47*blow-.451*down])
        axis=unit(mix(Z,body@local_axis,hold))
        up=458*lift_arc+49*behind
        target=apply(chest,[.085*mid[0]-36*blow-8*lift_arc,-442+208*lift_arc+204*behind-45*blow,
                            1349+up+65*blow-78*down])
        gr=mix(gr,target-spacing*.5*axis,hold)
    if cast:
        axis=unit([-.086*gather+.249*thrust,.075*gather-.473*thrust+.022*pulse,1])
        gr=origin+delta+.21*d[16]+gather*(np.array([-161,220,-47])+.08*ev[17])
        shoulder=apply(chest,[-182,-8,1381])
        gr=mix(gr,shoulder+[-72,-512,48+d[16,2]*.093+10*pulse],thrust)
    if hit:
        recoil=saturate(d[11,2]/435)
        gr=origin+delta+d[16]*.39-264*Y*recoil+102*Z*recoil
        axis=unit([.91*recoil,-.22*recoil,1-.49*recoil])
    if dying:
        side=ease((-d[7,1]-366)/710)
        gr=origin+delta+[d[16,0]*.44,-24,0]
        axis=unit([.19*bend,-side,1-fall+.016*fall])
        gr[2]=max(gr[2],1050*axis[2]+14)
        gr[0]-=side*208+108*bend
        gr[1]-=fall*315
        gr[2]=mix(gr[2],62.,fall)
    # Keep the shaft in reach in its normal plane. Both palms share the same line.
    for _ in range(0 if role in ('Standing','Fidget') else 3):
        for i in ([0,1] if hold>.01 else [1]):
            offset=0 if i else 191
            shift=signs[i]*[10,-19,31]*saturate(d[11+5*i,2]/690)
            a=apply(chest,signs[i]*[162,1,1355]+shift)
            rel=gr+offset*axis-a
            along=rel@axis
            away=rel-along*axis
            fixed=np.clip(along,-295,319 if cast else 265)
            radial=np.sqrt(230**2-min(abs(fixed),163 if cast else 195)**2)
            dist=np.clip(np.linalg.norm(away),297-radial+9,297+radial-13)
            gr+=((fixed-along)*axis+unit(away)*dist-away)*(1 if i else ease(hold))
        if not dying:gr[2]=max(gr[2],1050*axis[2]+2)
    if strike:
        # Open the elbows above the brow while the far hand steers the gem back.
        gr-=X*76*winding
        spacing+=31*winding
    slide=(6+63*ease((k*2-35)/15))*bend*(1-fall) if dying else 0
    poleR=swing(Z,axis)
    low=-(wood@poleR[2]).min()
    gr[2]=max(gr[2],low+.9)
    if dying:
        gr[2]=mix(gr[2],low+7,fall)
        gr[0]=min(gr[0],root[0]-295*bend)
        gr[0]+=fall*112
        gr[1]+=32*window(t,.59,.69,.74,.81)
        gr[2]=mix(gr[2],low+1,bend*(1-side))
    g[index['B_Staff']]=rigid(poleR,gr)@np.linalg.inv(bind[index['B_Staff']])
    g[index['Socket_Staff_Head']]=g[index['B_Staff']]
    gr-=axis*slide
    for i,side in enumerate(sides):
        sign=signs[i]
        clav,arm,fore,hand,twistbone,wing,cap,half,bag,roll=[side+' '+n for n in
            ('Clavicle','UpperArm','Forearm','Hand','Twist','Wing','XhalfUpperArm','XhalfForearm','Bag','Gather')]
        n=9+5*i
        drive=d[n+2]
        raise_arm=lift if not i else saturate(d[16,2]/690)
        if walk:raise_arm*=.3
        if fidget and i==0:raise_arm=gesture*.25
        if strike:raise_arm=max(raise_arm,hold*.55)
        slide=body@(sign*[25*raise_arm,-19*raise_arm,31*raise_arm])
        g[index[clav]]=chest.copy()
        g[index[clav],:3,3]+=slide
        a=apply(g[index[clav]],bind[index[arm],:3,3])
        pole=body@(sign*[.75,.39,-1.2])+.001*(p[n+1]-(p[n]+p[n+2])*.5)
        if strike:
            pole=mix(pole,body@(sign*[1,-.38,-1.23]),hold)
        if i:
            e,w,F=hand_at(a,gr,axis,pole,i,hold if strike else 0.)
            if dying:
                # Keep a little flex under load as he rolls off the staff.
                for _ in range(8):
                    if unit(e-a)@unit(w-e)<cos(radians(15)):break
                    choices=[]
                    for deg in (-1.,1.):
                        R=turn(axis,deg)
                        b=gr+R@(e-gr)
                        d0=gr+R@(w-gr)
                        choices.append((unit(b-a)@unit(d0-b),b,d0,R@F))
                    _,e,w,F=min(choices,key=lambda item:item[0])
        else:
            goal=a+np.array([111,-64,-428])+1.03*(drive-d[n])
            if walk:
                sweep=p[11,1]-p[9,1]
                goal=a+[162+drive[0]*.18,sweep,-385+drive[2]*.47+.0013*sweep**2]
            if attack:
                goal[0]=max(a[0]+91,goal[0])+87*lift
                goal[2]+=130*lift-200*reach
            if cast:
                goal+=ev[11]*.16*gather
                goal=mix(goal,a+[228,349,-105]+.17*drive,thrust)
            if hit:goal=goal+[26,-480*recoil,58*recoil]
            if dying:
                touch=ease((-d[1,1]+.5*d[11,2])/218)*(1-fall)
                goal=mix(goal,apply(chest,[116,-332,1247]),touch)
                pole+=body@X*touch*1.35
                goal=mix(goal,root+[535,-541,-113],fall)
            if strike:goal[0]+=74*window(t,.72,.865,.91,1)
            if fidget:
                chin=g[index['Head']]
                stroke=window(t,.36,.526,.532,.605)+window(t,.606,.677,.68,.72)
                goal=mix(goal,apply(chin,[70,-234,1397-9*stroke]),gesture)
                pole=mix(pole,unit(apply(chin,[192,-264,1203])-a),gesture)
            if cast:goal[0]+=90*load
            goal[0]=max(goal[0],a[0]+(85 if not (fidget or dying) else 85-240*(touch if dying else gesture)))
            if hit:
                guard=anchor(g,'Head')+[84,-247,-14]
                goal=mix(goal,guard,.886*recoil**.66)
                pole+=recoil*body@X*.52
            e,w=elbow(a,goal,pole)
            f=unit(w-e)
            F=swing(body@H,f)@body@basis
            if attack or hit:
                amt=lift if attack else recoil
                up=unit(mix(f,Z,.54*amt))
                if attack:up=unit(mix(up,unit([.32,-.58,1]),reach*.46))
                palm=frame(up,X)
                F=relative(palm@F.T,amt)@F
            if fidget:
                think=chin[:3,:3]@frame([-.649,.435,.625],[-.725,-.526,-.400])
                F=relative(think@F.T,gesture)@F
            if strike and hold>0:
                e1,w1,F1=hand_at(a,gr+spacing*axis,axis,pole,i,hold)
                snap=ease(hold/.86)
                e,w=mix(e,e1,snap),mix(w,w1,snap)
                F=relative(F1@F.T,snap)@F
                w+=F1[:,1]*hold*ease((.98-hold)/.34)*155+F1[:,0]*(1-snap)*snap*253
        if not i and dying:
            floor=apply(at(F@basis.T,B,w),V[np.r_[sleeves[0][-1][0]:s["arms"]+(s["armEnd"]-s["arms"])//2]])[:,2].min()
            w[2]+=max(0,7-floor)
        if not i and hold<.86:
            F=relative(swing(F[:,2],unit(w-e)),1-gesture**5)@F
            if (attack or hit) and raise_arm:
                F=turn(F[:,0],-min(52,raise_arm*26+(37*reach if attack else 0)))@F
        S=np.diag(sign)
        handR=F@basis.T@S
        put(g,hand,handR,w)
        g[index['Socket_Palm_'+('Right' if i else 'Left')]]=g[index[hand]]
        squeeze=1. if i else ease((hold-.885)/.115)
        for j in range(5):
            for l,b in enumerate(fingers[i,j]):
                m=fists[b]
                stretch=I
                if attack and not i:
                    stretch=turn(N,(j-2.5)*6*lift)@turn(A,-7*lift)
                if fidget and not i and j>0:
                    curl=[0,19,56,62,69][j]*gesture
                    stretch=turn(A,curl*[.67,1.,1.24][l])
                T=at(stretch,bind[b,:3,3],bind[b,:3,3])
                if fidget and i==0 and j>=2:
                    T=at(turn(A,curl*[.17,.73,1.22][l]),bind[b,:3,3],
                         apply(parent,bind[b,:3,3]) if l else bind[b,:3,3])
                    parent=T
                if squeeze:T=at(relative(m[:3,:3],squeeze),bind[b,:3,3],mix(bind[b,:3,3],apply(m,bind[b,:3,3]),squeeze))
                if fidget and i==0 and j==0:
                    T[:3,3]+=gesture*(A*6+H*9-N*4+handR.T@chin[:3,:3]@[-10,9,10+6*stroke])*(l+1)/3
                if j==0 and 0<hold<1 and not i:
                    T[:3,3]+=(H*35-A*14+N*7)*window(hold,.48,.73,.89,.967)*(.86+l*.18)
                    T[:3,3]-=A*8*window(hold,.90,.96,.985,1)
                g[b]=g[index[hand]]@T
        # The sleeve section normals follow the shoulder, elbow bisector and forearm.
        u,v=unit(e-a),unit(w-e)
        r0=swing(body@(sign*[101,-1,-189]),u)@body
        r1=swing(handR@(sign*H),v)@handR
        rmid=bisect(r0,r1)
        put(g,arm,r0,a)
        put(g,fore,swing(r0@(sign*H),v)@r0 if hit and not i else (r1 if strike else swing(sign*H,v)),e)
        g[index[twistbone]]=at(r1,sign*B,w-10*v)
        g[index[cap]]=at(bisect(body,r0),center(sleeves[i][0]),a+u*21)
        g[index[half]]=at(rmid,center(sleeves[i][5]),e)
        g[index[bag]]=at(bisect(rmid,r1),center(sleeves[i][6]),mix(e,w-v*98,.41))
        g[index[roll]]=at(r1,center(sleeves[i][8]),w-v*117)
        from drape_arm import sleeve
        sleeve(g,i,a,e,w,body,r1)
        g[index[wing]]=at(body@turn(Y,-sign[0]*raise_arm*25),sign*[145,0,1438],
                            apply(g[index[clav]],sign*[145,0,1438])+body@(sign*[14,0,16]*raise_arm))
    return g
def solve(role):
    if role=='Dead':
        return np.repeat(np.load(W/'Death_bake.npy')[-1:],2*clips[role][1]+1,axis=0)
    p,a,e=sample(role)
    if role=='Hit':
        # The MM9 wrist changes direction in two samples. Spread the guard across the recoil.
        p[:,11]=gaussian_filter1d(p[:,11],1.26,axis=0,mode='nearest')
    G=np.stack([retarget(role,k/2,*v) for k,v in enumerate(zip(p,a,e))])
    if role=='Strike':
        from drape_arm import tension
        for g in G:tension(g)
    if role in loops:G[-1]=G[0]
    from cloth import drape
    drape(role,G)
    assert np.isfinite(G).all()
    return G
if __name__=='__main__':
    for role in sys.argv[1:] or clips:
        g=solve(role)
        np.save(W/(role+'_bake.npy'),g)
        np.save(W/(role+'.npy'),g[::2])
        print(role,len(g),flush=True)
