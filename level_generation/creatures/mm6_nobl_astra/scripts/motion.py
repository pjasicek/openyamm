"""World-space retargeting. The only time maps here are source phases, blend windows and foot contacts."""
from skeleton import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from collections import Counter
def sample(name,clip,t):
    _,N=data(name)
    x,a=poses(name,clip,t)
    _,b=poses(name,None,0)
    return dict(zip(N,x.swapaxes(0,1))),dict(zip(N,(a@trans(b)).swapaxes(0,1)))
def track(t,*points):
    return PchipInterpolator(*np.asarray(points).T)(t)
def length(a):return np.linalg.norm(a,axis=-1)
def angle(a,b):return np.rad2deg(np.arccos(np.clip(dot(unit(a),unit(b)),-1,1)))
def fk(x,r):
    for j,p in enumerate(parent):
        if p>=0:x[:,j]=x[:,p]+mv(r[:,p],heads[j]-heads[p])
def transform(x,r,node,base,delta=0,Q=None):
    k,b=ids[node],ids[base]
    x[:,k]=x[:,b]+mv(r[:,b],heads[k]-heads[b])+delta
    r[:,k]=r[:,b] if Q is None else Q
def setarm(x,r,part,upper,lower,D):
    shoulder,elbow,hand=[ids[part+n] for n in ('UpperArm','Forearm','Hand')]
    c=ids['Spine3']
    a,b=heads[elbow]-heads[shoulder],heads[hand]-heads[elbow]
    A=swing(mv(r[:,c],a),upper)@r[:,c]
    # Scapular glide on the forward reach.
    lu=mv(trans(r[:,c]),upper)
    shift=clamp((-lu[:,1]-.57)*3)
    x[:,shoulder]+=mv(r[:,c],shift[:,None]*[0,-6,-21])
    # Align the flared cuff with the forearm while the palm turns around the grip.
    E=swing(mv(D,b),lower)@D
    # Share pronation with the upper sleeve before carrying the cuff as one rigid band.
    shaft=unit(b)
    change=trans(A)@E
    twist=dot(log(trans(swing(shaft,mv(change,shaft)))@change),shaft)
    roll=twist-np.clip(twist,-1.50,1.50)
    A=rotvec(upper*roll[:,None])@A
    r[:,shoulder]=A
    r[:,elbow]=E
    r[:,hand]=D
    x[:,elbow]=x[:,shoulder]+upper*length(a)
    x[:,hand]=x[:,elbow]+lower*length(b)
    # Forearm twist turns the seam gradually. The leather remains one piece.
    transform(x,r,part+'Cuff',part+'Forearm')
    band=V[s['other' if part=='R ' else 'sleeve'][13]].mean(0)
    x[:,ids[part+'Cuff']]+=mv(D-E,band-heads[hand])
    mid=unit(upper+lower)
    twist=blend(A,E,.47)
    transform(x,r,part+'Elbow',part+'Forearm',Q=swing(mv(twist,unit(a+b)),mid)@twist)
    sign=1 if part=='L ' else -1
    lift=clamp(1+mv(trans(r[:,c]),upper)[:,2])
    Q=blend(r[:,c],A,.40)
    transform(x,r,part+'Deltoid',part+'UpperArm',mv(r[:,c],lift[:,None]*[0,0,12]),Q)
    x[:,ids[part+'Elbow']]+=unit(upper-lower)*clamp((angle(upper,lower)-18)/52)[:,None]*9
    k=ids[part+'Deltoid']
    x[:,k]=x[:,shoulder]+mv(Q,heads[k]-heads[shoulder])+mv(r[:,c],lift[:,None]*[sign*18,0,6])
    for key in ids:
        if key.startswith(part) and key[-1].isdigit() and key.split()[1][:-1] in ('Index','Middle','Pinky','Thumb','Ring'):
            transform(x,r,key,part+'Hand')
    if part=='R ':transform(x,r,'Sword','R Hand')
    local=mv(trans(r[:,c]),upper)
    for j in range(4):
        direction=np.array([.78*sign,[-1.,-.51,.36,.91][j],0])
        value=clamp(((local@direction)-.22)*1.25)
        z=lift*113+value*110+shift*31
        delta=np.column_stack(((sign*(18+value*30)),np.full(len(x),0),z))
        transform(x,r,part+'Mantle'+str(j),'Spine3',mv(r[:,c],delta))
def elbow_limit(u,v,lo=14,hi=126):
    a=angle(u,v)
    return mv(rotvec(unit(np.cross(u,v))*np.deg2rad(np.clip(a,lo,hi)-a)[...,None]),v)
def standarm(part):
    m=posed('stand')
    rows=s['other' if part=='R ' else 'sleeve']
    p,q=V[rows[-1]],m['v'][rows[-1]]
    a,b=p.mean(0),q.mean(0)
    D=Rotation.align_vectors(q-b,p-a)[0].as_matrix()
    elbow=m['v'][rows[5]].mean(0)
    u=unit(elbow-where[part+'UpperArm'])
    v=unit(b-elbow)
    if part=='R ':
        v=unit(.53*v+.47*mv(D,socket[:,0]))
        D=swing(D@socket[:,0],unit(D@socket[:,0]+.16*v))@D
    if part=="R ":u=unit(u+[-.103,0,0])
    v=elbow_limit(u,v,14,100)
    return u,v,D
neutral={p:standarm(p) for p,_,_ in sides}
def basearm(d,part,body):
    a,b,c=[d[part+n] for n in ('UpperArm','Forearm','Hand')]
    u,v=unit(b-a),unit(c-b)
    sign=1 if part=='L ' else -1
    local=mv(trans(body),u)
    local[:,0]=sign*np.maximum(sign*local[:,0],.51+.28*np.abs(local[:,1]))
    local[:,1]=np.clip(local[:,1],-.93,.31)
    u=mv(body,unit(local))
    v=elbow_limit(u,v,16,89)
    return u,v,swing(neutral[part][1],v)@neutral[part][2]
def attach(x,r,d,g):
    for k in ('Pelvis','Spine','Spine1','Spine2','Spine3','Neck','Head','L Clavicle','R Clavicle'):
        r[:,ids[k]]=g[k]
    # The clavicles descend from the neck in the source hierarchy. Re-seat them on the chest.
    chest=r[:,ids['Spine3']]
    for p,sign,sleeve in sides:r[:,ids[p+'Clavicle']]=blend(chest,g[p+'Clavicle'],.36)
    x[:,0]=heads[0]+(d['Pelvis']-srcX[ns.index('Pelvis')])*1.04
    fk(x,r)
    for p,sign,sleeve in sides:
        transform(x,r,p+'Clavicle','Spine3',Q=r[:,ids[p+'Clavicle']].copy())
        transform(x,r,p+'UpperArm',p+'Clavicle')
    for k in ['Neck','Head']:
        i=ids[k]
        local=log(trans(chest)@r[:,i])
        local[:,:2]*=np.minimum(1,.17/np.maximum(length(local[:,:2]),1e-6))[:,None]
        r[:,i]=chest@rotvec(local)
    diff=log(trans(chest)@r[:,ids['Head']])
    diff[:,:2]*=.5
    diff[:,2]=np.clip(diff[:,2],-.70,.70)
    r[:,ids['Neck']]=chest@rotvec(diff*.56)
    transform(x,r,'Head','Neck',mv(chest,length(diff)[:,None]*[0,0,7]),chest@rotvec(diff))
def leg(x,r,part,ankle,Q,bend):
    a,b,c=[ids[part+k] for k in ('Thigh','Calf','Foot')]
    A,B=heads[b]-heads[a],heads[c]-heads[b]
    h=x[:,a]
    v=ankle-h
    dist=length(v)
    u=unit(v)
    axis=unit(bend-u*dot(u,bend)[:,None])
    s=(length(A)**2-length(B)**2+dist**2)/(2*dist)
    k=h+u*s[:,None]+axis*np.sqrt(np.maximum(0,length(A)**2-s**2))[:,None]
    x[:,b]=k
    x[:,c]=ankle
    r[:,a]=swing(A,k-h)
    r[:,b]=swing(B,ankle-k)
    r[:,c]=Q
    transform(x,r,part+'Toe0',part+'Foot')
def cloth(x,r,phase,stream=0):
    hip=r[:,0]
    chest=r[:,ids['Spine3']]
    knees=np.stack([x[:,ids[p+'Calf']] for p,_,_ in sides],axis=1)
    local=np.einsum('tij,tkj->tki',trans(hip),knees-x[:,0,None])
    for j,(part,sign,_) in enumerate(sides):
        transform(x,r,part+'Tail0','Pelvis',mv(hip,np.maximum(0,local[:,j,1]-5)[:,None]*[0,.62,0]))
    transform(x,r,'Scabbard','Pelvis',mv(hip,[6,0,0]),hip@turn(1,-4-7*phase))
    if not np.isscalar(stream) and np.mean(stream)>120:
        transform(x,r,'Scabbard','Pelvis',mv(hip,[12,0,0]),hip@turn(1,-11))
    for j,k in enumerate([.15,.42,.80,1.]):
        lag=blend(chest,hip,.58*k)
        drag=(stream+phase*180+32)*k
        for i in range(7):
            key=f'Cape_{i}_{j}'
            origin=np.array([0,105,1290])
            p=x[:,ids['Spine3']]+mv(chest,origin-heads[ids['Spine3']])
            q=heads[ids[key]]-origin
            r[:,ids[key]]=lag
            x[:,ids[key]]=p+mv(lag,q)+mv(lag,np.column_stack((phase*(i-3)*k*24,drag,drag*.22)))
def attack(x,r,t):
    body=track(t,(0,0),(.21,.14),(.40,.28),(.50,.355),(.56,.415),(.60,.493),(.69,.554),(.82,.79),(1.02,1.2))
    arm=track(t,(0,0),(.17,.14),(.35,.235),(.45,.30),(.50,.335),(.54,.363),(.57,.412),(.60,.445),(.64,.515),(.70,.538),(.79,.567),(.91,.679),(1.02,.8))
    d,g=sample('nobleman','AttackMelee',body)
    a,h=sample('highwayman','AttackMelee',arm)
    u=track(t,(0,0),(.24,.24),(.55,.418),(.6,.552),(.82,.78),(1.02,1.019))
    old,_=sample('old','Attack',u)
    phase=ease(t/.245)*ease((1.02-t)/.255)
    for k in ('Spine','Spine1','Spine2','Spine3','Neck','Head','L Clavicle','R Clavicle'):
        local=Rotation.from_matrix(g[k]).as_euler('xyz',degrees=True)
        local[:,:2]=gaussian_filter1d(local[:,:2],1.2,axis=0)
        local[:,:2]*=1-.78*ease((t-.665)/.14)[:,None]
        local[:,0]+=3.8*(ease((t-.48)/.091)-ease((t-.575)/.050))
        local[:,2]=gaussian_filter1d(local[:,2],.53,axis=0)
        g[k]=Rotation.from_euler('xyz',local,degrees=True).as_matrix()
    g["Pelvis"]=blend(g["Pelvis"],g["Spine3"],.33)
    attach(x,r,d,g)
    # The unarmed cut travels only 34 mm vertically. Layer the installed lunge on its root.
    dip=(old['B_Pelvis']-old['B_Pelvis'][0])*[.42,.68,.54]
    root=x[:,0]+dip*phase[:,None]
    # Spread the donor stride across the push, preserving the original reach at impact.
    push=track(t,(0,0),(.18,.015),(.34,.055),(.4,.14),(.47,.465),(.54,.873),(.60,1.),(.64,1.01),(.69,.9),(.80,.53),(.93,.1),(1.02,0))
    target=mix(heads[0],root[18],push[:,None])
    target[:,2]=gaussian_filter1d(root[:,2],1.28)+1.88*np.exp(-((t-.60)/.052)**2)
    target[:,:2]+=push[:,None]*[-11.30,5.91]
    x+=(target-x[:,0])[:,None]
    for part,sign,_ in sides:
        # Plant in the widened stance as soon as the lead foot lands.
        target=heads[ids[part+'Foot']].copy()
        step=old['B_'+part[0]+'_Foot']-old['B_'+part[0]+'_Foot'][0]
        travel=step[(t>.25)&(t<.62)].mean(0)*[.34,.66,0]
        f=ease((t-.05)/.29)*ease((1.02-t)/.3) if sign>0 else np.zeros(len(t))
        ankle=target+f[:,None]*travel
        ankle[:,2]+=np.sin(f*np.pi)*14
        leg(x,r,part,ankle,I,np.array([sign*.38,-1,0]))
    c=r[:,ids['Spine3']]
    q,v,D=basearm(d,'L ',c)
    openhand=ease(t/.22)*ease((.59-t)/.12)
    q=unit(q+openhand[:,None]*[.63,.24,-.26])
    v=unit(v+openhand[:,None]*[.47,.05,-.36])
    v=elbow_limit(q,v,17,100)
    D=swing(neutral['L '][1],v)@neutral['L '][2]
    setarm(x,r,'L ',q,v,D)
    # Forehand plane from the donor's projected arm heading and weapon axis.
    u,v,D=basearm(a,'R ',c)
    raw=a['R Hand']-a['R UpperArm']
    heading=np.rad2deg(np.unwrap(np.arctan2(raw[:,1],raw[:,0])))
    heading-=360*round((heading[0]+135)/360)
    sword=poses('highwayman','AttackMelee',arm)[1][:,data('highwayman')[1].index('Ybasesword'),:,0]
    arc=np.rad2deg(np.unwrap(np.arctan2(sword[:,0],-sword[:,1])))
    # Increase the high-speed sweep, keeping the attack direction of the donor.
    theta=(heading-heading[18])*1.14+(arc-arc[18])*.40-11
    theta=np.clip(theta,-114,82)-.28*np.maximum(theta,0)+ease((t-.652)/.086)*8
    fit=ease((t-.04)/.39)*ease((1.02-t)/.31)
    upper=unit(a['R Forearm']-a['R UpperArm'])
    upper[:,2]*=.75
    upper=unit(upper)
    upper=mv(turn(2,-2*ease((t-.58)/.06)),upper)
    local=mv(trans(c),upper)
    local[:,0]=np.minimum(local[:,0],-.65-.11*clamp((.59-t)/.03))
    local[:,1]=np.minimum(local[:,1],.32)
    upper=mv(c,unit(local))
    # The arm starts ahead of the blade and the wrist releases late in the cut.
    release=np.exp(-((t-.567)/.018)**2)
    theta-=30*release
    lower=mv(turn(2,theta-17-12*np.exp(-((t-.60)/.047)**2)+38*release),[1.,0,0])
    upper=mv(turn(2,21*release),upper)
    upper=elbow_limit(lower,upper,18,88)
    U,B,H=neutral['R ']
    u=unit(mix(U,upper,fit[:,None]))
    recover=ease((t-.665)/.355)
    u=unit(u+np.sin(recover*np.pi)[:,None]*[-.46,-.83,.07])
    # Unroll the forearm about the blade axis. Keep the point in a low outside arc.
    guard=H@socket
    initial=np.degrees(np.arctan2(guard[0,1],-guard[1,1]))
    roll=ease((t-.105)/.31)*ease((1.0-t)/.26)
    sweep=ease((t-.06)/.32)*ease((.97-t)/.26)
    yaw=mix(initial,theta,sweep)
    S=turn(2,yaw)@turn(0,(1-roll)*18)@turn(1,(1-roll)*100)@np.diag([1.,-1.,-1.])
    v=unit(mix(B,lower,roll[:,None]))
    v=unit(v+np.sin(recover*np.pi)[:,None]*[0,-.71,.06])
    v=elbow_limit(u,v,16,104)
    D=S@socket.T
    D=blend(H,D,ease(t/.18)*ease((1.02-t)/.15))
    setarm(x,r,'R ',u,v,D)
    cloth(x,r,phase)

def restpose():
    d,g=sample('nobleman','Standing',[0])
    x=heads[None].copy()
    r=np.broadcast_to(I,(1,len(keys),3,3)).copy()
    attach(x,r,d,g)
    for p,sign,_ in sides:
        setarm(x,r,p,*[val[None] for val in neutral[p]])
    cloth(x,r,np.zeros(1))
    return x,r
def lock_stance(t,x,r):
    # Local interpolation swings the ankle between fixed world positions during a fast turn.
    from between import half
    # Repeated local inverses amplify even small scale errors in the donor bases.
    r=Rotation.from_matrix(r.reshape(-1,3,3)).as_matrix().reshape(r.shape)
    for _ in range(3):
        h,y,q=half(t,x,r)
        retain=np.arange(len(h))%2==0
        for p,sign,_ in sides:
            foot=ids[p+'Foot']
            planted=(h>=.36)&(h<=.70) if sign>0 else np.ones(len(h),bool)
            target=x[np.argmin(abs(t-.60)),foot]
            drift=length(y[:,foot]-target)
            insert=planted & (drift>.75) & (np.arange(len(h))%2==1)
            if insert.any():
                y[insert,ids[p+'Toe0']]+=target-y[insert,foot]
                y[insert,foot]=target
                retain|=insert
        if retain.sum()==len(t):break
        t,x,r=h[retain],y[retain],q[retain]
    # The hem spreads and lifts across the knees as support shifts to the front leg.
    for p,sign,_ in sides:
        x[:,ids[p+'Panel2']]+=np.exp(-((t-.53)/.034)**2)[:,None]*[sign*6.,0.,5.]
    return t,x,r

def solve(role):
    from actions import gaits,durations,gait,acting
    duration=durations[role]
    t=np.r_[np.arange(int(np.ceil(duration*30-1e-6)))/30,duration]
    x=np.tile(heads,(len(t),1,1))
    r=np.tile(I,(len(t),len(keys),1,1))
    if role=='Attack':attack(x,r,t)
    elif role in gaits:gait(x,r,t,role)
    elif role in ('Death','Dead'):
        from fall import fall
        fall(x,r,t,role)
    else:acting(x,r,t,role)
    if role not in gaits and role!='Dead':
        X,A=restpose()
        enter,leave={'Hit':(.129,.19),'Fidget':(.47,.52),'Standing':(.2,.2),'Attack':(.16,.073)}.get(role,(.16,.19))
        fade=ease(t/enter)*(ease((t[-1]-t)/leave) if role!='Death' else 1)
        x=mix(X,x,fade[:,None,None])
        r=blend(A,r,fade[:,None])
    if role=='Attack':
        # Maintain the ankle locks through the rapid turn and delay the elbow release.
        from between import half
        tt,xx,rr=half(t,x,r)
        # Carry the onset of the push through the middle of the planted step.
        xx[29,:,1]-=.85
        for j in (29,31,33,35,37):
            h,m=xx[j:j+1],rr[j:j+1]
            for p,sign,_ in sides:
                leg(h,m,p,x[j//2,ids[p+'Foot']],I,np.array([sign*.38,-1,0]))
            if j==33:
                b,e,w=[ids['R '+n] for n in ('UpperArm','Forearm','Hand')]
                u,v=unit(h[:,e]-h[:,b]),unit(h[:,w]-h[:,e])
                Q=turn(2,-6.)
                setarm(h,m,'R ',mv(Q,u),mv(Q,v),turn(2,-2.5)@m[:,w])
        keep=np.sort(np.r_[np.arange(0,len(tt),2),29,31,33,35,37])
        t,x,r=tt[keep],xx[keep],rr[keep]
    # Preserve the flexion in the planted guard through both crossfades.
    for p,sign,sleeve in sides:
        a,b,h=[ids[p+k] for k in ('UpperArm','Forearm','Hand')]
        u,v=x[:,b]-x[:,a],x[:,h]-x[:,b]
        q=swing(v,elbow_limit(u,v,13,136))
        x[:,h]=x[:,b]+mv(q,v)
        for k in ('Forearm','Cuff','Hand'):
            r[:,ids[p+k]]=q@r[:,ids[p+k]]
    for part,sign,sleeve in sides:
        h,e=ids[part+'Hand'],ids[part+'Forearm']
        fore=unit(x[:,h]-x[:,e])
        across=unit(heads[ids[part+'Index1']]-heads[ids[part+'Pinky1']])
        u=mv(r[:,h],across)
        d=np.rad2deg(np.arcsin(dot(fore,u)))
        cap=24+10*ease((.057-abs(t-.6))/.023) if part=='R ' and role=='Attack' else 24
        r[:,h]=rotvec(unit(np.cross(u,fore))*np.deg2rad(np.clip(d,-17,cap)-d)[:,None])@r[:,h]
    for k,i in ids.items():
        if k=='Sword' or k.split()[-1][:-1] in ('Thumb','Index','Middle','Ring','Pinky'):
            transform(x,r,k,'R Hand' if k=='Sword' else k[:2]+'Hand')
    for part,sign,sleeve in sides:
        calf,foot=ids[part+'Calf'],ids[part+'Foot']
        thigh=ids[part+'Thigh']
        bend=log(trans(r[:,thigh])@r[:,calf])[:,0]
        K=blend(r[:,thigh],r[:,calf],.5)
        transform(x,r,part+'Knee',part+'Calf',mv(K,np.maximum(bend-.6,0)[:,None]*[0,-26,4]),K)
        angle=log(trans(r[:,foot])@r[:,calf])
        dz=66*np.maximum(0,angle[:,0]-.13)+34*np.abs(angle[:,1])
        transform(x,r,part+'Greave',part+'Calf',mv(r[:,calf],dz[:,None]*[0,-.26,1]))
        D,E=r[:,ids[part+'Hand']],r[:,ids[part+'Cuff']]
        h=ids[part+'Hand']
        band=V[s[sleeve][13]].mean(0)
        x[:,ids[part+'Cuff']]=x[:,h]+mv(E,heads[ids[part+'Forearm']]-heads[h])+mv(D-E,band-heads[h])
        x[:,ids[part+'Greave']]+=x[:,foot]+mv(r[:,calf],heads[calf]-heads[foot])-x[:,calf]
    if role in gaits or role=='Standing':x[-1],r[-1]=x[0],r[0]
    from drape import drape
    if role in ('Running','Sprint'):
        # The supporting knee changes between two samples during the flight phase.
        from between import half
        t,x,r=half(t,x,r)
    drape(x,r,role in gaits)
    if role=='Attack':t,x,r=lock_stance(t,x,r)
    if role in gaits or role=='Standing':x[-1],r[-1]=x[0],r[0]
    return t,x,r
if __name__=='__main__':
    for role in sys.argv[1:] or ['Attack']:
        t,x,r=solve(role)
        assert np.isfinite(x).all() and np.max(np.abs(np.linalg.det(r)-1))<.002
        np.savez(W/f'{role}.npz',t=t,x=x,r=r)
