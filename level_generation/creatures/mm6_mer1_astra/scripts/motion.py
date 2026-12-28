"""World-space donor fit, planted feet, club draw and throw of the cloth. Millimetres."""
from source import *
import newbones
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from math import sin,cos,radians
I=np.eye(3)
down=np.array([0.,0,-1])
def blend(a,b,t):return a+(b-a)*t
def smooth(t):
    x=np.clip(t,0,1)
    return x*x*(3-2*x)
def fade(t,a,b):return smooth((t-a)/(b-a))
@lru_cache(None)
def fit(rows):
    a=np.asarray(rows)
    return PchipInterpolator(a[:,0],a[:,1:])
def curve(t,*rows):
    return fit(rows)(np.clip(t,rows[0][0],rows[-1][0]))
def turn(a,b,f):return Rot.from_rotvec(Rot.from_matrix(b@a.T).as_rotvec()*f).as_matrix()@a
def aim(d,hint):
    z=-unit(d)
    x=unit(np.cross(-np.array(hint),z))
    return np.stack([x,np.cross(z,x),z],1)
def hinge(a,b,c,end,pole):
    length=np.linalg.norm(end-a)
    u=unit(end-a)
    x=(length**2+b*b-c*c)/(2*length)
    return a+x*u+np.sqrt(max(0,b*b-x*x))*unit(pole-u*(pole@u))
THUMB_ROLL=[-14,-46,-75]
THUMB_DIR=[(31.81,-8.46,-11.56),(26.33,13.48,-11.24),(-4.74,4.45,-30.34)]
def fingers(joints,b,grip,openhand):
    s=1 if b=='L_' else -1
    for i in range(5):
        thumb=i==4
        key=b+('Thumb' if thumb else 'Finger'+str(i))
        for j in range(3):
            k=key+str(j)
            p,m=joints[par[k]]
            q=p+m@(pos[k]-pos[par[k]])
            if thumb:
                free=[(24,-19,0),(12,4,0),(10,8,2)][j]
                closed=[(55,-29,0),(39,22,32),(43,38,10)][j]
            else:
                free=(newbones.relax(i,j),(i-1.6)*.8 if j==0 else 0,0)      # final review 1: nearly straight
                angles=((62.6,65.7,63.6,43.5),(57.7,66.4,60.4,57.8),(58.2,51.4,53.,54.4))      # final review 1: grip_fit.py on the longer fingers, the last two 2 to 4 degrees tighter
                closed=(angles[j][i],0,0)
            curl,fan,roll=blend(np.array(free)*(1-.86*openhand),np.array(closed),grip)
            rm=m@Z(s*roll)@X(fan)@Y(s*curl)
            if thumb and grip:
                # The thumb opposes the index around the shaft.
                d=THUMB_DIR[j]
                rm=turn(rm,joints[b+'Hand'][1]@axis(down,d)@Z(s*THUMB_ROLL[j]),grip)      # stop A2: the thumb lies on its pad, not on its edge
            joints[k]=(q,rm)
def feet(b,s,u,run,src):
    # Phase relative to heel contact. Preserve the donor's ankle lift and rear kick.
    v=(u-(.75 if run else .234)-(0 if s<0 else .5))%1
    stride=1650 if run else 1350
    contact=.32 if run else .50
    h=(v-contact)/(1-contact)
    if h<=0:
        y=(v-contact/2)*stride
        lift=0
        pitch=0
    else:
        phase=contact*stride/2
        y=CubicSpline([0,.27,.54,.85,1],[phase,phase+(130 if run else 95),95,-phase-57,-phase],
                      bc_type=((1,stride*(1-contact)),(1,stride*(1-contact))))(h)
        z=src[b+'Foot'][2]-src['Pelvis'][2]
        lift=(max(0,z+(745 if run else 808))*(.17 if run else .32)+22)*fade(h,0,.24)*fade(h,1,.70)
        pitch=curve(h,(0,0),(.28,30 if run else 17),(.63,15 if run else 4),(.85,-9),(1,0))[0]
    m=Z(s*(8 if run else 12))@X(pitch)
    x=s*(116 if run else 128)
    return np.array([x,y,sole(b,m)+lift]),m
def sole(b,m):
    v=V[(lab==b+'Boot')&(V[:,2]<164)]-pos[b+'Foot']
    return -(v@m[2]).min()

def cloth(j,pel,pR,drop,fall,run):
    # The panels clear the swept knee, and compress at the floor during the kneel.
    for k in range(12):
        a=k*pi/6
        s=sin(a); c=cos(a)
        b='L_' if s>0 else 'R_'
        for l in range(3):
            key=f'Skirt{k}_{l}'
            q=pos[key]-pos['Pelvis']
            m=turn(pR,I,.35+.29*l)
            p=pel+m@q
            if abs(s)<.1:b='R_'
            def leg(side):
                knee=j[side+'Calf'][0]
                foot=j[side+'Foot'][0]
                return [blend(j[side+'Thigh'][0],knee,.56),knee,blend(knee,foot,.54)][l]
            left,right=leg('L_'),leg('R_')
            middle=(left[1]+right[1])/2-pel[1]
            spread=(left[1]-right[1])/2
            adv=middle+s*spread*.46-c*(np.hypot(spread,30)-30)*.98
            p[1]+=adv*.97
            p[0]+=s*min(33,np.hypot(spread,30)*.22+abs(middle)*.19)
            p[2]+=min(100,adv**2/1600)
            if run and l==2:
                # The back panel rides up the calf as the heel leaves the ground.
                slide=fade(adv,11,166)*max(0,-c)**.57
                p[1]-=slide*149
                p[2]+=slide*167
            if run and l==1:
                p[2]+=32*fade(adv,4,112)*max(0,-c)
            if drop:
                # The hem goes round behind the knees, with the opening facing
                # down the shins as they come to rest.
                bent=np.array([s*[268,278,275][l],[-12,30,202][l]-c*[211,183,16][l],
                               [328,173,165][l]-c*[0,147,145][l]])
                rest=np.array([s*297,[-142,30,204][l]-c*[30,14,13][l],173-c*157])
                p=blend(p,blend(bent,rest,fall),drop**[1,.9,.70][l])
                p[2]+=max(0,-c)*[0,75,147][l]*sin(pi*drop)
                if l==1:
                    p[2]-=124*s*s*max(c,0)*fade(fall,0,.16)*fade(fall,.91,.36)
                m=turn(m,X(90),drop*max([.1,.64,1][l],fall))
                # The planted left toe lifts its panel until that knee has followed the right.
                tuck=fade(drop,.10,.41)*fade(drop,.99,.67)*max(0,s+.50*c)
                p+=np.array([[32,-47,0],[90,-127,14],[81,-159,106]][l])*tuck
            j[key]=(p,m)

def club_track(f):
    # Wrist target, palm normal independent of the original sword wrist.
    return curve(f,(0,-391,-93,884,0,0),(5,-359,-68,865,-15,-67),(8,-402,-128,947,-36,-27),
                 (12,-460,64,1260,-105,42),(15,-354,115,1468,-143,31),
                 (17,-398,35,1521,-91,27),(19,-381,-207,1528,-27,9),(20,-346,-297,1500,-6,2),
                 (21,-309,-345,1472,-3,0),(22,-249,-424,1436,0,-2),(23,23,-626,1249,5,-4),
                 (24,196,-593,1148,33,-8),(26,305,-478,1046,87,-11),
                 (29,300,-399,1035,107,-17),(34,125,-463,1068,85,-19),
                 (40,-277,-470,1009,23,-23),(46,-491,-257,924,-21,-19),
                 (52,-402,-128,947,-36,-27),(55,-359,-68,865,-15,-67),(61,-391,-93,884,0,0))
def pose(role,f,n,src,base,choice,trial=False):
    u=f/n
    ramp=fade(u,0,.16)*fade(u,1,.84)
    gait=role in ('Walk2','Jog')
    run=role=='Jog'
    dead=role=='Death'
    attack=role=='Attack'
    hit=role=='Hit'
    hand=role=='Fidget'
    c=src['Chest']-base['Chest']
    h=src['Hip']-base['Hip']
    d=src['Pelvis']-base['Pelvis']
    pel=pos['Pelvis'].copy()
    yaw,hip,lean,roll,neck=0.,0.,0.,0.,0.
    drop=fall=grip=0.
    if gait:
        v=(u-(.75 if run else .234))%1
        pel+=np.array([-18*sin(2*pi*v),0,(-64 if run else -54)+(-24 if run else -16)*cos(4*pi*v)])
        yaw=src['Chest']*(.38 if run else .63)
        hip=-yaw*.60
        lean=(11 if run else 1.8)+.5*sin(4*pi*v)
        roll=(2.0 if run else 2.45)*sin(2*pi*v)
    elif attack:
        ramp=fade(f,6,14)*fade(f,48,32)
        hip,yaw,lean,fy,dz=curve(f,(0,0,0,0,0,0),(6,0,0,0,0,0),(14,-24,-48,-5,44,-59),
           (17,-25,-51,-4,34,-66),(19,-10,-39,1,-24,-76),(21,21,-4,8,-101,-92),
           (23,27,42,13,-151,-109),(26,29,60,19,-177,-95),(30,25,61,18,-155,-48),
           (39,6,18,8,-46,-18),(49,0,0,0,0,0),(61,0,0,0,0,0))
        yaw=yaw*.84+c*.16*ramp
        hip=hip*.91+h*.09*ramp
        pel+=np.array([(.22*d[0]+curve(f,(0,0),(15,-67),(19,-33),(24,39),(32,34),(46,0))[0])*ramp,fy,dz+.13*d[2]*ramp])
        grip=fade(f,2.7,5)*fade(f,57.3,55)
    elif dead:
        first=fade(f,6,24)
        second=fade(f,17,33)
        drop=.55*first+.45*second
        fall=fade(f,35,51)
        hitfloor=fade(f,48,55)
        hip=h*.36*fade(f,0,9)*(1-drop)
        yaw=c*.38*fade(f,0,9)*(1-fall)+curve(f,(0,0),(10,9),(22,-12),(33,8),(41,-6),(51,3),(60,1))[0]
        lean,roll,shift=curve(f,(0,0,0,0),(9,17,4,-24),(17,26,-6,-70),(25,12,-10,-87),
                        (32,5,5,13),(37,15,8,49),(43,44,2,33),(48,88,15,23),
                        (51,105,23,19),(55,106.5,19,17),(60,106,20,16))
        pel+=np.array([shift,-235*fall+26*sin(pi*drop),-476*drop-173*fall+.13*d[2]*(1-drop)])
        neck=82*fade(f,39,54)
    elif hit:
        ramp=fade(f,0,3)*fade(f,26,14)
        hip,yaw,lean,roll,neck=curve(f,(0,0,0,0,0,0),(3,9,24,-13,8,-14),(6,16,40,-18,11,-21),
                                      (10,12,30,-12,7,-24),(16,4,9,3,-2,-8),(21,-3,-5,2,-1,2),(26,0,0,0,0,0))
        yaw+=.13*c*ramp
        pel+=d*[.12,.14,.12]*ramp+curve(f,(0,0,0,0),(5,47,83,-50),(10,22,121,-90),
                                          (16,-23,76,-62),(26,0,0,0))
    else:
        scale=ramp*(.13 if hand else .8)
        pel+=d*scale
        hip=h*scale
        yaw=c*scale
        neck=src['HeadTurn'][2]*ramp*(.48 if hand else .6)
        lean=src['Spine2Turn'][0]*scale
        if not hand:lean+=1.3*sin(pi*u)**2
        else:
            weigh=fade(f,28,40)*fade(f,57,42)
            shoulder=fade(f,13,39)*fade(f,84,54)
            gaze=fade(f,33,51)*fade(f,78,61)
            pel+=np.array([57,-12,-15])*shoulder
            neck+=30*gaze-14*fade(f,8,22)*fade(f,40,25)
            roll-=4*shoulder
            lean+=4.5*fade(f,10,26)*fade(f,49,32)
    pR=Z(hip)@Y(-roll*.65 if gait else 0)@X(lean*(.74 if dead else .14))
    r=Z(yaw)@Y(roll)@X(lean)
    if attack:
        follow=fade(f,23,28)*fade(f,41,31)
        r=X(10*follow)@r
    j={'Pelvis':(pel,pR)}
    for k,a in [('Spine',.28),('Spine1',.81),('Spine2',1),('Neck',1),('Head',1)]:
        m=turn(pR,r,a)
        p0,m0=j[par[k]]
        p=p0+m0@(pos[k]-pos[par[k]])
        if k in ['Head','Neck']:
            if dead:
                m=r@X(18*fade(f,0,13)*fade(f,37,26)-30*fall+15*hitfloor)@Z(neck)@X(-13*fall)
            else:
                m=Z(yaw*.24+neck)@Y(roll*.45)@X(lean*.24+src['HeadTurn'][0]*.15*ramp)
        if k in ('Neck','Head'):
            if hit:m=m@X(32*fade(f,0,6)*fade(f,22,9))
            if hand:m=m@X(13*fade(f,6,26)*fade(f,44,31)-6*gaze)
        j[k]=(p,m)
    pt,m=j['Head']
    j['Cheeks']=(pt+m@(pos['Cheeks']-pos['Head'])+[0,0,-6*cos(4*pi*(v-.085)) if run else 0],m)
    belly=Z(hip*.62+yaw*.38)@X(lean*.56)
    lag=0
    if attack:lag=curve(f,(0,0),(17,6),(23,-11),(29,-4),(34,3),(44,0))[0]
    jig=np.zeros(3)
    if gait:
        jig=[-8*sin(2*pi*(v-.11)),0,-(21 if run else 7)*cos(4*pi*(v-.09))]
        lag=3*sin(2*pi*(v-.1))
    if dead:
        jig=curve(f,(0,0,0,0),(11,6,0,-13),(25,-23,8,6),(34,21,0,-16),(47,7,-4,-12),
                  (51,8,0,25),(55,2,0,-4),(60,0,0,0))
    if hit:
        jig=curve(f,(0,0,0,0),(4,-12,-31,17),(10,14,24,-17),(15,0,-12,4),(22,0,0,0))
        lag=curve(f,(0,0),(5,-9),(10,7),(16,-3),(22,0))[0]
    if attack:jig[1]=curve(f,(0,0),(16,10),(22,18),(26,-31),(31,9),(38,0))[0]
    j['Belly']=(pel+belly@(pos['Belly']-pos['Pelvis'])+jig,Z(lag)@belly)
    spine=j['Spine2'][0]
    club=pel+pR@(pos['Club']-pos['Pelvis'])
    sway=0
    if gait:sway=(5.4 if run else 3.9)*(.5+.5*cos(2*pi*u-(1.63 if run else -1.02)))
    if hit:sway=2*fade(f,0,5)*fade(f,12,7)
    cm=X(180)@Y(-6-sway+1.2*sin(2*pi*u))@X((7 if gait else 1.1)*sin(2*pi*u))
    if dead:
        club=blend(club,blend(np.array([-387,10,451]),np.array([-385,-159,54]),fall),drop)
        cm=X(180-90*fall)@Y(-6-29*drop)
    for k in ('Satchel','BeltEnd'):
        weight=fall**2 if k=='BeltEnd' else fall
        shift=[-60,-4,102] if k=='Satchel' else [3,0,45]
        if hand and k=='Satchel':
            weight=weigh
            shift=[-10,-9,16]
        j[k]=(pel+pR@(pos[k]-pos['Pelvis'])+np.array(shift)*weight,pR@Z((-8 if hand else -22)*weight if k=='Satchel' else 0)@(X(-31*weigh) if hand and k=='Satchel' else I))
    for s,b in [(-1,'R_'),(1,'L_')]:
        thigh=pel+pR@(pos[b+'Thigh']-pos['Pelvis'])
        foot=pos[b+'Foot'].copy();fm=Z(s*13)
        if gait:foot,fm=feet(b,s,u,run,src)
        if hit and s>0:
            give=fade(f,1,8)*fade(f,24,16)
            foot+=[42*give,192*give,43*sin(pi*give)]
        if attack and s>0:
            step=fade(f,13,22)*fade(f,47,35)
            foot+=np.array([24,-245,0])*step
            foot[2]+=53*sin(pi*step)
        if attack and s<0:
            pitch=23*fade(f,15,24)*fade(f,41,28)
            fm=fm@X(pitch)
            foot+=Z(s*13)@(I-X(pitch))@np.array([0,-170,-104])
            foot[2]=sole(b,fm)
        if dead:
            kneel=first if s<0 else second
            foot=blend(foot,[s*(171+41*fall),384,100],kneel**.72)
            fm=Z(s*13)@X(77*kneel)@Z(s*(39 if s>0 else 7)*fall)
            foot[2]=sole(b,fm)
        knee=hinge(thigh,400,404,foot,np.array([s*.22,-1,0]))
        if dead:
            knee=blend(knee,blend(np.array([s*145,-12,158]),np.array([s*144,84,154]),fall),kneel)

        j[b+'Thigh']=(thigh,axis(pos[b+'Calf']-pos[b+'Thigh'],knee-thigh))
        j[b+'Calf']=(knee,axis(pos[b+'Foot']-pos[b+'Calf'],foot-knee))
        j[b+'Foot']=(foot,fm)
        j[b+'Toe0']=(foot+fm@(pos[b+'Toe0']-pos[b+'Foot']),fm)
        clav=spine+r@(pos[b+'Clavicle']-pos['Spine2'])
        sh=spine+r@(pos[b+'UpperArm']-pos['Spine2'])
        if attack and s<0:
            sh+=r@np.array([-18,-22,5])*fade(f,20,27)*fade(f,43,35)
        target=pos[b+'Hand'].copy()
        delta=src[b+'Hand']-base[b+'Hand']-d
        target+=ramp*delta*(.08 if hand else .25)
        pole=np.array([s,.63,.1])
        openhand=0
        close=0
        if gait:
            target=pel+np.array([s*389,(src[b+'Hand'][1]-src['Pelvis'][1])*.86+(-30 if run else 69),
                                  (22 if run else -20)+(src[b+'Hand'][2]-src['Pelvis'][2])*.63])
            pole=np.array([s*.45,1,-.02])
            if run:
                swing=s*sin(2*pi*(v+.12))
                target=pel+np.array([s*(405+17*swing),-247+120*swing+.12*delta[1],205-88*swing+19*cos(4*pi*v)])
                pole=np.array([s*.45,.68,-.76])
                close=.27
        if hand and s<0:
            reach=fade(f,6,28)*fade(f,73,54)
            target=blend(target,pel+[-306-24*weigh,-320-70*weigh,-144+60*weigh],reach)
            target[1]-=42*sin(pi*reach)+8*fade(f,29,34)*fade(f,64,58)+6*fade(f,39,44)*fade(f,64,58)
            close=.33*weigh
            pole=np.array([-1,.09,-.25])
        if hand and s>0:target[0]+=53*shoulder
        if attack:
            if s<0:
                x,y,z,az,elev=club_track(f)
                target=np.array([x,y,z])+.05*ramp*delta
                pole=curve(f,(0,-1,1,0),(12,-1,1,-.3),(19,-1,-.21,-.85),(23,-1,-.64,-.83),
                            (28,-1,-1,-.50),(36,-1,-1,-.38),(45,-1,.5,-.4),(53,-1,1,0))
                close=grip
            else:
                counter=curve(f,(6,390,-95,885),(15,242,-479,1137),(19,360,-282,1032),
                              (23,432,51,950),(27,385,216,914),(32,415,130,975),(41,391,-122,899))
                target=blend(target,counter+.07*delta,ramp)
                pole=curve(f,(0,1,.63,.1),(15,1,-.28,-.35),(24,1,.58,.22),(42,1,.63,.1))
        if hit:
            gather=fade(f,0,7)*fade(f,22,11)
            if s<0:
                target=curve(f,(0,-391,-93,884),(3,-243,-353,1207),(7,111,-244,1496),
                            (10,133,-225,1458),(14,-94,-358,1265),(19,-335,-268,973),(26,-391,-93,884))
                pole=blend(pole,np.array([-1,-1,.3]),gather)
                close=.36*gather
            else:
                target=curve(f,(0,391,-93,884),(4,444,-249,1229),(8,412,-311,1318),
                            (13,391,-286,1105),(19,398,-166,865),(26,391,-93,884))
                pole=blend(pole,np.array([1,.33,-.46]),gather)
                openhand=gather
            target+=.04*delta*ramp
        if dead:
            clutch=fade(f,0,11)*fade(f,32,17)
            target=blend(target,pel+[s*161,-429,174+s*46],clutch)
            target[1]-=110*sin(pi*clutch)
            pole=blend(pole,np.array([s,-.29,-.36]),clutch)
            target=blend(target,pel+[s*396,-281,16 if s<0 else 0]+delta*.04,fade(f,15,30))
            if s<0:
                target=blend(target,[-360,-485,599],fade(f,27,37))
                target=blend(target,[-351,-1005,59],fall)
                pole=blend(pole,[-1,.09,-.58],drop)
            else:
                target=blend(target,[455,-299,24],fall)
                pole=blend(pole,[1,-.28,-.45],drop)
            openhand=drop*(1-.33*fall)
        upper=np.linalg.norm(pos[b+'Forearm']-pos[b+'UpperArm'])
        lower=np.linalg.norm(pos[b+'Hand']-pos[b+'Forearm'])
        if trial:
            target=sh+unit(src[b+'Hand']-src[b+'UpperArm'])*min(upper+lower-4,np.linalg.norm(src[b+'Hand']-src[b+'UpperArm']))
            pole=src[b+'Forearm']-src[b+'UpperArm']
        wr=sh+unit(target-sh)*min(upper+lower-4,np.linalg.norm(target-sh))
        el=hinge(sh,upper,lower,wr,pole)
        # Bend around the trunk in chest space, with the elbow kept to the outside of its shoulder.
        rel=r.T@(el-spine)
        clearance=max(0,383-abs(rel[1]+35)*.20)
        rel[0]=s*max(s*rel[0],min(383,max(250,clearance)))
        el=spine+r@rel
        if hit:
            rel[0]+=s*(62 if s>0 else 20)*gather
            el=spine+r@rel
        if attack and s<0:
            # Lead the crossing hand with the elbow on the power stroke.
            drive=curve(f,(17,-589,182,1354),(19,-588,-18,1321),(20,-523,-285,1311),
                        (21,-448,-314,1279),(22,-335,-470,1202),(23,-168,-607,1119),
                        (24,7,-670,1076),(26,153,-622,1041))
            el=blend(el,drive,fade(f,14,18)*fade(f,27,24))
            rel=r.T@(el-spine)
            rel[0]=min(rel[0],-min(385,max(270,390-abs(rel[1]+35)*.27)))
            el=spine+r@rel
        if attack and s>0:
            el[2]=min(el[2],sh[2]-59)
        # The pole may move around the rib cage, but cannot lengthen either bone.
        if hit or (attack and s>0):
            reachArm=fade(f,0,3)*fade(f,n,n-4)
            pivot=sh+upper*unit(el-sh)
            wr=blend(wr,pivot+lower*unit(wr-pivot),reachArm)
            el=blend(el,pivot,reachArm)
        if attack and s<0:
            load=fade(f,14,19)*fade(f,22,19)
            wr+=load*np.array([-57,66,-53])
            wr+=r@np.array([-82,0,9])*fade(f,23,28)*fade(f,34,29)
            bend=fade(f,13,16)*fade(f,39,34)
            el=blend(el,hinge(sh,upper,lower,wr,el-sh),bend)
        el=wr+lower*unit(el-wr)
        sh=el+upper*unit(sh-el)
        if attack and s<0:
            # Abduct the whole shoulder through the binding during the overhead load.
            clearance=r[:,0]*(-24*fade(f,15,19)*fade(f,22,20))
            sh+=clearance
            el+=clearance
            wr+=clearance
        raiseArm=fade((r.T@(el-sh))[2],-165,75)
        j[b+'Clavicle']=(clav,r@Y(-s*10*raiseArm))
        um=axis(pos[b+'Forearm']-pos[b+'UpperArm'],el-sh)
        fm=axis(pos[b+'Hand']-pos[b+'Forearm'],wr-el)
        hm=axis(down,wr-el)
        if attack and s<0 and not trial:
            direction=Z(az)@X(-elev)@np.array([0,-1,0])
            desired=aim(wr-el,direction)
            swing=axis(desired@np.array([0,-1,0]),direction)
            draw=fade(f,4.2,12)*fade(f,55.8,48)
            take=fade(f,0,5)*fade(f,60,55)
            grasp=cm@X(-90)@Y(-17)
            hm=turn(hm,turn(grasp,swing@desired,draw),take)
        elif hand and s<0:
            hm=turn(hm,aim([.72,-.55,-.58],[.6,.8,0]),reach)
        elif hit:
            hm=turn(hm,aim([1,0,.15] if s<0 else [.1,-.3,1],[0,0,-1] if s<0 else [1,0,0]),gather)
        elif dead:
            hm=turn(hm,aim([-s,0,.17],[0,0,1]),clutch*.7)
            hm=turn(hm,aim([-.23,-1,-.05] if s<0 else [.21,1,-.17],[-s,0,0]),fall)
        # Limit radial deviation. Allow the club to lead or trail the wrist.
        if (attack and s<0) or hit or hand:
            local=hm.T@unit(wr-el)
            bend=np.degrees(np.arcsin(np.clip(local[1],-1,1)))
            limit=17.7 if attack else 19.5
            if abs(bend)>limit:
                pivot=np.degrees(np.arctan2(-local[1],-local[2]))
                free=np.degrees(np.arcsin(min(1,sin(radians(limit))/np.linalg.norm(local[1:]))))
                hm=hm@X(-np.sign(pivot)*max(0,abs(pivot)-free))
        if hit:
            angle=np.degrees(np.arccos((-hm[:,2]@unit(wr-el)).clip(-1,1)))
            if angle>52:hm=turn(hm,axis(-hm[:,2],wr-el)@hm,1-52/angle)
        twist=Rot.from_matrix(hm@fm.T).as_rotvec()
        ax=unit(wr-el)
        tm=Rot.from_rotvec(ax*(ax@twist)*.78).as_matrix()@fm
        for k in ['UpperArmRoll','Elbow','ForearmRoll','ForearmMid']:j[b+k]=(el,fm)
        j[b+'UpperArm']=(sh,um)
        j[b+'Forearm']=(el,fm)
        j[b+'ForearmTwist']=((el+wr)/2,tm)
        j[b+'Hand']=(wr,hm)
        fingers(j,b,close,openhand)
        if s<0 and attack:
            if 5<=f<=55:
                club=wr+hm@[42.5,0,-55.22]
                cm=hm@X(90)
    j['Club']=(club,cm)
    cloth(j,pel,pR,drop,fall,run)
    return j
frames={'Standing':60,'Walk2':32,'Jog':20,'Fidget':88,'Attack':61,'Hit':26,'Death':60}
def clip(role,choice=0,trial=False):
    n=frames[role]
    t,q=source(role,choice)
    u=np.arange(n+1)/n
    if role=='Attack':
        u=PchipInterpolator([0,7,15,23,29,44,61],[0,.015,.11,.35,.47,.68,1])(u*n)
    if role=='Death':u=PchipInterpolator([0,.24,.54,.72,.86,1],[0,.17,.37,.48,.60,1])(u)
    vals={k:PchipInterpolator(t/t[-1],v)(u) for k,v in q.items()}
    for k,v in vals.items():
        if role in ['Walk2','Jog','Standing']:v[-1]=v[0]
    base={k:v[0] for k,v in vals.items()}
    out=[]
    for f in range(n+1):
        scene=pose(role,f,n,{k:v[f] for k,v in vals.items()},base,choice,trial)
        out.append(np.array([np.block([[m,p[:,None]],[np.zeros((1,3)),np.ones((1,1))]]) for p,m in (scene[k] for k in names)]))
    M=np.array(out)
    if role=='Attack':transport(M)
    sleeve_roll(M)
    # Momentum in the wide panels. Periodic padding keeps the stride seam exact.
    skirt=[i for i,k in enumerate(names) if k.startswith('Skirt')]
    if role in ('Walk2','Jog'):
        M[:-1,:,:3,3][:,skirt]=gaussian_filter1d(M[:-1,:,:3,3][:,skirt],1.45,axis=0,mode='wrap')
        M[-1]=M[0]
    elif role=='Death':
        ground(M)
        M[:,:,:3,3][:,skirt]=gaussian_filter1d(M[:,:,:3,3][:,skirt],1.65,axis=0,mode='nearest')
        for m in M:
            t=m.copy()
            t[:,:3,3]-=np.einsum('iab,ib->ia',t[:,:3,:3],np.array(list(pos.values())))
            m[skirt,2,3]+=max(0,-skin(t)[lab=='Robe',2].min())
    return M

def sleeve_roll(M):
    # Transport the upper-arm frame through the elbow bend, then unwrap cuff roll
    # once for the clip. Split it across the cloth so no ring blends opposing rotations.
    for b in ('L_','R_'):
        def frames(k):return M[:,names.index(b+k),:3]
        upper=frames('UpperArm')
        elbow=frames('Forearm')[:,:,3]
        cuff=frames('ForearmTwist')[:,:,:3]
        u=unit(elbow-upper[:,:,3])
        d=unit(frames('Hand')[:,:,3]-elbow)
        bind=unit(pos[b+'Hand']-pos[b+'Forearm'])
        swing=Rot.from_matrix(np.stack([axis(a@bind,v) for a,v in zip(upper[:,:,:3],d)])).as_rotvec()
        aligned=Rot.from_rotvec(swing).as_matrix()@upper[:,:,:3]
        q=Rot.from_matrix(cuff@aligned.transpose(0,2,1)).as_quat()
        roll=np.unwrap(2*np.arctan2((q[:,:3]*d).sum(1),q[:,3]))[:,None]
        for k,f,t in [('UpperArmRoll',0,.21),('Elbow',.5,.42),('ForearmRoll',1,.63),('ForearmMid',1,.82)]:
            center=unit(blend(u,d,f))
            base=Rot.from_rotvec(f*swing).as_matrix()@upper[:,:,:3]
            frames(k)[:,:,:3]=Rot.from_rotvec(center*roll*t).as_matrix()@base
            frames(k)[:,:,3]=elbow

def transport(M):
    # Transport sleeve frames around the elbow path. The shortest rotation from
    # bind on every frame introduces a roll when the arm crosses the chest.
    hand=names.index('R_Hand')
    grip=[i for i,k in enumerate(names) if k.startswith(('R_Finger','R_Thumb')) or k in ('R_Hand','Club')]
    # Feather the club and the closed hand as one piece through maximum load.
    # Rotate about the keeper until the fingers close. Let the palm approach
    # from outside the handle, on the same path on release.
    club=names.index('Club')
    right=np.array([k.startswith(('R_Palm','R_Finger','R_Thumb')) for k in lab])
    for start,sgn in [(0,1),(60,-1)]:
        parked=M[start,club]
        carried=M[start+sgn*5,club]
        for l in range(1,5):
            m=M[start+l*sgn]
            f=fade(l,0,5)
            m[club,:3,:3]=turn(parked[:3,:3],carried[:3,:3],f)
            m[club,:3,3]=blend(parked[:3,3],carried[:3,3],f)
            sm=m.copy()
            sm[:,:3,3]-=np.einsum('iab,ib->ia',sm[:,:3,:3],np.array(list(pos.values())))
            fingers_world=skin(sm)[right]-m[club,:3,3]
            for offset in range(0,116,2):
                loc=(fingers_world-[offset,0,0])@m[club,:3,:3]
                if np.min(np.linalg.norm(loc[:,:2],axis=1))>=15.3:break
            for i in grip:
                if i!=club:m[i,0,3]-=offset
            el=names.index('R_Forearm')
            sh=names.index('R_UpperArm')
            m[el,:3,3]=m[hand,:3,3]+unit(m[el,:3,3]-m[hand,:3,3])*np.linalg.norm(pos['R_Hand']-pos['R_Forearm'])
            m[sh,:3,3]=m[el,:3,3]+unit(m[sh,:3,3]-m[el,:3,3])*np.linalg.norm(pos['R_Forearm']-pos['R_UpperArm'])
            m[names.index('R_ForearmTwist'),:3,3]=(m[hand,:3,3]+m[el,:3,3])/2
    original=M.copy()
    for k in range(6,len(M)-7):
        a,b,c=original[k-1:k+2,hand,:3,:3]
        alpha=.76 if k in [20,21,22,40,41,42] else .54
        delta=turn(b,turn(a,c,.5),alpha)@b.T
        # A slight lag of the head of the club keeps the wrist behind
        # the elbow as the cut gathers speed.
        delta=Z(curve(k,(18,0),(21,-1.25),(22,-2.8),(23,0),(24,0))[0])@delta
        if 20<=k<=24:
            target=Z(club_track(k)[3])@X(-club_track(k)[4])@np.array([0,-1,0])
            delta=axis(delta@M[k,club,:3,2],target)@delta
        origin=M[k,hand,:3,3].copy()
        for i in grip:
            M[k,i,:3,:3]=delta@M[k,i,:3,:3]
            M[k,i,:3,3]=delta@(M[k,i,:3,3]-origin)+origin
    for a,b in [('UpperArm','Forearm'),('Forearm','Hand')]:
        i,j=[names.index('R_'+k) for k in [a,b]]
        axis_path=unit(M[:,j,:3,3]-M[:,i,:3,3])
        rot=M[:,i,:3,:3]
        final=rot[-1].copy()
        for k in range(1,len(M)):
            rot[k]=axis(axis_path[k-1],axis_path[k])@rot[k-1]
        delta=Rot.from_matrix(final@rot[-1].T).as_rotvec()@axis_path[-1]
        for k,u in enumerate(axis_path):
            rot[k]=Rot.from_rotvec(u*delta*fade(k,5,len(M)-6)).as_matrix()@rot[k]
    # The cuff takes the palm roll while the upper forearm keeps the elbow frame.
    i=names.index('R_ForearmTwist')
    twist=[]
    for k,m in enumerate(M):
        q=Rot.from_matrix(m[j,:3,:3]@rot[k].T).as_quat()
        twist.append(2*np.arctan2(q[:3]@axis_path[k],q[3]))
    twists=np.unwrap(twist)
    twists-=np.linspace(0,1,len(twists))*round((twists[-1]-twists[0])/(2*pi))*2*pi
    for k,t in enumerate(twists):
        M[k,i,:3,:3]=Rot.from_rotvec(axis_path[k]*t*.78).as_matrix()@rot[k]
def ground(M):
    def group(m,sel,keys,settle):
        sm=m.copy()
        sm[:,:3,3]-=np.einsum('iab,ib->ia',sm[:,:3,:3],np.array(list(pos.values())))
        low=skin(sm)[sel,2].min()
        dz=-min(0,low)-max(0,low)*settle
        for k in keys:m[names.index(k),2,3]+=dz
    for i,m in enumerate(M):
        rest=fade(i/frames['Death'],.815,.915)
        group(m,lab=='Robe',[k for k in names if k.startswith('Skirt')],0)
        for b in ['L_','R_']:
            group(m,lab==b+'Boot',[b+s for s in ['Thigh','Calf','Foot','Toe0']],0)
            group(m,np.array([l.startswith(b) and 'Boot' not in l for l in lab]),
                  [k for k in names if k.startswith(b) and not k.endswith(('Foot','Toe0','Thigh','Calf','Clavicle'))],rest)
        if rest:
            # The left elbow lands first. Lower the trailing fingers about the wrist as he settles.
            hand=names.index('L_Hand')
            palm=lab=='L_Palm'
            keys=[i for i,k in enumerate(names) if k.startswith(('L_Hand','L_Finger','L_Thumb'))]
            pivot=m[hand,:3,3].copy()
            base=m[keys].copy()
            lo,hi=0,30
            for _ in range(16):
                a=(lo+hi)*.5
                q=X(-a)
                m[keys,:3,:3]=q@base[:,:3,:3]
                m[keys,:3,3]=(base[:,:3,3]-pivot)@q.T+pivot
                t=m.copy()
                t[:,:3,3]-=np.einsum('iab,ib->ia',t[:,:3,:3],np.array(list(pos.values())))
                if skin(t)[palm,2].min()<0:hi=a
                else:lo=a
            q=X(-lo*rest)
            m[keys,:3,:3]=q@base[:,:3,:3]
            m[keys,:3,3]=(base[:,:3,3]-pivot)@q.T+pivot
        for s,ks in [(['Purse','Latch','Stud','Flap','Tab-1','Tab1'],['Satchel']),
                     (['Tail','Buckle'],['BeltEnd']),(['Cap','Face','Crop','REar','LEar'],['Head','Neck','Cheeks'])]:
            group(m,np.isin(lab,s),ks,rest)
        key=names.index('Club')
        z=(B@m[key,2,:3]).min()+m[key,2,3]
        m[key,2,3]-=min(0,z)+max(0,z)*rest
        group(m,np.isin(lab,['Doublet','Belt']),['Pelvis','Belly','Spine','Spine1','Spine2'],fade(i,45,54))
