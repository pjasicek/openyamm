from motion import *
gaits={'Walking':(1.,1550,.018,.193),'Walk2':(.82,1750,.018,.18),
       'Jog':(.66,2800,.38,.108),'Running':(.5,3350,.26,.094),'Sprint':(.56,4100,.26,.078)}
durations=dict(Standing=2.,**{k:v[0] for k,v in gaits.items()},Attack=1.02,Hit=.70,Death=1.65,Dead=1.,Fidget=2.5)
def donor(name,k,phase):
    return sample(name,k,phase*source(name).clip_times(k)[-1])
def floor_z(part,Q):
    i=np.where(weights[:,ids[part+'Foot']]>.999)[0]
    return -np.min((Q[:,2]@(V[i]-where[part+'Foot']).T),axis=1)
def carry(x,r,d,p,w,lower=.52,hit=None,lift=None):
    c=r[:,ids['Spine3']]
    u,v,D=basearm(d,p,c)
    a,b,H=neutral[p]
    u=unit(mix(mv(c,a),u,w))
    v=unit(mix(mv(c,b),v,lower))
    local=mv(trans(c),v)
    sign=1 if p=='L ' else -1
    local[:,0]=sign*np.maximum(.04,sign*local[:,0])
    local[:,1]=np.minimum(local[:,1],.21)
    v=elbow_limit(u,mv(c,unit(local)),16,99)
    D=swing(mv(c,b),v)@c@H
    if lift is not None:
        q=turn(0,-lift)
        v,D=mv(q,v),q@D
    if hit is not None:
        # Keep the recoil wide on both sides. Pronation carries the edge clear of the greave.
        spread=hit
        q=turn(2,-sign*spread*.45)@turn(1,-sign*spread)
        u=mv(q,u)
        v=mv(q,v)
        D=q@D
        if sign<0:
            local=mv(trans(c),u)
            local[:,1]=np.minimum(local[:,1],-.20)
            u=unit(mv(c,local))
    setarm(x,r,p,u,v,D)
def gait(x,r,t,role):
    cycle,stride,contact,width=gaits[role]
    phase=t/cycle
    walk=role.startswith('Walk')
    clan=role in ['Running','Sprint']
    d,g=donor('clansoldier' if clan else 'nobleman','Walking' if walk else 'Running',phase)
    if role=='Jog':
        g['Pelvis']=turn(2,9)@g['Pelvis']
    if clan:
        waist=g['Spine']
        for name in ('Spine','Spine1','Spine2','Spine3','Neck','Head','L Clavicle','R Clavicle'):
            g[name]=turn(0,8.5)@g[name]
    a=donor('highwayman','Walking',phase)[0] if walk else d
    root=d['Pelvis']
    d['Pelvis']=srcX[ns.index('Pelvis')]+(root-root.mean(0))*(.86 if clan else 1.)-[0,0,45 if walk else 67]
    attach(x,r,d,g)
    if clan:
        # Both thighs descend from Spine. Keep their parent in the approved running pose.
        r[:,ids['Spine']]=waist
        for p,_,_ in sides:
            transform(x,r,p+'Thigh','Spine')
    for p,sign,_ in sides:
        foot=p+'Foot'
        q=(phase-contact+(.5 if sign<0 else 0)+.5)%1-.5
        raw=d[foot]
        factor=ease((abs(q)-width)/(.097 if walk else .115))
        pitch=Rotation.from_matrix(g[foot]).as_euler('xyz',degrees=True)[:,0]
        Q=turn(0,np.clip(pitch,-19,101)*factor)
        target=np.tile(where[foot].astype(float),(len(t),1))
        target[:,0]+=sign*factor*np.clip(sign*raw[:,0]-177,-43,25)
        # Match the source off the ground. Keep a linear contact in travel space.
        y=raw[:,1]*(1.03 if not clan else .94)
        target[:,1]+=mix(q*stride,y,factor)
        target[:,2]=floor_z(p,Q)+factor*np.maximum(0,(raw[:,2]-raw[:,2].min())*(.69 if walk else .58))
        target[:,2]+=8 if not walk else 4
        if walk:target[:,2]=floor_z(p,Q)+4+(target[:,2]-floor_z(p,Q)-4)*ease((abs(q)-.24)/.066)
        if role=='Jog':
            target[:,2]=np.minimum(target[:,2],np.maximum(floor_z(p,Q)+16,raw[:,2]*.94))
            target[:,2]=np.maximum(target[:,2],floor_z(p,Q)+8)
        leg(x,r,p,target,Q,np.array([sign*(.10 if role=='Jog' else .26 if clan else .32),-1,0]))
        carry(x,r,a if sign<0 else d,p,.73,.32 if walk and sign<0 else .64)
    cloth(x,r,np.zeros(len(t)),(76 if role=='Walk2' else 218 if walk else 445 if not clan else 430)+17*np.sin(phase*4*np.pi))
    if role=='Jog':
        # Dampen yaw at the hem around the centreline of the cloth.
        for j in range(4):
            x[:,[ids[f'Cape_{i}_{j}'] for i in range(7)],0]-=x[:,ids[f'Cape_3_{j}'],0,None]*[0,.21,.4,.51][j]
    if role=='Walk2':
        for j in range(4):
            # The centre has to yield to the heel during push-off.
            push=np.exp(-(((phase-.35+.25)%.5-.25)/.116)**2)
            for i in range(7):
                x[:,ids[f'Cape_{i}_{j}'],1]+=[0,17,14,-85][j]+push*[0,13,80,224][j]*np.exp(-((i-3)/1.9)**2)
def acting(x,r,t,role):
    phase=t/t[-1]
    if role=='Standing':
        d,g=donor('nobleman','Standing',phase)
        air=np.sin(phase*np.pi)**2
        for k in ('Spine','Spine1','Spine2','Spine3','Neck','Head','L Clavicle','R Clavicle'):
            g[k]=blend(g[k][0],g[k],.15)
        attach(x,r,d,g)
        for k in ('Spine1','Spine2','Spine3','Neck','Head','L Clavicle','R Clavicle','L UpperArm','R UpperArm'):
            x[:,ids[k]]+=air[:,None]*[0,-3.9,3.1]*(.47 if k=='Spine1' else 1.)
        src=d['L UpperArm']-d['R UpperArm']
        yaw=np.arctan2(src[:,1],src[:,0])
        base=x[:,ids['L UpperArm']]-x[:,ids['R UpperArm']]
        align=turn(2,np.rad2deg(yaw-yaw[0]+np.arctan2(base[0,1],base[0,0])-np.arctan2(base[:,1],base[:,0])))
        for p,sign,_ in sides:
            shoulder=ids[p+'UpperArm']
            chest=x[:,ids['Spine3']]
            x[:,shoulder]=chest+mv(align,x[:,shoulder]-chest)
            a,b,H=neutral[p]
            q=g[p+'UpperArm']@g[p+'UpperArm'][0].T
            v=g[p+'Forearm']@g[p+'Forearm'][0].T
            setarm(x,r,p,mv(q,a),mv(v,b),v@H)
        cloth(x,r,np.zeros(len(t)))
        for j in range(4):
            for i in range(7):
                b=ids[f'Cape_{i}_{j}']
                x[:,b]=mix(x[0,b],x[:,b],1-.27*j)+air[:,None]*[0,0,1.49*j]
        return
    if role=='Hit':
        d,g=donor('nobleman','Hit',phase)
        b,m=sample('nobleman','Hit2',track(t,(0,0),(.065,.48),(.125,.63),(.36,.7),(.7,.73)))
        f=ease((.25-t)/.16)
        f*=.91
        for k in g:
            g[k]=blend(g[k],m[k],f)
            d[k]=mix(d[k],b[k],f[:,None])
        for k in g:
            g[k]=rotvec(gaussian_filter1d(log(g[k]),1.22,axis=0))
            d[k]=gaussian_filter1d(d[k],1.22,axis=0)
        base=srcX[ns.index('Pelvis')]
        d['Pelvis']=base+(d['Pelvis']-base)*[1,.37,.75]
    else:
        d,g=donor('highwayman','Fidget2',phase)
        d['Pelvis']=srcX[ns.index('Pelvis')]+d['Pelvis']-d['Pelvis'][0]
    attach(x,r,d,g)
    for p,sign,_ in sides:
        leg(x,r,p,where[p+'Foot'],I,np.array([sign*.34,-1,0]))
        if role=='Fidget' and sign>0:
            carry(x,r,d,p,.11,.08)
            continue
        if role=='Hit':
            spread=ease((t-.05)/.21)*ease((.63-t)/.33)
            carry(x,r,d,p,.86,.54 if sign>0 else .44,hit=spread*(34 if sign<0 else 17))
        else:
            # Raise the sword point into the nobleman's downward line of sight.
            pitch=ease((t-.05)/.55)*ease((2.44-t)/.55)*(18+4*ease((t-1.28)/.56))
            carry(x,r,d,p,.92,.5,lift=pitch)
    cloth(x,r,np.zeros(len(t)),ease(1-abs(t-.27)/.27)*90 if role=='Hit' else 0.)
