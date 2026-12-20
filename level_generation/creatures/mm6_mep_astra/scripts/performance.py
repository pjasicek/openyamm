"""Fitted world motion. Curves are sampled in actual donor frames, time is in 60 Hz ticks."""
from skeleton import *
from audition import source
from functools import lru_cache

roles=dict(Standing=120,Walking=48,Walk2=54,Jog=43,Running=36,Sprint=36,Fidget=240,Attack=86,Cast=86,Hit=30,Death=109,Dead=60)
stride=dict(Walking=1260,Walk2=1374,Jog=2205,Running=2580,Sprint=4098)
sources=dict(Standing='dookmilitia Standing',Walking='guard Walking',Walk2='guard Walking',
             Jog='guard Running',Running='guard Running',Sprint='guard Running',Fidget='guard Fidget',
             Attack='lichking AttackMelee',Cast='lichking ResurrectSpell',Hit='dookmilitia Hit2',Death='dookmilitia Death')
@lru_cache(None)
def capture(key):
    actor,clip=key.split()
    m=model(actor)
    t,w,p,a,g=source(m,clip)
    rest_axis=source(m,'Standing')[3][0]
    return p*1000,a@rest_axis.swapaxes(1,2)
def take(role):
    p,r=capture(sources[role])
    n=roles[role]
    tick=np.arange(n+1)
    at=tick*(len(p)-1)/n
    if role=='Attack':
        at=PchipInterpolator([0,17,34,48,57,63,69,76,86],[0,2.4,6,9,11.1,12.85,15.2,21,30])(tick)
    if role=='Cast':
        at=PchipInterpolator([0,15,32,49,56,63,69,77,86],[0,3,9,19,29,36,39,45,60])(tick)
    if role=='Death':
        at=PchipInterpolator([0,11,24,36,49,60,74,92,109],[0,4,8,13,18,22,27,34,39])(tick)
    loop=role in stride or role=='Standing'
    def resample(values):
        values=values.copy()
        if loop:values[-1]=values[0]
        a=CubicSpline(np.arange(len(p)),values,bc_type='periodic' if loop else 'not-a-knot')(at)
        if loop:
            b=gaussian_filter1d(a[:-1],.84,axis=0,mode='wrap')
            return np.concatenate([b,b[:1]])
        return gaussian_filter1d(a,1.65 if role!='Hit' else 1.62,axis=0)
    # Retain donor roll, pitch and yaw relative to the source Standing bones.
    rv=Rot.from_matrix(r.reshape(-1,3,3)).as_rotvec().reshape(-1,22,3)
    return at,resample(p),resample(rv)

# These are the three gaits the PeasantM3 bindings play.
locomotion=('Walk2','Jog','Sprint')

def trunk(role,p,r,k):
    n=len(p)
    gait=role in stride
    run=gait and role not in ('Walking','Walk2')
    tick=np.arange(n)
    fade=np.ones(n)
    if role in ('Attack','Cast'):fade=band(tick,0,14,73,86)
    if role=='Hit':fade=band(tick,0,5,21,30)
    if role=='Death':fade=rise(tick,0,8)
    if role=='Fidget':fade=band(tick,0,29,200,240)
    origin=p[:,0]-p[0,0]
    def heading(a):
        return np.degrees(np.unwrap(np.arctan2(a[:,1],a[:,0])))
    x=p[:,7]-p[:,15]
    z=p[:,4]-p[:,0]
    back=np.column_stack([np.degrees(np.arctan2(-z[:,1],z[:,2])),np.degrees(np.arcsin(unit(z)[:,0])),heading(x)])
    h=np.degrees(r[:,0].copy())
    h[:,2]=heading(p[:,10]-p[:,18])
    gaze=np.degrees(r[:,5]).copy()
    if gait:
        origin-=origin.mean(0)
        origin[:,2]-=83 if run else 41
        back-=back.mean(0)
        back[:,0]+=12 if run else 4
        back[:,2]*=.74
        h-=h.mean(0)
        h[:,2]*=-.86
        h[:,0]*=.34
        gaze-=gaze.mean(0)
        gaze[:,0]+=6 if run else 1
        if role in locomotion:
            # Shift weight over the supporting leg without copying the guard's full torso roll.
            origin[:,0]+=(6 if run else 12)*np.cos(2*np.pi*(tick/(n-1)-(.35 if run else 0)))
    else:
        back-=back[0]
        h-=h[0]
        gaze-=gaze[0]
        if role=='Attack':
            back[:,2]*=-1
            h[:,2]*=-1
            drive=band(k,6,14,20,30)
            origin[:,1]-=136*drive
            origin[:,2]-=61*drive
            back[:,0]*=.62
            gaze[:,2]=back[:,2]*.32
        if role=='Cast':
            origin[:,1]-=78*band(k,6,24,39,54)
            gaze[:,2]=back[:,2]*.33
        if role=='Hit':
            origin[:,2]-=92*band(k,2,9,16,30)
            back[:,1]*=.65
        if role=='Death':
            land=rise(k,6,26)
            origin[:,1]+=441*rise(k,6,20)
            origin[:,2]-=66*land
            back[:,0]=np.maximum(back[:,0],-91)-1*land
            back[:,2]*=.55
            back[:,1]*=.66
            h=back*(.8+.065*land[:,None])
            gaze=back.copy()
            gaze[:,0]+=18*band(k,8,17,21,28)
            gaze[:,2]-=20*land
    poses=[]
    for i,b in enumerate(fade):
        x=heads.copy();q=np.tile(I,(len(x),1,1))
        S=turn(*(b*back[i])); Q=turn(*(b*h[i]))
        Q=blend(S,Q,.48)
        G=turn(*(b*gaze[i]))
        diff=np.degrees(Rot.from_matrix(S.T@G).as_rotvec())
        lim=np.array([4,4,14])
        H=S@Rot.from_rotvec(np.radians(lim*np.tanh(diff/lim))).as_matrix()
        if role in locomotion:
            # Measure the combined lean in world space, including yaw on a pitched spine.
            up=Q@(heads[spine]-heads[hips])+S@(heads[neck]-heads[spine])
            up+=blend(S,H,.5)@(heads[head]-heads[neck])+H@(heads[head+1:head+3].mean(0)-heads[head])
            level=turn(y=-(.77 if run else .51)*np.degrees(np.arctan2(up[0],up[2])))
            Q,S,H=level@Q,level@S,level@H
        x[hips]+=origin[i]*b
        q[hips]=Q
        carry(x,q,spine,hips);q[spine]=S
        carry(x,q,neck,spine);q[neck]=blend(S,H,.5)
        carry(x,q,head,neck);q[head]=H
        for j in [head+1,head+2,wrap,trail,collar]:
            carry(x,q,j,head if j in [head+1,head+2] else spine)
        x[collar]+=S@[0,0,-18]
        for j,distance in [(beard,48),(tip,17)]:
            carry(x,q,j,neck)
            x[j]+=S@[0,-distance,0]
        x[wrap]+=S@[0,15,0]
        x[trail]+=S@[0,1,-9]
        if role=="Death":
            impact=rise(k[i],13,22)
            x[wrap]+=S@[0,-3*impact,0]
            x[trail]+=S@[0,2*impact,9*impact]
        for j in [coat,hem,sash,tie,end]:
            carry(x,q,j,hips)
        poses.append((x,q))
    return poses,fade

def foot_target(s,pitch):
    j=legs[s][-1]
    q=turn(x=pitch)
    vs=V[feet[s]]-heads[j]
    return q,-(vs@q.T)[:,2].min()

def soles(role,p,r,k):
    both=[]
    for s,leg in enumerate(legs):
        sg=1-2*s;j=12+8*s
        loc=np.tile(heads[leg[2]],(len(k),1))
        z=np.zeros(len(k));pitch=z.copy()
        if role in stride:
            run=role not in ('Walking','Walk2')
            period=k[-1]
            start,dur=((3.5+7.5*s,3.8) if run else (21.7-15*s,15.4))
            if role=='Sprint':start+=.4;dur=3.12
            phase=(k-start)%period
            swing=ramp((phase-dur)/(period-dur))
            raw=p[:,j]-p[:,0]
            y=raw[:,1]-raw[:,1].mean()
            fy=y*(715 if run else 731)/np.ptp(y)
            back=(phase-dur*.5)*stride[role]/period
            amt=.2 if role=='Sprint' else .32
            out=rise(swing,0,amt)
            land=rise(swing,1-amt,1)
            if role in locomotion:
                # Match ground speed before touchdown while the sandal is still visibly airborne.
                settle=.99 if role=='Sprint' else .98 if run else .965
                land=rise(swing,settle-amt,settle)
            loc[:,1]+=back*(1-out)+fy*(out-land)+(back-stride[role])*land
            inset=60 if role in locomotion else 16
            loc[:,0]+=(-inset*sg+(raw[:,0]-raw[:,0].mean())*.32*(out-land))
            pitch=38*np.tanh(np.degrees(r[:,j,0])/45)*band(swing,0,.24,.68,1)
            if role=="Sprint":pitch+=17*band(swing,.55,.81,.85,.987)
            air=p[:,j,2]-p[:,j,2].min()
            z=air*(.47 if run else .54)*band(swing,0,.21,.76,1)
            if role in locomotion:
                z+=28*band(swing,.58,.82,.86,1)
        if role in ('Attack','Cast') and not s:
            d=band(np.arange(len(k)),14,52,68,85)
            loc[:,1]-=(318 if role=='Attack' else 242)*d
            loc[:,0]+=36*d
            z=(60-12*np.cos(np.radians(r[:,j,0])))*4*d*(1-d)
        for i in range(len(k)):
            q,h=foot_target(s,pitch[i])
            loc[i,2]=h+z[i]
        both.append((loc,pitch,z))
    for loc,pitch,z in both:
        loc[:,2]-=np.maximum(0,np.minimum(both[0][2],both[1][2])-14)
    return both

def fitlegs(x,q,role,i,p,k,b,targets,knees=None):
    H=q[hips]
    for s,(a,e,h) in enumerate(legs):
        sign=1-2*s;j=12+8*s
        carry(x,q,a,hips)
        foot,pitch,z=targets[s]
        x[h]=foot[i]
        q[h]=turn(x=pitch[i])
        if role=='Death':
            land=rise(k,5,18)
            x[h]+=land*(x[hips]+p[j]-p[0]-x[h])
            q[h]=turn(-84*land,sign*14*land,-sign*13*land)
            clearance=-((V[feet[s]]-heads[h])@q[h].T)[:,2].min()
            x[h,2]=clearance+max(0,p[j,2]-p[0,2]-10)*land
        # The knee plane follows the captured femur. Preserve the ankle target on ground contacts.
        d=x[h]-x[a];length=np.linalg.norm(d)
        axis=unit(d)
        c=p[j-1]-(p[j]+p[j-2])*.5
        bend=unit(c+[sign*10,-82,0])
        if role not in stride:
            follow=0 if role=='Standing' else b
            bend=unit(bend*follow+[0,follow-1,0])
        bend=unit(bend-axis*(axis@bend))
        flex=np.sqrt(4900*np.logaddexp(0,(822**2-length**2)/19600))
        amount=min(268,flex)*b
        if role not in stride:amount*=rise(np.linalg.norm(x[a]-heads[a])+abs(x[h,1]-heads[h,1]),0,60)
        x[e]=x[a]+d*.48+bend*(31+.83*amount)
        if role=='Death':
            landing=p[j-1]-p[0]
            landing+=H@[sign*31,-8,-83*band(k,10,16,22,28)]
            x[e]+=rise(k,6,17)*(x[hips]+landing-x[e])
        if role in stride:
            height=(H.T@(x[e]-x[a]))[2]
            x[e]-=H[:,2]*19*np.logaddexp(0,(height+225)/19)
        if knees is not None:x[e]=knees[i,s]
        q[a]=align(heads[e]-heads[a],x[e]-x[a])
        q[e]=align(heads[h]-heads[e],x[h]-x[e])
        for joint in pants[s][1:]:
            v=heads[joint]-heads[e]
            f=rise(v[2],114,-112)
            q[joint]=blend(q[a],q[e],f)
            x[joint]=x[e]+q[joint]@v
            x[joint]-=bend*np.linalg.norm(q[a]-q[e])*(1-abs(f*2-1))*9
        mid=pants[s][0]
        apex=pants[s][1]
        q[mid]=blend(H,q[apex],.54)
        x[mid]=.54*x[apex]+.46*(x[hem]+H@(V[3706+s*459:3718+s*459].mean(0)-heads[hem]))
        x[mid]+=H@[0,0,-40*rise((H.T@(x[e]-x[a]))[2],-319,-126)]
    # Lift the short coat away from the driving thigh. Let the hanging ends lag behind it.
    drive=max(heads[e,1]-(q[hips].T@(x[e]-x[hips]))[1] for a,e,h in legs)
    if role=="Death":drive=min(drive,350)
    reach=max(0,drive-18)
    x[hem]+=H@[0,-reach*.14,reach*.035]
    for j,f in zip([sash,tie,end],[.12,.54,1.]):
        x[j]+=H@[f*(p[0,0]-p[4,0])*.13*(0 if role=="Standing" else b),-f*(reach*.38+6+124*(band(k,9,15,23,30) if role=="Death" else 0)),f*reach*.17]

    if role=='Death':
        settle(x,q,k)

def settle(x,q,k):
    # The knot settles first. The fringe folds over the thigh after the hip lands.
    H=q[hips]
    for j,offset,delay in [(sash,[3,28,0],0),(tie,[15,27,1],1),(end,[43,17,6],2)]:
        w=rise(k,19+delay,27+delay)
        drape=x[hem]+H@(heads[j]-heads[hem]+offset)
        x[j]+=w*(drape-x[j])
    q[end]=H@turn(x=9*rise(k,21,29)+5*rise(k,31,39))

from reach import animate_arms

def drop(x,q,k):
    # The fingers unwind first. The butt strikes before the head and pivots on the floor.
    gap=rise(k,10.6,14)
    x[pole]-=348*gap*(q[pole]@shaft0[:,1])
    w=rise(k,14.4,22)
    tipaxis=unit([.2,1,0])
    x[pole]=(1-w)*x[pole]+w*np.array([-1025,623,0])
    q[pole]=blend(q[pole],align(q[pole]@shaft0[:,2],tipaxis)@q[pole],w)
    x[pole,2]+=max(0,1.3-prop(x,q)[:,2].min())
    carry(x,q,socket,pole)

def action(role):
    k,p,r=take(role)
    frames,fade=trunk(role,p,r,k)
    targets=soles(role,p,r,k)
    centers=[]
    knees=None
    if role in stride or role=='Hit':
        # The ankle plant stays exact. Round the knee path through full extension.
        for i,(x,q) in enumerate(frames):
            fitlegs(x,q,role,i,p[i],k[i],fade[i],targets)
        raw=np.array([[x[a] for _,a,_ in legs] for x,q in frames])
        if role in stride:
            smooth=gaussian_filter1d(raw[:-1],.98,axis=0,mode="wrap")
            knees=np.concatenate((smooth,smooth[:1]))
        else:
            knees=gaussian_filter1d(raw,.91,axis=0)
            knees+=raw[0]-knees[0]
        frames,fade=trunk(role,p,r,k)
    for i,(x,q) in enumerate(frames):
        fitlegs(x,q,role,i,p[i],k[i],fade[i],targets,knees)
        centers.append(animate_arms(role,x,q,k[i],p[i],fade[i],p[0]))
        if role=='Death':
            z=skin(x,q)[:,2].min()
            x[1:,2]-=z
            drop(x,q,k[i])
            centers[-1]=np.array(centers[-1])-[0,0,z]
    X,R=map(np.array,zip(*frames))
    E=np.array(centers)
    if role!='Death':
        X[-1]=X[0];R[-1]=R[0];E[-1]=E[0]
    return X,R,E,k

def save(role,X,R,E,k):
    np.savez(work/(role+'.npz'),x=X,r=R,e=E,k=k)
    mesh=np.array([skin(x,q) for x,q in zip(X,R)],np.float32)
    polemesh=np.array([prop(x,q) for x,q in zip(X,R)],np.float32)
    np.save(work/(role+'_skin.npy'),mesh);np.save(work/(role+'_stick.npy'),polemesh)
    print(role,'bottom',mesh[:,:,2].min(1).min().round(1),mesh[:,:,2].min(1).max().round(1),
           'pole',polemesh[:,:,2].min().round(2),'top',mesh[:,:,2].max().round(2),flush=True)

if __name__=='__main__':
    for role in sys.argv[1:] or sources:
        X,R,E,k=action(role)
        save(role,X,R,E,k)
        if role=='Death':save('Dead',*(np.repeat(v[-1:],61,axis=0) for v in [X,R,E,k]))
