"""Copy of scripts/motion.py with a hook: OVERRIDE[clip] = dict(pos, pel, che, head, ua, fo, ha) replaces the body and arm tracks of a clip, and the sleeves,
robe, cords and hair are solved on top of it. Everything without an override is unchanged."""
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
import json
P=Path(__file__).resolve().parents[1]
OVERRIDE={}
HAIRSIDE=[.03,.03,0]   # the falling hair keeps this far to the left of the knife arm about frame 22
NECK=.083   # how far the lying head moves away from the chest; clipset.py lowers it
def deg(a):return float(np.degrees(a))
bones=json.loads((P/'work/bones.json').read_text())
names=list(bones)
parent=np.array([names.index(p) if p else -1 for p,v in bones.values()])
rest=np.array([v for p,v in bones.values()])
donors=np.load(P/'work/donors.npz')
durations=dict(Standing=3,Walking=1,Jog=.7,Sprint=.56,Running=22/30,Attack=1.5,Hit=.5,Fidget=3,Death=44/30,Dead=1)
stride=dict(Walking=1.82,Jog=2.399,Running=2.399,Sprint=3.795)
def rx(a):return Rotation.from_euler('x',a,degrees=True).as_matrix()
def rz(a):return Rotation.from_euler('z',a,degrees=True).as_matrix()
def ry(a):return Rotation.from_euler('y',a,degrees=True).as_matrix()
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
TURN=dict(Attack=120.,Fidget=120.)   # degrees, lower cuff of a raised arm; the sleeves of Hit and Death swing by themselves, a turn on top folds them
def cuff_shift(rot,raised,lower):
    # Axial shear flattens the hanging cloth without reversing the lip.
    return rot@np.array([0,.058+.271*lower,.033*lower])*raised
def track(k,u):
    a=donors[k]
    q=CubicSpline(a[:,0],a[:,1:])(u).reshape(-1,9,3)
    return q-q[0]
def source(clip,t):
    g=clip in stride
    u=t/t[-1]
    loop=clip=='Standing' or g
    if clip=='Attack':
        u=PchipInterpolator([0,8,12,16,18,23,30,45],[0,.144,.224,.305,.377,.5,.68,1])(t*30)
    key={'Attack':'A','Standing':'S','Fidget':'I','Hit':'H','Death':'Z'}.get(clip,'F')
    x=track(key,u)
    if g:x=.65*x+.35*track('L',u)
    if loop:x-=u[:,None,None]*x[-1]
    x=gaussian_filter1d(x,.82 if clip!='Death' else 1.1,axis=0,mode='wrap' if loop else 'nearest')
    x-=x[0]
    if clip!='Death':x-=u[:,None,None]*x[-1]
    return x
def animation(clip):
    O=OVERRIDE.get(clip)
    if clip=='Dead':
        _,M,V=animation('Death')
        return np.linspace(0,1,31),M[[-1]*31],V[[-1]*31]
    T=durations[clip]
    time=np.linspace(0,T,round(T*30)+1)
    src=source(clip,time)
    g=clip in stride
    run={'Walking':.25,'Jog':.68,'Running':.8,'Sprint':1}.get(clip,0)
    attack=clip=='Attack';death=clip=='Death';hit=clip=='Hit';idle=clip=='Fidget'
    out=[]
    previous={}
    for f,t in enumerate(time):
        u=t/T;ph=2*np.pi*u
        hip,c,h,sr,er,wr,sl,el,wl=src[f]
        def curve(fr,vals):return float(CubicSpline(fr,vals,bc_type='clamped')(f))
        def peak(x,w):return np.exp(-((f-x)/w)**2)
        def jab(*y):return curve([0,6,11,14,16,18,21,26,34,45],y)
        lean=run*17+(h[1]-hip[1])*(-18 if g else -23)
        twist=(sl[1]-sr[1])*(28 if g else 37)
        tilt=-h[0]*15
        bend=lean*.45
        yaw=twist*.44
        pos=hip*[.22,.16,.48]+[0,-run*.092,-.008*run]
        gaze=tilt*1.5
        nod=lean*.43
        drop=fall=0
        breath=np.sin(ph)
        if clip=='Standing':
            lean+=2.1*breath
            pos+=np.array([.003*breath,0,.009*breath])
            gaze+=4*np.sin(ph)*np.cos(ph)
            nod+=2*np.sin(ph)
        if g:
            lean+=run*6+5
            bend+=2*run
            pos[1]=-.028*run
            nod*=.42
        if attack:
            pos=hip*[.42,.61,.45]+[0,-.358*peak(20,4.7)+.063*peak(10,4),-.164*peak(20,4.6)+.041*peak(12,4)]
            bend=jab(0,-8,-11,6,16,19,12,10,8,0)
            yaw=jab(0,-9,-14,2,12,16,15,9,3,0)
            lean=-36*(h[1]-hip[1])+jab(0,-11,-24,-6,21,34,41,26,8,0)
            twist=jab(0,-20,-34,-8,15,28,30,19,5,0)
            nod=lean*.35
            gaze+=.28*twist*peak(10,5)
        if hit:
            kick=peak(6,3.8)*np.sin(np.pi*u)
            pos=[hip[0]*.15,.22*kick,-.085*kick]
            lean=-30*kick-29*h[1]*smooth(f/4)-3.2*peak(10,1.5);bend=-25*kick
            nod=lean*1.14
        if idle:
            listen=smooth(f/25)*smooth((49-f)/22)
            inspect=smooth((f-16)/22)*smooth((82-f)/27)
            gaze=-h[0]*50-20*inspect
            nod+=9*inspect-5*listen
            tilt-=6*listen
            lean+=4*listen
            pos[2]-=.015*listen
        if death:
            fall=float(smooth((f-7)/31))
            drop=float(np.clip(-hip[2]/.87,0,1))
            land=smooth((f-28)/12)
            fall=.61*fall+.19*drop+.20*land
            if f>=40:fall=1.
            throw=smooth(f/12)*smooth((36-f)/16)
            lean=-90*fall-throw*29+10*peak(33,4)
            bend=-90*fall-throw*6
            nod=-90*fall-throw*39+5*fall+16*peak(32,5)
            twist*=1-fall;yaw*=1-fall;tilt*=1-fall;gaze=0
            pos=[hip[0]*(1-fall)*.45,.51*fall+.16*hip[1]*(1-fall),-.885*fall**1.95]
        if O:
            pos=O['pos'][f];Q=O['pel'][f];bend=deg(np.arctan2(-Q[1,2],Q[2,2]));yaw=deg(np.arctan2(Q[1,0],Q[0,0]));Q=O['che'][f];lean=deg(np.arctan2(-Q[1,2],Q[2,2]));twist=deg(np.arctan2(Q[1,0],Q[0,0]));nod=deg(np.arctan2(-O['head'][f][1,2],O['head'][f][2,2]))
        if O and death:fall=float(O['fall'][f]);throw=float(O['throw'][f])
        settle=1-fall if death else 1-smooth(f/7)*smooth((45-f)/15) if attack else 1
        if not O:
            lean+=9*settle
            bend+=4*settle
            nod+=4*settle
        extra=10*peak(18.5,5) if attack else 0
        shoulder=rz(twist)@rx(lean)@ry(tilt)
        if attack and not O:
            # Compensate at the hips to keep the accepted world-space wrist path.
            for a,l in ((.37,.12),(.75,.11)):
                plane=rz((.6*yaw+.4*twist) if a==.37 else (.23*yaw+.77*twist))
                base=bend*(1-a)+lean*a
                pos+=plane@(rx(base)-rx(base+extra*a))@[0,0,l]
            lean+=extra
            nod+=.4*extra
        R=[];V=[]
        for i,k in enumerate(names):
            p=parent[i]
            M=R[p] if p>=0 else np.eye(3)
            v=V[p]+M@(rest[i]-rest[p]) if p>=0 else rest[i]+pos
            if k=='B_Pelvis':M=rz(yaw)@rx(bend)
            elif k=='B_Spine':M=rz(.6*yaw+.4*twist)@rx(.63*bend+.37*lean)
            elif k=='B_Spine1':M=rz(.23*yaw+.77*twist)@rx(.25*bend+.75*lean)
            elif k=='B_Spine2':M=rz(twist)@rx(lean)@ry(tilt)
            elif k.endswith('Clavicle'):
                M=shoulder
                v=V[p]+M@(rest[i]-rest[p])
            elif k=='B_Neck':
                v[2]-=.1392*fall**5
                v[1]+=NECK*fall**4
                if hit:v+=M@[0,-.012*kick,.024*kick]
                if attack:v+=M@[0,-.003*peak(9,7),.010*peak(9,7)]
                if attack or idle:
                    # Clear the high edge of the V during the downward look at peak spine twist.
                    v+=(M@[0,-.004,.016])*(peak(20,7) if attack else peak(19,11))
                M=rz(.45*twist+.55*gaze)@rx(.6*lean+.4*nod)
            elif k=='B_Head':
                M=rz(gaze)@rx(nod)@ry(tilt-(22*listen if idle else 0))@rz(53*fall**4)
            elif k=='LockCrown':
                # The hair underneath the occiput compresses against the floor.
                v[2]+=.022*fall**5
            elif k in ('LockNape','LockCollar','Lock'):
                lift=run*(6+2*np.sin(ph-1))+(2*peak(21,5) if attack else 0)
                if clip=='Standing':lift+=1.2*breath
                if hit:lift+=7*kick
                if death:lift=10*throw
                if k=='LockNape':
                    v=.44*v+.56*(V[names.index('B_Head')]+R[names.index('B_Head')]@(rest[i]-rest[names.index('B_Head')]))
                    v+=M@[0,.002,-.006]
                    # Keep the nape soft as the skull turns up against the spine.
                    v+=M@[0,.034,-.012]*np.clip((lean-nod)/33,0,1)
                if k=='LockCollar':
                    v+=M@[0,.006,-.003-.023*np.clip((lean-nod)/33,0,1)]
                if k=='Lock':
                    M=M@rx(lift)
                    v+=M@[0,-.013,-.012]*np.clip((lean-nod)/33,0,1)
                if death:
                    # Spread the hair sideways beside the head as the cheek touches down.
                    weight=smooth((fall-.69)/.31)
                    dest={'LockNape':[-.123,1.137,.104],'LockCollar':[-.154,1.062,.027],'Lock':[-.147,1.003,.027]}[k]
                    v=(1-weight)*v+weight*(np.array(dest)+[0,NECK-.083,0]+(np.array(HAIRSIDE)*np.exp(-((t*30-22.5)/3.)**2) if O else 0))
                    M=rz(-17*weight)@rx((lean+lift)*(1-weight)-90*weight)
            elif k.startswith('FrontCord'):
                swing=6+run*(6+4*np.sin(ph))+(2*breath if clip=='Standing' else 0)
                if attack:swing+=9*peak(24,4.5)
                if hit:swing+=-.56*bend+6*np.sin(np.pi*u)
                pitch=.44*bend-swing
                if death:
                    loose=smooth((f-34)/7.6)
                    pitch=(1-loose)*(bend-swing-16*throw)+loose*(-36+(2.6 if k.endswith('R') else 12.7))
                M=rz(yaw)@rx(pitch)
            elif k.startswith('Skirt'):
                z=rest[i,2];q=z/1.04;trail=(1-q)**1.5
                d=1 if k[-1]=='1' else -1
                rad=np.interp(z,[0,.18,.405,.67,.9],[.405,.255,.19,.152,.145])
                drift=run*.38+(.044-.015*run)*np.sin(ph+5.1*q)*min(1,run*4)
                life=.024*np.sin(ph+5*q) if g else 0
                if clip=='Standing':
                    drift=.014*breath
                    life=.009*np.sin(ph+3*q)
                lag=drift
                if attack:lag=.38*peak(26,7)+.09*peak(19,5.5)-.105*peak(10,5.5)-.176*peak(21,4.7)
                if hit:lag=-.14*kick
                if death:
                    # Paired front/rear rails bring the robe down around the thin torso.
                    billow=peak(19,7)*smooth(f/9)*smooth((39-f)/12)
                    M=rx(-90*fall+(25-40*q)*billow)
                    squeeze=smooth((f-34+1.5*(1-q))/6)
                    center=V[0]+rx(-90*fall)@[0,0,z-1.04]
                    center[1]-=.17*np.sin(q*np.pi)*billow
                    center[2]+=.16*billow*(1-q)
                    center[2]-=(.137-.06*q)*squeeze
                    # Keep the trailing bell full without levering the back up off the ground.
                    center[2]+=max(0,(rad+.018)*abs(M[2,1])+.015-center[2])*(1-squeeze)*smooth(f/11)
                    v=center+M@[0,-d*.49*(.953-.16*q)*squeeze,0]
                else:
                    M=rz(yaw*q*q+life*160*q)@rx(bend*q**3)
                    wave=run*.061*np.sin(ph+5*q)*np.sin(np.pi*q)
                    if attack:wave=.073*np.sin(np.pi*q)*peak(19,5)
                    v=rest[i]+np.array([pos[0]*q+life*q,pos[1]*q+lag*trail+wave,pos[2]*q])
                    if attack:v[0]+=.056*peak(12,4)*(1-q)
            elif k.startswith(('B_R_','B_L_','Shreds')):
                right=k.startswith('B_R') or k=='ShredsR'
                sign=-1 if right else 1
                sh,e,w=(sr,er,wr) if right else (sl,el,wl)
                if k.endswith('UpperArm'):
                    lift=(sh[1]-e[1])*38
                    spread=28+sign*(e[0]-sh[0])*32+(6*abs(np.sin(np.pi*u)) if idle else 0)
                    pitch=-7+93*(w[2]-e[2])
                    sweep=-sign*20+33*(w[0]-e[0])
                    roll=0;flex=0
                    if clip=='Standing':
                        spread+=.85*breath;pitch+=3*breath
                        lift+=3*breath
                    if idle and right:
                        v+=np.array([-.036,-.018,0])*inspect
                        lift+=86*inspect
                        spread+=6*inspect
                        pitch+=55*inspect
                        sweep+=24*inspect
                        roll=(10+26*np.sin((f-36)*.13))*inspect
                    if g:
                        pitch+=sign*8*np.sin(ph)+(1 if right else 8)*run
                        lift+=sign*10*np.sin(ph+.55)+(6 if right else 42)*run
                        spread+=(2 if right else -4)*run
                        sweep+=6*np.sin(ph-.8)+sign*10*run
                    if attack:
                        if right:
                            v[0]-=.017*peak(10,4)
                            lift=jab(0,24,16,19,57,73,55,26,6,0)-23*(e[1]-sh[1])
                            spread=jab(28,57,103,98,45,29,33,56,48,28)
                            spread+=8.2*peak(15,1.16)
                            lift-=7*peak(15,1.1)
                            pitch=jab(-7,39,97,105,87,23,-14,-20,-14,-7)+27*(w[2]-e[2])
                            sweep=jab(20,6,-3,3,6,7,6,1,5,20)
                            flex=jab(0,0,6,9,13,22,10,0,0,0)
                        else:
                            lift=jab(0,50,80,74,57,38,29,19,4,0)
                            spread=jab(28,19,14,28,46,61,67,48,32,28)
                            pitch=jab(-7,21,14,5,6,3,-8,-24,-17,-7)
                            sweep=jab(-20,-6,9,18,35,62,69,32,1,-20)
                    if hit:
                        spread+=kick*43;lift+=23*kick;pitch+=33*kick
                        sweep+=sign*kick*65
                    if death:
                        lift=lift*(1-fall)+fall*7-21*throw
                        spread=28+fall*52+29*throw+9*peak(7,4)*smooth(f/4)
                        openarms=smooth((f-18)/15)
                        sweep=-sign*20+sign*(92 if right else 71)*(.29*fall+.71*openarms)
                        pitch=pitch*(1-fall)+fall*(-2 if right else -4)+12*throw
                        roll=(90 if right else 83)*fall
                    pitch-=(1 if right else 5)*settle
                    sweep-=sign*(3 if right else 5)*settle
                    spread-=2*settle
                    if right:
                        flex+=8*settle
                    else:
                        spread+=4*settle
                        sweep+=2*settle
                        if death:spread+=4*np.sin(np.pi*fall)
                    M=rz(-29*fall**3 if not right else 0)@ry(-sign*spread)@rx(-lift)
                    fore=rz(sweep)@rx(-pitch)@ry(roll)
                    # Keep roll on the twist link. The wrist contributes only the last few degrees.
                    hand=fore@rx(-flex)
                    if death:
                        hand=rz(sweep)@rx(-pitch-flex+(20 if right else 6)*fall**6)@ry(roll-(4 if right else 1)*fall**6)
                    arms=(fore,hand,sign)
                if k.endswith('Forearm'):
                    M=arms[0]
                    if death:v[2]+=(.029 if right else .0325)*fall**5
                if k.endswith(('ForearmTwist','Hand')):M=arms[1]
                if death and k.startswith('B_L_Finger') and k[-2]!='0':
                    M=M@rx(-[14,17,18][int(k[-1])]*fall**3)
                if k.startswith('Shreds'):
                    # Solve the material swing in cuff space. The pendulum pivots
                    # inside the hanging lip so there is no one-frame correction at impact.
                    angle=-8.
                    if g:angle+=run*25+6*np.sin(ph-.95)
                    if attack:angle+=jab(0,28,63,79,77,64,28,-14,-9,0) if right else jab(0,14,21,17,10,2,-3,-9,-4,0)
                    if hit:angle+=26*np.sin(np.pi*u)**2
                    if idle and right:angle+=22*inspect
                    if clip=='Standing':angle+=4*breath
                    if death:
                        angle+=27*throw+12*fall
                        v[2]+=(.058 if not right else 0)*fall**4
                    raised=smooth((-R[p][2,1]-.23)/.68)
                    v+=cuff_shift(R[p],raised,.92)
                    M=R[p]@rx(angle)@ry(-sign*4)
                    if death:
                        M=rz((-12 if right else 36)*fall**4)@rx((-30 if right else 10)*fall**4)@M
            elif k.startswith(('Bend','Cuff','Low')):
                side=k[4] if not k.startswith('Low') else k[-1]
                fa=names.index('B_'+side+'_Forearm')
                a=R[names.index('B_'+side+'_UpperArm')]
                e=V[fa]
                rot=R[fa]
                raised=smooth((-rot[2,1]-.23)/.68)
                b=rot@rx(-90)
                if k.startswith('Bend'):
                    t=int(k[-1])/5
                    # Parallel transport first. Unwrap axial twist independently
                    # so a raised forearm cannot flip the elbow inside out.
                    axis=np.cross(a[:,2],b[:,2])
                    angle=np.arctan2(np.linalg.norm(axis),a[:,2]@b[:,2])
                    axis*=angle/max(1e-8,np.linalg.norm(axis))
                    delta=(Rotation.from_rotvec(axis).as_matrix()@a).T@b
                    spin=np.arctan2(delta[1,0],delta[0,0])
                    spin+=np.rint((previous.get(side,spin)-spin)/(2*np.pi))*2*np.pi
                    previous[side]=spin
                    M=Rotation.from_rotvec(axis*t).as_matrix()@a@rz(np.degrees(spin)*t)@rx(90*t)
                    bind=np.array([0,-.132*t*t,.129*(1-t)**2])
                    v=e+a[:,2]*bind[2]+rot[:,1]*bind[1]*(1-.058/.132*raised)-M@bind
                else:
                    M=rot
                    v=e+cuff_shift(rot,raised,float(k.startswith('Low')))
                    if k.startswith('Low') and raised>0 and clip in TURN:
                        # the lower cuff turns while it slides back, lowest point of the lip kept: a shift alone folds it over and its normals keep pointing the old way
                        M=rot@rx(TURN[clip]*raised);lip=np.array([np.sign(rest[i][0])*.155,-.13,.80])-rest[i];v=v+rot@lip-M@lip
            if O:
                if k=='B_Neck':v=V[p]+R[p]@(rest[i]-rest[p])
                if k in O['R']:M=O['R'][k][f]
                if k.endswith('Forearm'):arms=(M,O['R'][k[:4]+'Hand'][f],arms[2])
            V.append(v);R.append(M)
        out.append((R,V))
    ro,po=[np.array(a) for a in zip(*out)]
    for sign,side in ((1,'L'),(-1,'R')):
        foot=names.index('B_'+side+'_Foot')
        if g:
            # Virtual planted stride under the shroud. The cloth never follows the ankle.
            q=(time/T+.25*sign+.5)%1-.5
            width=.19 if run<.5 else .15
            x=np.clip((np.abs(q)-width)/(.5-width),0,1)
            po[:,foot,1]=stride[clip]*(q-np.sign(q)*.5*smooth(x))
            po[:,foot,2]=.067+.19*np.sin(x*np.pi/2)**2
            po[:,foot,0]=sign*.074
            po[:,foot-1]=(po[:,foot]+po[:,foot-2])*.5-[0,.09,0]
        elif not death:
            po[:,foot]=rest[foot]
            po[:,foot-1]=(po[:,foot]+po[:,foot-2])*.5-[0,.07,0]
    if attack or hit or idle or death:
        _,r,p=animation('Standing')
        for i in ([0] if death else [0,-1]):ro[i]=r[0];po[i]=p[0]
    # Let loose cloth catch up with quick arm turns. Filter in its parent's
    # local axes, preserving the attachment, all hand tracks and end poses.
    if attack or hit or death:
        for i,k in enumerate(names):
            if k.startswith(('Cuff','Low','Shreds','Bend')):
                side=k[4] if k.startswith('Bend') else k[-1]
                j=names.index('B_'+side+'_Forearm')
                if k.startswith(('Bend','Cuff')):continue
                sigma=1.52 if attack else 3.4 if hit else 2.3
            elif k.startswith('Skirt') and (attack or death):
                j=0
                sigma=1.0 if death else .92
            else:continue
            local=np.einsum('tji,tj->ti',ro[:,j],po[:,i]-po[:,j])
            smoothpos=gaussian_filter1d(local,sigma,axis=0,mode='nearest')
            if not k.startswith('Skirt'):
                # Half a key of inertia in the long side of the bell.
                delay=.48 if attack else .35 if death else .14
                smoothpos[1:]=(1-delay)*smoothpos[1:]+delay*smoothpos[:-1]
                if hit:
                    smoothpos[:,0]+=(1 if side=='L' else -1)*.032*np.exp(-((np.arange(len(time))-9)/3.2)**2)
                if side=='L' and (attack or death):
                    smoothpos[:,0]+=.039*np.exp(-((np.arange(len(time))-10.5)/3.2)**2)
                if attack and side=='R':
                    # The outside of the sleeve rolls sideways into the stab.
                    smoothpos[:,0]+=.025*np.exp(-((np.arange(len(time))-16)/3.7)**2)
            end=smooth(np.arange(len(time))/4)*smooth(np.arange(len(time))[::-1]/4)
            dp=np.einsum('tij,tj->ti',ro[:,j],smoothpos-local)
            if k.startswith('Skirt') and not death:dp[:,2]=0
            po[:,i]+=dp*end[:,None]
    return time,ro,po
