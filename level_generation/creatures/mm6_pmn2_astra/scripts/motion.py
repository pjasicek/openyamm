"""Mage rig in mm. Fit section frames from the two physical trials, then key world targets."""
from inputs import *
from flex import spin,arc,ringframes,flex
from scipy.spatial.transform import Rotation
from math import sin,cos,pi
review=P/'review'/('s3a' if os.getenv('ASTRA3A') else 's2')
roles=dict(Standing=120,Walking=63,Jog=44,Running=40,Attack=73,Cast=73,Hit=45,Death=85,Dead=2,Fidget=180)
I=np.eye(3)
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
def trans(a):return a.swapaxes(-1,-2)
def mv(a,v):return (a@v[...,None])[...,0]
def dot(a,b):return (a*b).sum(-1)
def unit(v):return v/np.linalg.norm(v)
def rot(v):return Rotation.from_rotvec(v).as_matrix()
def turn(x=0,y=0,z=0):return Rotation.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
def blend(a,b,t):return a@rot(Rotation.from_matrix(trans(a)@b).as_rotvec()*t)
def sat(x):return np.clip(x,0,1)
def ease(x):
    u=sat(x)
    return u*u*(3-2*u)
data=np.load(work/'bind.npz')
T,tags=data['tri'],data['tags']
carry,lift=[np.load(work/(name+'.npz')) for name in ['carry','lift']]
V=carry['v'].astype(float)*1000
L=lift['v'].astype(float)*1000
# True circular mating surfaces with a 0.25 mm allowance at the leather rim.
for start,radius in [(5484,52),(5496,56)]:
    frame0=ringframes(V[5388:5584])[int((start-5388)/12)]
    angle=np.arange(12)*pi/6
    ring=V[start:start+12]
    ring[:]=ring.mean(0)+radius*np.column_stack((np.cos(angle),np.sin(angle)))@frame0[:,:2].T
mats=carry['mats'].astype(float)
A=mats[:,:3,3]*1000
B=lift['mats'][:,:3,3]*1000
D=lift['mats'][:,:3,:3]@trans(mats[:,:3,:3])
pole=np.load(work/'pole.npz')
wood=pole['v']
section=json.loads((work/'sections.json').read_text())
rings=json.loads((work/'rings.json').read_text())
# Even the throat rows before weighting. Their irregular spacing under the beard
# works straight on but folds the side of the neck during a coupled turn.
for j,row in enumerate(section['neck'][:3]):
    p=V[row].copy()
    V[row]=.5*p+.25*(np.roll(p,1,axis=0)+np.roll(p,-1,axis=0))
keys=[];parent=[];heads=[];axes=[]
W=np.zeros((len(V),110))
def joint(name,p,point,basis=I):
    i=len(keys)
    keys.append(name)
    parent.append(p)
    heads.append(np.array(point,dtype=float))
    axes.append(basis)
    return i
def rigid(ids,j):
    W[ids]=0
    W[ids,j]=1
def fade(ids,j,t):
    W[ids]*=(1-t)[:,None]
    W[ids,j]=t
prefix='mixamorig:'
rootbone=joint('Xbase',-1,[0,0,0])
hips=joint('Xmid',rootbone,[0,-17,957])
spine=joint(prefix+'Spine',hips,[0,-15,1053])
# Coupled look pivots. Their midpoint is at the throat. The separation adds
# vertical travel on pitch so the beard clears the collar in a diagonal look.
neck=joint(prefix+'Neck',spine,[0,0,1052])
head=joint(prefix+'Head',neck,[0,0,2048])
hair=joint('Nape',head,[0,54,1640])
rigid(slice(None),hips)
rigid(slice(0,3316),spine)
rigid(slice(2364),head)
ids=np.unique(T[tags=='Hair'])
fade(ids,hair,sat((1630-V[ids,2])/97)*sat((V[ids,1]-12)/70))
# Follow the column lines of the nape mesh, tucking the troughs
# between the five main locks and letting two smaller side locks turn in.
x,y,z=V[ids].T
u=abs(x)
depth=ease((y-28)/34)*ease((1750-z)/100)*ease((z-1538)/24)
wave=np.interp(u,[0,13,31,56,77,95],[5,-5,6,-5,7,0])
V[ids,1]+=depth*wave
V[ids,0]+=np.sign(x)*depth*wave*sat((u-35)/38)
V[ids,2]-=depth*wave*sat((1595-z)/44)
V[2396:2428,:2]*=.87
V[2418:2423,2]+=[1,2.5,3.8,1.2,0]
V[2428:2460,:2]*=.95
# Roll the inner rim down toward the trapezius. The cloth nearest the neck
# shares the first part of the look movement.
for start,mix in [(2492,1.),(2556,.68),(2524,.42),(2588,.17)]:
    ids=np.arange(start,start+32)
    a=np.arange(32)*pi/16
    rear=sat(-np.cos(a))
    side=np.sin(a)**2
    V[ids,2]-=mix*(4+17*rear+8*side)
    V[ids,1]-=mix*(6*rear+2*side)
    V[ids,0]-=mix*(8+2*rear)*np.sin(a)
    fade(ids,head,mix*(.015+.043*rear+.018*side))
for row,t in zip(section['neck'],[.885,.604,.125,0]):
    W[row,spine]=1-t
    W[row,head]=t
torso=np.arange(3148,3316)
fade(torso,hips,ease((1175-V[torso,2])/100))
# Shoulder cloth travels up, forward and outward by different amounts along the folded edge.
cloth=[];limbs=[];holes=[];chain=[];hands=[];sockets=[];legs=[];tails=[]
for end,sg in [('Front',-1),('Back',1)]:
    bone=joint('Mantle'+end,spine,[0,sg*120,1360])
    cloth.append(bone)
    ids=np.arange(2620,3100)
    fade(ids,bone,ease((118-abs(V[ids,0]))/100)*sat((V[ids,1]*sg-45)/65)*sat((1360-V[ids,2])/150))
for side,label in enumerate(['Left','Right']):
    sg=1-2*side
    ids=np.arange(2620,3100)
    ids=ids[V[ids,0]*sg>10]
    diff=L[ids]-V[ids]
    group=[]
    for j in range(3):
        bone=joint('Mantle'+label+'XYZ'[j],spine,[220*sg,0,1310])
        group.append(bone)
        amp=[90*sg,-202,420][j]
        w=np.maximum(0,diff[:,j]/amp)
        W[ids,spine]-=w
        W[ids,bone]=w
    cloth.append(group)
    ids=section['armholes'][side]
    # Cut the underarm higher, rounding the transition from chest to axilla.
    for j in range(3,10):
        i=3124+sg*j if sg>0 else 3148-j
        V[i,2]+=34+1.6*(j-6)**2
        V[i,0]+=sg*(6+1.54*(j-6)**2)
        V[i,1]-=.43*(j-6)**3
    for j in range(3,11):
        V[ids[j],2]+=max(0,30-1.6*(j-7)**2)
        V[ids[j],0]+=sg*max(0,14-1.3*(j-7)**2)
        if j>7:V[ids[j],1]+=6
        if j==10:V[ids[j],2]+=10
    hole=joint(label+'Clavicle',spine,V[ids].mean(0))
    rigid(ids,hole)
    for r,j in enumerate((12,14,16,None,None,None,None,None,None,None,None,6,8,10)):
        if j is not None:W[ids[r]]=W[section['cape'][-1][j*sg]]
    # Let the shoulder of the jerkin follow the deltoid at the front
    # edge of the armhole, tapering to zero under the arm.
    for j,w in [(3,.033),(4,.019),(5,.009)]:
        for i in [3100+(sg*j)%24,3124+(sg*j)%24]:
            W[i,spine]-=w
            W[i,group[2]]=w
    for r,w in zip(range(3,11),(.89,.71,.56,.47,.47,.53,.675,.837)):
        edge=ids[2 if r<=6 else 11]
        rigid([ids[r]],spine)
        W[ids[r]]=w*W[edge]+(1-w)*W[ids[r]]
    ids=ids[3:11]
    heads[hole]=V[ids].mean(0)
    M=(L[ids]-L[ids].mean(0)).T@(V[ids]-heads[hole])
    u,_,vt=np.linalg.svd(M)
    holes.append((hole,L[ids].mean(0),u@vt))
    start=4770+618*side
    for j,scale in enumerate([.90,.94,.98]):
        row=slice(start+12*j,start+12*(j+1))
        V[row]=A[15*side+j]+(V[row]-A[15*side+j])*scale
    sections=start+np.cumsum([0]+[12]*11+[16]*4)
    arm=[]
    p=hole
    for j in range(15):
        name='UpperArm' if j<4 else 'ForeArm'
        p=joint(label+name+str(j),p,A[j+15*side])
        rigid(slice(sections[j],sections[j+1]),p)
        arm.append(p)
    palm=joint(prefix+label+'Hand',p,A[30+side])
    hands.append(palm)
    limbs.append(arm+[palm])
    rigid(slice(sections[-1],start+618),palm)
    sockets.append(joint('Socket_Palm_'+label,palm,V[start+207:start+226].mean(0)))
    for f,digit in enumerate(['Thumb','Index','Middle','Ring','Pinky']):
        rows=rings[side*5+f]
        p=palm
        fingers=[]
        for j,(a,b) in enumerate([(0 if not f else 1,4),(4,6),(6,len(rows))]):
            p=joint(label+digit+str(j+1),p,V[rows[a]].mean(0))
            fingers.append(p)
            rigid(np.concatenate(rows[a:b]),p)
        chain.append(fingers)
    upper=joint(label+'Skirt',hips,[130*sg,0,970])
    hem=joint(label+'Hem',upper,[130*sg,0,805])
    thigh=joint(label+'Thigh',hips,[115*sg,0,746])
    shin=joint(label+'Knee',thigh,[149*sg,9,465])
    foot=joint(label+'Foot',shin,[174*sg,15,134])
    legs.append((upper,hem,thigh,shin,foot))
    ids=np.arange(3372,3545)
    x,y,z=V[ids].T
    f=sat((sg*x+145)/290)*sat((984-z)/151)
    g=sat((893-z)/147)
    W[ids,hips]-=f
    W[ids,upper]=f*(1-g)
    W[ids,hem]=f*g
    ids=np.arange(3545,3934) if not side else np.arange(3934,4323)
    z=V[ids,2]
    rigid(ids,hem)
    fade(ids,thigh,sat((728-z)/137))
    fade(ids,shin,sat((595-z)/137))
    fade(ids,foot,sat((461-z)/319))
    base=4629 if not side else 4488
    for j,(a,b) in enumerate([(base,base+25),(base+25,base+141)]):
        ids=np.arange(a,b)
        mid=V[ids].mean(0)
        p=joint(label+['Tassel','Pouch'][j],hips,[mid[0],mid[1],1016])
        q=joint(keys[p]+'End',p,[mid[0],mid[1],940])
        fade(ids,p,sat((1020-V[ids,2])/90))
        fade(ids,q,sat((944-V[ids,2])/90))
        tails.append((p,q))
staff=joint('Staff',hands[1],carry['pole'][:3,3]*1000,carry['pole'][:3,:3]@C)
club=joint('Socket_Staff_Head',staff,heads[staff]+[0,0,464],axes[staff])
tip=joint('StaffTip',staff,heads[staff]+[0,0,524],axes[staff])
for i in np.flatnonzero((W>1e-6).sum(1)>4):
    j=W[i].argsort()[-5]
    assert W[i,j]<.07
    W[i,W[i].argmax()]+=W[i,j]
    W[i,j]=0
print('Rig',len(keys),'joints, weights',W.min(),W.max(),np.count_nonzero(W>1e-6,axis=1).max())
if os.getenv('ASTRA3A'):
    import tailor
    tailor.fit(V,W,T,tags)
W=W[:,:len(keys)]
W[abs(W)<1e-6]=0
assert W.min()>=0 and np.allclose(W.sum(1),1)
assert np.count_nonzero(W,axis=1).max()<=4
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
heads=np.array(heads);axes=np.array(axes)
def skin(X,R):
    return sum((X[j]+mv(R[j],V-heads[j]))*w[:,None] for j,w in zip(idx.T,weights.T))
def stick(X,R):
    return X[staff]+wood@C@axes[staff].T@R[staff].T

# Separate the swing of the radius from pronation. A direct interpolation of the
# absolute rotations takes opposite arcs on adjacent sections of the bracer.
def frame(d):
    z=unit(d)
    y=unit(np.cross(z,[1,0,0]))
    return np.array([np.cross(y,z),y,z]).T
def prep(side):
    ids=np.r_[15*side:15*side+15,30+side]
    a,b=A[ids],B[ids]
    a[4],b[4]=carry['elbow'][side],lift['elbow'][side]
    F=frame(a[-1]-a[4])
    G=frame(b[-1]-b[4])
    bend=Rotation.from_matrix(G@F.T).as_rotvec()
    delta=D[ids].copy()
    delta[5:]=F@G.T@delta[5:]
    roll=Rotation.from_matrix(delta).as_rotvec()
    return a,b,bend,roll,(b-b[4])@G@F.T
paths=[prep(s) for s in range(2)]
def arms(X,R,side,h,reach,swing,abduct,aim,fall):
    j,target,q=holes[side]
    X[j]+=h*(target-X[j])
    R[j]=blend(I,q,h)
    group=cloth[2+side]
    X[group]+=np.diag([90*(1-side*2),-202,420])*h
    a,b,bend,roll,local=paths[side]
    ids=limbs[side]
    u=rot(bend*h)
    r=Rotation.from_rotvec(roll*h).as_matrix()
    r[5:]=u@r[5:]
    x=a+h*(b-a)
    if not side:x[0]+=[7*h,-6*h,-8*h]
    x[5:]=x[4]+((a[5:]-a[4])*(1-h)+local[5:]*h)@u.T
    pivot=np.array([(1-2*side)*214,0,1360])
    for k,i in enumerate(ids):
        w=min(1,(k+1)/4)
        g=turn(swing*w,abduct*w,fall*w)
        X[i]=pivot+g@(x[k]-pivot)+w*reach
        R[i]=g@r[k]
    if side:
        # Turn the staff forward from the brow and carry the rear end outboard.
        pivot=X[ids[4]].copy()
        for k,i in enumerate(ids):
            w=sat(k/5)
            q=turn(x=-23*aim*w,y=(8.16*aim-20*sin(aim*pi))*w,z=90*aim*w)
            X[i]+=sat(k-4)*(q-I)@(X[i]-pivot)
            if k==4:X[i]+=[-4*aim,0,9*aim]
            if k==3:X[i,1]+=7*aim
            R[i]=q@R[i]
    else:
        for f,joints in enumerate(chain[:5]):
            for k,i in enumerate(joints):
                R[i]=R[parent[i]]@turn(y=(1-h)*([0,0,0] if not f else [6,10,7])[k])
    for i in [sockets[side]]+sum(chain[side*5:side*5+5],[]):
        p=parent[i]
        X[i]=X[p]+R[p]@(heads[i]-heads[p])
        if side or i==sockets[side]:R[i]=R[p]
def attach(X,R):
    for i in (staff,club,tip):
        p=parent[i]
        X[i]=X[p]+R[p]@(heads[i]-heads[p])
        R[i]=R[p]
def step(phase,duty):
    t=phase%1
    if t<duty:return 2*t/duty-1,0.
    s=(t-duty)/(1-duty)
    return 1-2*ease(s),sin(pi*s)**2
def recovery(role,t):
    # Raise the club in the parasagittal plane. The grip can roll independently
    # about the shaft without dragging its tip back across the brow.
    first,ra=pose(role,59)
    last,rb=pose(role,0)
    u=(t-59)/14
    w=np.interp(14*u,np.arange(15),[0,.054,.119,.182,.248,.319,.398,.491,.588,.684,.771,.856,.93,.98,1])
    X=first+(last-first)*w
    R=blend(ra,rb,w)
    a=ra[staff,:,2]
    k,b=arc(a,rb[staff,:,2])
    up=rot(k*b)
    twist=Rotation.from_matrix(rb[staff]@ra[staff].T@up.T).as_rotvec()
    q=rot(k*b*w)@rot(a*twist[2]*w)@ra[staff]
    for s,ids in enumerate(limbs):
        hand=ids[15]
        if s:
            R[hand]=q
            E=ids[4]
            X[E]+=np.array([-12,26,-26])*sin(pi*w)
            direction=unit(np.array([-.387,-1.,0.]))
            def offset(x,r):
                return x[hand]-x[E]-255*(r[hand]@direction)
            X[hand]=X[E]+255*(q@direction)+(1-w)*offset(first,ra)+w*offset(last,rb)
            X[hand]+=np.array([10,-45,10])*sin(pi*w)
            X[hand,2]+=23*sin(pi*w)**2+239*w**4*sin(pi*w)
        else:
            X[hand]+=np.array([201,-188,0])*sin(pi*w)
            X[ids[4]]+=np.array([100,-51,0])*sin(pi*w)
        for i in [sockets[s]]+sum(chain[s*5:s*5+5],[]):
            p=parent[i]
            if s:R[i]=q
            else:R[i]=R[p]@blend(ra[p].T@ra[i],rb[p].T@rb[i],w)
            X[i]=X[p]+R[p]@(heads[i]-heads[p])
    attach(X,R)
    return X,R

def pose(role,t):
    if role in ('Attack','Cast') and t>59:return recovery(role,t)
    X=heads.copy()
    R=np.tile(I,(len(X),1,1))
    u=t/roles[role]
    a=2*pi*u
    gait=role in ('Walking','Jog','Running')
    running=role in ('Jog','Running')
    cast=role=='Cast'
    hit=role=='Hit'
    falling=role in ('Death','Dead')
    def beat(start,end):return ease((t-start)/(end-start))
    def pulse(a,b,c,d):return beat(a,b)-beat(c,d)
    bob=0.;lean=0.;yaw=0.;pitch=0.;roll=0.;turning=0.
    side=10.; sway=0.
    lift_t=aim=fall=shock=wind=duck=0.
    free=1.5;carry_angle=0.;plant=0.;drive=0.
    rise=0.;kneel=0.;bank=0.
    if role in ('Attack','Cast'):
        wind=pulse(0,10,10,26)
        lift_t=pulse(9,33 if cast else 35,59,73)
        aim=pulse(44 if cast else 41,58,59,67)
        duck=pulse(0,13,51,73)
        kneel=(72 if cast else 91)*duck
        lean=wind*6+aim*(4 if cast else 10)
        pitch=-lean*.63
        side-=21*duck
        drive=aim*(22 if cast else 43)
        rise=17*lift_t if cast else 0
    elif gait:
        span,duty,height={'Walking':(326,.50,91),'Jog':(327,.35,181),'Running':(300,.35,212)}[role]
        bob=(20 if running else 11)*cos(2*a+.44)-(14 if running else 13)
        side=sin(a)*19
        sway=sin(a-.8)
        turning=(5 if running else 3.3)*cos(a)
        yaw=-turning*.72
        lean=9 if running else 3
        pitch=-lean*.8
        free=(25 if running else 17)*cos(a-.19)
        speed,air=step(u,duty)
        plant=(span*speed if not running else -76*cos(a))
        carry_angle=(-5+2*cos(a) if running else np.degrees(np.arcsin(plant*.72/1165)))
        rise=(53 if running else 57*air)
    elif hit or falling:
        if role=='Dead':t=85.
        shock=pulse(0,9,13,39)
        lean=-13*shock
        roll=4*shock
        pitch=-10*shock
        yaw=7*shock
        free=1.5+17*shock
        side-=47*shock
        kneel=55*pulse(4,17,17,45)
        if hit:
            lean=-24*shock
            pitch=-16*shock
            free=1.5-49*shock
            rise=44*shock
        if falling:
            fall=.22*beat(8,31)+.78*beat(26,60)
            bank=beat(42,70)
            lift_t=.61*pulse(6,25,29,53)
            rise=105*pulse(5,25,29,49)
            lean+=18*pulse(25,46,46,62)-3*pulse(59,63,64,72)
            pitch+=10*pulse(24,49,49,65)-13*bank
            yaw-=22*bank
            free+=11*bank-31*pulse(9,24,30,57)
    else:
        breathe=sin(a)
        bob=2*breathe
        side+=4*breathe
        pitch=.65*sin(a)
        free+=1.3*sin(a)
        if role=='Fidget':
            turning=9*pulse(12,61,99,153)
            yaw=27*pulse(14,55,96,152)
            rise=68*pulse(68,102,108,124)+8*pulse(124,129,130,137)
            pitch=3*pulse(30,60,80,155)
            side-=44*pulse(10,74,96,167)
            free-=6*pulse(43,82,106,155)
    rootmove=np.array([side,0.,bob-kneel])
    for s,(upper,hem,thigh,shin,foot) in enumerate(legs):
        sg=1-2*s
        push=air=height_now=0.
        if gait:
            phase=(u+s*.5)%1
            speed,air=step(phase,duty)
            push=speed*span
            height_now=height*air
        if falling and s:
            air=pulse(0,12,13,22)
            height_now=88*air
            push=143*pulse(0,18,19,31)
        if hit and not s:
            air=pulse(3,14,16,30)
            push=115*pulse(3,19,23,43)
            height_now=64*air
        z=height_now-bob+kneel
        k=push*.47-air*(152 if running else 99)-kneel*.99
        ankle=np.array([sg*(-47+bank*(80 if s else 24))-side,push+bank*(103 if s else 78),z+bank*47*s])
        knee=np.array([sg*(-20+bank*20)-side*.58,k+bank*(68 if s else -29),z*.49+28*air])
        if falling:
            bend=pulse(12+4*s,34+3*s,47,63+4*s)
            flexion=(32+4*s)*bend+(10 if not s else 2)*bank
            shin_angle=(27+6*s)*bend+(8 if not s else 1)*bank
            thigh_turn=turn(x=-flexion)
            shin_turn=turn(x=shin_angle)
            knee_delta=(thigh_turn-I)@[0,0,-328]
            knee_delta[0]+=sg*(38*bend+(76 if not s else 0)*bank)
            knee+=knee_delta
            ankle+=knee_delta+(shin_turn-I)@[0,0,-338]
            R[thigh]=turn(x=-flexion*.58)
            R[shin]=turn(x=(shin_angle-flexion)*.45)
            k+=knee_delta[1]
        if falling:
            # Hips drop before the trunk. As the pelvis rolls, the boots
            # slide forward and the body settles into the skirt.
            slide=pulse(36,51,51,65)
            ankle[1]-=240*slide
            knee[1]-=136*slide
            X[hem,1]+=52*bank+36*slide
            X[upper,1]+=53*bank+31*slide
        X[upper]+=[0,k*.044,z*.03]
        X[hem]+=[0,k*.143,z*.09]
        X[thigh]+=knee*.54
        X[shin]+=knee
        X[foot]+=ankle
        R[foot]=turn(x=air*(27 if running else 13)+(shin_angle if falling else 0),z=bank*(22 if s else -24))
    for j,(p,q) in enumerate(tails):
        w=sin(a-.55*j) if gait else 0
        move=np.array([w*5,-abs(w)*7-(12 if gait else .20*kneel),abs(w)*2])
        if falling:move[1]-=27*bend
        X[p]+=move*.46
        X[q]+=move
    for j,bone in enumerate(cloth[:2]):
        X[bone]+=[sway*4,(-1+2*j)*(abs(sway)*3+duck*4+bank*3),3*sway]
    torso=turn(lean,roll,turning)
    pivot=X[spine].copy()
    for s in (0,1):
        reach=np.array([0.,-37*sin(pi*lift_t),rise*lift_t])
        if not s:
            reach[0]+=29*bank+(9 if running else 0)
            if falling:reach[0]+=36*pulse(2,12,17,28)
            reach+=np.array([63*aim+19*lift_t,30*aim+9*lift_t,-110*aim-60*lift_t*pulse(38,43,51,58)])
            arms(X,R,s,0 if falling else lift_t,reach,free*(1-lift_t),-6*(1-lift_t)-6*bank,0,31*bank)
        else:
            reach+=np.array([-43*aim,-drive,21*sin(aim*pi)])
            arms(X,R,s,lift_t,reach,0,0,aim,-42*bank)
    for i in range(neck,len(keys)):
        if any(i in leg for leg in legs) or any(i in pair for pair in tails):continue
        X[i]=pivot+torso@(X[i]-pivot)
        R[i]=torso@R[i]
    R[spine]=torso
    # The walking stick advances with the left step. Counter-rotate at the
    # elbow so a supporting shaft stays vertical while the trunk recoils.
    ids=limbs[1]
    if not falling or t<38:
        hold=(1-ease(lift_t*4))*(1-beat(10,38) if falling else 1)
        pole_rot=turn(x=carry_angle)
        offset=np.array([0.,plant*.28,rise-bob+.05])
        target=heads[staff]+offset-rootmove+[0,0,bob]
        if role=='Walking':
            target[2]-=(wood@C@axes[staff].T@pole_rot.T)[:,2].min()+1165
        delta=target-(X[ids[-1]]+pole_rot@(heads[staff]-heads[ids[-1]]))
        for k,i in enumerate(ids):
            w=min(1,(k+1)/(7 if shock else 4))
            X[i]+=w*delta*hold
            if k<5 and not shock:
                R[i]=turn(y=hold*delta[2]*[.16,.22,.21,.17,.08][k])@R[i]
        X[cloth[3][2],2]+=max(0,delta[2])*hold*2.35
        g=blend(I,pole_rot@torso.T,hold)
        pivot=X[ids[-1]].copy()
        for k,i in enumerate(ids):
            q=blend(I,g,sat((k-3)/3))
            R[i]=q@R[i]
            X[i]=pivot+q@(X[i]-pivot)
        for i in [sockets[1]]+sum(chain[5:],[]):
            p=parent[i]
            R[i]=R[p]
            X[i]=X[p]+R[p]@(heads[i]-heads[p])
    if role=='Cast':
        X[limbs[0][4],1]-=27*pulse(17,31,37,48)
    if role in ('Attack','Cast'):
        X[ids[4]]+=[-23*wind,-7*wind,-12*wind]
    if role=='Walking':X[ids[4]]+=[-14,4,8]
    if running:
        X[ids[4]]+=[-17,-20,-20]
    if bank:
        pivot=X[ids[4]].copy()
        for k,i in enumerate(ids[4:],4):
            q=turn(x=3.04*bank,z=-33*bank*sat((k-4)/3))
            X[i]=pivot+q@(X[i]-pivot)
            R[i]=q@R[i]
        pivot=X[ids[-1]].copy()
        for k,i in enumerate(ids):
            q=turn(z=-18*bank*sat((k-10)/4))
            X[i]=pivot+q@(X[i]-pivot)-[0,42.08*bank*sat((k+1)/4),0]
            R[i]=q@R[i]
        for i in [sockets[1]]+sum(chain[5:],[]):
            p=parent[i]
            R[i]=R[p]
            X[i]=X[p]+R[p]@(heads[i]-heads[p])
    R[neck]=torso@turn(x=pitch*.5,z=yaw*.5)
    X[head]=X[neck]+R[neck]@(heads[head]-heads[neck])
    R[head]=torso@turn(x=pitch,z=yaw)
    X[hair]=X[head]+R[head]@(heads[hair]-heads[head])
    R[hair]=R[head]@turn(x=-1.5*sway,y=2*sway+2*shock)
    for i in (neck,head,hair):
        X[i]+=torso@[0,21*bank,23*bank+8*shock]
    if bank:
        # Settle the mantle under his shoulder blades and let the head tip back.
        pivot=np.array([0,0,1310])
        for i in [spine,neck,head,hair,*cloth[:2],*cloth[2],*cloth[3],holes[0][0],holes[1][0]]:
            q=turn(x=-8*bank)
            X[i]=pivot+q@(X[i]-pivot)+[0,10*bank,0]
            R[i]=q@R[i]
    X+=rootmove
    attach(X,R)
    if falling:
        f=turn(x=-90*fall)
        X=(X-[0,0,920])@f.T+[0,538*fall,920-777*fall]
        R=f@R
    if falling:
        X[:,2]-=skin(X,R)[:,2].min()
    low=stick(X,R)[:,2].min()
    if low<.02:
        low-=.02
        for k,i in enumerate(ids):
            X[i,2]-=min(1,(k+1)/4)*low
        for i in [sockets[1]]+sum(chain[5:],[]):X[i,2]-=low
        attach(X,R)
    return X,R

f=[ringframes(V[start:start+196]) for start in [4770,5388]]
def sculpt(X,R):
    for s,ids in enumerate(limbs):
        prior=None
        for x,r in zip(X,R):
            h=hands[s]
            p,q=x[ids],r[ids]
            q[12:15]=r[h]
            p[12:15]=x[h]+(heads[ids[12:15]]-heads[h])@r[h].T
            sign=1-2*s
            # A common humeral axis leaves air between the ribs and the biceps.
            root=x[spine]+r[spine]@(np.array([sign*238,0,1331])-heads[spine])
            local=r[spine].T@(p[4]-root)
            h=sat((r[spine].T@(x[cloth[2+s][2]]-x[spine]))[2]/420-(1310-1053)/420)
            high=ease((local[2]+135)/125)
            if s:
                p[4]+=r[spine]@np.array([-40,-21,-28])*(1-h)
                p[4]+=r[spine]@np.array([-24,-53,-31])*ease((local[1]-7)/61)*(1-h)
            else:
                p[4]+=r[spine]@np.array([9+32*high,-8,-7-35*high])*(1-h)
            d=p[4]-root
            initial=np.array([sign*(34+45*h),-73*h,-71+86*h])
            p[0]=root+r[spine]@initial+.17*(d-r[spine]@initial)
            if s:p[0]+=r[spine]@np.array([0,19,3])*ease((local[1]-7)/61)*(1-h)
            k,b=arc(-sign*(q[0]@f[s][0])[:,2],unit(p[4]-p[0]))
            align=.45+.41*s*(1-h)*ease((140-np.linalg.norm(p[4]-p[0]))/43)
            q[0]=spin(k,b*align)@q[0]
            prior=flex(p,q,f[s],sign,prior,pi*s)
            x[ids],r[ids]=p,q

def save():
    data=dict(v=V/1000,names=keys,parent=parent,h=heads/1000,basis=axes,weights=W)
    approved=np.load(P/'work/motion.npz') if os.getenv('ASTRA3A') else None
    for k,count in roles.items():
        if approved is None:
            X,R=map(np.array,zip(*(pose(k,i) for i in range(count+1))))
            sculpt(X,R)
        else:
            assert np.array_equal(approved['h'],data['h'])
            X,R=approved[k+'X']*1000,approved[k+'R']
        data[k+'X']=X/1000
        data[k+'R']=R
        v=np.array([skin(x,r) for x,r in zip(X,R)],dtype='f')
        p=np.array([stick(x,r) for x,r in zip(X,R)],dtype='f')
        np.save(work/(k+'_skin.npy'),v)
        np.save(work/(k+'_stick.npy'),p)
        print(k,'floor',v[:,:,2].min(1).min(),v[:,:,2].min(1).max(),'pole',p[:,:,2].min(),flush=True)
    np.savez(work/'motion.npz',**data)
if __name__=='__main__':save()
