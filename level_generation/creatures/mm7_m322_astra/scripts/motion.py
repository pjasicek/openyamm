"""Sample FHP, level its reference pose, then solve the supports in world space."""
from bind import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicHermiteSpline

length=lambda k: np.linalg.norm(B[k]-H[k])
feet={sd:np.flatnonzero((v[:,2]<52)&(v[:,0]*s>0)) for sd,s in sides}
FHPtime={name:float(donor.clip_times(name)[-1]) for name,n in roles.values()}
def timing(role,f):
    clip,n=roles[role]
    p=f/n
    if role=='Fidget':
        start=96
        sec=np.clip((f-start)/30,0,FHPtime[clip])
        if 0<sec<FHPtime[clip]:return clip,sec
        return 'stand1',FHPtime['stand1']*((f if f<=start else f-start-71)/ (start if f<=start else n-start-71))
    if role=='Hit':return clip,min(f/30,.38)
    if role=='Death':return clip,min(f/30,FHPtime[clip])
    if role=='Dead':return clip,FHPtime[clip]
    return clip,FHPtime[clip]*p

def chain(k,m,rel,pole):
    a,b=B[k]-H[k],B[m]-H[m]
    l,h=length(k),length(m)
    d=np.clip(np.linalg.norm(rel),abs(l-h)+1,l+h-.5)
    u=unit(rel)
    x=(l*l-h*h+d*d)/(2*d)
    mid=x*u+np.sqrt(max(0,l*l-x*x))*unit(pole-u*(pole@u))
    return swing(a,mid),swing(b,d*u-mid)

def gait_ankle(sd,s,p,run,w):
    # A sole rolling over a fixed edge must also carry its ankle around that edge.
    stride,c,pitch=(2028,.349,46) if run else (1540,.557,33)
    phase=(p+(.05 if run else .54)+(.5 if s<0 else 0))%1
    foot=sd+'Foot'
    verts=v[feet[sd]]-H[foot]
    d=unit(B[foot]-H[foot])
    yaw=rz(-s*(11 if run else 8))
    def stance(t):
        theta=-(6 if run else 12)*ease(t,.115,0)+pitch*ease(t,.17 if run else .365,c+.058)
        r=rx(theta)@yaw
        pivot=verts[np.argmin(verts@r[2])]
        dy=((yaw-r)@pivot)[1]
        return r,np.array([s*(98 if run else 111),85+stride*(t-.5*c)+dy,-np.min(verts@r[2])])
    if phase<=c:return stance(phase)
    a,u=stance(c)
    b,l=stance(0)
    t=(phase-c)/(1-c)
    # Retain the source toe direction and its heel recovery in swing.
    j=71 if s>0 else 68
    q=w[j+1,:3,3]-w[j,:3,3]
    turn=np.degrees(np.arctan2(-q[2],-q[1]))-33
    env=sin(pi*t)**2
    r=rx(env*(.36*turn+(9 if run else 3)))@blend(a,b,ease(t,.04,.89))
    dy1=(u[1]-stance(c-.001)[1][1])*1000
    y=CubicHermiteSpline([c,1],[u[1],l[1]],[dy1,stride])(phase)
    y+=env*(.16*(w[j,1,3]-w[1,1,3]-y)+(-28 if run else -41))
    lift=(119 if run else 44)*sin(pi*t)**1.45
    if run:
        lift+=36*sin(pi*t)**2*ease(t,.51,.73)
        y+=41*sin(pi*t)*ease(t,.47,.79)
    lift+=env*(.29*(w[j,2,3]-w[1,2,3]+745))
    return r,np.array([u[0]+s*env*23,y,-np.min(verts@r[2])+lift])

def rotate_arm(sd,s,rel,pole,hand,r,curl,base):
    a,b,h=sd+'Arm',sd+'ForeArm',sd+'Hand'
    # Cap extension before the elbow locks. Twist follows only axial rotation.
    rel=unit(rel)*min(np.linalg.norm(rel),length(a)+length(b)-4.5)
    A,F=chain(a,b,base.T@rel,base.T@pole)
    A,F=base@A,base@F
    fore=unit(F@(B[b]-H[b]))
    right=axes[1]*[s,1,1]
    if hand is None:
        hand=swing(F@(axes[2]*[s,1,1]),fore)@F
        hand=rot(fore,-15)@hand
    def projected(u):return unit(u-(u@fore)*fore)
    before,after=projected(F@right),projected(hand@right)
    roll=np.degrees(np.arctan2(np.cross(before,after)@fore,before@after))
    r[a],r[b],r[h]=A,rot(fore,.61*roll)@F,hand
    r[sd+'Elbow']=blend(A,r[b],.5)
    r[sd+'Twist']=rot(fore,.925*roll)@F
    for i,digit in enumerate(digits):
        prev=hand
        for n,mul in enumerate((.76,1.,.51),1):
            k=sd+digit+str(n)
            if s<0:
                axis=unit(np.cross(B[k]-H[k],-right))
                prev=prev@rot(axis,curl*mul*[.32,.68,.85,1.,1.16][i])
            r[k]=prev
    return roll

def pose(role,f,w,clip,sec):
    n=roles[role][1]
    t=f/n
    run=role=='Jog'
    gait=run or role=='Walking'
    fall=role=='Death'
    hit=role=='Hit'
    gesture=clip=='Fidget4'
    # Transport through the fitted source frame, then remove the donor's relaxed lean.
    raw={k:w[j,:3,:3]@frame[k].T for k,j in src.items()}
    err=max(np.max(abs(raw[k]@frame[k]-w[j,:3,:3])) for k,j in src.items())
    assert err<1e-6
    delta={k:raw[k]@frame[k]@stand[j,:3,:3].T for k,j in src.items()}
    mix=ease(t,1,.42) if hit else 1.
    down=ease(sec,.59,1.26) if fall else 0
    base=I
    if fall:
        pitch=np.degrees(np.arctan2(-delta['Pelvis'][1,2],delta['Pelvis'][2,2]))
        base=rx((1-.90*down)*pitch-90*.90*down)
    sym=np.diag([-1,1,1])
    r={}
    for i,k in enumerate(['Pelvis','B_Spine','Ribs','Chest','B_Neck','B_Head']):
        turn=delta[k]
        if gesture:turn=sym@turn@sym
        if fall:
            r[k]=blend(base,turn,(.57-.47*down) if i else 0)
        elif gait:
            r[k]=rx((8 if run else -4) if i else 0)@blend(I,turn,.36 if i else .24)
        else:
            r[k]=blend(I,turn,mix*(.52 if hit else .41 if gesture else .94)) if i else I
    # Let the seat carry body weight. Ease the spine over the mass of the hair.
    settle=ease(sec,.95,1.43) if fall else 0
    if fall:
        for k,deg in zip(('Pelvis','B_Spine','Ribs','Chest'),(2.5,29.5,16.5,4)):
            r[k]=rx(deg*settle)@r[k]
    r['Hair']=rx(1.74*settle)@blend(r['Chest'],r['B_Head'],.12)
    root=H['Pelvis'].copy()
    if fall:root[1]=w[1,1,3]
    if hit:root[1]=.80*w[1,1,3]*mix
    if gait:root[0]=w[1,0,3]*.54
    goals={}
    caps=[]
    for sd,s in sides:
        a,b,h=sd+'Thigh',sd+'Shin',sd+'Foot'
        if gait:
            r[h],goals[sd]=gait_ankle(sd,s,t,run,w)
        else:
            r[h]=rz(-s*6)
            goals[sd]=np.array([s*136.,34,-np.min((v[feet[sd]]-H[h])@r[h][2])])
        rel=goals[sd]-(r['Pelvis']@(H[a]-H['Pelvis']))
        caps.append(rel[2]+np.sqrt((length(a)+length(b)-3)**2-np.sum((rel[:2]-root[:2])**2)))
    if gait:
        phase=(t+(.05 if run else .54))%.5
        wave=.5*(1+cos(4*pi*(phase-(.339 if run else .268))))
        level=(895+56*wave if run else 914+35*wave)+.09*w[1,2,3]
        root[2]=min(level,*caps)
    else:
        root[2]=min(root[2]-10,*caps)+mix*w[1,2,3]*(.62 if hit or gesture else 0)
    for sd,s in sides:
        a,b,h=sd+'Thigh',sd+'Shin',sd+'Foot'
        if fall:
            # Match the source fall and foot pitch. Use its folding trunk and leg vector
            # to drive knee flexion through impact, relaxing into a supine spread.
            j=71 if s>0 else 68
            target=base.T@(w[j,:3,3]-w[1,:3,3])
            bend=ease(sec,.53,.76)*ease(sec,1.28,.82)
            goals[sd]=np.array([s*(136+down*47),34+42*down-81*settle+(.52*target[1]-28)*bend,101+159*bend])
            r[h]=base@rx(24*down)@rz(s*(-6+26*down))
        rel=base@(goals[sd]-[0,0,(956 if fall else root[2])])-r['Pelvis']@(H[a]-H['Pelvis'])
        if not fall:rel[:2]-=root[:2]
        r[a],r[b]=chain(a,b,rel,base@np.array([s*.09,-1,0]))
        r[sd+'Knee']=blend(r[a],r[b],.5)
        r[sd+'Shoulder']=r['Chest']
    def fk():
        x={'Pelvis':root.copy()}
        for k in keys[1:]:
            p=parent[k]
            if p in r and p in x:x[k]=x[p]+r[p]@(H[k]-H[p])
        return x
    x=fk()
    if fall:
        # Locate the first point on the moving support hull before fitting the loaded arm.
        test=np.flatnonzero((abs(v[:,0])<190)|(v[:,2]<630))
        rr=np.array([r.get(k,base) for k in keys])
        xx=np.array([x.get(k,root) for k in keys])
        root[2]-=skin(rr,xx,test)[:,2].min()
        x=fk()
    rolls=[]
    for sd,s in sides:
        j=64 if s>0 or gesture else 58
        shift=w[j,:3,3]-w[1,:3,3]-(stand[j,:3,3]-stand[1,:3,3])
        if gesture and s<0:shift=sym@shift
        shoulder=x[sd+'Arm']
        if s<0:
            rest_rel=np.array([-108,-68,-477.])
            delta_arm=shift*np.array([.36,.74,.57])
            curl=19.
            if gait:
                delta_arm[1]-=42 if run else 0
                delta_arm[2]+= (126-.36*shift[1] if run else .19*abs(shift[1]))
                if run:delta_arm[1]-=119
            elif gesture:delta_arm*=.76
            elif hit:delta_arm=shift*[.78,.53,.49]*mix
            elif fall:
                delta_arm=(1-down)*shift*[.61,.55,.42]
                delta_arm+=down*np.array([-278,147,216])+[0,12*settle,0]
            rel=base@(rest_rel+delta_arm)
            pole_dir=base@np.array([-.31,.89-.67*down,-.64])
            handrot=None
        else:
            # The shaft tangent at the grip is crooked. Fit its lowest actual vertex
            # together with the elbow pole, with no free translation of the attachment.
            dy=-201.
            spread=319.
            lift=.65
            pitch=15.
            az=2.
            if gait:
                dy+=.30*shift[1]
                spread+=24 if run else 9
                lift+=(121 if run else 40)+.34*shift[2]
                pitch+=(.041*shift[1]-9 if run else .035*shift[1])
                az+=4
            if hit:
                lift+=.53*shift[2]*mix
                dy+=.21*shift[1]*mix
                spread+=.22*abs(shift[0])*mix
                pitch-=.033*shift[2]*mix
            if fall:
                lift+=(1-down)*.20*shift[2]
                spread+=down*241
                az+=down*92
                dy+=down*292
                pitch-=down*6
            desired=rz(az)@rx(pitch)@np.array([[0,1,0],[0,0,-1],[-1,0,0.]])
            desired=rx(4.68*down)@desired
            handrot=base@desired@basis3.T
            h=lift-(pole@desired[2]).min()
            wrist=np.array([spread,dy,h])
            if fall:
                wrist[2]+=down*128
                wrist=base@(wrist-[0,0,956])+root+[0,0,81*settle]
            rel=wrist-shoulder
            pole_dir=base@np.array([.33,1-.94*down,-.77])
            curl=0
        rolls.append(rotate_arm(sd,s,rel,pole_dir,handrot,r,curl,base))
    r['Sword']=r['LeftHand']
    return np.array([r[k] for k in keys]),root,rolls,err

def forward(rr,root):
    x=np.empty((len(rr),len(keys),3))
    x[:,0]=root
    for i,p in enumerate(par[1:],1):x[:,i]=x[:,p]+rr[:,p]@(heads[i]-heads[p])
    return x
def ground(rr,xx):
    heights=[]
    ids=np.flatnonzero((z<125)|(z>760))
    for r,x0 in zip(rr,xx):
        heights.append(skin(r,x0,ids)[:,2].min())
    xx[:,:,2]-=np.array(heights)[:,None]

def solve(role):
    clip,n=roles[role]
    cyc=role in ('Standing','Walking','Jog','Fidget')
    seq=[timing(role,f) for f in range(n+1)]
    samples=[source(k,s) for k,s in seq]
    line=[pose(role,f,w,k,s) for f,(w,(k,s)) in enumerate(zip(samples,seq))]
    rr,root,rolls,err=map(np.array,zip(*line))
    sigma={'Standing':.7,'Walking':.63,'Jog':.57,'Fidget':1.5,'Hit':1.12,'Death':1.42}[role]
    def smooth(a):
        if cyc:
            g=gaussian_filter1d(a[:-1],sigma,axis=0,mode='wrap')
            return np.concatenate((g,g[:1]))
        g=gaussian_filter1d(a,sigma,axis=0,mode='nearest')
        g[0]=a[0]
        if role=='Hit':g[-1]=a[-1]
        return g
    U,_,Vt=np.linalg.svd(smooth(rr))
    fit=U@Vt
    if role in ('Walking','Jog'):
        for i,k in enumerate(keys):
            if k.endswith(('Foot','Shin','Thigh','Knee')):
                fit[:,i]=Rotation.from_matrix(.62*rr[:,i]+.38*fit[:,i]).as_matrix()
        fit[-1]=fit[0]
    else:root=smooth(root)
    xx=forward(fit,root)
    if role not in ('Walking','Jog'):ground(fit,xx)
    else:
        for i,(r0,x0) in enumerate(zip(fit,xx)):
            low=min(skin(rr[i],forward(rr[i:i+1],root[i])[0],ids)[:,2].min() for ids in feet.values())
            xx[i,:,2]+=low-min(skin(r0,x0,ids)[:,2].min() for ids in feet.values())
    if cyc:xx[-1]=xx[0]
    return fit,xx,rolls,err.max()

staff_points,staff_tri=staff()
staff_points*=1000
def stick(r,x):return staff_points@(r[J['Sword']]@staff_axes).T+x[J['Sword']]
def angles(r,x,sd):
    a,e,w,m,ind,pink=[x[:,J[sd+k]] for k in ('Arm','ForeArm','Hand','Middle1','Index1','Pinky1')]
    fore=unit(w-e)
    across=unit(ind-pink)
    dorsal=unit(np.cross(across,m-w))*(-1 if sd=='Left' else 1)
    return np.degrees(np.stack([np.arccos(dot(unit(e-a),fore).clip(-1,1)),np.arcsin(dot(fore,across)),
             np.arcsin(dot(fore,dorsal)),np.arccos(dot(fore,r[:,J[sd+'Twist']]@unit(H[sd+'Hand']-H[sd+'ForeArm'])).clip(-1,1))],1))
def span(a):return np.array([a.min(0),a.max(0)]).round(2).T.tolist()

if __name__=='__main__':
    data=dict(v=v/1000,h=heads/1000,basis=frames,weights=weights,names=keys,parent=par,tri=T,tag=tags,tone=tone)
    for role,(_,n) in roles.items():
        if role=='Dead':
            for key in ('R','X'):data[role+key]=np.repeat(data['Death'+key][-1:],n+1,axis=0)
            continue
        r,x,rolls,err=solve(role)
        rod=np.array([stick(a,b)[:,2].min() for a,b in zip(r,x)])
        print(role,'rod',span(rod),'roll',span(rolls),'dev',span(angles(r,x,'Left')),'right',span(angles(r,x,'Right')),
              'head',span(x[:,J['B_Head'],2]),flush=True)
        data[role+'R'],data[role+'X'],data[role+'err']=r,x/1000,err
    np.savez(W/'motion.npz',**data)
