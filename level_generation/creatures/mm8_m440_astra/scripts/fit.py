"""Retarget the donor trajectories. Metres, +Z forward. Keep rigid pieces on single joints."""
import numpy as np,json
from pathlib import Path
from scipy.interpolate import PchipInterpolator as Curve, CubicHermiteSpline
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d
from audition import P,unit
A=np.array
X,Y,Z=np.eye(3)
rig=json.loads((P/'work/rig.json').read_text())
rest={k:A(v) for k,(p,v) in rig.items()}
parent={k:p for k,(p,v) in rig.items()}
J=list(rest)
src=dict(np.load(P/'work/motion.npz'))
body=dict(np.load(P/'work/M440.npz'))
club=dict(np.load(P/'work/Club.npz'))['v']
parts=body['parts']
soles={s:np.isin(parts,['Foot'+s,'Toes'+s,'Nails'+s]) for s in 'RL'}
def rot(axis,angle):return Rot.from_rotvec(axis*np.radians(angle)).as_matrix()
def rx(a):return rot(X,a)
def ry(a):return rot(Y,a)
def rz(a):return rot(Z,a)
def angle(v):return np.degrees(np.arctan2(v[...,2],-v[...,1]))
def ground(p,r,bind):
    # Evaluate height in the exported arm spread. Blended shoulder rotations do not cancel.
    j,w=body['j'],body['w']
    restpos=A(list(rest.values()))
    spread=bind[:,:3,:3]
    point=(spread[j]@(body['v'][:,None,:]-restpos[j])[:,:,:,None])[...,0]+bind[j,:3,3]
    point=np.sum(point*w[:,:,None],axis=1)
    local=np.einsum('ijk,ijkl->ijl',point[:,None,:]-bind[j,:3,3],spread[j])
    for i in range(len(p)):
        y=np.sum(w*((local*r[i,j,1]).sum(2)+p[i,j,1]),axis=1)
        c=club@r[i,J.index('Club'),1]+p[i,J.index('Club'),1]
        p[i,:,1]-=min(y.min(),c.min())

def forward(R,h):
    p={}
    for k in J:
        b=parent[k]
        if b is None:p[k]=h
        else:
            p[k]=p[b]+R[b]@(rest[k]-rest[b])
            if k not in R:R[k]=R[b]
    return p
def track(key,x):
    q=src[key]
    return Curve(np.linspace(0,1,len(q)),q)(x)
def yaw(v):return np.degrees(np.arctan2(-v[...,2],v[...,0]))
def lean(q):
    v=q[...,1,:]-q[...,0,:]
    return np.degrees(np.arctan2(v[...,2],v[...,1]))
def chain(top,target,hint):
    a,b=.377,.347
    d=target-top
    length=np.linalg.norm(d)
    f=unit(d);h=unit(hint-f*(hint@f))
    x=(a*a+length*length-b*b)/(2*length)
    knee=top+f*x+h*np.sqrt(max(0,a*a-x*x))
    axis=unit(np.cross(h,f))
    def frame(v):
        y=-unit(v)
        return np.stack((axis,y,np.cross(axis,y)),1)
    return frame(knee-top),frame(target-knee)
def swing(a,s):
    return rx(-a)@rz(s)
def wrist(f,d):
    # The club goes through the thumb side. Drop axial displacement from the forearm.
    x=unit(np.cross(-f,d))
    return np.stack([x,np.cross(d,x),d],1)
def gaitfoot(u,s,stride,run):
    # Use the donor's trailing ankle lift and knee drive around an exact translating stance.
    period=.564 if not run else (.232 if stride>3 else .283)
    t=(u+(.5 if s>0 else 0))%1
    reach=stride*period/2
    z=reach-stride*t
    y=pitch=0
    if t>period:
        f=(t-period)/(1-period)
        q=src['ORunning' if run else 'OWalking']
        start=.0 if run else .71
        cycle=.8 if run else .59
        source=np.interp((start+cycle*f)%1,np.arange(121)/120,q[:,8,1])
        a=.15 if run else .18
        # Clamped cubic extension at both ends preserves the speed through the heel plant.
        v=stride*(1-period)
        z=CubicHermiteSpline([0,a,.59,.9,1],[-reach,-reach-.066,.066,reach+.053,reach],
                             [-v,0,1.52,0,-v])(f)
        ramp=min(1,f*5,(1-f)*6)
        y=max(0,source-(.122 if run else .112))*(1.15 if run else 1.24)*ramp
        pitch=Curve([0,.18,.38,.66,.85,1],[0,40,58,8,-11,0] if run else [0,32,51,9,-12,0])(f)
        y=max(y,.228*np.sin(np.radians(abs(pitch)))+.014*ramp)
    return A([s*(.158 if run else .178),.116+y,z]),float(pitch),10*s
def frames(role,t,duration):
    u=t/duration
    N=len(t)
    def curve(*rows):
        pts=A(rows)
        return Curve(pts[:,0],pts[:,1:])(u).T
    def wave(a,b,c,d):
        return curve((0,0),(a,0),(b,1),(c,1),(d,0),(1,0))[0]
    def const(x):return np.full(N,x,float)
    rolekey={'Hit':'B','Fidget':'T','Death':'T'}.get(role,'O')
    run=role in ['Jog','Running','Sprint']
    gait=run or role=='Walking'
    q=track(rolekey+('Running' if run else role),u)
    hipx,hipy,hipz,pyaw,ppitch,cyaw,cpitch,roll,neck,head,turn,grunt=map(const,
        [0,.728,0,-4,0,-7,0,-4,0,0,5,0])
    # upper elevation, abduction, forearm elevation, abduction, club pitch, yaw
    R0=[-13,17,60,8,23,42]
    L0=[-20,14,21,21]
    right=np.tile(A(R0,float)[:,None],N)
    left=np.tile(A(L0,float)[:,None],N)
    foot={}
    for s in (-1,1):
        foot[s]=np.tile(A([s*.187,.116,s*.104,0,s*21])[:,None],N)
    if gait:
        stride={'Walking':1.654336,'Running':2.37,'Jog':2.7509,'Sprint':3.5983}[role]
        for s in foot:
            foot[s]=A([[*p,b,c] for p,b,c in [gaitfoot(f,s,stride,run) for f in u]]).T
        q=track('ORunning' if run else 'OWalking',(u+(.73 if run else .27))%1)
        q[-1]=q[0]
        def smooth(x):return np.r_[gaussian_filter1d(x[:-1],1.3,mode='wrap'),gaussian_filter1d(x[:-1],1.3,mode='wrap')[0]]
        ph=2*np.pi*u
        # Heel strike at zero. The low point is after contact, during double support.
        hipx=-(.018 if run else .038)*np.sin(ph+.12)
        hipy=(.697 if run else .666)-(.029 if run else .024)*np.cos(2*ph-(1.4 if run else .48))
        hipy+=.09*(smooth(q[:,0,1])-q[:,0,1].mean())
        cyaw=smooth(yaw(q[:,9]-q[:,3]))*(.26 if run else .39)
        pyaw=-cyaw*.62
        cpitch=(11 if run else 3)+(smooth(lean(q))-lean(q).mean())*.32+2.1*np.cos(2*ph-1.6)
        roll=(2.5 if run else 4.5)*np.sin(ph+.26)
        head=(cpitch-cpitch.mean())*.71
        turn=cyaw*.24
        z=smooth(angle(q[:,4]-q[:,3]))
        d=(z-z.min())/np.ptp(z)
        carry=np.cos(ph-3.59)
        if run:
            right=A([-28+19*d,28+4*d,55+13*d,2-6*d,26+7*carry,32+4*carry])
        else:
            right=A([-24+36*d,25+5*d,49+42*d,3-5*d,38+31*carry,21-13*carry])
        left=A([smooth(angle(q[:,10]-q[:,9]))*(.90 if run else .62),25+6*d,
                smooth(angle(q[:,11]-q[:,10]))*.68+30,14-7*d])
    elif role=='Standing':
        a=q[:,1,1]-q[0,1,1]
        cpitch+=.64*(lean(q)-lean(q)[0]);cyaw+=yaw(q[:,9]-q[:,3])-yaw(q[0,9]-q[0,3])
        hipy+=.45*a
        right[2]+=(q[:,5,2]-q[0,5,2])*140
        right[4]+=right[2]-R0[2]
        head-=cpitch*.62
    elif role=='Attack':
        u=np.interp(t,[0,1.065,duration],[0,1.065,41/30])/(41/30)
        # The donor lift is compressed in the middle of the stroke, leaving time to load and recover.
        v=curve((0,0),(.21,.125),(.42,.27),(.51,.32),(.59,.408),(.663,.50),(.73,.65),(.83,.79),(1,1))[0]
        q=track('BAttack',v)
        troll=track('TAttack',np.interp(v,[0,.25,.5,.66,1],[0,.24,.392,.495,1]))
        load=wave(.01,.18,.84,.995)
        twist=yaw(q[:,9]-q[:,3])-yaw(q[0,9]-q[0,3])
        hipx,hipy,hipz,pyaw,ppitch=curve((0,0,.728,0,-4,0),(.14,-.024,.698,-.028,-9,4),
            (.42,-.142,.797,-.098,-29,-8),(.51,-.148,.789,-.087,-25,-7),
            (.62,-.062,.719,.007,14,10),(.72,.006,.614,.131,18,24),
            (.8,.015,.608,.14,16,24),(.93,-.016,.677,.039,1,8),(1,0,.728,0,-4,0))
        cyaw+=twist*.33*load+curve((0,0),(.16,0),(.42,-57),(.51,-61),(.584,-39),(.687,11),(.79,15),(.9,10),(1,0))[0]
        cpitch=load*(.71*(lean(q)-lean(q)[0])+.51*(lean(troll)-lean(troll)[0]))
        roll+=curve((0,0),(.36,-9),(.56,-7),(.72,12),(.85,8),(1,0))[0]
        turn+=cyaw*.67*load
        cpitch+=curve((0,0),(.5,-3),(.64,0),(.75,15),(.81,17),(.94,3),(1,0))[0]
        finish=wave(.672,.768,.814,.92)
        cpitch+=19*finish
        head=.38*cpitch
        neck=cpitch*.75
        # Independent stamp. The left foot breaks contact again on the way back.
        foot[1][:4]=curve((0,.187,.116,.104,0),(.155,.187,.116,.104,0),
            (.29,.208,.352,.243,3),(.425,.229,.564,.39,-17),(.51,.234,.51,.423,-10),
            (.61,.261,.239,.398,1),(.653,.285,.116,.364,0),(.814,.285,.116,.364,0),
            (.903,.188,.19,.246,-6),(.98,.187,.116,.104,0),(1,.187,.116,.104,0))
        foot[1][4]+=12*wave(.49,.64,.815,.976)
        upper=np.degrees(np.unwrap(np.arctan2((q[:,4]-q[:,3])[:,2],-(q[:,4]-q[:,3])[:,1])))
        fore=np.degrees(np.unwrap(np.arctan2((q[:,5]-q[:,4])[:,2],-(q[:,5]-q[:,4])[:,1])))
        right=curve((0,*R0),(.1,-31,33,48,1,15,37),(.25,38,43,117,6,92,16),
            (.42,96,50,175,3,179,26),(.51,103,50,202,7,195,37),(.575,111,42,183,0,180,25),
            (.627,92,24,142,-6,130,7),(.664,61,17,110,-6,87,14),
            (.703,31,21,67,-10,29,15),(.757,16,20,37,-12,-6,14),
            (.783,11,18,35,-11,-8,14),(.824,12,17,38,-10,-4,20),
            (.87,0,15,30,-6,-8,36),(.925,-13,20,45,0,8,38),(.99,*R0),(1,*R0))
        right[0]+=.21*load*(upper-right[0])
        right[0]+=3.8*np.exp(-((t-.882)/.048)**2)
        cpitch+=3.5*np.exp(-((t-.901)/.047)**2)
        right[2]+=.17*load*(fore-right[2])
        # Let the wrist uncock just after the upper arm peaks.
        right[4]+=5.325*finish+3.367*np.exp(-((t-1.068)/.083)**2)
        right[4]+=5.2*np.exp(-((t-.927)/.027)**2)
        left=curve((0,*L0),(.2,5,32,62,4),(.45,29,39,99,4),(.57,13,39,82,1),
                   (.73,-82,36,-61,18),(.83,-77,40,-47,18),(.93,-34,32,1,20),(1,*L0))
    elif role in ('Fidget','Hit'):
        hit=role=='Hit'
        gain=wave(.002,.17,.71,.999)
        cyaw+=.63*gain*(yaw(q[:,9]-q[:,3])-yaw(q[0,9]-q[0,3]))
        cpitch=gain*(lean(q)-lean(q)[0])*(.78 if hit else .59)
        turn+=gain*(q[:,2,0]-q[0,2,0])*68
        hipy+=gain*(q[:,0,1]-q[0,0,1])*.34
        grunt=wave(.13,.36,.41,.78)
        head=cpitch*.44-grunt*(19 if hit else -9)
        neck=cpitch*.57
        if hit:
            turn=cyaw+12+grunt*3
            neck-=grunt*15
            cpitch-=grunt*11
            hipz-=grunt*.058
            right+=A([-26,18,-34,4,-33,-42])[:,None]*grunt
            left+=A([-28,32,45,19])[:,None]*grunt
        else:
            hipx+=curve((0,0),(.22,.071),(.5,-.076),(.7,-.062),(1,0))[0]
            hipy+=curve((0,0),(.22,-.041),(.38,.022),(.51,-.046),(.74,.012),(1,0))[0]
            right+=A([21,15,45,2,47,-23])[:,None]*wave(.1,.37,.45,.83)
            right[2]+=curve((0,0),(.36,0),(.42,11),(.53,-12),(.61,6),(.79,0),(1,0))[0]
            roll+=gain*10*np.sin((u-.35)*2*pi)
            grunt=wave(.39,.46,.54,.67)
            head+=grunt*1-12*wave(.21,.33,.41,.53)
            turn-=8*wave(.13,.25,.56,.81)
            left[2]+=gain*(q[:,11,1]-q[0,11,1])*90
    elif role=='Death':
        # A step breaks under him. The chest recoils before support fails, then the back takes the blow.
        hipz,hipy,ppitch=curve((0,0,.728,0),(.13,-.048,.749,-8),(.28,-.192,.692,-29),
            (.42,-.433,.511,-58),(.525,-.617,.266,-84),(.59,-.648,.285,-91),(.7,-.654,.294393,-89),(1,-.654,.294393,-89))
        fall=curve((0,0),(.17,.21),(.39,.66),(.55,1),(1,1))[0]
        pyaw*=1-fall;cyaw*=1-fall;roll*=1-fall
        cpitch=curve((0,0),(.12,-18),(.31,-52),(.46,-94),(.53,-123),(.60,-118),(.73,-123),(1,-123))[0]
        cpitch+=.17*(lean(q)-lean(q)[0]-cpitch)*wave(.001,.12,.32,.49)
        neck=curve((0,0),(.19,-40),(.43,-104),(.55,-154),(.62,-182),(.7,-163),(.84,-195.856),(1,-195.856))[0]
        head,turn=curve((0,0,5),(.18,-35,-6),(.45,-91,-12),(.59,-140,-3),(.64,-165,13),(.71,-151,21),(.89,-172,32),(1,-172,32))
        right=curve((0,*R0),(.17,4,42,92,16,51,14),(.37,72,65,161,39,127,11),
                    (.52,106,65,162,28,139,17),(.65,93,61,122,46,99,10),(.82,72,49,94,58,51,5),
                    (.94,66,39,59.739,69,7.9873,2),(1,66,39,59.739,69,7.9873,2))
        left=curve((0,*L0),(.18,-12,48,42,24),(.37,39,73,125,35),(.55,64,61,118,36),
                   (.72,61,43,86,36),(.86,64,43,82.024,19),(1,64,43,82.024,19))
        for s,i in [(-1,8),(1,14)]:
            if s==1:
                rows=[(.14,.187,.116,.104,0),(.34,.205,.251,.27,-22),(.54,.277,.561,.017,-61),
                      (.65,.385,.735,-.209,-87),(.83,.298,.205,-.17,-98),(.94,.312,.0790785,-.152,-88)]
            else:
                rows=[(.4,-.187,.116,-.104,0),(.51,-.188,.146,-.054,-32),(.62,-.197,.427,-.03,-54),
                      (.73,-.235,.604,-.102,-66),(.86,-.248,.088,.016,-77),(.91,-.251,.116,.005,-80),(.98,-.25,.08,.019,-78)]
            foot[s][:4]=curve((0,s*.187,.116,s*.104,0),*rows,(1,*rows[-1][1:]))
            if s==1:foot[s][4]+=20*wave(.28,.54,.73,.92)
            foot[s][1]+=.09*wave(.4,.55,.69,.83)*(q[:,i,1]-.12)
    # Carry the spikes below the mouth. Blend back into the accepted movement at each end.
    if not gait:
        carry=np.ones(N) if role=='Standing' else 1-np.clip(t/.145,0,1)
        if role not in ('Standing','Death'):carry+=np.maximum(0,1-(duration-t)/.145)
        right[4]-=7*carry
        right[5]+=4*carry
    opening=const(0)
    if role=='Attack':
        opening=curve((0,0),(.16,5),(.45,22),(.64,28),(.78,-8),(1,0))[0]
    if role=='Hit':opening=grunt*32
    if role=='Death':opening=wave(.07,.32,.54,.82)*25
    if gait:opening=6*np.sin(ph+.85)
    frames=[]
    drape=[]
    for i in range(N):
        R={'B_Pelvis':ry(pyaw[i])@rx(ppitch[i]),'B_Spine2':ry(cyaw[i])@rz(roll[i])@rx(cpitch[i]),
           'B_Neck':ry(cyaw[i]*.35)@rx(neck[i]),'B_Head':ry(turn[i])@rx(head[i]),}
        R['Jaw']=R['B_Head']@rx(11*grunt[i])
        R['B_Spine']=ry(pyaw[i]*.68+cyaw[i]*.32)@rx(.52*ppitch[i]+.48*cpitch[i])
        R['B_Spine1']=ry(cyaw[i])@rz(roll[i]*.65)@rx(.16*ppitch[i]+.84*cpitch[i])
        h=A([hipx[i],hipy[i],hipz[i]])
        reach=[]
        for s,side in [(-1,'R'),(1,'L')]:
            b='B_'+side+'_'
            x,y,z,pitch,a=foot[s][:,i]
            r=ry(a)@rx(pitch)
            mask=soles[side]
            low=np.min((body['v'][mask]-rest[b+'Foot'])@r[1])
            y=max(y,-low)
            top=R['B_Pelvis']@(rest[b+'Thigh']-rest['B_Pelvis'])
            f=A([x,y,z])
            reach.append((s,side,top,f,r,a))
            if role!='Death':
                h[1]=min(h[1],y-top[1]+np.sqrt(max(0,.719**2-np.sum(((h+top-f)[[0,2]])**2))))
        lifts=[]
        trailing=[]
        sides=[]
        for s,side,offset,f,r,a in reach:
            b='B_'+side+'_'
            R[b+'Foot']=r
            R[b+'Thigh'],R[b+'Calf']=chain(h+offset,f,ry(a)@rx(ppitch[i]*.92 if role=='Death' else 0)@Z)
            thigh=angle((R['B_Pelvis'].T@R[b+'Thigh'])@-Y)
            lifts.append(max(0,thigh))
            spread=s*(R['B_Pelvis'].T@R[b+'Thigh']@-Y)[0]
            sides.append(s*np.clip((spread-.055)*50,0,32))
            trailing.append(np.clip(-thigh*.94,0,44) if role!='Death' else 0)
            R['Skirt'+side]=R['B_Pelvis']@rx(trailing[-1])
            if s==-1:
                ua,ab,fa,ad,pitch,az=right[:,i]
                D=ry(az)@rx(-pitch)@Z
            else:ua,ab,fa,ad=left[:,i]
            R[b+'UpperArm']=swing(ua,s*ab)
            R[b+'Forearm']=swing(fa,s*ad)
            if role=='Attack':
                wind=max(0,-cyaw[i]-7)
                twist=ry(-wind*(.68 if s<0 else .8))
                R[b+'UpperArm']=twist@R[b+'UpperArm']
                R[b+'Forearm']=twist@R[b+'Forearm']
            if s<0:
                F=R[b+'Forearm']@-Y
                # Limit sideways wrist deviation. Preserve the shaft line through the strike.
                bend=np.degrees(np.arcsin(np.clip(F@D,-1,1)))
                limit=25.0
                if role=='Attack':
                    limit+=14.5*np.exp(-((t[i]-1.033)/.127)**4)
                correction=bend-np.clip(bend,-limit,limit)
                if abs(correction)>1e-6:
                    pivot=unit(np.cross(F,D))
                    if role=='Attack':
                        R[b+'Forearm']=rot(pivot,-correction)@R[b+'Forearm']
                        F=R[b+'Forearm']@-Y
                    else:D=rot(pivot,correction)@D
                R[b+'Hand']=wrist(F,D)
                # Isolate roll about the forearm. The cuff cannot inherit wrist bend.
                z=unit(D-F*(F@D))
                R[b+'ForearmTwist']=np.stack([np.cross(-F,z),-F,z],1)
            else:
                R[b+'Hand']=R[b+'Forearm']@ry(-42)
                R[b+'ForearmTwist']=R[b+'Forearm']@ry(-26)
                for j in range(1,5):
                    finger=b+'Finger'+str(j)
                    fan=opening[i]*(j-2.5)*.19
                    R[finger]=R[b+'Hand']@rx(fan)@rz(opening[i]*.52-grunt[i]*8)
                    R[finger+'1']=R[finger]@rz(opening[i]*.55)
                    R[finger+'2']=R[finger+'1']@rz(opening[i]*.71)
        # Only the trailing thigh pushes the mail backwards.
        drape.append([-l for l in trailing]+[min(64,max(0,max(lifts)-22)*.91)]+sides+[np.clip((lifts[0]-lifts[1])*.32,-19,19)])
        pos=forward(R,h)
        p=A([pos[k] for k in J]);r=A([R[k] for k in J])

        frames.append((p,r))
    p,r=map(np.stack,zip(*frames))
    # The mail skirt and folded panel lag the knees, with a continuous loop seam.
    # The long hem needs more damping at heel strike and the front flap at ground contact.
    sigma=4.9 if gait else 3.8
    filtered=gaussian_filter1d(drape[:-1] if gait else drape,sigma,axis=0,mode='wrap' if gait else 'nearest')
    if role=='Walking':
        filtered[:,[0,1,3,4]]=gaussian_filter1d(A(drape)[:-1,[0,1,3,4]],5.75,axis=0,mode='wrap')
    if role=='Death':
        filtered[:,[2,5]]=gaussian_filter1d(A(drape)[:,[2,5]],5,axis=0,mode='nearest')
    if gait:filtered=np.vstack([filtered,filtered[0]])
    else:
        fade=np.minimum(t/.095,1)
        if role!='Death':fade=np.minimum(fade,(duration-t)/.095)
        filtered=A(drape)[0]+(filtered-A(drape)[0])*fade[:,None]
    for k,b in enumerate(('SkirtR','SkirtL','Front')):
        # The wide flap tilts up on the side of the high knee.
        tilt=filtered[:,3+k]*(-1.25 if b=='Front' else 1)
        pitch=-filtered[:,k]
        if gait and role!='Walking' and b!='Front':
            # Keep the trailing knee clear under the longer, heavier hem.
            pitch+=6
        r[:,J.index(b)]=r[:,0]@Rot.from_euler('xz',np.c_[pitch,tilt],degrees=True).as_matrix()
    import drape as textile
    textile.solve(body,rest,p,r,t,role,gait)
    if role=='Death' and 'FrontFold' in J:
        from fold import settle
        settle(t,p,r,A(list(rest.values())),J.index('Front'),J.index('FrontFold'))
    return p,r
pi=np.pi
dur={'Standing':2,'Walking':.96,'Running':22/30,'Jog':.74,'Sprint':.63,'Attack':1.60,'Hit':.5,'Fidget':2.4,'Death':1.45,'Dead':1}
def clips(bind):
    for role,secs in dur.items():
        t=np.linspace(0,secs,round(secs*60)+1)
        if role=='Dead':
            p,r=[np.repeat(a[-1:],len(t),axis=0) for a in last]
        else:
            p,r=frames(role,t,secs)
            if role=='Death':
                ground(p,r,bind)
                last=p,r
        yield role,t,p,r
