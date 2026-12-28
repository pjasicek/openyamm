"""Sample the approved gait in world space. Keep feet, transport swing axes and replace wrists."""
from export import *
old=G('',src/'mm7_m302.glb')
def sample(g,c):
    t,world=g.world(c)
    return {k:CubicSpline(t/t[-1],m[:,:3,3]*1000) for k,m in world.items()}
base={c:sample(old,c) for c in ('Standing','Walking','Jog','Death','Hit','Fidget')}
def attacks():
    for path,c in json.loads((W/'donors.json').read_text()):
        yield sample(G('',repo/'anim_library/rigs'/(path+'.glb')),c)
don=list(attacks())
def key(u,*pts):
    return PchipInterpolator([p[0] for p in pts],[p[1:] for p in pts])(u).squeeze()
def clamp(x):return np.clip(x,0,1)
def smooth(t):
    x=clamp(t);return x*x*(3-2*x)
def pose(c,u):
    gait=c in ('Walking','Jog'); attack=c=='Attack'; fall=c in ('Death','Dead')
    if c=='Dead':u=1
    m=base.get(c,base['Standing'])
    yaw=pitch=lean=pan=lift=roll=fling=sway=squash=step=heel=kick=stroke=0
    hip=np.array([0.,594.,0.]); A=None
    phase=u*np.pi*2
    if c=='Standing':
        breath=(1-np.cos(phase))*.5
        pitch=-1.7*breath;pan=3*np.sin(phase);lift=breath; sway=2*np.sin(phase)
        hip[0]=4*np.sin(phase)
    if gait:
        run=c=='Jog'
        hip[1]=(472 if run else 535)+(.49 if run else .44)*(m['B_Pelvis'](u)[1]-(532 if run else 576))
        hip[2]=16 if run else 9
        hip[0]=(m['B_Head'](u)[0]-10)*(.24 if run else .0)
        delta=m['B_L_UpperArm'](u)-m['B_R_UpperArm'](u)
        yaw=(.81 if run else 1.01)*np.degrees(np.arctan2(-delta[2],delta[0]))
        lean=-.45*yaw; pitch=9 if run else 9.5;pan=yaw*.55;lift=1.6*np.cos(phase*2)
        if not run:hip[0]-=.60*yaw
        sway=7*np.sin(phase+.4); fling=-5 if run else -2
    if attack or c.startswith('Try'):
        alt=c=='TryB';A=don[int(alt)]
        D=lambda k:A['Bip01 '+k](tau)
        tau=u
        if attack:
            tau=key(u,(0,0),(.285,.222),(.38,.275),(.444,.315),(.51,.376),(.64,.5),(1,1))
        sep=D('L UpperArm')-D('R UpperArm')
        yaw=np.degrees(np.arctan2(-sep[2],sep[0]))-2
        pitch=np.degrees(np.arctan2(*(D('Neck')-D('Spine'))[[2,1]]))+4
        lean=yaw*.45; pan=yaw*.45
        if attack:
            step=smooth((u-.17)/.214)*(1-smooth((u-.71)/.215))
            heel=np.sin(step*np.pi)
            hip+=key(u,(0,0,0,0),(.24,-72,-40,-49),(.35,-34,-57,19),(.437,9,-57,94),(.56,34,-108,134),(.8,8,-33,45),(1,0,0,0))
            lean=key(u,(0,0),(.213,-29),(.386,22),(.6,20),(1,0))
            yaw=.44*yaw+key(u,(0,0),(.269,-32),(.419,24),(.56,21),(1,0))
            pitch=.55*pitch+key(u,(0,0),(.29,-7),(.439,-3),(.55,14),(1,0))
            yaw*=smooth(u/.15)*smooth((1-u)/.15);pitch*=smooth(u/.15)*smooth((1-u)/.15)
            pan=yaw*.65;lift=-.50*pitch;sway=key(u,(0,0),(.34,6),(.476,14),(.59,11),(.78,-5),(1,0))
            fling=key(u,(0,0),(.22,-15),(.34,-13),(.5,-12),(.63,-10),(1,0))
    if c=='Fidget':
        stroke=smooth(u/.24)*(1-smooth((u-.735)/.25))
        yaw=(m['B_L_UpperArm'](u)[2]-m['B_L_UpperArm'](0)[2])*(-.16)*stroke
        pitch=2*stroke; lift=key(u,(0,0),(.25,-3),(.42,-4),(.73,-10),(1,0));pan=6*stroke
    if c=='Hit':
        kick=key(u,(0,0),(.13,.5),(.32,1),(.48,.79),(.74,.37),(.935,.016),(1,0))
        hip+=np.array([-57,-90,-50])*kick
        pitch=-39*kick; yaw=12*kick;pan=-11*kick;lift=51*kick
        fling=key(u,(0,0),(.16,-7),(.35,-55),(.5,-46),(.81,0),(.895,-4),(1,0))
    if fall:
        tilt=key(u,(0,0),(.18,.04),(.35,.38),(.56,.96),(.66,1),(.78,.97),(1,1))
        hip=key(u,(0,0,594,0),(.17,0,549,-66),(.33,0,381,-209),(.465,0,127,-318),(.58,0,126,-324),(.75,0,126,-328),(1,0,126,-328))
        pitch=-89*tilt;lean=0;lift=88*tilt
        fling=key(u,(0,0),(.23,-10),(.46,-59),(.58,-36),(.74,14),(.87,11),(1,14))
        squash=smooth((u-.33)/.22)
    if not gait: pitch+=2.4*(1-squash)
    d={}
    def setb(b,q,pos=None):
        p=par[b]
        if pos is None:pos=d[p][0]+d[p][1]@(bind[b]-bind[p])
        d[b]=pos,q
        return pos
    setb('B_Pelvis',ry(lean)@rx(pitch*(1 if fall else .2)),hip)
    torso=ry(yaw)@rx(pitch)@rz(roll)
    setb('B_Spine',ry(.55*yaw+.45*lean)@rx(pitch*(1 if fall else .65)))
    setb('B_Spine2',torso)
    head=ry(pan)@rx(-lift)
    setb('B_Neck',blend(torso,head,.5))
    hp=setb('B_Head',head)
    for side in 'RL':setb('Eye'+side,head@rx(stroke*13)@ry(-3*stroke))
    for i in range(3):
        k='Cap'+str(i+1)
        p=setb(k,head@rx(-fling*(.12+.36*kick)*(i+1)-squash*(24+i*20)))
        if fall:
            d[k]=p+squash*Z*(-10),d[k][1]
    if fall:
        for i in range(3):
            k='Cap'+str(i+1);p,q=d[k]
            d[k]=p+Y*key(u,(0,0),(.5,0),(.636,13),(.74,4),(1,4)),q
    for s,k in [(-1,'R'),(1,'L')]:
        for i in range(4):
            q=ry(.89*yaw+.11*pan)@rx(pitch+fling*(.5+.32*i)-stroke*4)@rz(sway*(.6+.23*i)+s*fling*.035)
            if kick:
                fan=key(u,(0,0),(.22,.15),(.39,1),(.56,.59),(.76,0),(1,0))
                q=q@rz(s*fan*[22,20,17,9][i])@rx(fan*[-6,-9,21,63][i])
            joint='Lock'+k+str(i)
            root=hp+blend(head,torso,.64 if attack else .21)@(bind[joint]-bind['B_Head'])
            setb(joint,q,None if i else root)
        b='B_'+k+'_'
        th=b+'Thigh';cl=b+'Calf';ft=b+'Foot'
        start=setb(th,np.eye(3))
        toe=ry(s*10);end=np.array([s*105,76,s*159.])
        if gait:
            p=m[ft](u)
            end=np.array([s*107,76+max(0,p[1]-(126 if s>0 else 116)),p[2]-(62 if s>0 else 84)])
            toe=ry(s*7)
            # Heel rises as the weight reaches the toe.
            reach=end-start
            drop=np.sqrt(max(0,528**2-reach[0]**2-reach[2]**2))
            excess=start[1]-drop-end[1]
            if excess>0:
                end[1]+=excess
                toe=toe@rx((1 if end[2]<0 else -1)*excess/(3.1 if end[2]<0 else 1.33))
        if attack and s>0:end+=[19*step,53*heel,134*step]
        if k=='L' and kick:
            end+=kick*np.array([6,321,277]);toe=ry(9)@rx(-30*kick)
        if fall:
            end=key(u,(0,*end),(.33,*end),(.465,*end),(.565,s*137,512,9),(.68,s*169,600 if s>0 else 414,-99),(.84,s*196,134,35 if s>0 else 143),(1,s*196,76 if s>0 else 69,35 if s>0 else 143))
            toe=ry(s*(10+14*tilt))@rx((-14 if s>0 else -66)*smooth((u-.47)/.18))
            floor=-((v[tags==k+'sole']*1000-bind[ft])@toe[1]).min()
            end[1]=max(floor,end[1]) if u<.82 else floor+(end[1]-76)*smooth((.95-u)/.13)
        def ik(a,b,L,l,pole):
            v=unit(b-a); r=min(L+l-.9,max(abs(L-l)+2,np.linalg.norm(b-a)))
            mid=(r*r+L*L-l*l)/(2*r)
            return a+mid*v+sqrt(max(0,L*L-mid*mid))*unit(pole-v*(v@pole))
        pole=ry(s*10)@rx(-85*squash)@Z
        if fall:
            pole=unit([s*67,end[2]-start[2],start[1]-end[1]])
        knee=ik(start,end,279,250,pole)
        setb(th,swing(-Y,knee-start));setb(cl,swing(-Y,end-knee),knee)
        setb(ft,toe,end);setb(b+'Toe0',toe)
        clav=b+'Clavicle';up=b+'UpperArm';fa=b+'Forearm';ha=b+'Hand'
        setb(clav,torso)
        sh=setb(up,np.eye(3))
        upper=np.array([s*.51,-.89,-.10]);lower=np.array([s*.15,-.96,.18])
        bend=24 if s<0 else 0;tw=46. if s<0 else -10.
        if gait or c=='Standing':
            arm=m[fa](u)-m[up](u);arm0=m[fa](0)-m[up](0)
            if gait:
                upper=unit(arm)
                lower=unit(m[ha](u)-m[fa](u))
                lower[2]=lower[2]*.94-.12
                if s<0:
                    bend=25 if run else 23
                    tw=14
            else:
                upper+=.65*(arm-arm0)/228
                lower+=(m[ha](u)-m[fa](u)-m[ha](0)+m[fa](0))/225
        if A:
            m0=smooth(u/.13)*(1-smooth((u-.73)/.27))
            upper=(1-m0)*upper+m0*unit(D(k+' Forearm')-D(k+' UpperArm'))
            lower=(1-m0)*lower+m0*unit(D(k+' Hand')-D(k+' Forearm'))
            if attack:
                if s<0:
                    # Draw the elbow back while the free shoulder leads the step.
                    upper,lower,bend,tw=drive(u,upper,lower)
                else:
                    upper[0]=max(.39,upper[0]); upper[1]=min(-.24,upper[1])
                    lower[0]=max(-.22,lower[0])
        if c=='Hit':
            upper=upper*(1-kick)+kick*np.array([.56,.25,.7] if s>0 else [-.89,-.42,.09])
            lower=lower*(1-kick)+kick*np.array([.19,.96,.14] if s>0 else [-.74,.44,.49])
            if s<0:bend-=kick*43
        if fall:
            upper=upper*(1-tilt)+tilt*np.array([s*.94,-.37,.22])
            lower=lower*(1-tilt)+tilt*np.array([s*.97,.025 if s<0 else -.123,.25])
            settle=key(u,(0,0),(.32,0),(.56,1),(.68,-.33),(.83,.13),(1,0))
            upper[2]+=.14*settle
            lower[2]+=.31*settle
            lower[1]+=.14*settle
            tw*=1-tilt;bend=bend*(1-tilt)+(9.93 if s<0 else 0)*tilt
        if c=='Fidget' and s>0:
            goal=key(u,(0,350,567,42),(.16,309,792,360),(.26,131,948,301),(.425,119,944,301),(.57,121,871,315),(.70,126,762,308),(.79,143,714,357),(.86,187,715,284),(1,350,567,42))
            el=ik(sh,goal,228,178,unit([1,-.28,-.15]))
            upper=upper*(1-stroke)+unit(el-sh)*stroke
            lower=lower*(1-stroke)+unit(goal-el)*stroke
        ua=swing(-Y,upper); fore=swing(-Y,lower)
        hand=fore@ry(tw)@rx(bend)
        if c=='Fidget' and s>0:
            hand=blend(hand,rz(-90)@ry(-90),stroke)
            rot=Rot.from_matrix(fore.T@hand).as_quat()
            tw=np.degrees(2*np.arctan2(rot[1],rot[3]))
            fore=fore@ry(tw*.45)
            tw*=.78
            cuff=fore@ry(tw*.67)
            vec=Rot.from_matrix(cuff.T@hand).as_rotvec()
            vec[0]=np.clip(vec[0],-.426,.426)
            vec[2]=np.clip(vec[2],-.82,.82)
            hand=cuff@Rot.from_rotvec(vec).as_matrix()
        else:
            fore=fore@ry(tw*.42)
            tw*=.78
        setb(up,ua);setb(fa,fore);setb(b+'ForearmTwist',fore@ry(tw*.67));setb(ha,hand)
        if s<0:setb('Sword',hand@rx(90))
        for j in range(5):
            for i in range(3):
                joint=b+'Finger'+str(j)+str(i)
                curl=1-stroke if c=='Fidget' else 1-kick if c=='Hit' else 1-squash if fall else 1
                rot=hand
                if s>0:
                    if j==4:rot=hand@ry(-17*curl)@rx(19*curl)
                    else:rot=hand@rz(-curl*([20,42,55][i]+2*j))@rx((1.5-j)*6*curl)
                setb(joint,rot)
    if c=='Fidget' and .13<u<.81:
        stroke_contact(d,u)
        # Re-solve both arm lengths to the surface point without moving the fingers.
        wr=d['B_L_Hand'][0]
        old_el=d[fa][0]
        el=ik(sh,wr,228,178,old_el-sh)
        setb(up,swing(old_el-sh,el-sh)@ua)
        fix=swing(lower,wr-el)
        setb(fa,fix@fore)
        setb(b+'ForearmTwist',fix@d[b+'ForearmTwist'][1])
    if fall and u>.34:ground(d,u)
    return d

def sleeves(poses,side):
    b='B_'+side+'_'
    angles=[]
    for p in poses:
        u=p[b+'UpperArm'][1]
        l=p[b+'ForearmTwist'][1]
        rel=u.T@swing(l[:,1],u[:,1])@l
        angles.append(np.arctan2(rel[0,2],rel[0,0]))
    for p,roll in zip(poses,np.degrees(np.unwrap(angles))):
        shoulder,u=p[b+'UpperArm']
        elbow,fore=p[b+'Forearm']
        cuff,l=p[b+'ForearmTwist']
        # A long pronation winds around the humerus too. Keep sections circular through the bend.
        u=u@ry(.21*roll)
        p[b+'UpperArm']=shoulder,u
        q=swing(u[:,1],l[:,1])
        for i,y in enumerate([643,663,681,700,719,740,764,806,870]):
            t=smooth((775-y)/118)
            axis=blend(np.eye(3),q,t)@u@ry(.79*roll*smooth((929-y)/296))
            r=(y-716)*u[:,1] if y>=716 else (716-y)/83*(cuff-elbow)
            p[b+'Sleeve'+str(i)]=elbow+r,axis

def skinned(d):
    mat=np.array([np.c_[q,p-q@bind[k]] for k in names for p,q in [d.get(k,(bind[k],np.eye(3)))]])
    xyz=np.einsum('vk,vkab,vb->va',w,mat[j],np.c_[v*1000,np.ones(len(v))])
    return xyz

def stroke_contact(d,u):
    xyz=skinned(d)
    tri=xyz[f[np.isin(tags[f[:,0]],['beard','locks'])]]
    pts=xyz[np.isin(tags,['Lpalm']+['Ldigit'+str(i) for i in range(5)])]
    a,b,c=tri.transpose(1,0,2)
    b=b-a;c=c-a
    delta=pts[:,None]-a
    den=b[:,0]*c[:,1]-b[:,1]*c[:,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        x=(delta[:,:,0]*c[:,1]-delta[:,:,1]*c[:,0])/den
        y=(delta[:,:,1]*b[:,0]-delta[:,:,0]*b[:,1])/den
        ok=(x>=0)&(y>=0)&(x+y<=1)
        if not ok.any():return
        gap=(delta[:,:,2]-x*b[:,2]-y*c[:,2])[ok].min()
    offset=(2.34+2.4*smooth((u-.65)/.1)-gap)*smooth((u-.13)/.055)*smooth((.81-u)/.052)
    offset=max(offset,-65*smooth((u-.174)/.042))
    for name,(p,q) in d.items():
        if name.startswith(('B_L_Finger','B_L_Hand','B_L_ForearmTwist')):
            d[name]=p+Z*offset,q

def ground(d,u):
    # The hem reaches the floor as the boots lift. Keep both heels in their own IK.
    xyz=skinned(d)
    low=xyz[np.isin(tags,['stud','belt','shirt','edge','vest','seat']),1].min()
    dy=(.35-low)*smooth((u-.425)/.04)
    for k,(p,q) in d.items():
        if not k.endswith(('Foot','Thigh','Calf','Toe0')):d[k]=p+dy*Y,q
    for s in 'RL':
        mask=np.isin(tags,[s+'palm',s+'brace',s+'rivets']+[s+'digit'+str(i) for i in range(5)])
        offset=.9-xyz[mask,1].min()-dy
        offset=max(offset,offset*smooth((u-.52)/.13))
        if s=='R':
            fingers=xyz[mask]+Y*(dy+offset)
            pivot=fingers[fingers[:,1].argmin()]
        for k,(p,q) in d.items():
            if k.startswith(('B_'+s+'_Hand','B_'+s+'_Finger','B_'+s+'_ForearmTwist')) or (s=='R' and k=='Sword'):
                d[k]=p+Y*offset,q
    # Seat the head, not the butt of the club. The fingers bear the weight of the grip.
    for _ in range(3):
        p,q=d['Sword']; club=cv*1000@q.T+p
        club=club[club[:,2]>pivot[2]+185]
        if not len(club):break
        x,y,z=club[np.argmin(club[:,1])]
        rot=rx(np.degrees((y-.7)/(z-pivot[2]))*(1 if y<.7 else smooth((u-.405)/.05)))
        for k,(p,q) in d.items():
            if k.startswith(('B_R_Hand','B_R_Finger','Sword')):
                d[k]=pivot+rot@(p-pivot),rot@q
        if u>.43:
            lift=Y*(.9-skinned(d)[np.isin(tags,['Rdigit'+str(i) for i in range(5)]),1].min())
            for k,(p,q) in d.items():
                if k.startswith(('B_R_Hand','B_R_Finger','Sword')):d[k]=p+lift,q
    delta=.75-xyz[tags=='hook',1].min()-dy
    for k,(p,q) in d.items():
        if k.startswith('Cap'):d[k]=p+Y*max(delta,delta*smooth((u-.56)/.09)),q
    delta=.65-((cv*1000@d['Sword'][1].T)[:,1]+d['Sword'][0][1]).min()
    if delta>0:
        for k,(p,q) in d.items():
            if k.startswith(('B_R_Hand','B_R_Finger','B_R_ForearmTwist','Sword')):d[k]=p+Y*delta,q

def transport(poses,k):
    # Minimise roll about the humerus and return to rest over the whole cycle.
    r=[p[k][1] for p in poses]
    axes=[q@Y for q in r]
    track=[r[0]]
    for a,b in zip(axes,axes[1:]):track.append(swing(a,b)@track[-1])
    residual=Rot.from_matrix(track[-1].T@r[-1]).as_rotvec()[1]
    for i,(p,q) in enumerate(zip(poses,track)):
        p[k]=p[k][0],q@ry(np.degrees(residual)*smooth(i/(len(r)-1)))

def drive(u,upper,lower):
    # Upper arm direction, forearm elevation and bearing, wrist deviation and pronation.
    a,b,c,el,az,bend,tw=key(45*u,
        (0,-.51,-.89,-.1,13,-38,24,46),
        (5,-.85,-.46,-.31,73,-36,12,16),
        (9,-.85,.04,-.52,133,-14,0,-12),
        (12,-.79,.31,-.54,159,10,-16,-2),
        (14,-.88,.41,-.32,165,16,-14,-2),
        (16,-.87,.45,.19,157,17,4,-12),
        (18,-.37,.68,.67,142,45,24,-37),
        (19,-.24,.72,.68,127,59,32,-60),
        (20,-.039,.68,.746,101.2,44,38.5,-98.8),
        (21,.07,.41,.91,72,48,37,-106),
        (23,.23,-.07,1.,34,70,26,-88),
        (26,.14,-.50,.84,18,53,24,-28),
        (30,-.24,-.76,.58,11,7,24,4),
        (37,-.71,-.68,.04,14,-38,26,38),
        (45,-.51,-.89,-.1,13,-38,24,46))
    t=smooth(45*u/5)*(1-smooth((45*u-37)/8))
    # Swing uses a world -Y rest axis. Remove the azimuth already built into its shortest arc.
    return (unit(upper)*(1-t*.925)+np.array([a,b,c])*t*.925,
            unit(lower)*(1-t*.99)+(ry(az)@rx(-el)@(-Y))*t*.99,bend,tw+az*t)
from math import sqrt
lengths={'Standing':1.8,'Walking':1.,'Jog':.7,'Attack':1.5,'Fidget':2.5,'Hit':.625,'Death':1.2,'Dead':1.}
if __name__=='__main__':
    import sys
    clips={}
    for c,l in ({'TryA':1.5,'TryB':1.4} if 'try' in sys.argv else lengths).items():
        t=np.linspace(0,l,round(l*(48 if c in ('Walking','Jog') else 30))+1)
        poses=[pose(c,u) for u in t/l]
        if c in ('Fidget','Hit','Attack','Death'):poses[0]=pose('Standing',0)
        if c in ('Fidget','Hit','Attack'):poses[-1]=poses[0].copy()
        if c=='Attack':
            for side in 'RL':transport(poses,'B_'+side+'_UpperArm')
        for side in 'RL':sleeves(poses,side)
        clips[c]=t,poses
    write(clips)
