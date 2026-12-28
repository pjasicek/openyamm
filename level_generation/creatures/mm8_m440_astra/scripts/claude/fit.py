"""Retarget the donor trajectories. Metres, +Z forward. Keep rigid pieces on single joints."""
import numpy as np,json
from pathlib import Path
from scipy.interpolate import PchipInterpolator as Curve, CubicHermiteSpline
from scipy.spatial.transform import Rotation as Rot,Slerp
from scipy.ndimage import gaussian_filter1d
from audition import P,unit
A=np.array
X,Y,Z=np.eye(3)
rig=json.loads((P/'work/c/rig.json').read_text())
rest={k:A(v) for k,(p,v) in rig.items()}
parent={k:p for k,(p,v) in rig.items()}
J=list(rest)
src=dict(np.load(P/'work/motion.npz'))
skin=dict(np.load(P/'work/c/skin.npz'))
club=dict(np.load(P/'work/c/Club.npz'))['v']
SPREAD=36.
_low=skin['v'][:,1]<70
soles={s:(skin['v']/1000)[_low&(skin['v'][:,0]*q>0)] for s,q in (('R',-1),('L',1))}
def rot(axis,angle):return Rot.from_rotvec(axis*np.radians(angle)).as_matrix()
def rx(a):return rot(X,a)
def ry(a):return rot(Y,a)
def rz(a):return rot(Z,a)
def angle(v):return np.degrees(np.arctan2(v[...,2],-v[...,1]))
RESTP=A(list(rest.values()))
def bindframes():
    """rotation and place of every joint in the exported pose: arms opened by SPREAD about the shoulder"""
    q=np.tile(np.eye(3),(len(J),1,1));o=RESTP.copy()
    for s,side in [(-1,'R'),(1,'L')]:
        t=rz(s*SPREAD);c=rest['B_'+side+'_UpperArm']
        for i,name in enumerate(J):
            if name.startswith('B_'+side+'_') and not any(x in name for x in ('Clavicle','Thigh','Calf','Foot','Toe')) or (s<0 and name=='Club'):
                q[i]=t;o[i]=c+t@(rest[name]-c)
    return q,o
BINDR,BINDP=bindframes()
def skinned(vb,j,w,p,r):
    """what the game draws: vb in the exported pose (metres), one frame p (joints,3), r (joints,3,3)"""
    M=r@BINDR.transpose(0,2,1);t=p-np.einsum('jab,jb->ja',M,BINDP);o=np.zeros_like(vb)
    for k in range(j.shape[1]):o+=w[:,k:k+1]*(np.einsum('iab,ib->ia',M[j[:,k]],vb)+t[j[:,k]])
    return o
def turned(n,j,w,r):
    M=r@BINDR.transpose(0,2,1);return unit(sum(w[:,k:k+1]*np.einsum('iab,ib->ia',M[j[:,k]],n) for k in range(j.shape[1])))
def worn():
    """everything he wears but the hanging cloth, from the last build: helmet, straps and belt touch the floor before the skin does"""
    f=P/'work/c/M440.npz'
    if not f.exists():return None
    m=np.load(f);k=~np.isin(m['parts'],['Skirt','Rag']);return m['vb'][k]/1000,m['j'][k],m['w'][k]
def ground(p,r):
    """the body lies on the floor: skin and club, measured as drawn"""
    vb=skin['vb'][::3]/1000;j,w=skin['j'][::3],skin['w'][::3];g=worn()
    for i in range(len(p)):
        y=skinned(vb,j,w,p[i],r[i])[:,1].min();c=club@r[i,J.index('Club'),1]+p[i,J.index('Club'),1]
        d=[] if g is None else [skinned(*g,p[i],r[i])[:,1].min()]
        p[i,:,1]-=min([y,c.min(),*d])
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
        ramp=min(1,f*(5 if run else 2.9),(1-f)*6)
        y=max(0,source-(.122 if run else .112))*(1.15 if run else 1.24)*ramp
        pitch=Curve([0,.18,.38,.66,.85,1],[0,40,58,8,-11,0])(f) if run else Curve([0,.12,.27,.44,.68,.85,1],[0,12,34,49,10,-12,0])(f)
        y=max(y,.228*np.sin(np.radians(abs(pitch)))+.014*ramp)
    return A([s*(.158 if run else .178),.116+y,z]),float(pitch),10*s
# The corpse settles: small offsets of the last pose, solved by settle_dead.py so that head, hands, club and seat lie on the floor. Each comes in from the landing of its part.
DEAD=json.loads((P/'scripts/claude/dead.json').read_text()) if (P/'scripts/claude/dead.json').exists() else {}
def frames(role,t,duration):
    # Attack: the downswing leaves the hold .05 s earlier, or the hand passes 11 m/s and the blow reads as a cut. Length and hit (.955 s) stay.
    # The warp stands here and not in clips(): the cloth, the gates and the export must all see the same body at the same time.
    clock=np.asarray(t,float)
    if role=='Attack': t=Curve([0,.40,.55,.66,.955,1.10,duration],[0,.40,.575,.71,.955,1.09,duration])(np.asarray(t,float))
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
            right=A([-27+27*d,34+4*d,44+17*d,13-6*d,9+8*carry,14+5*carry])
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
            (.62,-.062,.719,.007,14,10),(.72,.006,.648,.131,18,24),
            (.8,.015,.642,.14,16,24),(.93,-.016,.677,.039,1,8),(1,0,.728,0,-4,0))
        cyaw+=twist*.33*load+curve((0,0),(.16,0),(.42,-57),(.51,-61),(.584,-39),(.687,11),(.79,15),(.9,10),(1,0))[0]
        cpitch=load*(.71*(lean(q)-lean(q)[0])+.51*(lean(troll)-lean(troll)[0]))
        roll+=curve((0,0),(.36,-9),(.56,-7),(.72,12),(.85,8),(1,0))[0]
        turn+=cyaw*.26*load-7*wave(.54,.60,.76,.90)   # eyes stay on the victim while the chest winds up
        cpitch+=curve((0,0),(.5,-3),(.64,0),(.75,4),(.81,4),(.94,1),(1,0))[0]
        finish=wave(.672,.768,.814,.92)
        cpitch+=6*finish      # as on the sprite: trunk bent about 45 degrees, the face still on the victim
        # The head follows the trunk down: at most 24 degrees of bend at the nape, or the rim sinks into the back.
        head=np.maximum(.38*cpitch,cpitch-15)
        neck=np.maximum(cpitch*.75,cpitch-8)
        # Independent stamp. The left foot breaks contact again on the way back.
        foot[1][:4]=curve((0,.187,.116,.104,0),(.155,.187,.116,.104,0),
            (.29,.208,.352,.243,3),(.425,.229,.564,.39,-17),(.51,.234,.51,.423,-10),
            (.61,.261,.239,.398,1),(.653,.285,.116,.364,0),(.814,.285,.116,.364,0),
            (.903,.188,.19,.246,-6),(.98,.187,.116,.104,0),(1,.187,.116,.104,0))
        foot[1][4]+=12*wave(.49,.64,.815,.976)
        upper=np.degrees(np.unwrap(np.arctan2((q[:,4]-q[:,3])[:,2],-(q[:,4]-q[:,3])[:,1])))
        fore=np.degrees(np.unwrap(np.arctan2((q[:,5]-q[:,4])[:,2],-(q[:,5]-q[:,4])[:,1])))
        right=curve((0,*R0),(.1,-31,33,48,1,15,37),(.25,38,43,117,6,92,16),
            (.40,94,50,176,4,190,8),(.455,101,48,198,7,230,-44),(.51,104,47,200,7,228,-46),(.548,109,44,193,4,204,-14),(.585,110,40,176,0,172,20),
            (.627,92,24,142,-6,130,7),(.664,61,17,110,-6,87,14),
            (.703,31,21,67,-10,27,15),(.752,35,19,38,-9,-13,18),
            (.79,50,10,27,-8,-21,31),(.826,54,13,24,-3,-20.5,47),
            (.864,33,19,34,0,-9,57),(.915,-5,18,56,1,9,53),(.99,*R0),(1,*R0))
        right[0]+=.21*load*(upper-right[0])
        right[0]+=3.8*np.exp(-((t-.882)/.048)**2)
        cpitch+=3.5*np.exp(-((t-.901)/.047)**2)
        right[2]+=.17*load*(fore-right[2])
        # Let the wrist uncock just after the upper arm peaks.
        right[4]+=5.325*finish+3.367*np.exp(-((t-1.068)/.083)**2)
        right[4]+=5.2*np.exp(-((t-.927)/.027)**2)
        left=curve((0,*L0),(.2,12,43,68,9),(.32,30,56,96,14),(.45,38,56,104,12),(.57,16,45,84,5),
                   (.73,-82,36,-61,18),(.83,-77,40,-47,18),(.93,-34,32,1,20),(1,*L0))
    elif role in ('Fidget','Hit'):
        hit=role=='Hit'
        gain=wave(.002,.17,.71,.999)
        cyaw+=(.28 if hit else .63)*gain*(yaw(q[:,9]-q[:,3])-yaw(q[0,9]-q[0,3]))
        cpitch=gain*(lean(q)-lean(q)[0])*(.62 if hit else .59)
        turn+=gain*(q[:,2,0]-q[0,2,0])*68
        hipy+=gain*(q[:,0,1]-q[0,0,1])*.34
        grunt=wave(.13,.36,.41,.78)
        head=cpitch*.44-grunt*(17 if hit else -9)
        neck=cpitch*.57
        if hit:
            # sprite nb, nc: he stays square to the attacker, the head flies back further than the chest, the club swings out to his right
            turn=5+(cyaw+7)*.5-4*grunt
            cpitch-=grunt*9
            neck=cpitch*.8-grunt*23
            head=cpitch*.72-grunt*25                                    # 33 with 15 for the neck pressed the rim of the helmet 33 mm into the nape: the neck takes the larger part of the bend
            hipz-=grunt*.058
            right+=A([-14,24,-24,40,-4,-92])[:,None]*grunt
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
        cpitch=curve((0,0),(.12,-18),(.31,-52),(.46,-92),(.53,-119),(.60,-114),(.73,-119),(1,-119))[0]
        cpitch+=.17*(lean(q)-lean(q)[0]-cpitch)*wave(.001,.12,.32,.49)
        neck=curve((0,0),(.19,-40),(.43,-98),(.55,-142),(.62,-168),(.7,-152),(.84,-172),(1,-172))[0]
        head,turn=curve((0,0,5),(.18,-35,-6),(.45,-88,-10),(.59,-126,0),(.64,-152,10),(.71,-138,17),(.89,-149,24),(1,-149,24))
        right=curve((0,*R0),(.17,4,42,92,16,51,14),(.37,72,65,161,39,127,11),
                    (.52,106,65,162,28,139,17),(.65,98,61,126,46,99,10),(.82,90,52,98,58,51,5),
                    (.94,82,46,62,62,7.9873,2),(1,82,46,62,62,7.9873,2))
        left=curve((0,*L0),(.18,-12,48,42,24),(.37,39,73,125,35),(.55,64,61,118,36),
                   (.72,82,49,96,36),(.86,82,49,80,24),(1,82,49,80,24))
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
        if DEAD:
            def ramp(a,b):x=np.clip((t*60-a)/(b-a),0,1);return x*x*(3-2*x)
            seat,skull,armr,arml=ramp(39,47),ramp(48,70),ramp(62,80),ramp(54,74)
            hipy=hipy+DEAD['hip']*seat;arch=DEAD['arch']*seat;neck=neck+DEAD['neck']*skull;head=head+DEAD['head']*skull
            for k,v in enumerate(DEAD['right']):right[k]+=v*armr
            for k,v in enumerate(DEAD['left']):left[k]+=v*arml
    if role!='Death' or not DEAD:arch=const(0)
    # Carry the spikes below the mouth. Blend back into the accepted movement at each end.
    if not gait:
        carry=np.ones(N) if role=='Standing' else 1-np.clip(t/.145,0,1)
        if role not in ('Standing','Death'):carry+=np.maximum(0,1-(duration-t)/.145)
        right[4]-=1*carry
        right[5]+=4*carry
    opening=const(0)
    if role=='Attack':
        opening=curve((0,0),(.16,5),(.45,22),(.64,28),(.78,-8),(1,0))[0]
    if role=='Hit':opening=grunt*32
    if role=='Death':opening=wave(.07,.32,.54,.82)*25
    if gait:opening=6*np.sin(ph+.85)
    frames=[]
    for i in range(N):
        R={'B_Pelvis':ry(pyaw[i])@rx(ppitch[i]),'B_Spine2':ry(cyaw[i])@rz(roll[i])@rx(cpitch[i]),
           'B_Neck':ry(cyaw[i]*.35)@rx(neck[i]),'B_Head':ry(turn[i])@rx(head[i]),}
        R['Jaw']=R['B_Head']@rx(11*grunt[i])
        lo_=.72 if role=='Attack' else .52   # the blow bends higher up: the belt lies between pelvis and first joint
        R['B_Spine']=ry(pyaw[i]*.68+cyaw[i]*.32)@rx(lo_*ppitch[i]+(1-lo_)*cpitch[i])
        R['B_Spine1']=ry(cyaw[i])@rz(roll[i]*.65)@rx(.16*ppitch[i]+.84*cpitch[i])
        if arch[i]:
            for k in ('B_Spine','B_Spine1'):R[k]=rx(arch[i])@R[k]
        h=A([hipx[i],hipy[i],hipz[i]])
        reach=[]
        for s,side in [(-1,'R'),(1,'L')]:
            b='B_'+side+'_'
            x,y,z,pitch,a=foot[s][:,i]
            r=ry(a)@rx(pitch)
            low=np.min((soles[side]-rest[b+'Foot'])@r[1])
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
        pos=forward(R,h)
        p=A([pos[k] for k in J]);r=A([R[k] for k in J])

        frames.append((p,r))
    p,r=map(np.stack,zip(*frames))
    if role=='Attack':windup(clock,p,r)
    return p,r
WIND=dict(a=12,b=22,c=42,d=51,s=5.)
def windup(t,p,r):
    """The solved wrist let the club whip across the back in three frames and then stand still. Between the lift and the blow the joints of the club arm turn on a smooth path (local rotations, wide mean over time); the blow keeps its own."""
    fine=np.arange(0,round(t[-1]*60)+1)/60
    if len(t)!=len(fine) or abs(t-fine).max()>1e-6:
        q,o=frames('Attack',fine,1.6)                                    # the same path whatever times are asked for
        for name in ('B_R_UpperArm','B_R_Forearm','B_R_ForearmTwist','B_R_Hand'):
            i=J.index(name);r[:,i]=Slerp(fine,Rot.from_matrix(o[:,i]))(np.clip(t,0,fine[-1])).as_matrix()
        carried(p,r);return
    k=t*60;w=ss((k-WIND['a'])/(WIND['b']-WIND['a']))*(1-ss((k-WIND['c'])/(WIND['d']-WIND['c'])))
    new={}
    for name in ('B_R_UpperArm','B_R_Forearm','B_R_ForearmTwist','B_R_Hand'):
        i,b=J.index(name),J.index(parent[name]);loc=Rot.from_matrix(np.einsum('nba,nbc->nac',r[:,b],r[:,i])).as_quat()
        for n in range(1,len(loc)):
            if loc[n]@loc[n-1]<0:loc[n]*=-1
        g=gaussian_filter1d(loc,WIND['s'],axis=0,mode='nearest');g=loc*(1-w[:,None])+g/np.linalg.norm(g,axis=1)[:,None]*w[:,None]
        new[name]=Rot.from_quat(g).as_matrix()
    for name in new:i,b=J.index(name),J.index(parent[name]);r[:,i]=r[:,b]@new[name]
    carried(p,r)
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def carried(p,r):
    """places of the club arm, and the rotations of what the hand carries, from its joints"""
    for i,name in enumerate(J):
        b=parent[name]
        if not (name.startswith('B_R_') and any(x in name for x in ('Forearm','Hand','Finger'))) and name!='Club':continue
        b=J.index(b)
        if 'Finger' in name or name=='Club':r[:,i]=r[:,J.index('B_R_Hand')] if not name.startswith('B_L') else r[:,i]
        p[:,i]=p[:,b]+np.einsum('nab,b->na',r[:,b],rest[name]-rest[J[b]])
pi=np.pi
dur={'Standing':2,'Walking':.96,'Running':22/30,'Jog':.74,'Sprint':.63,'Attack':1.60,'Hit':.5,'Fidget':2.4,'Death':1.45,'Dead':1}
def clips():
    for role,secs in dur.items():
        t=np.linspace(0,secs,round(secs*60)+1)
        if role=='Dead':
            p,r=[np.repeat(a[-1:],len(t),axis=0) for a in last]
        else:
            p,r=frames(role,t,secs)
            if role=='Death':
                ground(p,r)
                last=p,r
        yield role,t,p,r
