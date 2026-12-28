"""Fit donor paths to the goblin. All directions and joint centres here are absolute Blender space."""
from shape import *
from scipy.interpolate import PchipInterpolator as Curve
from scipy.linalg import solveh_banded
from functools import lru_cache
hands()
model=dict(np.load(P/'work/rig.npz'))
prop=dict(np.load(P/'work/bill.npz'))
assert list(model['names'])==names
dur={'Standing':3.2,'Walking':1.1,'Jog':.70,'Fidget':3.8,'Attack':1.6,'Hit':.8,'Death':1.3333333333,'Dead':1}
@lru_cache(None)
def source(key,c,name):
    with np.load(P/f'work/{key}.npz') as d:
        t=d[f'{c}:t'].astype(float);v=d[f'{c}:Bip01 {name}'][:,:3,3]@A([[1,0,0],[0,0,1],[0,-1,0]])
    return Curve(t/t[-1],v)
def sample(key,c,name,f):return source(key,c,name)(np.clip(f,0,1))
def path(t,*rows):
    q=A(rows)
    return Curve(q[:,0],q[:,1:])(np.clip(t,q[0,0],q[-1,0]))
def smooth(a,b,u):return a+(b-a)*u
def align(a,b):
    u,v=unit(a),unit(b);c=np.cross(u,v)
    return turn(c,np.degrees(np.arctan2(np.linalg.norm(c),u@v)))
def ik(a,b,pole,d,e):
    diff=b-a;axis=unit(diff);h=np.clip(np.linalg.norm(diff),abs(d-e)+.001,d+e-.001)
    x=(d*d-e*e+h*h)/(2*h)
    return a+x*axis+unit(pole-axis*(axis@pole))*np.sqrt(max(0,d*d-x*x))
def length(a,b):return np.linalg.norm(B[a]-B[b])
def audition(key,t,guard,span,az,pitch,yaw,amount):
    # Retarget the two hand-centre tracks, separation and shoulder turn. Keep a
    # common approach and exit to compare the donor strokes on the same actor.
    if key=='r':
        f=np.interp(t,[0,.28,.52,.71,.8,1.,1.6],[0,.16,.31,.375,.448,.57,1])
        scale=.753
    else:
        f=np.interp(t,[0,.38,.53,.80,1.,1.6],[0,0,.118,.537,.73,1])
        scale=1.13
    def track(n):return sample(key,0,n,f)*scale
    a,b=track('L Hand'),track('R Hand')
    d=unit(b-a)
    width=np.linalg.norm(b-a)
    dl=track('L UpperArm')-track('R UpperArm')
    turn_=np.degrees(np.arctan2(dl[1],dl[0]))
    target=(a+b)*.5-.5*min(.338,width)*d
    tilt=np.degrees(np.arctan2(d[2],-d[1]))
    if key=='r':
        # The axe winds past vertical with crossed wrists. Follow the continuous
        # arc and offset the axe grip to the bill's edge.
        tilt=(tilt%360)-94
        target+=A([.01,-.16,.015])
    else:
        target+=A([-.04,-.296-.25*S(.19,.48,f),.025])
    return (smooth(guard,target,.64*amount),smooth(span,np.clip(width,.13,.338),amount),
            az+amount*np.degrees(np.arctan2(d[0],max(.2,abs(d[1]))))*.24,
            smooth(pitch,tilt,.60*amount),smooth(yaw,turn_,.64*amount))

def pose(clip,t,trial=None):
    actual=t
    if clip=='Attack' and t<.4:
        # Spread the first elbow lift over more of the wind-up.
        t+=.006*sin(2*pi*t/.4)
    f=t/dur[clip];ph=2*pi*f
    p={};r={}
    def setj(j,o,v=None):
        h=names[parents[names.index(j)]]
        p[j]=v if v is not None else p[h]+r[h]@R[h].T@(B[j]-B[h])
        r[j]=o
    def don(c,n,a,key='g'):return sample(key,c,n,a)
    def turnbody(c,a,key='g'):
        dl=don(c,'L UpperArm',a,key)-don(c,'R UpperArm',a,key)
        return np.degrees(np.arctan2(dl[1],dl[0]))
    lean=roll=yaw=hip=hp=hy=0
    root=A([0,0,.905])
    gait=clip in ('Walking','Jog');run=clip=='Jog'
    asleep=clip in ('Death','Dead')
    if asleep and clip=='Dead':t=dur['Death'];f=1.
    step=fall=kick=release=free=fold=recoil=0.
    center=A([.171,-.317,.949]);az=6;pitch=23;cut=0
    span=.313
    poleShift=0
    if clip=='Standing':
        breath=(1-cos(ph))*.5
        a=don(6,'Head',f)-smooth(don(6,'Head',0),don(6,'Head',1),f)
        root+=A([sin(ph)*.009,0,-.004*breath])
        yaw=2*sin(ph)+.5*(turnbody(6,f)-smooth(turnbody(6,0),turnbody(6,1),f))
        hp=breath*1.35;hy=-3*sin(ph)
        center+=a*.43+[sin(ph)*.01,-.008*breath,.014*breath]
        pitch+=1.3*sin(ph)
    if gait:
        c=4 if run else 3
        # keep the main harmonic of shoulder counterrotation across the source loop seam
        y0,y1=cycle(c)
        yaw=y0*cos(ph)+y1*sin(ph)
        hip=-7*cos(ph);lean=20 if run else 2
        hy=yaw*.21;hp=lean*.36-1.6*sin(2*ph)
        root=A([(.018 if run else .023)*sin(ph+.12),0,(.826 if run else .868)+(.026 if run else .014)*cos(2*ph+2.7)])
        # At left heel strike the right hand leads and the hook trails low.
        arm_phase=ph+pi
        az=90+5*sin(arm_phase);pitch=-3+20*cos(arm_phase-.23)
        free=1.
    if clip=='Fidget':
        fold=S(.31,1.11,t)*S(3.49,2.69,t)
        free=S(.04,.31,t)*S(3.76,3.49,t)
        a=(don(5,'Head',f)-don(5,'Head',0))*fold
        hy=14*sin(ph)*fold;lean=-3*fold-7*a[1]
        root+=A([.022*fold,0,-.006*fold])
        center+=fold*A([-.157,.089,.319])+a*.032+.043*X*S(.5,.76,fold)*S(1,.84,fold)
        pitch+=40*fold;az+=15*fold+23*sin(fold*pi)**2
    if clip=='Hit':
        recoil=S(.015,.237,t)*S(.69,.272,t)
        free=S(.0,.288,t)*S(.8,.539,t)
        h=don(1,'Head',f)-don(1,'Head',0)
        give=S(0,.222,t)*S(.80,.51,t)
        bow=S(.26,.497,t)*S(.8,.52,t)
        roll=-28*recoil-9*bow;lean=-37*recoil+31*bow
        yaw=turnbody(1,f)*.32*free-8*recoil;hip=-6*recoil
        hy=-13*recoil;hp=lean*1.21
        root+=A([-.04*recoil,.054*give,-.114*give])+h*.035*free
        center+=path(t,(0,0,0,0),(.09,.137,-.09,.184),(.231,.293,.154,.343),(.32,.273,.129,.312),(.516,.198,-.149,.004),(.67,.065,-.076,.007),(.8,0,0,0))
        az+=74*S(0,.26,t)*S(.74,.355,t);pitch+=2*recoil-42*bow
    if clip=='Attack':
        # Back foot takes the wind-up. The right foot plants ahead of the chest turn.
        step=S(.34,.694,t)*S(1.462,1.076,t)
        pulse=S(.46,.79,t)*S(1.43,1.033,t)
        coil=S(0,.412,t)*S(.72,.44,t)
        hip=-27*coil+29*S(.493,.706,t)*S(1.431,1.014,t)
        yaw=-51*S(.017,.525,t)*S(.779,.526,t)+36*S(.588,.84,t)*S(1.48,1.034,t)
        lean=-13*coil+34*S(.547,.845,t)*S(1.44,1.008,t)
        roll=8*coil+6*pulse;hp=lean*.49;hy=yaw*.28
        root+=A([-.057*pulse+.064*coil,.047*coil-.292*pulse,-.044*coil-.103*pulse])
        a=S(.035,.46,t)*S(1.5,1.045,t)
        center=path(t,(0,*center),(.236,.006,-.364,1.24),(.46,-.168,-.227,1.517),
                 (.557,-.165,-.195,1.584),(.637,-.128,-.396,1.69),(.703,-.115,-.649,1.72),
                 (.756,-.068,-.848,1.467),(.80,-.047,-.892,1.249),(.895,.128,-.846,.777),
                 (1.056,.171,-.768,.781),(1.185,.14,-.663,.898),(1.38,.187,-.4,1.017),(1.6,*center))
        span=path(t,(0,.313),(.31,.255),(.515,.337),(.61,.324),(.796,.137),(1.037,.137),(1.6,.313))[0]
        az,pitch,cut=path(t,(0,6,23,0),(.227,22,57,2),(.34,73,92,4),(.5,99,137,8),(.588,99,134,10),
                         (.667,91,105,14),(.723,83,72,17),(.773,82,32,19),(.8,81,12,16),
                         (.846,96,-12,28),(.924,117,-34,44),(1.042,120,-32,41),
                         (1.232,68,-7,26),(1.45,22,16,8),(1.6,6,23,0))
        if trial:
            center,span,az,pitch,yaw=audition(trial,t,center,span,az,pitch,yaw,a)
        poleShift=pulse
    if asleep:
        fall=S(.083,.723,t);kick=S(.32,.587,t)*S(.927,.598,t)
        d=don(2,'Head',f)-don(2,'Head',0)
        root+=path(t,(0,0,0,0),(.17,-.036,.075,-.062),(.40,-.075,.289,-.318),(.634,-.044,.542,-.684),(.73,-.032,.56,-.700),(.86,-.03,.56,-.722),(1.334,-.03,.56,-.741))
        roll=-17*S(.01,.28,t)*S(.75,.335,t)
        lean=-90*fall+4*kick+4*d[2]*sin(pi*f)
        hp=lean+18*kick;hy=25*fall
        hip=roll*.22-10*fall;yaw=roll*.5+7*fall
        free=S(.0,.30,t);release=S(.048,.32,t)
        center=path(t,(0,*center),(.148,.32,-.388,1.317),(.277,.451,-.211,1.49),
                    (.424,.546,.061,1.263),(.607,.56,.303,.552),(.727,.544,.43,.045),
                    (.795,.529,.456,.125),(.89,.515,.474,.043),(1.334,.515,.474,.043))
        az,pitch,cut=path(t,(0,6,23,0),(.186,35,34,11),(.34,70,23,39),(.602,88,7,78),(.731,92,0,90),(.916,91,0,90),(1.334,91,0,90))
    az,pitch,cut=np.radians([az,pitch,cut])
    D=A([-cos(az)*cos(pitch),-sin(az)*cos(pitch),sin(pitch)])
    edge=A([sin(az),-cos(az),0])*sin(cut)-A([cos(az)*sin(pitch),sin(az)*sin(pitch),cos(pitch)])*cos(cut)
    blade=frame(D,edge)
    def trunk(u,an):return turn(Z,an)@turn(Y,roll*u)@turn(X,lean*u)
    setj(pel,trunk(.26 if not asleep else 1.,hip),root)
    for j,u in [(sp,.52),(mid,.78),(ch,1)]:
        setj(j,trunk(u if not asleep else 1.04,smooth(hip,yaw,u)))
    tuck=S(.37,.618,t)*S(.94,.73,t) if clip=='Attack' else 0
    # Let the neck extend after the shoulder blades hit the ground.
    settle=S(.70,1.20,t) if asleep else 0
    # Take the chin back when the leading knuckles rise level with it.
    chin=S(.55,.697,t)*S(.854,.697,t) if clip=='Attack' else 0
    rest=S(1.19,1.335,t) if asleep else 0
    # Lift the chin above the protracted right shoulder through the folded hold.
    proud=turn(X,-7.5*fold)
    setj(neck,proud@trunk(.96,(yaw+hy)/2)@turn(X,-6*tuck-4*chin-38*settle-1*rest))
    hp-=6*tuck+4*settle
    setj(head,proud@turn(Z,hy)@turn(Y,roll*.92)@turn(X,hp))
    tail=turn(X,(4+7*sin(2*ph) if gait else 0)+4*recoil+19*S(.25,.39,t)*S(.56,.423,t)*(clip=="Hit")-6*fall)
    sweep=S(.54,1.04,t) if asleep else 0
    setj(hair,r[head]@turn(Z,-88*sweep)@turn(Y,5*sin(ph)*(1-fall)*sin(pi*f)))
    # Let the narrow tail hang close to the nape, then swing clear on recoil.
    hang=1-S(.02,.31,t) if asleep else 1-recoil
    setj(tip,r[hair]@turn(X,49*sweep-13*hang)@tail)
    p[tip]-=r[head]@Y*(.009*hang)
    if asleep:
        p[tip]-=Z*.01569*rest
    if clip=='Hit':
        p[tip]+=r[head]@Z*.039*S(.14,.28,t)*S(.53,.415,t)
    setj(weapon,blade,center-0.17*S(.70,1,fold)*D)
    # Place the hips behind the forward knee. Retain the old upper-body
    # targets until the two-handed fit and release passes have finished.
    saved=p[pel]
    delta,ready,_=guard(clip,actual)
    p[pel]=saved+delta
    r[pel]=turn(Y,6.5*ready)@r[pel]
    for s,k in sides:
        n='B_'+s+'_';th=n+'Thigh';kn=n+'Calf';ft=n+'Foot'
        setj(th,I)
        foot=A([.183*k,-.045*k,.084])
        fy=13*k;fp=0
        if gait:
            h=(f+(.5 if k<0 else 0))%1
            base=.365 if run else .56
            dist=2.1 if run else 1.49
            fy=4*k
            if h<base:
                dy=(h-base/2)*dist
                fp=-24*S(base-.15,base,h) if run else 12*S(.093,0,h)-22*S(base-.143,base,h)
                lift=0
            else:
                h=(h-base)/(1-base)
                # donor heel kick and knee drive between the last toe and next heel
                track=ankles(c,h)
                dy=dist*base*(.5-S(0,1,h))+.052*sin(2*pi*h)+track[1]*.135*sin(pi*h)
                lift=(.174 if run else .089)*sin(pi*h)**1.25*(1+.37*cos(pi*h))+.19*track[2]*sin(pi*h)
                fp=path(h,(0,-24 if run else -22),(.23,-58 if run else -33),(.76,3 if run else 17),(1,0 if run else 12))[0]
            foot=A([k*(.093 if run else .113),dy,.084+lift])
        if not gait:
            plant=1-S(.322,.567,t) if asleep else 1-step if k<0 else 1
            foot+=plant*A([.002*k,.035-.05*k,0])
            fy+=plant*(2 if k>0 else 6)
        if clip=='Attack' and k<0:
            foot[1]-=.568*step;foot[2]+=.128*sin(pi*step)
        if asleep:
            foot[1]-=(.260 if k==1 else .018)*S(.28,.692,t)
            foot[0]+=k*(.04 if k==1 else .072)*fall
            fp=(78 if k==1 else 28)*fall+(23 if k==1 else 14)*kick
            foot[2]+=(.298 if k==1 else .084)*kick
            fy+=k*(8 if k==1 else 18)*fall
        fr=turn(Z,fy)@turn(X,-fp)
        if asleep:
            # Roll on the rear edge until the foot is airborne. Blend back
            # to the old landing during the kick, never while planted.
            pin=1-(S(.32,.54,t) if k>0 else S(.604,.873,t))
            heel=A([0,.067,-.084])
            anchor=A([.185*k,.035-.095*k,0])+turn(Z,15 if k>0 else -7)@heel
            foot[:2]=smooth(foot[:2],(anchor-fr@heel)[:2],pin)
        sole=sole_points[s]@fr.T
        foot[2]+=-.084-sole[:,2].min()
        pole=turn(Z,fy)@turn(X,-90*S(.18,.61,t) if asleep else 0)@(-Y)
        # The rear knee opens beside the vent as the torso falls past it.
        if asleep and k<0:pole-=.30*X*S(.33,.56,t)*S(.785,.62,t)
        hip0=p[th]
        knee=ik(hip0,foot,pole,length(th,kn),length(kn,ft))
        setj(th,align(B[kn]-B[th],knee-hip0)@turn(Z,fy*.42),hip0)
        setj(kn,align(B[ft]-B[kn],foot-knee)@turn(Z,fy*.52),knee)
        setj(ft,fr,foot);setj(n+'Toe0',fr)
        for panel,facing in [('Apron',1),('Vent',-1),('Skirt',0)]:
            v=r[pel].T@(knee-hip0)
            a=np.degrees(np.arctan2(-v[1],-v[2]))
            if facing:a=facing*max(0,facing*a)*(.503 if gait and facing==1 else .85)
            else:a*=.55
            side=np.degrees(np.arctan2(v[0],np.hypot(*v[1:])))
            setj(panel+s,r[pel]@turn(Y,-side*.65)@turn(X,-a))
        if gait:
            p['Apron'+s]+=r[pel]@Z*(.021*S(.235,.387,-v[1]))
            p['Apron'+s]+=r[pel]@X*(k*.013*S(.28,.387,-v[1]))
            p['Apron'+s]-=r[pel]@Y*(.074*S(.05,.35,-v[1])+.036*S(.24,.35,-v[1]))
        p['Skirt'+s]+=r[pel]@X*(k*.010*S(.06,.33,abs((r[pel].T@(knee-hip0))[1])))
        for panel,facing in [('Apron',1),('Vent',-1)]:
            p[panel+s]-=r[pel]@Y*facing*(.012*S(.146,.33,-v[1]*facing))
    for j,k in [('Front',1),('SkirtBack',-1)]:
        thighs=[r[pel].T@(p['B_'+s+'_Calf']-p['B_'+s+'_Thigh']) for s,l in sides]
        angle=max(0,*[np.degrees(np.arctan2(-k*v[1],-v[2])) for v in thighs])
        setj(j,r[pel]@turn(X,-k*min(65,angle*(.46 if gait and k==1 else .62))))
        if gait and k==1:
            p[j]+=r[pel]@Z*(.045*S(31,60,angle))
            for (s,l),v in zip(sides,thighs):
                lift=.030*S(37,60,angle)*S(.34,.08,-v[1])
                if run:lift+=.013*S(31,60,angle)
                p['Apron'+s]+=r[pel]@Z*lift
        p[j]-=r[pel]@Y*(k*(.066+.027*S(36,55,angle) if gait and k==1 else .037)*S(11,51,angle))
    if asleep:
        p['SkirtBack']-=r[pel]@Y*.013*S(.51,.68,t)
    p[pel]=saved
    for s,k in sides:
        n='B_'+s+'_';cl=n+'Clavicle';sh=n+'UpperArm';el=n+'Forearm';tw=n+'ForearmTwist';hand=n+'Hand'
        setj(cl,r[ch]@turn(Z,24*fold if k<0 else 0));setj(sh,I)
        shoulder=p[sh]
        grip=center+(span if k<0 else 0)*D
        loose=free if k<0 else release
        other=shoulder+A([.142*k,-.277,-.41])
        if gait:
            swing=-cos(arm_phase)
            other=shoulder+A([-.145-.016*sin(arm_phase),-.151+(.279 if run else .255)*cos(arm_phase),
                              (-.367 if run else -.47)+(.207 if run else .154)*swing])
        if clip=='Fidget':other=smooth([-.24,-.331,.931],A([.245,-.379,1.124])+S(.947,1,fold)*A([.023,-.026,.022]),fold)
        if clip=='Hit':other=shoulder+A([-.185,-.15+.161*recoil,-.407])
        if asleep:
            throw=A([.362*k,-.20,.354 if k==1 else -.146])
            other=shoulder+smooth(throw,A([.128,-.473,-.079] if k==1 else [-.186,.398,-.097]),fall)
        opened=loose
        if not gait and loose:
            opened=S(0,.16,loose)
            loose=S(.11,1,loose)
            if k<0:
                if clip=='Fidget':other+=A([-.03,-.143,-.118])*sin(pi*fold)**2+A([-.065,-.130,.017])*S(.55,.82,fold)*S(1,.84,fold)
                if asleep or clip=='Hit':
                    grip=smooth(grip,A([-.212,-.343,1.011]),S(.045,.15,t) if asleep else S(.055,.175,t)*S(.772,.648,t))
                grip-=.134*Z*S(.95,1,opened)*(1-loose)
            else:
                grip+=A([.131,.084,.013])*S(.91,1,opened)*(1-loose)
        grip=smooth(grip,A(other),loose)
        axis=unit(smooth(D,unit((-X-.51*Y if not gait else -Y+.43*Z) if k<0 else -Y+.5*X),loose))
        pole=A([k*(.72+.65*poleShift),.95,-.80])
        if gait:pole=A([.6,.27,-.23]) if k==1 else A([-.24,.84,-.38])
        if clip=='Fidget' and k<0:pole=smooth(pole,A([-1.03,-1.64-1.1*S(.89,.95,fold),-1.49-2.2*S(.55,.78,fold)*S(1,.88,fold)]),fold)
        if clip=='Hit' and k==1:
            pole=smooth(pole,A([1.,-.51,-.39]),S(.02,.23,t)*S(.72,.49,t))
        if clip=='Fidget' and k==1:pole=smooth(pole,A([.91,.02,-.48]),fold)
        if asleep:pole=smooth(pole,A([.83*k,.15 if k>0 else -.24,-.14]),S(.12,.48,t))
        wrist=grip.copy()
        for it in range(7):
            elbow=ik(shoulder,wrist,pole,length(sh,el),length(el,hand))
            arm=unit(wrist-elbow)
            hr=frame(axis,arm)
            if loose>.01:
                hr=frame(unit(axis-loose*(axis@arm)*arm),arm)
            wrist=grip-hr@A([0,GRIP,-k*PAD])
        if clip=="Fidget" and k<0:
            reach=length(sh,el)+length(el,hand)-.005
            if np.linalg.norm(wrist-shoulder)>reach:
                wrist=shoulder+reach*unit(wrist-shoulder)
            elbow=ik(shoulder,wrist,pole,length(sh,el),length(el,hand))
            hr=turn(Y,-11*fold)@turn(Z,-.2*fold+4*S(.963,1,fold))@turn(X,-68*fold+S(.963,1,fold))@hr@turn(Y,-16*S(.89,1,fold))
        if gait and k==1:
            # Keep the palm frame continuous even when shaft and forearm align in projection.
            wave=cos(arm_phase-.1)
            back=(.079 if run else .037)-(.145 if run else .124)*wave
            outside=.305+.011*sin(arm_phase)-shoulder[0]
            elbow=shoulder+A([outside,back,-np.sqrt(length(sh,el)**2-outside**2-back**2)])
            hr=frame(D,-Z+.177*X)
            wrist=elbow+length(el,hand)*(turn(X,-18 if run else -13)@hr[:,1])
            p[weapon]=wrist+hr@A([0,GRIP,-PAD])
        if asleep:
            # At rest settle the left bracer, then the palms onto the ground.
            wrist-=Z*(.00448 if k>0 else 0)*rest
            hr=turn(X,(6.85 if k>0 else -2.72)*rest)@hr
        ru=align(B[el]-B[sh],elbow-shoulder)
        rf=align(B[hand]-B[el],wrist-elbow)
        rt=align(hr[:,1],wrist-elbow)@hr@R[hand].T
        setj(sh,ru);setj(el,rf,elbow);setj(tw,rt,elbow);setj(hand,hr,wrist)
        setj(n+'ForearmHinge',rf,elbow)
        if k<0:
            if gait:
                # Close the free knuckles across the thumb. The higher run swing
                # needs less roll and a little more flexion than the walk.
                # Roll the thumb across as the fist comes forward.
                lead=S(.36,-.50,cos(ph))
                curl=turn(Y,32+30*lead)@turn(X,-17)@turn(Z,-5) if run else turn(Y,70)@turn(X,-13)
                hr=hr@curl
            setj(n+'FingerBase',hr)
        for l in range(5):
            for j in range(3):
                bend=(k*[43,95,138][j] if l else -k*[6,28,44][j])*opened
                rot=turn(X,bend)
                if not l:
                    # Clear the wood before letting the thumb sweep out beside the index.
                    v=S(.12,.79,loose)
                    rot=turn(Z,-7*opened)@turn(Y,-k*[16,19,21][j]*opened)@rot
                    # Aim the thumb out from the palm, easing the last phalanx forward.
                    src=[[28,12,34],[1,21,34],[-34,21,21]][j]
                    dst=[[29,21,21],[14,34,11],[1,39,4]][j]
                    mirror=A([1,1,-k])
                    flat=align(mirror*src,mirror*dst)
                    rot=Rot.from_rotvec(v*Rot.from_matrix(flat@rot.T).as_rotvec()).as_matrix()@rot
                else:
                    relax=S(.35,1,loose)
                    if asleep:relax*=S(.08,.51,t)
                    rot=turn(Z,relax*(l-2.5)*1.85)@turn(X,-k*relax*(.55+l*.2)*[4,14,23][j])@rot
                if k<0 and opened and (not asleep or t<.44):
                    # Release the shaft with a cupped hand. Keep each fingertip
                    # at a different distance from the palm.
                    amount=S(.27,.44,t) if asleep else 0
                    if l:
                        bend=([30,54,74][j]-l*[2,3,4][j])*opened
                        if gait:bend=-[[16,47,87],[12,46,65],[18,57,67],[20,75,77]][l-1][j]
                        if clip=='Hit':bend*=1-.36*loose
                        if clip=='Fidget':bend-=S(.70,1,fold)*[-6,-4,4][j]
                        new=turn(Z,.65*(l-2.5)*opened)@turn(X,-bend)
                    else:
                        new=turn(Z,[4,-7,-13][j]*opened)@turn(X,-[11,21,24][j]*opened)
                        if gait:
                            new=align([[32,10,41],[3,11,44],[-24,24,30]][j],
                                      [[33,11,40],[0,10,43],[-38,16,-16]][j])
                    if not gait and loose<.1:
                        # Keep the last joint hooked as the shaft exits the palm.
                        if l:
                            lift=([34,68,85] if asleep else [15,39,66])[j]
                            new=turn(X,-lift*opened)
                        else:
                            new=turn(Z,-3*opened)@turn(X,[5,14,22][j]*opened)
                    rot=Rot.from_rotvec(amount*Rot.from_matrix(rot@new.T).as_rotvec()).as_matrix()@new
                setj(n+'Finger'+str(l)+str(j+1),hr@rot)
    return A([r[n] for n in names]),A([p[n] for n in names])
@lru_cache(None)
def cycle(c):
    q=np.arange(20)/20;f=(q+(.258 if c==4 else .725))%1
    d=sample('g',c,'L UpperArm',f)-sample('g',c,'R UpperArm',f)
    a=np.degrees(np.arctan2(d[:,1],d[:,0]))
    return np.clip([.074*(a@np.cos(2*pi*q)),.074*(a@np.sin(2*pi*q))],-12,12)
def ankles(c,h):
    return sample('g',c,'L Foot',(.258+.365+.635*h if c==4 else .725+.56+.44*h)%1)-[.12,0,.17]
sole_points={s:model['v'][model['w'][:,names.index('B_'+s+'_Foot')]>.95]-B['B_'+s+'_Foot'] for s,k in sides}
def skin(r,p):
    m=r@model['R'].transpose(0,2,1); d=p-np.einsum('jab,jb->ja',m,model['pos'])
    return np.einsum('vab,vb->va',(model['w']@m.reshape(len(names),9)).reshape(-1,3,3),model['v'])+model['w']@d
def fit(r,p,t):
    # Coupled inverse kinematics. Both hands stay on the helve. Fit the elbow
    # paths, the slip of the forward hand and the rotation of each palm.
    j=names.index(weapon)
    D,edge,cross=r[:,j].transpose(2,0,1)
    n=len(p)
    x=np.zeros((n,14));x[:,:3]=p[:,j]
    idx=lambda s,h:names.index('B_'+s+'_'+h)
    x[:,3]=np.sum((p[:,idx('R','Hand')]-p[:,j])*D,axis=1)
    for i,(s,k) in enumerate(sides):
        h=4+4*i
        angles_=[-22,-18,-53,-99,-139,-137,-66,-22] if not i else [6,28,-19,-61,-39,-20,-12,6]
        x[:,h]=np.deg2rad(np.interp(t,[0,.24,.42,.6,.81,1.,1.24,1.6],angles_))*.16
        x[:,h+1:h+4]=p[:,idx(s,'Forearm')]
        for v in [0,-1]:
            y=r[v,idx(s,'Hand'),:,1]
            x[v,h]=np.arctan2(-y@edge[v],y@cross[v])*.16
    x0=x.copy()
    # Let the haft find a natural angle on the return to guard.
    slack=np.maximum(S(1.019,1.264,t)*S(1.59,1.46,t),.48*S(0,.27,t)*S(.53,.32,t))
    def basis(x):
        d=x[:,12:14]*slack[:,None]*3.8
        rot=Rot.from_rotvec(d[:,0:1]*edge+d[:,1:2]*cross).as_matrix()
        return (rot@r[:,j]).transpose(2,0,1)
    def arms(x,i,s,k):
        D,edge,cross=basis(x)
        h=4+4*i
        a=x[:,h:h+1]/.16
        y=np.cos(a)*cross-np.sin(a)*edge
        hr=np.stack([D,y,np.cross(D,y)],2)
        wrist=x[:,:3]+(x[:,3:4]*D if i else 0)-hr@A([0,GRIP,-k*PAD])
        return p[:,idx(s,'UpperArm')],x[:,h+1:h+4],wrist,hr
    norm=lambda a:np.linalg.norm(a,axis=1,keepdims=True)
    wind=S(.246,.452,t)*S(.761,.608,t)
    strike=S(.699,.779,t)*S(.928,.86,t)
    goal=path(t,(0,-.10),(.691,.051),(.76,-.044),(.831,-.122),(1,-.208))[:,0]
    def residual(x):
        q=[(x[:,:3]-x0[:,:3])*[3.8,3,3.8],(x[:,3:4]-x0[:,3:4])*3.1,x[:,12:14]*.62,
           np.minimum(norm(x[:,:3]-.148*basis(x)[0]-p[:,names.index(ch)])-.255,0)*7,
           np.minimum(x[:,3:4]-.126,0)*26]
        for i,(s,k) in enumerate(sides):
            a,b,c,m=arms(x,i,s,k)
            u=b-a;v=c-b
            h=4+4*i
            q.append(((u[:,2]-goal)*strike*2.6)[:,None])
            if i:
                q.append((u-[-.234,-.07,.145])*wind[:,None]*4.3)
            else:
                q.append((u-[-.031,-.256,-.11])*wind[:,None]*3.8)
            # Accelerate the leading upper arm on the late drive, then allow the hook to coast.
            if i:
                q.append((u-path(t,(.62,-.165,-.024,.185),(.69,-.201,-.172,.119),(.754,.014,-.286,-.060),(.824,.054,-.251,-.133),(.914,.095,-.154,-.231)))*S(.618,.685,t)[:,None]*S(1.05,.94,t)[:,None]*7)
            q.extend([(norm(u)-.295)*48,(norm(v)-.273)*48,
                      (v-.273*m[:,:,1])*.75,(x[:,h:h+1]-x0[:,h:h+1])*.22,
                      (u-[k*.107,-.097,-.22])*.31,
                      np.maximum(0,u[:,2:]-.216*wind[:,None]-.055*strike[:,None]+.007)*9,
                      np.minimum(k*(b[:,0:1]-a[:,0:1])-.01+.246*wind[:,None],0)*6,
                      np.minimum(norm(b-p[:,names.index(head)])-.286,0)*5,
                      np.minimum(norm(c-p[:,names.index(head)])-.336,0)*7,
                      np.minimum(norm(.7*c+.3*b-p[:,names.index(head)])-.332,0)*9,
                      np.minimum(norm((b+c)*.5-p[:,names.index(head)])-.287,0)*6,
                      np.minimum(norm(c-p[:,names.index(ch)])-.286,0)*4,
                      np.maximum(0,norm(v-.273*m[:,:,1])-.116)*10])
        return np.hstack(q)
    # Use the block diagonal Jacobian plus first and second differences.
    stride=x.shape[1];m=x.size
    reg=np.kron(np.diff(np.eye(n),2,axis=0),np.diag([4,4,4,3]+[3.5,4,4,4]*2+[3.5,3.5]))
    reg=reg.T@reg
    cost=lambda x:np.sum(residual(x)**2)+x.ravel()@reg@x.ravel()
    for _ in range(32):
        v=residual(x);J=np.stack([(residual(x+dx)-v)*1e5 for dx in np.eye(stride)*1e-5],2)
        H=reg.copy()
        for i,d in enumerate(J.transpose(0,2,1)@J):
            a=slice(stride*i,stride*(i+1))
            H[a,a]+=d
        H.flat[::m+1]+=.22
        g=(np.einsum('nki,nk->ni',J,v).ravel()+reg@x.ravel())
        band=np.zeros((2*stride+1,m))
        for i in range(len(band)):band[i,:m-i]=H.diagonal(i)
        band[0,:stride]+=1e8;band[0,-stride:]+=1e8
        delta=solveh_banded(band,g,lower=True).reshape(x.shape)
        start=cost(x)
        for rate in [1,.5,.25,.125,.0625]:
            if cost(x-rate*delta)<start:break
        else:break
        x-=rate*delta
        if start-cost(x)<1.e-6:break
    for i,(s,k) in enumerate(sides):
        sh,el,tw,ha=[idx(s,l) for l in ['UpperArm','Forearm','ForearmTwist','Hand']]
        a,b,c,m=arms(x,i,s,k)
        for v in range(1,n-1):
            # keep the fingers in the hand frame
            for l,joint in enumerate(names):
                if joint.startswith('B_'+s+'_Finger'):
                    p[v,l]=c[v]+m[v]@r[v,ha].T@(p[v,l]-p[v,ha])
                    r[v,l]=m[v]
            p[v,ha]=c[v];p[v,el]=p[v,tw]=b[v];r[v,ha]=m[v]
            r[v,sh]=align(B[names[el]]-B[names[sh]],b[v]-a[v])
            r[v,el]=align(B[names[ha]]-B[names[el]],c[v]-b[v])
            r[v,tw]=align(m[v,:,1],c[v]-b[v])@m[v]@R[names[ha]].T
    p[1:-1,j]=x[1:-1,:3]
    r[:,j]=basis(x).transpose(1,2,0)
def releases(clip,r,p,t):
    from scipy.ndimage import gaussian_filter1d as soften
    j=names.index(weapon)
    for s,k in sides:
        prefix='B_'+s+'_'
        sh,el,tw,ha=[names.index(prefix+n) for n in ('UpperArm','Forearm','ForearmTwist','Hand')]
        children=[i for i,n in enumerate(names) if n.startswith(prefix+'Finger')]
        if clip=='Death':
            am=S(.112 if k==1 else .071,.21,t)*S(.84,.59,t)
        elif clip=='Hit':
            am=S(.067,.18,t)*S(.745,.613,t) if k<0 else np.zeros(len(t))
        else:
            am=np.zeros(len(t))
        if clip=='Death' and k<0:
            # Continuously transport the elbow pole through the change from palm up
            # to palm down. Interpolation of opposite poles can flip the elbow.
            for i in range(5,20):
                a=p[i,sh]
                c=p[i,ha]
                pole=path(t[i],(.167,-.43,.25,-.2),(.27,-.23,.16,-.58),(.413,-.38,-.22,-.48),(.667,-.60,-.27,-.078))
                p[i,el]=ik(a,c,pole,.295,.273)
        wp=p[:,ha].copy();ep=p[:,el].copy()
        wrist=soften(wp,1.35,axis=0);elbow=soften(ep,1.32,axis=0)
        rot=Rot.from_matrix(soften(r[:,ha],1.7,axis=0)).as_matrix()
        for i,u in enumerate(t):
            old=r[i,ha].copy()
            m=old.copy()
            a=p[i,sh]
            b=ep[i];c=wp[i]
            if clip in ('Death','Hit') and k<0 and (i in (1,2) or (clip=='Hit' and i in (22,23))):
                b=ik(a,c,b-a,.295,.273)
            if am[i]>0:
                c=smooth(c,wrist[i],am[i])
                b=ik(a,c,smooth(b,elbow[i],am[i])-a,.295,.273)
                m=Rot.from_matrix(smooth(old,rot[i],am[i])).as_matrix()
            A0=unit(c-b)
            delta=align(m[:,1],A0)
            d=Rot.from_matrix(delta).as_rotvec()
            limit=24 if clip!='Fidget' else 39
            if (clip=='Death' and i>=4) or (k<0 and clip=='Hit' and 2<i<22):limit=7
            adjust=Rot.from_rotvec(d*max(0,1-np.radians(limit)/max(1e-8,np.linalg.norm(d)))).as_matrix()
            m=adjust@m
            delta=m@old.T
            p[i,children]=c+(p[i,children]-wp[i])@delta.T
            r[i,children]=delta@r[i,children]
            r[i,ha]=m
            if (clip=='Death' and i<=2 or clip=='Hit' and (i<=2 or i>=22)) and k==1:
                for q,name in enumerate(names):
                    if name.startswith(('B_R_Hand','B_R_Finger')):
                        p[i,q]=c+delta@(p[i,q]-wp[i])
                        r[i,q]=delta@r[i,q]
            if k==1 and (clip!='Death' or i<=3):
                # Before release the wood shares the same swing as the grip.
                p[i,j]=c+delta@(p[i,j]-wp[i]);r[i,j]=delta@r[i,j]
            p[i,ha]=c;p[i,el]=p[i,tw]=b
            r[i,sh]=align(B[names[el]]-B[names[sh]],b-a)
            r[i,el]=align(B[names[ha]]-B[names[el]],c-b)
            r[i,tw]=align(m[:,1],c-b)@m@R[names[ha]].T
        if clip=='Death':
            # Spread the supination over the fall while leaving the grip frames alone.
            for _ in range(6):
                turns=Rot.from_matrix(r[1:,ha]@r[:-1,ha].transpose(0,2,1)).as_rotvec()
                for i in range(4 if k==1 else 3,23):
                    delta=Rot.from_rotvec(.28*(turns[i]-turns[i-1])).as_matrix()
                    p[i,children]=p[i,ha]+(p[i,children]-p[i,ha])@delta.T
                    r[i,children]=delta@r[i,children]
                    r[i,ha]=delta@r[i,ha]
                    m=r[i,ha]
                    r[i,tw]=align(m[:,1],p[i,ha]-p[i,el])@m@R[names[ha]].T

def guard(clip,t):
    # Stay planted throughout the loop and the fold. Hand off to the
    # original stroke before the lift, to the fall before the kick.
    if clip=='Attack':
        if t<.4:t+=.006*sin(2*pi*t/.4)
        u=1-S(0,.35,t)*S(1.6,1.24,t)
    elif clip=='Hit':u=1-S(0,.21,t)*S(.80,.54,t)
    elif clip=='Death':u=1-S(.01,.26,t)
    elif clip in ('Standing','Fidget'):u=1
    else:u=0
    fold=S(.28,1.04,t)*S(3.52,2.76,t) if clip=='Fidget' else 0
    return u*A([.004,.037,-.013]),u*(1-fold),fold

def brace(clip,r,p,t):
    # After the coupled solve, cant the trunk toward the pole. Keep both
    # palms and the shaft in world space. Re-bend the elbows to meet them.
    for i,time in enumerate(t):
        delta,lean,fold=guard(clip,time)
        if not np.any(delta):continue
        pos,rot=p[i],r[i]
        offset=delta.copy()
        for joint,amount in [(pel,0),(sp,.48),(mid,.83),(ch,1)]:
            j=names.index(joint)
            pos[j]+=offset
            rot[j]=turn(X,12*lean*amount)@rot[j]
            if joint!=ch:
                offset=pos[j]+rot[j]@(B[names[j+1]]-B[joint])-pos[j+1]
        j=names.index(ch)
        movement=lambda joint:pos[j]+rot[j]@(B[joint]-B[ch])-pos[names.index(joint)]
        shift=movement(neck)
        pos[names.index(neck):names.index(hair)+2]+=shift
        for s,k in sides:
            n='B_'+s+'_'
            cl,sh,el,tw,ha=[names.index(n+name) for name in ('Clavicle','UpperArm','Forearm','ForearmTwist','Hand')]
            offset=movement(n+'Clavicle')
            pos[cl:sh+1]+=offset
            pos[ha]+=fold*delta
            pos[[m for m,h in enumerate(names) if h.startswith(n+'Finger')]]+=fold*delta
            a,b,c=pos[sh],pos[el],pos[ha]
            elbow=ik(a,c,b+offset-a,length(n+'UpperArm',n+'Forearm'),length(n+'Forearm',n+'Hand'))
            pos[el]=pos[tw]=elbow
            rot[sh]=align(B[n+'Forearm']-B[n+'UpperArm'],elbow-a)
            rot[tw]=align(rot[ha,:,1],c-elbow)@rot[ha]@R[n+'Hand'].T
        pos[names.index(weapon)]+=fold*delta

def build(clip,trial=None):
    t=np.linspace(0,dur[clip],round(dur[clip]*30)+1)
    r,p=map(np.array,zip(*(pose(clip,v,trial) for v in t)))
    if clip=='Attack':fit(r,p,t)
    if clip in ('Hit','Fidget','Death'):releases(clip,r,p,t)
    if clip=='Death':
        j=names.index(weapon)
        p[:,j]+=S(.103,.171,t)[:,None]*S(.405,.211,t)[:,None]*[.073,-.123,.062]
    if clip in ('Walking','Jog'):
        for joint in ['Front','ApronL','ApronR','SkirtBack','SkirtL','SkirtR']:
            j=names.index(joint)
            def smooth_loop(frames):
                return sum(w*np.roll(frames,l,axis=0) for w,l in zip([.06,.22,.44,.22,.06],range(-2,3)))
            r[:-1,j]=Rot.from_matrix(smooth_loop(r[:-1,j])).as_matrix()
            if joint.startswith('Apron'):
                r[:-1,j]=Rot.from_matrix(smooth_loop(r[:-1,j])).as_matrix()
            r[-1,j]=r[0,j]
            if joint in ('Front','ApronL','ApronR'):
                # The two knees take turns lifting this panel. Soften the handover at the waist too.
                base=names.index(pel)
                q=r[:-1,base]
                local=np.einsum('nji,nj->ni',q,p[:-1,j]-p[:-1,base])
                p[:-1,j]=p[:-1,base]+np.einsum('nij,nj->ni',q,smooth_loop(smooth_loop(local)))
                p[-1,j]=p[0,j]
    brace(clip,r,p,t)
    # Bend the skin around the elbow bisector. Keep the exposed forearm in
    # the hinge plane and carry the wrist roll on the separate twist joint.
    for s,k in sides:
        sh,el,half,ha=[names.index('B_'+s+'_'+n) for n in ('UpperArm','Forearm','ForearmHinge','Hand')]
        p[:,half]=p[:,el]
        for i in range(len(t)):
            u=r[i,sh]
            bend=align(u@(B[names[ha]]-B[names[el]]),p[i,ha]-p[i,el])
            r[i,half]=Rot.from_rotvec(.5*Rot.from_matrix(bend).as_rotvec()).as_matrix()@u
            r[i,el]=bend@u
    for i in range(len(t)):
        h=skin(r[i],p[i])[:,2].min()
        if clip!="Jog":p[i,:,2]-=h
        j=names.index(weapon)
        wp=prop['v']@r[i,j].T+p[i,j]
        if clip in ('Dead','Death'):
            p[i,j,2]-=wp[:,2].min()*S(.68,.728,t[i] if clip=='Death' else 1)
            if clip=='Death' and t[i]>.73:p[i,j,2]+=.06*S(.73,.8,t[i])*S(.89,.8,t[i])
    return r,p,t
if __name__=='__main__':
    data={}
    for c in dur:
        r,p,t=build(c)
        print(c,len(t),t[-1],np.linalg.norm(np.diff(p,axis=0),axis=-1).max().round(3),flush=True)
        for n,d in zip(['R','p','s'],[r,p,t]):data[c+'|'+n]=d
    np.savez(P/'work/clips.npz',**data)
