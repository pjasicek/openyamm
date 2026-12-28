"""Retarget world directions to the short stump and fitted shoulders. Plant on measured sole surfaces."""
from source import *
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicHermiteSpline
from math import cos,sin,pi
bind=dict(np.load(W/'bind.npz'))
body=dict(np.load(W/'body.npz'))
club=dict(np.load(W/'club.npz'))
names=list(bind['names'])
idx=names.index
X,Y,Z=np.eye(3)
def rot(axis,a):
    return Rotation.from_rotvec(axis*np.radians(a)).as_matrix()
def rx(a):return rot(X,a)
def ry(a):return rot(Y,a)
def rz(a):return rot(Z,a)
def lerp(a,b,f):return (1-f)*a+f*b
def ease(x,lo,hi):
    t=np.clip((x-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)
def between(a,b,u):
    return a@Rotation.from_rotvec(Rotation.from_matrix(a.T@b).as_rotvec()*u).as_matrix()
def align(d):
    # Minimal swing away from the straight limb.
    axis=np.cross(-Z,d)
    return rot(unit(axis),np.degrees(np.arctan2(np.linalg.norm(axis),-d[2])))
def angles(v):
    return np.degrees(np.arctan2(-v[1],-v[2]))
def rig_local():
    return np.stack([r.T@(x-bind['p'][i]) for x,i,r in zip(bind['p'],bind['parent'],bind['r'][bind['parent']])])
offset=rig_local()
def skin(p,r,g=body):
    m=r@bind['r'].transpose(0,2,1)
    t=p-(m@bind['p'][:,:,None])[:,:,0]
    return np.einsum('ij,ijk->ik',g['w'],(m[g['j']]@g['v'][:,None,:,None])[...,0]+t[g['j']])
def arm_matrix(a,b,yaw=0):
    return rz(yaw)@rx(-a)@ry(-b)
def leg(p,d,angle):
    length=np.linalg.norm(d)
    v=unit(d); pole=rz(angle)@-Y
    f=unit(pole-v*(v@pole))
    k=(.410**2-.429**2+length**2)/(2*length)
    return p+v*k+f*np.sqrt(max(0,.410**2-k**2))
def curve(x,keys):
    a=np.array(keys)
    return PchipInterpolator(a[:,0],a[:,1:])(x)
def travel(t,side,role,stride,sourceleg):
    walk=role=='walk'
    # Centre stance on each leg. The weak side has the shorter clearance and the later swing.
    duty=.50 if walk else (.25 if role=='run' else .205)
    phase=(t-(.5 if side=='L' else 0)+duty/2)%1
    x=.127 if walk else .112
    offset=.0 if walk else (.022 if side=='R' else -.018)
    if phase<duty:return (phase-duty/2)*stride+offset,0.,0.,x
    u=(phase-duty)/(1-duty)
    lift=(.092 if side=='L' else .051) if walk else (.32 if role=='run' else .41)
    h=stride*duty/2
    q=0 if walk else .05
    k=.57 if walk and side=='R' else .47
    # Toe off and knee drive from the donor, with a clamped tangent at each plant.
    y=CubicHermiteSpline([0,.20,k,.84,1],[h,h+.052+q,.06+q,-h-.034,-h],
        [stride*(1-duty),0,-(h+.08)*4.5,0,stride*(1-duty)])(u)
    dz,tilt=curve(u,[(0,0,0),(.18,.48,18 if walk else 42),(.37,1,22 if walk else 65),
        (.62,.75,9 if walk else 29),(.845,.43,-10),(1,0,0)])
    blend=np.sin(np.pi*u)**2
    y+=blend*.24*(sourceleg[1]-y)
    dz=lift*dz*(1-.18*blend)+blend*.18*np.clip(sourceleg[2]-.1,0,lift)
    if not walk and side=='R':
        dz*=.58
        tilt*=.61
        y-=.055*blend
    return y+offset,dz,tilt,x+blend*.012
def shoulder(chest,upper,e):
    # Scapular upward rotation begins after the first 30 degrees.
    d=chest.T@-upper[:,2]
    lift=max(0,np.degrees(np.arccos(np.clip(-d[2],-1,1)))-30)
    clav=chest@rz(e*d[1]*min(lift*.24,15))@ry(-e*lift*.31)
    return clav

def cap_pose(chest,clav,upper,e):
    # Transport the muscle along the shortest swing from its A pose.
    rest=ry(-e*29)
    axis=unit(np.cross(rest[:,2],chest.T@upper[:,2]))
    angle=np.degrees(np.arccos(np.clip(rest[:,2]@chest.T@upper[:,2],-1,1)))
    swing=chest@rot(axis,angle)
    return between(clav,swing,.29),between(swing,upper@rest.T,.23)

def solve(role,N,stride=0,rate=1):
    u=np.linspace(0,1,rate*N+1)
    tag={'idle':'M','cut':'Z','walk':'Z','fall':'Z','run':'M','sprint':'M','hit':'Z','cough':'L'}[role]
    phase=u
    if role=='cut':phase=curve(np.arange(N+1),[(0,0),(9,.18),(14,.27),(18,.329),(23,.445),(32,.66),(N,1)])[:,0]
    if role=='fall':phase=curve(u,[(0,0),(.46,.51),(.77,.89),(1,1)])[:,0]
    if role in ('run','sprint'):phase=(u+.25)%1
    data=sample(tag,'run' if role=='sprint' else role,phase)
    if role=='cut':over=sample('M','cut',curve(np.arange(N+1),[(0,0),(12,.19),(18,.345),(23,.45),(N,1)])[:,0])
    loop=role in ('walk','run','sprint','idle')
    def signal(a,sigma=1.1):
        if loop:
            x=gaussian_filter1d(a[:-1],sigma*rate,axis=0,mode='wrap')
            return np.concatenate([x,x[:1]])
        return gaussian_filter1d(a,sigma,axis=0)
    def turn(q):return np.degrees(np.unwrap(np.arctan2(q[:,1],q[:,0])))
    yaw=signal(turn(data['L_UpperArm']-data['R_UpperArm']))
    hip=signal(turn(data['L_Thigh']-data['R_Thigh']))
    trunk=signal(data['Neck']-data['Pelvis'])
    nod=signal(np.degrees(np.arctan2(-trunk[:,1],trunk[:,2])))
    shift=signal(data['Pelvis']-data['Pelvis'][0])
    breath=signal(data['Head']-data['Neck'])
    arms={}
    for s in 'LR':
        for name,a,b in [('up','UpperArm','Forearm'),('low','Forearm','Hand')]:
            dr=unit(data[s+'_'+b]-data[s+'_'+a])
            if role=='cut' and s=='L':
                dr=unit(.55*dr+.45*unit(over[s+'_'+b]-over[s+'_'+a]))
            arms[s+name]=unit(signal(dr,.95))
    out=[]
    for i,t in enumerate(u):
        # trunk pitch is positive forward. Yaw turns an extended left arm toward the victim when negative.
        wr=2*np.pi*t
        home=np.array([0.,.061,.898])
        center=home.copy()
        ph,cy,lean,roll,head,turnhead=0.,0.,9.,0.,2.,0.
        idle={'L':np.array([14,19,25,23,0,-25.]),'R':np.array([5,-21,38,-24,0.,0.])}
        ctrl={k:v.copy() for k,v in idle.items()}
        blend=1 if loop else ease(t,0,.2)*ease(t,1,.77)
        opening=0
        if role=='idle':
            center+=shift[i]*[.55,.3,.45]
            lean+=nod[i]-nod[0];cy+=yaw[i]-yaw[0]
            head+=np.degrees(breath[i,1]-breath[0,1])*4
            roll+=np.degrees(trunk[i,0]-trunk[0,0])*.65
        if role=='cut':
            # Spread the donor's acceleration out by joint, then let the club carry on through.
            center+=curve(i,[(0,0,0,0),(11,.049,.051,-.041),(17,-.052,-.140,-.163),
                (21,-.079,-.192,-.209),(27,-.046,-.144,-.142),(38,.009,-.018,-.045),(N,0,0,0)])
            center+=shift[i]*[.09,.075,.08]*blend
            ph=curve(i,[(0,0),(10,13),(13,8),(17,-19),(21,-24),(30,-12),(N,0)])[0]+.16*hip[i]*blend
            cy,lean,roll,head=curve(i,[(0,0,9,0,2),(10,26,-4,-4,-1),(13,20,1,-7,4),
                (17,-27,33,-7,15),(20,-47,43,-4,20),(25,-48,35,-2,21),(33,-23,14,0,12),(N,0,9,0,2)])
            cy+=.16*(yaw[i]-cy)*blend;lean+=.2*(nod[i]-lean)*blend;turnhead=cy*.35
            ctrl['L']=curve(i,[(0,*idle['L']),(5,5,45,31,42,6,-6),(10,82,60,112,38,9,-3),
                (13,135,33,158,17,4,-4),(15,128,26,150,12,0,-6),
                (16,123,22,128,6,-2,-12),(17,87,23,111,1,-6,-19),(18,52,24,55,0,-9,-26),
                (20,34,21,34,-5,-19,-22),(23,33,19,32,-18,-26,-19),
                (27,34,19,35,-24,-19,-18),(34,22,22,28,2,-14,-10),(42,3,21,19,16,0,-15),(N,*idle['L'])])
            ctrl['R']=curve(i,[(0,*idle['R']),(11,32,-28,62,-24,0,0),(19,-49,-39,-17,-37,0,0),
                (25,-40,-29,-6,-25,0,0),(N,*idle['R'])])
        if role in ('walk','run','sprint'):
            slow=role=='walk'
            center[1]=0
            center[0]=shift[i,0]*(.4 if slow else .22)
            center[2]=(.837+.034*cos(2*wr)+.08*shift[i,2] if slow else (.803 if role=='run' else .775)-.024*cos(2*wr))
            ph=hip[i]*.39;cy=yaw[i]*(.48 if slow else .115)
            lean=(4+26*sin(wr+.23)+.23*(nod[i]-nod.mean())) if slow else 32+2.7*sin(wr+.6)+.28*(nod[i]-nod.mean())
            head=(lean+7.5*sin(wr+.14)) if slow else 17+7*sin(wr-.52)
            roll=(2.6 if slow else 1.)*cos(wr);turnhead=cy*.28
            wave=cos(wr-.64) if slow else cos(wr)
            ctrl['L']=np.array([3-44*wave,26,25-45*wave,21,0,-11]) if slow else np.array([4+43*wave,18,39+33*wave,20,0,-13])
            ctrl['R']=np.array([2+24*wave,-20,32+23*wave,-21,0,0]) if slow else np.array([-8-30*wave,-32+9*sin(wr),25-28*wave,-29,0,0])
        if role=='hit':
            thrust=curve(t,[(0,0),(.16,.18),(.37,1),(.48,.92),(.72,.02),(.81,-.02),(1,0)])[0]
            center+=shift[i]*[.27,.20,.25]*blend+[.021*thrust,-.081*thrust,-.082*thrust]
            lean-=74*thrust;head-=92*thrust;roll=-6*thrust;cy=yaw[i]*blend*.38;ph=cy*.5
            for s,e in [('L',1),('R',-1)]:
                ctrl[s]=lerp(idle[s],np.array([-25,67*e,10,78*e,0,-11]),thrust)
        if role=='cough':
            thrust=curve(t,[(0,0),(.19,-.24),(.35,.9),(.45,.5),(.54,1),(.74,.32),(1,0)])[0]
            center+=shift[i]*[.35,.15,.4]*blend+[0,.062*thrust,-.035*thrust]
            lean+=nod[i]*.11*blend+34*thrust
            # The two head peaks follow the chest by two frames, even at full look-down.
            head=curve(i,[(0,2),(15,-7),(25,40.5),(32,24),(38,43),(52,14),(66,2)])[0]
            cy=yaw[i]*blend*.42
            for s,e in [('L',1),('R',-1)]:
                ctrl[s]+=np.array([-35,10*e,-35,12*e,0,0])*thrust
                ctrl[s][-1]+=5*max(0,thrust)
        if role=='fall':
            blend=ease(i,0,10)
            center+=curve(t,[(0,0,0,0),(.13,0,-.013,-.04),(.29,.012,.09,-.17),(.40,.02,.245,-.54),
                (.49,.018,.32,-.779),(.62,.011,.35,-.779),(.80,.006,.36,-.779),(1,.006,.36,-.779)])
            center+=shift[i]*[.2,.11,0]*np.sin(t*pi)
            lean=curve(t,[(0,9),(.17,-22),(.32,-60),(.43,-87),(.51,-93),(.57,-85),(.71,-92.1),(1,-92.1)])[0]
            lean+=.075*(np.clip(nod[i],-90,0)-lean)*blend*ease(t,.57,.27)
            ph=.29*hip[i]*blend*(1-t);cy=.18*yaw[i]*blend*ease(t,.55,.3)
            head=lean+curve(t,[(0,-1),(.19,-15),(.41,16),(.51,7),(.62,17),(.84,3),(1,3)])[0]
            opening=ease(i,8,12)
            for s,e in [('L',1),('R',-1)]:
                ctrl[s]=curve(t,[(0,*idle[s]),(.18,8,e*29,37,e*44,0,-8),
                    (.29,41,e*58,70,e*51,0,-8),(.42,50,e*78,54,e*73,0,-4),
                    (.55,77,e*65,86,e*62,0,0),(.69,66,e*64,85,e*58,0,0),
                    (.86,65,e*64,85,e*58,0,0),(1,65,e*64,85,e*58,0,0)])
                if e<0:
                    ctrl[s]+=ease(t,.35,.74)*np.array([-19,15,51,46,0,0])
        r=np.tile(np.eye(3),(len(names),1,1))
        p=np.zeros((len(names),3))
        p[0]=center
        r[0]=rz(ph)@rx(.28*lean if role!='fall' else lean*lerp(.28,.99,ease(t,0,.49)))
        chest=rz(cy)@ry(roll)@rx(lean)
        for k,f in [('Spine',.44),('Spine1',.79),('Spine2',1.)]:
            r[idx(k)]=between(r[0],chest,f)
        if role=='fall':
            settle=ease(t,.43,.51)
            for k,ang in [('Pelvis',19),('Spine',7),('Spine1',-4),('Spine2',-7.2)]:
                r[idx(k)]=r[idx(k)]@rx(ang*settle)
            chest=r[idx('Spine2')]
            head-=9*settle
        r[idx('Head')]=rz(turnhead)@ry(roll*.7)@rx(head)
        if role=='fall':
            r[idx('Head')]=r[idx('Head')]@rz(-48*ease(t,.41,.76))
        r[idx('Neck')]=between(chest,r[idx('Head')],.52)
        feet={}
        for s,e in [('L',1),('R',-1)]:
            k=s+'_'; a,b,fa,fb,turnhand,cock=ctrl[s]
            lift=max(0,(b*e-24)*.22)
            # Keep the near shoulder depressed as the head is thrown back.
            if role=='hit' and s=='L':lift-=19*thrust
            r[idx(k+'Clavicle')]=chest@ry(-e*lift)
            for seg,key,flex,abd in [('UpperArm','up',a,b),('Forearm','low',fa,fb)]:
                ra=arm_matrix(flex,abd,turnhand)
                weight={'idle':.27,'cut':.18,'walk':.21,'run':.32,'sprint':.32,'cough':.27,'hit':.17,'fall':.21}[role]
                v=arms[s+key][i]
                if loop and role=='idle':v=unit(-ra[:,2]+v-arms[s+key][0])
                if role=='fall':weight*=ease(t,.51,.28)
                if role=='cut' and s=='L':weight*=1-.86*ease(i,12,16)
                d=unit(lerp(-ra[:,2],v,weight*blend))
                r[idx(k+seg)]=ra@align(ra.T@d)
            if role=='cut' and s=='L':
                # Let the shoulder drop with the chop and clear the jaw on the follow-through.
                top=shoulder(chest,r[idx(k+'UpperArm')],e)
                r[idx(k+'Clavicle')]=between(top,chest@ry(4),ease(i,16,19)*ease(i,34,25))
            f=r[idx(k+'Forearm')]
            r[idx(k+'ForearmTwist')]=f
            r[idx(k+'Hand')]=f@rx(-cock)
            if role=='cut' and s=='L' and 13<=i<=23:
                pivot=center.copy()
                for key in ['Spine','Spine1','Spine2','L_Clavicle','L_UpperArm']:
                    j=idx(key);pivot+=r[bind['parent'][j]]@offset[j]
                end=club['v'][club['v'][:,1].argmin()]
                d=r[idx(k+'UpperArm')]@offset[idx(k+'Forearm')]+f@(offset[idx(k+'ForearmTwist')]+offset[idx(k+'Hand')])
                d+=r[idx(k+'Hand')]@(offset[idx('Sword')]+end)
                aim=curve(i,[(13,.39),(14,.33),(15,.192),(16,.066),(17,.024),(18,-.009),
                             (19,-.047),(20,-.074),(21,-.118),(23,-.216)])[0]
                yawCorrection=np.arctan2(-d[1],d[0])-np.arccos(np.clip((aim-pivot[0])/np.linalg.norm(d[:2]),-1,1))
                adjust=rz(np.degrees(yawCorrection)*ease(i,14,16)*ease(i,23,20))
                for seg in ['UpperArm','Forearm','ForearmTwist','Hand']:
                    r[idx(k+seg)]=adjust@r[idx(k+seg)]
            if stride:
                y,h,tilt,x=travel(t,s,role,stride,data[k+'Foot'][i]-data['Pelvis'][i]+.91*Z)
                angle=e*5
            else:
                y,h,tilt,x=e*.008,0,0,.196
                angle=e*9
                if role=='cut':
                    y+=-.225*ease(i,8,15)*ease(i,38,30) if e<0 else 0
                    h=.056*(ease(i,8,11)*ease(i,15,11)+ease(i,30,34)*ease(i,38,34)) if e<0 else 0
                if role=='fall':
                    mix=ease(t,.24 if e>0 else .34,.49 if e>0 else .58)
                    y=lerp(y,center[1]-(.64 if e>0 else .827),mix)
                    x+=mix*(.024 if e>0 else .053)
                    tilt=mix*(-79 if e>0 else -88)
                    h=curve(t,[(0,0),(.27 if e>0 else .38,0),(.44 if e>0 else .585,.23 if e>0 else .41),(.71,.03 if e>0 else 0),
                       (.78,0 if e>0 else .04),(.89,0),(1,0)])[0]
            foot=rz(angle)@rx(tilt)
            r[idx(k+'Toe0')]=r[idx(k+'Foot')]=foot
            sole=body['v'][np.isin(body['part'],[s+' heel',s+' foot',s+' toes'])]-bind['p'][idx(k+'Foot')]
            target=np.array([x*e,y,h-(sole@foot.T)[:,2].min()])
            feet[s]=(target,angle)
            hippt=r[0]@offset[idx(k+'Thigh')]
            reach=np.sqrt(max(.01,.838**2-np.linalg.norm((target-hippt-p[0])[:2])**2))
            p[0,2]=min(p[0,2],target[2]+reach-hippt[2])
        for s in 'LR':
            k=s+'_';target,angle=feet[s]
            thigh=p[0]+r[0]@offset[idx(k+'Thigh')]
            knee=leg(thigh,target-thigh,angle)
            if role=='fall':
                d=unit(target-thigh); pole=unit(lerp(rz(angle)@-Y,Z,ease(t,.24,.46)))
                f=unit(pole-d*(d@pole))
                l=np.linalg.norm(target-thigh);q=(.410**2-.429**2+l*l)/(2*l)
                knee=thigh+d*q+f*sqrtpos(.410**2-q*q)
            for seg,vec in [('Thigh',knee-thigh),('Calf',target-knee)]:
                r[idx(k+seg)]=rz(angle)@align(rz(-angle)@unit(vec))
        hand=r[idx('L_Hand')]
        r[idx('Sword')]=hand
        for j,k in enumerate(names):
            if k.startswith('L_Finger'):
                r[j]=hand@(ry(-opening*[32,97,162][len(k)-9]) if k[8]!='0' else ry(opening*(38+9*(len(k)-9))))
            if k.startswith('Cord'):
                chain=int(k[-1]);sign=int(k[4:-2])
                fall=ease(t,.27,.63) if role=='fall' else 0
                flutter=(5+chain*4)*np.sin(2*wr-.28*chain)*blend*(1-fall)
                bend=fall*(11-6*chain)-np.clip(.28*lean,-12,16)*(1-fall)
                r[j]=r[0]@rx(bend+flutter)@ry(-sign*(fall*(31+15*chain)+.66*flutter))
            if j:p[j]=p[bind['parent'][j]]+r[bind['parent'][j]]@offset[j]
        if role=='fall':
            for j,k in enumerate(names):
                if k.startswith('L_Finger'):
                    p[j]+=hand@np.array([.006 if k[8]!='0' else -.008,0,-.019 if k[8]!='0' else .008])*opening
            v=skin(p,r)
            if i>=27:
                # The last bounce ends with each arm independently resting on the ground.
                ground=v[np.isin(body['part'],['Torso','Band','Seat','R heel','L heel','L foot','R foot']),2].min()
                for s,e in [('L',1),('R',-1)]:
                    chain=[j for j,k in enumerate(names) if (k.startswith(s+'_') and
                           k[2:].startswith(('UpperArm','Forearm','Hand','Finger'))) or (s=='L' and k=='Sword')]
                    surface=np.isin(body['part'],['Palm','Thumb','Digit1','Digit2','Digit3','Digit4','L arm']
                                    if s=='L' else ['Stump','Stump splinters','R arm'])
                    pivot=p[idx(s+'_UpperArm')]
                    q=v[surface]-pivot
                    delta=0.
                    for _ in range(4):
                        test=q@ry(e*delta).T
                        x,_,z=test[test[:,2].argmin()]
                        delta+=np.degrees((z+pivot[2]-ground-.0002)/max(.18,x*e))
                    fix=ry(e*delta*ease(i,27,34))
                    r[chain]=fix@r[chain];p[chain]=(p[chain]-pivot)@fix.T+pivot
            p[:,2]-=skin(p,r)[:,2].min()
        out.append((p,r))
    pp,rr=map(np.stack,zip(*out))
    if role=='cut':
        j=idx('L_UpperArm')
        R=rr[:,j]
        delta=Rotation.from_matrix(R[1:]@R[:-1].transpose(0,2,1)).as_rotvec()
        spin=np.r_[0,np.cumsum(np.einsum('ij,ij->i',delta,R[:-1,:,2]))]
        correction=(gaussian_filter1d(spin,3.8)-spin)*ease(np.arange(N+1),0,6)*ease(np.arange(N+1),23,15)
        rr[:,j]=R@Rotation.from_rotvec(correction[:,None]*Z).as_matrix()
    for s,e in [('L',1),('R',-1)]:
        for i in range(len(pp)):
            cap,deltoid=idx(s+'_Cap'),idx(s+'_Deltoid')
            pp[i,cap]=pp[i,deltoid]=pp[i,idx(s+'_UpperArm')]
            rr[i,cap],rr[i,deltoid]=cap_pose(rr[i,idx('Spine2')],rr[i,idx(s+'_Clavicle')],rr[i,idx(s+'_UpperArm')],e)
    if role=='fall':
        release(pp,rr)
        settle_leg(pp,rr)
    if loop:pp[-1],rr[-1]=pp[0],rr[0]
    return pp,rr
def sqrtpos(x):return np.sqrt(max(0,x))
def settle_leg(p,r):
    # Roll about the line of support from heel to hip. Let the knee fall after the back lands.
    leg=[idx('L_'+k) for k in ('Thigh','Calf','Foot','Toe0')]
    hip,knee,ankle,toe=leg
    for i in range(30,len(p)):
        angle=curve(i,[(29,0),(32,5),(36,39),(40,94.55),(41,93.7),(43,94.5),(44,94.5)])[0]
        roll=rot(unit(p[i,hip]-p[i,ankle]),angle)
        r[i,leg]=roll@r[i,leg]
        # Relieve torsion at the crotch. The cloth turns less than the knee plane.
        r[i,hip]=r[i,hip]@rz(-.78*angle)
        r[i,knee]=r[i,knee]@rz(-.29*angle)
        # The ankle gives a little at contact so the outer toes settle beside the trouser cuff.
        r[i,[ankle,toe]]=ry(2.1*ease(i,37,40))@r[i,[ankle,toe]]
        for j in (knee,ankle,toe):
            parent=bind['parent'][j]
            p[i,j]=p[i,parent]+r[i,parent]@offset[j]

def release(p,r):
    j=idx('Sword');start=12
    position=p[start,j].copy(); orient=r[start,j].copy()
    speed=np.array([.34,-1.21,.99])
    # Free flight about the mass centre, then a short bounce on the elbow.
    cm=np.array([0,-.072,-.002])
    origin=position+orient@cm
    hit=None
    for i in range(start+1,len(p)):
        t=(i-start)/30
        if hit is None:
            R=rz(-130*t)@rx(-295*t)@orient
            q=origin+speed*t-4.905*t*t*Z-R@cm
            low=(club['v']@R.T+q)[:,2].min()
            if low<0:
                hit=i;land=R;contact=q-Z*low
        if hit is not None:
            t=(i-hit)/30
            u=ease(t,0,.29)
            R=between(land,rz(-103)@rx(180),u)
            q=contact+np.array([.082,.041,0])*u
            q[2]=(.0008 if 0<t<.29 else 0)-(club['v']@R.T)[:,2].min()+max(0,t*(.82-4.905*t))
        p[i,j],r[i,j]=q,R
    assert hit is not None
    print('flight',start,hit,position,contact)
def clips():
    out={}
    for key,role,n,stride in [('Standing','idle',72,0),('Walk2','walk',36,1.6091),('Jog','run',24,2.2022),
        ('Sprint','sprint',18,3.5625),('Attack','cut',51,0),('Hit','hit',24,0),('Fidget','cough',66,0),('Death','fall',44,0)]:
        out[key]=solve(role,n,stride,4 if stride else 1)
    for key in ['Attack','Fidget','Hit','Death']:
        for moving,standing in zip(out[key],out['Standing']):
            moving[0]=standing[0]
            if key!='Death':moving[-1]=standing[0]
    out['Dead']=tuple(np.repeat(v[-1:],31,axis=0) for v in out['Death'])
    out['Walking']=out['Walk2'];out['Running']=out['Jog']
    return out
