"""Motion in millimetres. Solve the arms to stock and the legs to the floor after fitting the donor torso."""
from model import *
from donor import maps,PchipInterpolator
from functools import lru_cache
from shot import shot
import sys;sys.path.insert(0,str(P/'scripts/claude'))
import gear
lengths=dict(Standing=2,Walking=.8,Walk2=.76,Running=44/60,Sprint=.53,Attack=1.9,Hit=.6,Fidget=2.5,Death=1.5,Dead=1)
strides=dict(Walking=1320,Walk2=1400,Running=2500,Sprint=2730)
par={}
bind={};offset={}
def joint(k,parent,o,anchor=None):
    par[k]=parent;bind[k]=a(o,float);offset[k]=a(o if anchor is None else anchor,float)
joint(B,None,[0,0,523],[0,0,0])
joint('B_Spine',B,[0,10,652])
joint('B_Spine1','B_Spine',[0,20,777])
joint(C,'B_Spine1',[0,35,922])
joint('B_Neck',C,[0,57,1040])
joint(H,'B_Neck',[0,84,1089])
for k,o,p in [('Lock1',[0,170,1024],C),('Lock2',[0,243,907],'Lock1'),('Lock3',[0,256,785],'Lock2'),('Braid1',[0,-63,1043],C),('Braid2',[0,-147,828],'Braid1')]:
    joint(k,p,o,bind[C])
for k,x,y in panels:joint(k,B,bind[B])
for side in 'RL':joint('FrontFold'+side,B,bind[B])
for s,side in [(-1,'R'),(1,'L')]:
    k='B_'+side+'_'
    joint('Plate'+side,C,bind[C])
    joint('Whisker'+side,C,[s*98,100,1050],bind[C])
    joint(k+'Clavicle',C,[s*70,35,943])
    joint(k+'UpperArm',k+'Clavicle',[s*237,35,922])
    joint(k+'Forearm',k+'UpperArm',[s*237,35,666])
    joint(k+'ForearmTwist',k+'Forearm',[s*237,35,666])
    o=a([s*237,35,454])
    grip=o-[s*48,-98,-34]
    joint(k+'Wrist',k+'ForearmTwist',o)
    joint(k+'Hand',k+'ForearmTwist',o,grip)
    if s<0:joint(k+'Grip',k+'Hand',o,grip)
    for i in range(5):
        d=k+'Finger'+str(i)
        for j,l in enumerate(gear.finger_joints(s,i,grip)):
            joint(d+str(j),(k+'Hand' if s>0 else k+'Grip') if j==0 else d+str(j-1),l)
    joint(k+'Thigh',B,[s*113,0,523])
    joint(k+'Calf',k+'Thigh',[s*113,0,272])
    joint(k+'Foot',k+'Calf',[s*113,0,35])
    joint(k+'Toe0',k+'Foot',[s*113,127,-20])
joint('Crossbow','B_R_Hand',offset['B_R_Hand'])
joint('String','Crossbow',bind['Crossbow']+[0,64,36])
joint('Bolt','Crossbow',bind['String'])
def grid():
    v=[];f=[];j=[];w=[];names=[];colors=[];bow=[];bf=[];bc=[];bn=[]
    for name,col,k,x,t,weights in build():
        if k=='Bow':
            bf.extend(t+len(bow));bow.extend(x);bc.extend([col]*len(t));bn.extend([name]*len(x))
            continue
        f.extend(t+len(v));v.extend(x+offset[k]);colors.extend([col]*len(t));names.extend([name]*len(x))
        for q in weights:
            j.append([list(par).index(b) for b in q]+[0]*(4-len(q)));w.append(list(q.values())+[0]*(4-len(q)))
    return tuple(map(a,(v,f,j,w,names,colors,bow,bf,bn,bc)))
V,F,J,W,N,colors,bow,bf,bn,bc=grid()
def skin_pose(m):
    trs=a([m[k]@tr(-b) for k,b in bind.items()])
    return np.einsum('vk,vkab,vb->va',W,trs[J,:3,:],np.c_[V,np.ones(len(V))])[:,:3]
def smooth(u):
    u=np.clip(u,0,1)
    return u*u*(3-2*u)
@lru_cache(None)
def spline(points):return PchipInterpolator(*np.array(points).T)
def curve(u,*points):return float(spline(points)(u))
def ik(base,tip,pole,l1,l2):
    d=tip-base;r=norm(d);d/=r
    v=unit(pole-d*(pole@d))
    z=np.clip((r*r+l1*l1-l2*l2)/(2*r),-l1,l1)
    return base+d*z+v*np.sqrt(max(0,l1*l1-z*z))
def local_sample(code,role,u):
    data=maps[code,role]
    def get(k):
        q=data[k];return q(u)-q(0)-(q(1)-q(0))*u
    return get
@lru_cache(None)
def butt_pocket(code):
    """Where the butt sits on the breast at the release, in the axes of B_Spine2: level at the cheek, pointing straight at the victim."""
    c=shot(code if code in 'RML' else 'S',1.05)
    a0=a([0.,0.,523.])+c['hip']
    turn,yaw,lean,roll=c['turn'],c['yaw'],c['lean'],c['roll']
    r=rz(yaw)@rx(-lean)@ry(roll)
    o=a0+r@(bind[C]-bind[B])
    neck=o+r@(bind['B_Neck']-bind[C]);head=neck+r@(bind[H]-bind['B_Neck'])
    p=a([head[0]+CHEEK[0],o[1]+CHEEK[1],head[2]+CHEEK[2]])
    return r.T@(p-o)
ROLL=65.;CARRY=26.                   # carrying hand: roll round the stock, slant of the palm across it
REST_FIST=(322.,190.,514.);FIST_IN,FIST_DOWN,FIST_ROLL=80.,-42.,0.      # left fist at rest: in front of the hip, knuckles towards the belly, as in the native frame
PL=(66.,30.)                         # left plate in the aim: forward and up with the shoulder
REST_BOW=(-330.0,106.0,472.1);REST_PITCH=-63.4;REST_HEAD=22.4;HOLD_ROLL=-75.;DEAD=[81.,-7.8,0.,-1.];REST_CARRY=18.1      # how he carries it standing: elbow, wrist and hand at the heights of the native frame
CHEEK=(-133.,118.,-46.)
import json
HEEL=gear.grow(a([-48.,-30.,-8.]),-1)      # where the palm turns against the fingers that hold the wood
CLENCH={k:Rotation.from_rotvec(q) for k,q in json.loads((P/'work/claude/fist.json').read_text()).items()}      # the tight left fist, solved by scripts/claude/fist.py
SUPPORT=json.loads((P/'work/claude/support.json').read_text());CUP={k:Rotation.from_rotvec(q) for k,q in SUPPORT['turns'].items()}      # the left hand under the fore-stock, solved by scripts/claude/support.py
TIPS={'strandR':a([-110,248,765.]),'strandL':a([112,248,785.])}
def pose(clip,t,code='D',opened=False):
    import sway
    return sway.apply(raw(clip,t,code,opened),clip,t,code)
def raw(clip,t,code='D',opened=False):
    u=t/lengths[clip]
    dead=clip in ('Dead','Death')
    if clip=='Dead':u=1
    run=clip in ('Running','Sprint')
    gait=clip in strides
    role=('Running' if run else 'Walk2') if gait else 'Death' if dead else clip
    if role=='Attack':role='Standing'
    g=local_sample('D' if code in 'RMLS' else code,role,u)
    a0=a([0.,0.,523.]);yaw=lean=turn=roll=nod=aim=kick=lift=reach=fall=kickleg=fling=step=stroke=pressure=0.
    if clip=='Standing':
        lean=g('lean')*.8-1.4*(1-cos(u*2*pi))/2;nod=-lean*.6;a0[2]+=4*(1-cos(u*2*pi))
        a0[0]+=7*sin(u*2*pi);roll=1.1*sin(u*2*pi);yaw=1.6*(sin(u*2*pi-.5)+sin(.5))
    if gait:
        h=g('hip');a0+=a([h[0]*.20 if run else 7*sin(2*pi*(u+.25)),0,-34 if run else -35])
        a0[2]+=(-11 if run else 8)*cos(4*pi*u)
        beat=2*pi*(u-(.31 if run else .24))+pi/2           # sin = 1 when the right heel lands
        yaw=(13 if run else 9.5)*sin(beat)
        lean=(17 if run else 5)+(2.6 if run else 1.5)*cos(4*pi*u+.6)
        turn=(8 if run else 6)*-sin(beat)
        roll=-(.6 if run else .7)*cos(2*pi*(u-(.46 if run else .48)))+(5.1 if run else 1.3)*sin(beat)-(.3 if run else .6)*cos(beat)      # the head stays over the hips while the shoulders turn
        nod=(-7 if run else -2)+1.5*cos(4*pi*u-.6)
    if clip=='Hit':
        # The blow lands on his left breast: head and chest go back and to his right at once, the arms fly after them.
        fling=curve(u,(0,0),(.05,.22),(.17,1),(.30,.90),(.52,.38),(.74,.05),(1,0))
        late=curve(u,(0,0),(.08,.10),(.27,1),(.42,.88),(.66,.30),(.86,.02),(1,0))
        rock=curve(u,(0,0),(.40,0),(.66,1),(.84,.35),(1,0))
        a0+=a([-34*fling+10*rock,-62*fling+16*rock,-22*fling-12*rock])
        lean=-19*fling+8*rock;yaw=15*fling-4*rock;turn=7*fling
        roll=-13*fling+3*rock;nod=-15*late+7*rock
    if clip=='Fidget':
        reach=curve(u,(0,0),(.09,.07),(.31,1),(.71,1),(.81,.8),(1,0))
        stroke=smooth((u-.34)/.36)
        pressure=smooth((u-.27)/.10)*(1-smooth((u-.66)/.1))
        yaw=-g('yaw')*.28+7*reach;lean=g('lean')*.31-6*reach+3*pressure;turn=-g('turn')*.38+3*reach;nod=reach*(15*stroke-13)
        roll=-3.5*reach;a0+=a([-17*reach,-8*reach,-10*reach+4*sin(2*pi*stroke)*reach])
    if clip=='Attack':
        c=shot(code if code in 'RML' else 'S',t)
        lift,aim,step=c['lift'],c['aim'],c['step']
        kick=smooth((t-1.05)/.08)*(1-smooth((t-1.22)/.30))
        turn,yaw,lean,roll,nod=c['turn'],c['yaw'],c['lean'],c['roll'],c['nod']
        a0+=c['hip']
    if dead:
        q=maps[code,'Death']
        fall=curve(u,(0,0),(.12,.01),(.22,.17),(.34,.58),(.46,1),(1,1))
        lift=curve(u,(0,0),(.14,.08),(.30,.9),(.45,1),(.58,.71),(.8,0),(1,0))
        kickleg=curve(u,(0,0),(.46,0),(.56,1),(.74,.12),(.85,0),(1,0))
        a0[0]=g('hip')[0]*(1-fall)
        a0[1]=curve(u,(0,0),(.14,-32),(.28,-174),(.44,-417),(.59,-446),(1,-446))
        a0[2]=curve(u,(0,523),(.13,471),(.22,433),(.32,320),(.44,178),(.51,178),(.6,178),(1,178))
        lean=(q['lean'](u)-q['lean'](0))*(1-fall)*.50-90*fall
        curl=curve(u,(0,0),(.10,.25),(.24,.55),(.40,1),(.47,.92),(.545,0),(.585,.10),(.63,0),(1,0))
        lean+=30*curl                                                                 # he folds in the middle: knees, seat, then back and head
        a0[2]+=curve(u,(0,0),(.46,0),(.505,17),(.555,0),(.585,5),(.615,0),(1,0))
        yaw=g('yaw')*(1-fall)+9*curl;turn=g('turn')*(1-fall);roll=-7*curl
        nod=-24*curve(u,(0,0),(.10,1),(.26,.2),(.40,-.9),(.52,.12),(.60,-.1),(.70,0),(1,0))
    m={}
    def put(k,p,r=I):m[k]=tr(p,r)
    def child(k,p,r):
        put(k,at(m[p],bind[k]-bind[p]),r)
    r0=rz(turn)@rx(90*fall)
    r=rz(yaw)@rx(-lean)@ry(roll)
    put(B,a0,r0)
    # Share trunk rotation, but place the shoulders from the fitted torso length.
    for k,b in [('B_Spine',.28),('B_Spine1',.63),(C,1)]:
        rb=rz(turn+(yaw-turn)*b)@rx(90*fall*(1-b)-lean*b)@ry(roll*b)
        put(k,a0+rb@(bind[k]-bind[B]),rb)
    child('B_Neck',C,r)
    hr=rz(yaw*.27+(c['look'] if clip=='Attack' else 0))@rx(-lean*.48-nod+fall*71)@ry((c['tilt'] if clip=='Attack' else 0)-18*fling)@rz(28*fling)
    child(H,'B_Neck',hr)
    m[H][2,3]+=6*aim+7*reach+12*fling-66*fall
    for k in ('Lock1','Lock2','Lock3','Braid1','Braid2'):child(k,par[k],r)      # sway.py hangs them
    for s,side in [(-1,'R'),(1,'L')]:
        k='B_'+side+'_'
        foot=a([s*256.,s*39.,87.])
        pitch=0;toe=45 if s<0 else 27              # his right boot turns out, the left points at the viewer, as on the sprite
        if gait:
            phase=(u+(0 if s<0 else .5))%1
            g2=maps[code,role]
            q=g2['R Foot'](phase)-g2['hip'](phase)
            f=(phase-(.33 if run else .24))%1
            plant=.274 if run else .485;stride=strides[clip]
            y=(plant/2-f)*stride
            swing=0.
            if f>plant:
                v=(f-plant)/(1-plant)
                y+=stride*smooth(v)
                pitch=curve(v,(0,0),(.23,-31 if run else -22),(.52,-23),(.8,13),(1,0))
                rise=max(0,sin(pi*v));swing=((max(0,q[2]+375)*(.19 if run else .51)*rise+12*rise)**3+(36*rise**.6)**3)**(1/3)      # off the floor at once: no toe dragged forward
            reachy=10*smooth((abs(y)-225)/60) if clip=='Walk2' else 0.      # at both ends of the step the short leg cannot follow the ground: there the sole hangs a finger's breadth over it
            foot[2]+=(swing**3+reachy**3)**(1/3)
            limit=218 if run else 176
            y=np.sign(y)*(min(abs(y),limit)+76*np.tanh(max(0,abs(y)-limit)/76))
            foot[0]=s*(149 if run else 169);foot[1]=y;toe=10
        # Keep the heel close to the floor as the foot rolls under the body.
        if dead:
            slip=smooth((u-.39)/.27)
            foot[0]+=s*(-75*slip)
            foot[1]=(1-slip)*foot[1]+slip*(-24+20*s)-kickleg*66
            pitch=fall*72+kickleg*12;toe*=1-fall*.65
            foot[2]+=kickleg*(207+s*39)
        if s<0 and clip=='Attack':
            foot+=a([14*step,-196*step,c['up']])
            pitch=c['heel'];toe+=2*step
        hip=at(m[B],[s*113,0,0])
        foot[2]+=-min(-87*cos(pitch*pi/180)+(-231 if pitch<0 else -85)*sin(abs(pitch*pi/180)),
                      -81*cos(pitch*pi/180)+(-238 if pitch<0 else -92)*sin(abs(pitch*pi/180)))-87
        if gait:
            foot[2]=max(foot[2],hip[2]-np.sqrt(483**2-norm((hip-foot)[:2])**2))
        pole=rx(90*fall)@a([s*sin(toe*pi/180),cos(toe*pi/180),0])
        knee=ik(hip,foot,pole,251,237)
        for name,p,q in [('Thigh',hip,knee),('Calf',knee,foot)]:
            put(k+name,p,align([0,0,-1],q-p)@rz(-s*toe))
        put(k+'Foot',foot,rz(-s*toe)@rx(pitch));child(k+'Toe0',k+'Foot',m[k+'Foot'][:3,:3])
    # Move the hem with each thigh in pelvis space. The centre shares both legs.
    knees=[r0.T@(m['B_'+side+'_Calf'][:3,3]-a0) for side in 'RL']
    for s,side in [(1,'R'),(-1,'L')]:
        lift_fold=(1+s*cos(2*pi*u-.27))*.5 if gait else 0
        put('FrontFold'+side,a0+r0@a([0,93,115])*lift_fold,r0)
    for k,x,y in panels:
        h=np.clip(.5+1.6*x,0,1)
        dx,dy,dz=(1-h)*knees[0]+h*knees[1]
        fwd=max(0,dy-63)
        expand=(.17*(abs(dx)-202)-2)*abs(x)**3
        if gait:
            phase=2*pi*u
            if y>.001:
                # The advancing thigh pushes the point sideways and gathers the lined edge under the belt.
                sector=round(np.arccos(y)*16/pi)
                swing=cos(phase-(0.28 if run else .43))
                lift_side=.5-.5*np.sign(x)*swing
                gather=.3+.7*lift_side
                inward=[0,27,73,112,115,56,0,0][sector]*(0.68 if run else .5)
                out=[0,.10,.36,.83,1,.8,.25,.05][sector]*(55 if run else 0)
                up=[8,19,37,74,114,124,80,40][sector]*(1.16 if run else 1)
                delta=[swing*(58 if run else 24)*np.exp(-sector*.35)-np.sign(x)*inward*gather,
                       out*gather,up*(.2+.8*lift_side)]
            else:
                across=1-2*h
                arch=across*cos(phase-.85)
                back=across*cos(phase-1.09)
                delta=[np.sign(x)*(7-7*arch)*abs(x)**2,(-27+27*back)*abs(y)**.39,(24-19*back)*abs(y)**.61]
        else:
            tail=8*fall+14*fall*abs(y)
            if y>0:
                tail-=36*max(0,1-abs(x)*2.5)**2+.42*max(0,dy-112)
                tail-=fall*(32+50*smooth((u-.56)/.29))*y**4.5
            delta=[np.sign(x)*(expand+(70*sin(pi*fall)+36*step)*abs(x)),(.85*dy-29 if y>=0 else min(6,.4*dy-7))*abs(y)**.39+tail,
                   (max(0,dz+211)*.66+fwd*.27)*max(0,y)**.48+max(0,-dy)*max(0,-y)*.32]
        put(k,a0+r0@delta,r0)
    # Grip origin and shooting line. Aim finishes ahead of release.
    origin=a(REST_BOW);pitch=REST_PITCH;heading=REST_HEAD
    if gait:
        wave=g('R Hand')[1]
        beat=2*pi*(u-(.31 if run else .24))+pi/2           # sin = 1 when the right heel lands
        ahead=-sin(beat)                                                              # +1: this arm in front
        origin=a([-352+16*ahead,196+(128 if run else 104)*ahead,(566 if run else 522)+(58 if run else 44)*ahead+(10 if run else 6)*cos(4*pi*u)])
        pitch=(-27 if run else -31)+(27 if run else 25)*-sin(beat-.32);heading=17-5*ahead
    if clip=='Standing':origin+=a([0,g('R Hand')[1],g('R Hand')[2]])
    if clip=='Hit':
        origin+=a([-190*late,-26*late+30*rock,120*late])
        pitch+=33*late+9*rock;heading+=38*late
    if clip=='Attack':
        # The butt rides in the pocket of the shoulder: it goes where the breast goes, and the muzzle climbs about it.
        pitch,heading=c['pitch'],c['heading']
        g1=rz(heading)@rx(pitch)
        pocket=at(m[C],butt_pocket(code))+c['butt']
        held=pocket+g1@[0,202,0]
        carried=(at(m[C],[-237,0,0])-a([-237.,35.,922.]))*[.8,.8,.25]                  # low in the hand the weapon goes with the shoulder
        origin=(1-lift)*(origin+carried)+lift*held+c['draw']+a([0,0,9])*sin(pi*np.clip(t/.30,0,1))
    if dead:
        origin=a([curve(u,(0,REST_BOW[0]),(.12,REST_BOW[0]-8),(.21,-404),(.37,-577),(.54,-612),(.8,-680),(1,-680)),
                  curve(u,(0,REST_BOW[1]),(.16,200),(.34,-278),(.47,-732),(.8,-816),(1,-816)),
                  curve(u,(0,REST_BOW[2]),(.14,REST_BOW[2]+78),(.28,751),(.42,506),(.58,332),(.8,DEAD[0]),(1,DEAD[0]))])
        pitch=curve(u,(0,REST_PITCH),(.14,REST_PITCH+20),(.33,68),(.48,85),(.69,16),(.81,DEAD[1]),(1,DEAD[1]))
        heading=REST_HEAD+(23-REST_HEAD)*smooth(u/.15)-1*sin(pi*min(1,u/.22))+76*smooth((u-.14)/.30)
    gun=rz(heading)@rx(pitch)
    put('Crossbow',origin,gun)
    released=0.
    if clip=='Attack':released=smooth((t-1.05)/.029)*(1-smooth((t-1.60)/.24))
    put('String',at(m['Crossbow'],[0,64+138*released,36]),gun)
    put('Bolt',at(m['Crossbow'],[0,64+138*released,36]),gun*max(.0001,1-released))
    for s,side in [(-1,'R'),(1,'L')]:
        k='B_'+side+'_'
        sh=at(m[C],[s*237,0,0])+aim*a([-72 if s<0 else 0,102 if s<0 else 61,28 if s<0 else 47])
        put(k+'Clavicle',sh+r@(bind[k+'Clavicle']-bind[k+'UpperArm']),r)              # carries the armhole with the shoulder
        put('Plate'+side,m[C][:3,3]-a([0,0,4*fall])
            +aim*a([s*(22 if s>0 else 97),PL[0] if s>0 else 157,PL[1] if s>0 else 56])
            +a([-23,-45,0])*kick*(s<0)+r@a([s*(fling*9+fall*8+lift*int(dead)*19),-6*fall,fall*5+(66 if dead else 0)*lift+12*fling]),r@rx(16*kick*(s<0)))      # the raised arm tips the plate back in the recoil
        child('Whisker'+side,C,r)
        op=spread=cup=0
        if s<0:
            # Carried, the back of the hand is outside and the stock hangs along the palm; for the shot the hand rolls under it.
            carry=1-smooth(max(aim*1.5,fall*2,lift*2))
            grip=origin;hand=gun@ry(-89+ROLL if gait else HOLD_ROLL)@rx(-90)      # one place on the wood through every clip that carries, raises, shoots or drops it: the fingers never turn round the stock
        else:
            grip=a(REST_FIST);hand=rz(FIST_IN)@rx(FIST_DOWN)@ry(FIST_ROLL);fist=1.
            if gait:
                ahead=cos(2*pi*(u-(.31 if run else .24)-.02))
                grip=a([348-60*max(0,ahead),146+(232 if run else 176)*ahead,(560 if run else 512)+(118 if run else 100)*max(0,ahead)+(56 if run else 6)*max(0,-ahead)])
                hand=rz(5+30*max(0,ahead))@rx((-20 if run else -34)+(46 if run else 40)*ahead)
            if clip=='Hit':
                grip+=a([150*late,-34*late+26*rock,236*late-14*rock])
                hand=rz(FIST_IN-late*(47+FIST_IN))@rx(FIST_DOWN+late*(24-FIST_DOWN))@ry(FIST_ROLL-(18+FIST_ROLL)*late);fist=1-1.15*late
            if clip=='Attack':
                catch,free=c['catch'],c['free']
                hold=at(m['Crossbow'],[SUPPORT['at'][0],187.,SUPPORT['at'][1]])
                cup=smooth((t-.43)/.055)*(1-smooth((t-1.05)/.05))                      # how far the hand wears its grip
                off=1.4*(1-smooth((t-.45)/.10)) if t<1 else 1.6*smooth((t-1.05)/.026)            # the wood goes in and out of the open hand from above
                grip=(1-catch)*grip+catch*hold+a([92,44,-62])*sin(catch*pi)+m['Crossbow'][:3,:3]@a([0,0,-62])*off*catch
                grip=(1-free)*grip+free*c['path']
                on=gun@ry(SUPPORT['roll'])@rx(-90)
                rest=rz(FIST_IN)@rx(FIST_DOWN)@ry(FIST_ROLL)
                loose=rz(-38)@rx(8)@ry(60)
                turned=lambda p,q,k:p@Rotation.from_rotvec(Rotation.from_matrix(p.T@q).as_rotvec()*k).as_matrix()
                hand=turned(rest,on,catch)
                hand=turned(hand,turned(loose,rest,smooth((t-1.24)/.40)),smooth((t-1.09)/.27))
                fist=c['fist']
                catch*=1-free
            if clip=='Fidget':
                # The upper locks follow the jaw when he looks down and to the side.
                room=4*(1-smooth(stroke/.32))+curve(t,(0,0),(.60,2),(.69,16),(.80,19),(.95,26),(1.06,24),(1.25,14),(1.42,5),(1.55,0),(1.77,2),(1.83,5),(1.92,2),(2.1,0),(2.5,0))      # the fingers lie in the hair, not in the beard's body
                touch=at(m['Lock2'],[-21+15*stroke,57+room+7.5*stroke+8*sin(pi*stroke),2-145*stroke])
                grip=(1-reach)*grip+reach*touch+[0,81*sin(reach*pi),0]
                hand=rz(FIST_IN+reach*(93-FIST_IN+7*stroke))@rx(FIST_DOWN+reach*(18-FIST_DOWN-22*stroke))@ry(FIST_ROLL+reach*(4+15*stroke-FIST_ROLL));fist=1-.62*reach+.22*pressure
            if dead:
                grip=(1-fall)*grip+fall*a([631,-554,108])+a([94*lift,-175*lift,294*lift])
                hand=rz(FIST_IN-(60+FIST_IN)*fall)@rx(FIST_DOWN+(24-FIST_DOWN)*fall)@ry(FIST_ROLL*(1-fall));fist=1-.70*smooth(u/.3)
        if s>0:op=(.62-fist)*1.05;spread=max(0,.62-fist)
        base=grip+hand@[s*48,-98,-34]
        wrist=base
        if s<0:
            # At rest turn the palm diagonally across the stock. Keep the knuckles closed on it.
            support=hand@rx((CARRY if gait else REST_CARRY)*carry)
            palm=grip+hand@HEEL-support@(HEEL-a([-48.,-98.,-34.]))
            wrist=palm
        pole=a([s*(1.51 if s<0 else .72),-.4,-1.])
        if clip=='Attack' and s>0:
            pole+=catch*a([.05,.56,-.52])+c['free']*aim*a([.44,.68,-.58])
        if run and s>0:pole=a([.8,-1.,-.2])                    # behind the fist all the way: the old one lay along the hanging arm, and the elbow flipped round the fist twice in every stride
        pole+=reach*a([.81,1.43,.30]) if s>0 else 0
        if dead:
            pole=(1-fall)*pole+fall*a([s*.32,-1,.16])
            if s<0:pole=pole*(1-lift*.7)+lift*.7*gun@a([-1,0.,-.25]);pole=pole+smooth((u-.62)/.20)*a([0,DEAD[2],DEAD[3]])      # and elbow and bracer come to rest on the floor
        if s>0 and norm(wrist-sh)>461:
            wrist=sh+unit(wrist-sh)*461
        el=ik(sh,wrist,pole,256,212)
        if clip=='Attack' and s<0:                             # the elbow rises with the aim, so that forearm and wrist share the roll the fingers no longer make
            ax=unit(wrist-sh);el=sh+Rotation.from_rotvec(ax*np.radians(18*aim)).apply(el-sh)
        ur=align([0,0,-1],el-sh)
        fr=align(ur@[0,0,-1],wrist-el)@ur                     # a hinge on the upper arm: no spin when the forearm points up
        if dead and s<0:ur=ur@rz(36*smooth((u-.35)/.16))
        if s>0:
            free=1-catch if clip=='Attack' else 1-.84*fall if dead else 1
            aimhand=align(hand[:,1],wrist-el)
            hand=Rotation.from_rotvec(Rotation.from_matrix(aimhand).as_rotvec()*(.61*free*(1-.95*reach))).as_matrix()@hand
        # Transfer roll to the bracer with no change to the forearm axis.
        turnIn=fr.T@hand[:,0]
        rollIn=38*turnIn[1]
        put(k+'UpperArm',sh,ur);put(k+'Forearm',el,fr);put(k+'ForearmTwist',el,fr@rz(rollIn))
        if s<0:
            put(k+'Grip',base,hand)
            hand=support
        put(k+'Wrist',wrist,align(hand[:,1],wrist-el)@hand)
        put(k+'Hand',palm if s<0 else wrist,hand)
        for i in range(5):
            d=k+'Finger'+str(i)
            for j in range(3):
                angle=[36,54,46][j] if i else [-9,-6,-5][j]-[0,12,20][j]*(1 if opened else spread)
                curl=op*((1,1.55,1.05,.62,.05)[i] if s>0 and op<0 else (1,1,1,1.15,1.55)[i] if s>0 else 1)
                if clip=='Attack' and s<0 and i==1:curl+=.42*(1-c['trig'])
                rot=rz(-s*(1 if opened else curl)*angle)
                if s>0 and op<0:rot=Rotation.from_rotvec(CLENCH[f'{i}{j}'].as_rotvec()*min(1,op/-.399)).as_matrix()
                if s>0 and cup:rot=(Rotation.from_matrix(rot)*Rotation.from_rotvec((Rotation.from_matrix(rot).inv()*CUP[f'{i}{j}']).as_rotvec()*cup)).as_matrix()
                key=d+str(j)
                child(key,par[key],m[par[key]][:3,:3]@rot)
    return m
