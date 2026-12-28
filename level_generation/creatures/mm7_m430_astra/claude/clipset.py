"""The wight's clips of the Claude round -> work/claude/anim.glb (export/mm7_m430.glb with whole clips replaced; clips not named here keep their bytes).
Attack: real downward chop put on the own body (attack.solve), loose cloth solved over it (cloth.py). clipset.py [clip ...]"""
import sys
import numpy as np
import clips,attack,cloth
from clips import names,smooth
def calm_side(side):
    """keep only part of the sideways bend of the trunk after the hit: the blow stays in front of him"""
    from scipy.spatial.transform import Rotation
    for f in range(len(side['che'])):
        for M in ('che','pel'):
            Q=side[M][f];a=Rotation.from_matrix(Q).as_euler('ZXY',degrees=True);a[2]*=.55;side[M][f]=Rotation.from_euler('ZXY',a,degrees=True).as_matrix()
    n=len(side['che']);a=lambda x:np.full(n,x);R=side['R'];p,c,h=side['pel'],side['che'],side['head'];R['B_Pelvis']=p;R['B_Spine2']=R['B_R_Clavicle']=R['B_L_Clavicle']=c;R['B_Spine']=attack.mix(p,c,a(.37));R['B_Spine1']=attack.mix(p,c,a(.75));R['B_Neck']=attack.mix(c,h,a(.42));return side
clips.NECK=.015   # was .083: the corpse's neck was 47 % longer than the standing one
def face_him(r,v,part):
    """keep only a part of the head's turn away from the victim"""
    r,v=r.copy(),v.copy();h=names.index('B_Head');kin=[h]+[i for i in range(len(names)) if under(i,h)]
    for f in range(len(r)):
        d=(r[f,h]@r[0,h].T)@np.array([0,-1.,0]);a=np.degrees(np.arctan2(d[0],-d[1]));Q=clips.rz(-(1-part[f])*a);p=v[f,h].copy();r[f,kin]=Q@r[f,kin];v[f,kin]=p+(v[f,kin]-p)@Q.T
    return r,v
def chin_up(r,v,deg):
    """head (with ears, hair roots) pitched up about its own joint, so that the chin stays off the collar when the game turns the head 45 degrees and down"""
    r,v=r.copy(),v.copy();h=names.index('B_Head');kin=[h]+[i for i in range(len(names)) if under(i,h)]
    for f in range(len(r)):
        ax=r[f,h]@np.array([1.,0,0]);Q=clips.Rotation.from_rotvec(-np.radians(deg[f])*ax).as_matrix();p=v[f,h].copy();r[f,kin]=Q@r[f,kin];v[f,kin]=p+(v[f,kin]-p)@Q.T
    return r,v
BACK=(('B_Spine',5.),('B_Spine1',2.5))   # degrees
FADE=dict(Attack=((0,9,33,45),(1,0,0,1)),Hit=((0,4,15),(1,.3,1)),Death=((0,8),(1,0)))
def upright(r,v,w):
    """the native figure stands upright; the rig's trunk stoops (chest 34 mm, head 84 mm too far forward over the hem in the side outline). The trunk bends back at the waist, head and arms keep their directions, long hair goes with the back"""
    r,v=r.copy(),v.copy();ix=names.index;kin={k:[ix(k)]+[i for i in range(len(names)) if under(i,ix(k))] for k in ('B_Spine','B_Spine1','B_Head','B_R_UpperArm','B_L_UpperArm')}
    def turn(f,k,a):
        ax=r[f,ix('B_Pelvis')]@np.array([1.,0,0]);Q=clips.Rotation.from_rotvec(np.radians(a)*ax).as_matrix();j=kin[k];p=v[f,ix(k)].copy();r[f,j]=Q@r[f,j];v[f,j]=p+(v[f,j]-p)@Q.T
    for f in range(len(r)):
        if w[f]>1e-6:
            for k,a,fw in ARMS:
                j=kin[k];Q=clips.Rotation.from_rotvec(np.radians(w[f])*(r[f,ix('B_Pelvis')]@np.array([-fw,a,0]))).as_matrix();q=v[f,ix(k)].copy();r[f,j]=Q@r[f,j];v[f,j]=q+(v[f,j]-q)@Q.T
            for k,a in BACK:turn(f,k,-a*w[f])
            for k,a in (('B_Head',HEAD),('B_R_UpperArm',1.),('B_L_UpperArm',1.)):turn(f,k,a*sum(q for _,q in BACK)*w[f])
    return r,v
ARMS=(('B_L_UpperArm',6.5,7.),('B_R_UpperArm',3.8,0.))   # degrees about the depth axis and forward: free arm 40 mm in, knife arm 28 mm out at the sleeve (front outline)
HEAD=.72  # part of the bend the head gives back
def base(clip):
    t,r,v=clips.animation(clip);r0,v0=r,v;w=np.ones(len(t))
    if clip in FADE:a=attack.PchipInterpolator(*FADE[clip]);w=a(np.clip(np.arange(len(t)),0,FADE[clip][0][-1]))
    r,v=upright(r,v,w)
    d=[cloth.hair_lie(t,*q) for q in ((r0,v0),(r,v))]   # what the bend changes between head and back goes into the hair, its own motion stays
    for n in ('LockNape','LockCollar','Lock'):
        i=names.index(n);R=np.einsum('tij,tkj->tik',d[1][0][:,i],d[0][0][:,i]);r[:,i]=np.einsum('tij,tjk->tik',R,r0[:,i]);v[:,i]=v0[:,i]+d[1][1][:,i]-d[0][1][:,i]
    return t,r,(v if clip in ('Dead','Death') else cloth.pin(r,v))
def Standing():t,r,v=base('Standing');r,v=cloth.hair_off(t,r,v,loop=True);r[-1],v[-1]=r[0],v[0].copy();return t,r,v
THROUGH=(18.6,20.5,23.5,28,40);PAST=((19,(-0.72,-0.12,-0.66),(-0.62,-0.42,-0.7)),(21.5,(-1.5,0.27,-0.68),(-1.4,-0.03,-0.72)),(23.5,(-0.62,0.45,-0.74),(-0.56,0.15,-0.78)),(25.2,(-0.61,0.36,-0.78),(-0.50,0.02,-0.86)),(28.5,(-0.52,0.0,-0.86),(-0.37,-0.46,-0.81)),(32,(-0.47,-0.10,-0.87),(-0.31,-0.63,-0.71)),(36,(-0.48,-0.08,-0.87),(-0.35,-0.56,-0.75)),(39.5,(-0.5,-0.05,-0.86),(-0.4,-0.42,-0.86)))   # frame, upper arm, forearm: swings through, hangs back, comes forward. The forearm always stays in front of the upper arm, else the elbow bends the wrong way and the whole arm turns over
REST=((24,32.5),(32,45.5))   # after the hit: source frame at 25 and 33. He does not wait in the end position
TAIL=(-.85,.6,0.,31.,.1,.62)   # hanging end of the knife sleeve: sideways at the turn (frame 22), sideways and back on the way home, that frame, how far it hangs along the arm
FREE_U=[(.30,-.85,-.30),(.30,-.92,-.12),(.55,-.80,-.05),(.98,-.12,.02),(.98,.05,-.04),(.90,.22,-.32),(.90,.22,-.32)];FREE_F=[(.05,-1.,.0),(.05,-1.,.12),(.25,-.95,.15),(.97,-.22,.06),(.97,-.10,-.02),(.72,-.55,-.25),(.72,-.55,-.25)]
LOAD=(26.,.24)   # lean back before the blow: degrees, metres
STREAM=np.array([(40,35,30,25,20),(66,55,42,34,28),(80,68,54,42,34),(108,88,58,34,24),(60,50,36,22,14),(0,0,0,0,0)],float)   # hem .. rope, frames 0 16 18.5 22.5 27 45: m430ae2 and af2, the robe streams back and up behind him
def rise(i,up,down,late=.45,slow=.8):
    """(n,5) weights, the hem later than the rope"""
    k=np.array([4,3,2,1,0.]);return smooth((i[:,None]-up[0]-late*k)/(up[1]-up[0]))*smooth((down[1]+slow*k-i[:,None])/(down[1]-down[0]))
def open_hand(O,w,wrist=.85,curl=0.):
    """free hand stretched in line with the forearm, claws spread; the bind pose lets the fingers hang"""
    F=O['R']['B_L_Forearm'];H=O['R']['B_L_Hand']=attack.mix(O['R']['B_L_Hand'],F,wrist*w)
    for d in range(1,5):
        for j,a in ((0,46.),(1,60.),(2,66.)):O['R'][f'B_L_Finger{d}{j}']=np.stack([h@clips.rx(-a*(1-curl*(j>0))*x)@clips.rz((d-2.4)*5*x) for h,x in zip(H,w)])
def raw(clip,u=None):
    """former body track of a clip as an override, retimed by u"""
    clips.OVERRIDE.pop(clip,None);t,r,v=clips.animation(clip);n=len(t);i=np.arange(float(n))
    if u is not None:v=np.stack([attack.CubicSpline(i,v[:,k])(u) for k in range(v.shape[1])],1);r=np.stack([attack.Slerp(i,attack.Rotation.from_matrix(r[:,k]))(u).as_matrix() for k in range(r.shape[1])],1)
    g=names.index;return dict(pos=v[:,0]-clips.rest[0],pel=r[:,0],che=r[:,g('B_Spine2')],head=r[:,g('B_Head')],R={k:r[:,g(k)].copy() for k in names if k.startswith('B_') and 'Finger' not in k and k not in('B_L_Thigh','B_R_Thigh','B_L_Calf','B_R_Calf','B_L_Foot','B_R_Foot')})
def aim(O,s,U,F,roll,w):
    """arm by directions (n,3) with weight w (n), hand keeps its angle to the forearm"""
    R=O['R'];f='B_%s_'%s;rel=np.einsum('tji,tjk->tik',R[f+'Forearm'],R[f+'Hand']);G=attack.fore(attack.unit(F),np.broadcast_to(roll,F.shape));R[f+'UpperArm']=attack.mix(R[f+'UpperArm'],attack.upper(attack.unit(U),attack.unit(F)),w);R[f+'Forearm']=attack.mix(R[f+'Forearm'],G,w);R[f+'ForearmTwist']=R[f+'Forearm'];R[f+'Hand']=np.einsum('tij,tjk->tik',R[f+'Forearm'],rel)
def Attack():
    i=np.arange(46.);bell=lambda c,l,r:np.where(i<c,np.exp(-((i-c)/l)**2),np.exp(-((i-c)/r)**2))
    def arms(s,up,fo):
        """right: the elbow leads, the forearm stays raised until the stab lands and opens through it; left: thrown out to his side after the hit, never behind the back"""
        if s=='R':
            k=np.interp(i,[0,8,13,16,18,20,23],[0,0,20,46,40,16,0]);inn=np.stack([clips.rz(a) for a in np.interp(i,[0,9,14,18,21,26],[0,0,8,17,10,0])]);up,fo=[np.einsum('tij,tj->ti',inn,q) for q in (up,fo)];ax=np.cross(fo,[0,0,1.]);ax=attack.unit(ax);out=[]
            for f in range(46):out.append(clips.Rotation.from_rotvec(np.radians(k[f])*ax[f]).as_matrix()@fo[f])
            up=attack.unit(up+np.outer(np.interp(i,[0,12,16,18,21,25],[0,0,.10,.22,.12,0]),[0,-.6,.8]));fo=np.array(out)
            w=np.interp(i,THROUGH,[0,.45,1,1,0]);w=(w*w*(3-2*w))[:,None];pu,pf=[attack.unit(attack.PchipInterpolator([q[0] for q in PAST],[q[m] for q in PAST])(np.clip(i,19,39.5))) for m in (1,2)];up,fo=attack.unit((1-w)*up+w*pu),attack.unit((1-w)*fo+w*pf);q=smooth((i-17.5)/2.5)*smooth((41-i)/5);q=q[:,None];return up,fo,(1-q)*np.array([0,-.35,-1.])+q*np.stack([-.45*smooth((i-21)/4),-fo[:,2],fo[:,1]],1)   # as on the sprite after the hit: the arm swings on down past the right hip, the blade points behind him
        # free arm of the sprite: palm forward at shoulder height in the draw, thrown out level to his side at the blow, then sinking
        w=attack.PchipInterpolator([0,4,9,14,24,32,39,45],[0,.45,1,1,1,.78,.50,0])(i)[:,None];g=[0,9,13,17.5,21.5,27,45];U=attack.PchipInterpolator(g,FREE_U)(i);Q=attack.PchipInterpolator(g,FREE_F)(i);return attack.unit((1-w)*up+w*attack.unit(U)),attack.unit((1-w)*fo+w*attack.unit(Q))
    clips.OVERRIDE['Attack']=calm_side(attack.solve('dn',keys=((0,5.5),(6,10.9),(10.5,16.8),(13.4,20.),(18,25.1),(20.5,27.2),*REST,(45,62)),hip=(1,2.2,1),lean=15*bell(19.,4.2,7.)-LOAD[0]*bell(8.,4.4,3.4),push=(((-.27,-.06),(18.6,4.8)),((LOAD[1],-.03),(8.5,3.8))),cock=((0,0),(8,10),(14,28),(18,24),(21,4),(27,0),(45,0)),yaw=lambda a:np.where(a>0,a*.62,a),tweak=arms))
    open_hand(clips.OVERRIDE['Attack'],smooth((i-12)/5)*smooth((28-i)/6))
    t,r,v=base('Attack');r,v=face_him(r,v,np.interp(i,[0,8,13],[.7,.7,.38]));r,v=chin_up(r,v,19.5*bell(5.9,3.4,3.7));r,v=cloth.robe(t,r,v,line=lambda b,l:.8*b+.55*l,zeta=.85,w0=((0,9.5),(1,34)),drag=9.);r,v=cloth.fly(t,r,v,attack.PchipInterpolator([0,16,18.5,22.5,27,45],STREAM)(i),rise(i,(11.5,17.),(24.5,32.)),az=np.interp(i,[0,16,22,45],[-12,-12,-24,-10]));r,v=cloth.sleeves(t,r,v,hang=TAIL[4],grav=TAIL[5],bias={'L':np.array([.60,0,0])*np.exp(-((i-38)/4.5)**2)[:,None],'R':(np.array([TAIL[0],0,0])*np.exp(-((i-22)/2.5)**2)[:,None]+np.array([TAIL[1],TAIL[2],0])*np.exp(-((i-TAIL[3])/3.)**2)[:,None])});r,v=cloth.cords(t,r,v);r,v=cloth.hair(t,r,v);r,v=cloth.hair_off(t,r,v,hold=True);return (t,*cloth.ground(t,r,v))
LIFT=-18
def under(i,h):
    while i>=0:
        i=clips.parent[i]
        if i==h:return True
    return False
FLAT=(.052,.066,.070,.054,.020)
def corpse(r,v,cord=-6.5):
    """the lying pose of the former clip, the rope ends turned off the robe and everything set on the floor with the new hem"""
    r,v=r.copy(),v.copy()
    for k in ('FrontCordL','FrontCordR'):r[:,names.index(k)]=r[:,names.index(k)]@clips.rx(cord)
    h=names.index('B_L_Hand');Q=r[0,h]@clips.rx(LIFT)@r[0,h].T;p=v[0,h].copy();kin=[i for i in range(len(names)) if i==h or under(i,h)];r[:,kin]=np.einsum('ab,tibc->tiac',Q,r[:,kin]);v[:,kin]=p+(v[:,kin]-p)@Q.T   # the larger hand would hold the body off the floor
    for k,a in enumerate(FLAT):v[:,names.index(f'Skirt{k}0'),2]+=a   # front of the robe off its own lining
    side_=v.copy()
    for n_,a in (('LockNape',.3),('LockCollar',.7),('Lock',1.)):side_[:,names.index(n_),0]+=.045*a   # strands out from under the knife sleeve
    r,v=cloth.hair_off([0],r,side_,still=True,cloth=('RSleeve',),rounds=6)
    x,_=cloth.skin(r,v,[l for l in LABELS() if l not in cloth.SOFT]);d=names.index('Dagger');k=cloth.knife_v();low=min(x[...,2].min(),((k-0)@r[0,d].T)[:,2].min()+v[0,d,2]);v[...,2]+=.0004-low;print('corpse set on the floor by mm',round(-low*1000,1));return cloth.sleeve_floor([0],r,v)
def LABELS():return list(np.unique(np.load(attack.Path(attack.__file__).parents[1]/'work/claude/mesh0.npz')['m']))
def Dead():
    t,_,_=clips.animation('Dead');_,r,v=Death();return t,np.repeat(r[-1:],len(t),0),np.repeat(v[-1:],len(t),0)
DOWN=-77.;CORD=[15,19,42,5,1];BIAS=np.array([1.,0,0])
DOWN_AT=dict(back=(18,22),pelvis=(18,23),skull=(26,34),robe4=(18,23),robe3=(18,23),robe2=(18,22),robe1=(20,26),robe0=(21,28),arms=(18,24),rope=(24,34))   # when each part of the body arrives on the floor
FOLDUP=np.array([(30,28,26,24,20),(92,84,74,64,55),(128,116,102,92,84),(100,98,95,92,90),(90,90,90,90,90)],float)   # the open hem folds up over the pelvis for one beat of the fall
def Death():
    """thrown back by the blow with both arms up, down on the back, the robe comes after and falls; ends exactly in the corpse of the former clip, so Dead stays as it is"""
    from donor import load
    clips.OVERRIDE.pop('Death',None);t,r0,v0=clips.animation('Death');n=len(t);i=np.arange(float(n));r0,v0=corpse(r0[-1:],v0[-1:]);E,pe=r0[-1],v0[-1,0];e=smooth((i-22)/14)
    keys=((0,9.5),(3,12),(8,16),(14,20.5),(22,30),(34,40),(44,46));_,q=load('kd');g,d=np.array(keys).T;u=attack.PchipInterpolator(g,d)(i);A=(q['rf']+q['lf'])/2-q['hip'];A=attack.CubicSpline(np.arange(len(A)),A)(u);leg=np.degrees(np.unwrap(np.arctan2(A[:,1],-A[:,2])));leg=leg-leg[0]*(1-smooth(i/8));leg=np.where(leg<-80,-80+.3*(leg+80),leg);leg=leg+(DOWN-leg)*smooth((i-15)/5)   # the hem goes to the floor right after the back
    def flail(s_,up,fo):
        """m430da0, db0: while the back drops, both arms stay up for a moment, free hand open"""
        w=(smooth((i-6)/6)*smooth((23-i)/6))[:,None]*.9;g=1 if s_=='L' else -1;U=np.array([g*.62,-.30,.72]);Q=np.array([.12,-.10,.98]) if g>0 else np.array([-.35,-.45,.80]);return attack.unit((1-w)*up+w*U),attack.unit((1-w)*fo+w*Q),(1-w)*np.array([0,-.35,-1.])+w*np.array([0,-1.,.15])
    back=smooth(i/26);O=attack.solve('kd',keys=keys,n=n,ends=(5,0),gaze=.6,to=(E,pe,e),to_arms=np.maximum(e,smooth((i-15.5)/8)),legs=.5,sm=.8,tweak=flail);O['pos'][:,1]+=(pe[1]-O['pos'][:,1])*(back-0)*(1-e);z=smooth((i-12)/9);O['pos'][:,2]+=(pe[2]-1.04-O['pos'][:,2])*z;O['fall']=np.maximum(smooth((i-10)/11),e)   # head, neck and hair turn together, done when the back lands
    O['fall'][i>=36]=1;O['throw']=smooth(i/8)*smooth((24-i)/12)*.7;clips.OVERRIDE['Death']=O
    t,r,v=base('Death');k=smooth(i/5);r,v=cloth.robe(t,r,v,keep=k,zeta=.8,w0=((0,12.5),(1,34)),L=leg,flat=.45+.6*smooth((i-13)/8),side=1-smooth((i-6)/8));r,v=cloth.sleeves(t,r,v,w=k,bias={'R':BIAS*np.exp(-((i-16.5)/2.6)**2)[:,None],'L':np.array([0.45,0,0])*np.exp(-((i-25)/4.0)**2)[:,None]});r,v=cloth.cords(t,r,v,w=k*smooth((33-i)/8),clear=np.interp(i,[0,10,15,19,30],CORD),low=np.interp(i,[0,12,20],[180,90,CORD[3]+3]))
    r,v=cloth.fly(t,r,v,attack.PchipInterpolator([0,13,16.5,20,45],FOLDUP)(i),.8*rise(i,(9.,14.5),(17.5,21.5),late=.3,slow=.25),az=180.)
    dv=v[:,0]-pe;goal=(np.broadcast_to(E,r.shape),v0[-1][None]+dv[:,None]*0);r,v=cloth.blend((r,v),goal,smooth((i-23)/13),('Skirt','Shreds','FrontCord'))
    r,v=cloth.blend((r,v),goal,smooth((i-27)/9),tuple(names));lie=smooth(i/4)*smooth((20-i)/7);r,v=cloth.hair_lie(t,r,v,lie);r,v=cloth.hair_off(t,r,v,sigma=1.,hold=True,w=smooth((23-i)/5));r,v=cloth.body_floor(t,r,v,only=('Wrap','Skull','Belt','Knot','Throat','Ear'),knife=False);r,v=cloth.body_floor(t,r,v,skip=('Skirt','Under','Lining','Hair','Underhair','LTails','RTails','LFray','RFray','Ends','Tuft')+cloth.SOFT);r,v=cloth.sleeve_floor(t,r,v);r,v=cloth.ground(t,r,v);r,v=cloth.blend((r,v),goal,smooth((i-30)/6),tuple(names));R,V=cloth.tail_floor(t,r,cloth.pin(r,v));k=smooth((36-i)/5);r,v=cloth.blend((r,v),(R,V),k,('Shreds',));return (t,*cloth.settle(t,r,v,DOWN_AT,clips.parent))
HIT_F=[0,1.8,4,6.5,9.5,15]
HIT_LU=[(.4,-.7,-.2),(.45,-.75,.30),(.60,-.30,.72),(.92,-.28,.16),(.85,-.35,-.25),(.5,-.4,-.75)];HIT_LF=[(-.2,-.9,.3),(-.45,-.45,.78),(-.05,-.22,.97),(.45,-.50,.74),(.45,-.85,.25),(.1,-1.,-.1)]
HIT_RU=[(-.5,-.1,-.85),(-.80,-.15,-.55),(-.90,.02,-.42),(-.91,.12,-.38),(-.86,.12,-.48),(-.5,.0,-.86)];HIT_RF=[(-.2,-.95,-.1),(-.65,-.75,-.05),(-.72,-.62,-.32),(-.62,-.74,-.24),(-.50,-.85,-.15),(-.1,-1.,-.05)]
SWING=np.array([(10,10,10,10,10),(20,24,26,24,18),(70,58,42,30,20),(100,86,64,42,24),(84,72,52,34,20),(20,18,14,10,6)],float)   # frames 0 3 5 7.5 10 15, to the front: m430nd0, ne0, the dark torn underside shows
def Hit():
    """the former blow, started at once (peak on frame 4 instead of 6). Free hand before the face, thrown up, claws at shoulder height; the knife arm drops; the lower robe comes after and swings up to the front past the hips"""
    n=16;i=np.arange(float(n));u=attack.PchipInterpolator([0,1,2.5,4,7,15],[0,2.4,4.6,6,8.2,15])(i);O=raw('Hit',u);P_=lambda q:attack.PchipInterpolator(HIT_F,q)(i);w=smooth(i/1.8)*smooth((15-i)/5)
    aim(O,'L',P_(HIT_LU),P_(HIT_LF),np.array([0,-1.,-.35]),w);aim(O,'R',P_(HIT_RU),P_(HIT_RF),np.array([0,-.35,-1.]),w);low=np.exp(-((i-7)/3.)**2)*smooth((15-i)/4);O['pos'][:,2]-=.10*low;O['pos'][:,1]+=.05*low
    clips.OVERRIDE['Hit']=O;t,r,v=base('Hit')
    w=smooth(i/2)*smooth((15-i)/6);r,v=cloth.robe(t,r,v,line=lambda b,l:.7*b+.45*l,zeta=.8,w0=((0,11.),(1,34)),keep=w,drag=11.);r,v=cloth.fly(t,r,v,attack.PchipInterpolator([0,3,5,7.5,10,15],SWING)(i),rise(i,(1.6,5.6),(9.,13.),late=.25,slow=.35),az=np.interp(i,[0,4,8,15],[215,205,190,184]));r,v=cloth.sleeves(t,r,v,w=w);r,v=cloth.cords(t,r,v,w=np.minimum(1,i/1.5)*smooth((15-i)/6),clear=18.);r,v=cloth.hair(t,r,v);r,v=cloth.hair_off(t,r,v,hold=True);return (t,*cloth.ground(t,r,v))
LAG=dict(Walking=(1.5,2.),Jog=(6.,5.),Running=(6.5,5.5),Sprint=(9.,7.))
def lag(clip,t,r,v):
    """long hair in a run: held off the back by the speed (first number, degrees) and thrown up and down twice per cycle, later than the body, the tip last (second number)"""
    m,a=LAG[clip];r=r.copy();v=v.copy();u=t/t[-1];ch=['LockNape','LockCollar','Lock'];j=[names.index(n) for n in ch]
    for n,(g,late) in enumerate(((.25,.10),(.35,.16),(.55,.24))):
        an=g*(m+a*np.sin(4*np.pi*(u-late)));sw=g*.6*a*np.sin(2*np.pi*(u-late))
        for f in range(len(t)):
            ax=r[f,j[n]]@np.array([1.,0,0]);Q=clips.Rotation.from_rotvec(np.radians(an[f])*ax).as_matrix()@clips.rz(sw[f]);p=v[f,j[n]].copy()
            for q in j[n:]:r[f,q]=Q@r[f,q];v[f,q]=p+Q@(v[f,q]-p)
    return r,v
STEP=dict(Walking=(.076,14.),Jog=(.085,15.),Running=(.090,15.),Sprint=(.095,15.))
def step(clip):
    """the knees push the robe from inside, as on the native side frames (front edge +-30 mm at knee height, up to +-60 mm at the hem, twice per cycle): the front rail goes forward and turns towards the swinging leg, hem later than knee"""
    t,r,v=base(clip);A,turn_=STEP[clip];u=t/t[-1];r,v=r.copy(),v.copy();push=lambda c:np.exp(2.2*(np.cos(2*np.pi*(u-c))-1));mean=push(0)[:-1].mean();top=np.zeros(len(t))
    for k,(g,late) in enumerate(((.85,.13),(.90,.07),(1.,.02),(.62,.0),(.16,.0))):
        l,q=push(.27+late),push(.77+late);f=names.index(f'Skirt{k}0');b=names.index(f'Skirt{k}1')
        for j in (f,b):   # the former glide: one long wave per cycle, no step in it. A quarter stays
            y=(v[:,j,1]-v[:,0,1])[:-1];c1=np.exp(-2j*np.pi*u[:-1]);v[:,j,1]-=.75*2*np.real((y*c1).mean()*np.exp(2j*np.pi*u))
        v[:,f,1]-=A*g*(l+q-mean*1.1);v[:,b,1]+=.45*A*g*(push(.02+late)+push(.52+late)-2*mean);a=turn_*g*(q-l)
        rad=np.interp(cloth.Zs[k],[0,.18,.405,.67,.9],[.405,.255,.19,.152,.145]);v[:,f,0]-=.55*rad*np.sin(np.radians(a))
        for i in range(len(t)):r[i,f]=clips.rz(a[i])@r[i,f]
        if k==3:top=np.degrees(np.arctan2(A*g*(l+q-mean*1.1),.37))
    for s in 'LR':
        i=names.index('FrontCord'+s)
        for f in range(len(t)):r[f,i]=clips.rx(-max(0,top[f])*1.05)@r[f,i]
    r[-1],v[-1]=r[0],v[0].copy();r,v=cloth.hair_lie(t,r,v,0. if clip=='Walking' else 1.);r,v=lag(clip,t,r,v);r,v=cloth.hair_off(t,r,v,loop=True);r[-1],v[-1]=r[0],v[0].copy();return t,r,v
def Fidget():
    """he looks along the knife, held out at belt height, point down (m430fa0 to fd0); it never comes before the face"""
    O=raw('Fidget');n=len(O['pos']);i=np.arange(float(n));w=smooth((i-14)/20)*smooth((84-i)/24);sway=np.sin((i-34)*.16)*w;_,rs,_=clips.animation('Standing');g=names.index
    for k in ('UpperArm','Forearm','ForearmTwist','Hand'):
        S=rs[0,g('B_R_'+k)];O['R']['B_R_'+k]=np.stack([(clips.ry(13*a+2*b)@clips.rz(-14*a) if k=='UpperArm' else clips.rz(-26*a-3*b)@clips.rx(-3*a))@S for a,b in zip(w,sway)])
    clips.OVERRIDE['Fidget']=O;t,r,v=base('Fidget');
    r,v=chin_up(r,v,4.*np.exp(-((np.arange(len(t))-57)/16.)**2));return (t,*cloth.hair_off(t,r,v,hold=True))
def Walking():return step('Walking')
def Jog():return step('Jog')
def Running():return step('Running')
def Sprint():return step('Sprint')
if __name__=='__main__':
    todo=sys.argv[1:] or ['Standing','Walking','Jog','Running','Sprint','Attack','Hit','Fidget','Death','Dead'];attack.write({k:globals()[k]() for k in todo},'work/claude/anim.glb',src='work/claude/frozen1/anim.glb' if sys.argv[1:] else 'export/mm7_m430.glb')   # single clips: the others stay as they were frozen;print('written',todo)
