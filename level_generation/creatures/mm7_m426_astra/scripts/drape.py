"""Damped panel follow with leg envelopes, seat and floor constraints. Baked as ordinary joint tracks."""
from motion import *
from relax import fit,rows
def delayed(x,frames,cycle):
    # Critically damped two-pole filter, primed with one whole previous cycle.
    r=x[0].copy()
    y=[]
    b=frames/(frames+2)
    v=r.copy()
    for q in (np.concatenate([x[:-1],x]) if cycle else x):
        v=mix(q,v,b)
        r=mix(v,r,b)
        y.append(r)
    return np.array(y[-len(x):])
def drape(a,poses):
    name=a['name']
    count=len(poses)
    cycle=name in loops
    # Positions of the thigh, knee, shin and instep in the plane of the moving seat.
    goals=np.empty((count,4,2,3))
    basepose=[]
    for i,(p,r) in enumerate(poses):
        pr=r[root]
        drop=max(0,936-p[root][2])*(1-a['fall'][i])
        basepose.append((pr,drop))
        for j,(s,sign) in enumerate(sides):
            path=np.array([p[s+k] for k in ['Thigh','Calf','Foot','Toe0']])
            v=(path-p[root])@pr+base[root]
            v[0,2]=935
            for b,z in enumerate(levels['G']):
                height=z+drop*(935-z)/800
                point=np.array([np.interp(height,v[::-1,2],v[::-1,k]) for k in range(3)])
                goals[i,b,j]=point
    prev=delayed(goals,2.7,cycle)
    inertia=delayed(np.array([p[root] for p,r in poses]),3,cycle)
    heads=delayed(np.array([p['Head'] for p,r in poses]),2,cycle)
    for i,(p,r) in enumerate(poses):
        pr,drop=basepose[i]
        fall=a['fall'][i]
        if name in falls:fall=max(fall,smooth((a['u'][i]-.27)/.125))
        settle=a['settle'][i] if name in falls else 0
        r[seat]=pr
        p[seat]=p[root]-pr@Y*130*settle
        jog=name=='Jog'
        walk=name in gaits
        slip=pr.T@(inertia[i]-p[root])
        slide=r['Spine3'].T@(heads[i]-p['Head'])
        for j,k in enumerate(['Hair'+str(j) for j in range(5)]):
            amount=[.86,.19,0,0,0][j]
            r[k]=lerp(r['Spine3'],r['Head'],amount)
            upper=p['Head']+r['Head']@(base[k]-base['Head'])
            lower=p['Spine3']+r['Spine3']@(base[k]-base['Spine3'])
            move=np.clip(slide[0]*.15,-7,7)
            lag=(max(0,min(25,slide[1]*.2))+(45 if jog else 6 if walk else 0))*(1-fall)
            p[k]=mix(lower,upper,amount)+r['Spine3']@Y*max(0,a['bend'][i]-12)*(.53 if j==1 else 0)+r['Spine3']@np.array([move,lag+a["coil"][i]*9,0])*(j/4)**3

        # Solve the panels in the moving frame of the pelvis.
        legids=np.ravel(sec['legs'])
        lp=np.array([p.get(k,origins[j]) for j,k in enumerate(bones)])
        lr=np.array([r.get(k,I) for k in bones])
        legs=(skin_at(lr,lp,legids)-p[root])@pr+base[root]
        lag=np.clip((prev[i,3,:,1]-goals[i,3,:,1]).mean()*.52,-66,66)
        if name in ('Standing','Fidget'):
            section=np.zeros((3,8,3))
        else:
            section=fit(legs,drop,lag,walk,name in falls)
        # Distribute the lift up to the waist, and let the flutes follow the delayed hem.
        profile=np.einsum('ij,jkl->ikl',rows,section)
        if name in falls:
            land=smooth((a['u'][i]-.375)/.185)
            for b in range(4):
                for j in range(8):
                    q=base[panel('G',j,b)]
                    x,y=q[:2]
                    h=np.cos(j*np.pi/4)
                    floor=[36,28,27,25][b]
                    top=[219,229,189,149][b]
                    if j==7:top-=[5,6,6,9][b]
                    top+=74*settle*(1-settle)
                    ht=mix(floor,top,max(.31 if abs(h)<.2 else 0,clamp(h*1.24)))
                    if j==5:ht+=7
                    if j==3:ht-=3
                    flat=[x*([.195,.24,.205,.199][b]+.18*(abs(h)<.2)),127-ht-y-20,28*b]
                    profile[b,j]=mix(profile[b,j],flat,land)
        depth=profile[:,3:6,1].max(1)
        swing=np.sin(2*np.pi*a['t'][i]) if walk else 0
        length=max(0,depth[3],depth[1]*1.3)+(.3*max(0,slip[1]))
        for b,z in enumerate(levels['G']):
            phase=(935-z)/783
            for j in range(8):
                k=panel('G',j,b)
                p[k]=p[root]+pr@(base[k]-base[root]+profile[b,j])
                r[k]=pr
            for j in (0,1,2,4):
                k=panel('C',j,b)
                q=base[k]
                side={0:-1,1:0,2:0,4:1}[j]
                trail=phase*(97 if jog else 34 if walk else 10)
                dx=phase*(slip[0]*.15-side*(a['coil'][i]*69+24*walk)+swing*47)
                dy=phase*(length+28)+trail
                dz=drop*phase+min(160,(length+trail)**2/1600)*phase
                if walk:
                    wave=np.sin(2*np.pi*a['t'][i]-phase*1.35)
                    dx+=phase*wave*(31 if j==1 else -11)
                    dy+=phase*wave*(24 if j==1 else 9*side)
                if name=='Hit':
                    dx-=a['reach'][i]*phase*(57-42*side)
                    dy-=a['reach'][i]*phase*(51-25*side)
                if name in falls:
                    dy=mix(dy,207+(.955+.045*settle)*(165-(930 if j==1 else 0)),fall)
                    # Let the train fan sideways as its border rolls onto the floor.
                    spread=fall+.30*np.sin(np.pi*fall)
                    # Pull the free ends forward while the rolled edge turns through vertical.
                    if j in (0,4):dy-=[42,78,100,151][b]*np.sin(np.pi*fall**.74)
                    dx=mix(dx,720*((j==0)-(j==4)),spread)
                    dy-=settle*76
                    dz+=fall*105*phase-58*phase*4*fall*(1-fall)
                    dz+=settle*phase*{0:112,1:-84,2:39,4:58}[j]
                p[k]=p[root]+pr@(q-base[root]+[dx,dy,dz])
                r[k]=pr
        # Local clearance for the outermost flute of each strip.
        for k in bones:
            if k.startswith("G") and "_" in k:
                p[k][2]=max(p[k][2],19+22*(1-settle)+40*clamp((1-fall)/.11))
        # Roll the inner return inwards where the long lining chords meet the binding.
        for j in [0,4]:
            k='Return'+str(j)
            g=panel('G',j,3)
            amount=clamp(4*fall*(1-fall))
            r[k]=pr
            p[k]=p[g]+pr@(base[k]-base[g]+Y*(4 if j==0 else -4)*amount)
        # Drop the front panels over the shins, releasing the sides as the knees settle.
        if name=='Death' and 10<i<26:
            sag=[0,.05,.1,.245,.39,.62,.86,1,.97,.86,.75,.60,.445,.31,.15,.04,0][i-10]
            for b,(front,left,right) in enumerate([(69,29,25),(135,93,85),(222,184,147)],1):
                for j,dz in enumerate([front,left,left*.26,0,0,0,right*.26,right]):
                    k=panel('G',j,b)
                    d=dz*sag*(1-smooth((2*i-39)/5) if j and b==1 else 1)
                    shift=np.array([0,-d*.12,-d])
                    if j in (1,2) and b<3:
                        shift[0]+=5*max(0,1-abs(i-23)/2)
                    if b==3 and j in [0,1,7]:
                        if j==0:shift[2]-=max(0,1-abs(i-23)/2)*12
                        r[k]=rot(X,(17 if j==0 else 8)*sag)@r[k]
                        if j==0:
                            p['Return0']+=shift
                            r['Return0']=r[k]
                    p[k]+=shift
        if name in falls:
            lp=np.array([p[k] for k in bones])
            lr=np.array([r[k] for k in bones])
            low_points=[]
            for b in range(4):
                layer=np.ravel([sec[k][8+b:9+b if b<3 else 13] for k in ('cloak','lining')])
                low=skin_at(lr,lp,layer)[:,2].min()
                low_points.append(max(0,2+9*(1-settle)+10*(1-fall)-low))
            for b in range(4):
                shift=max(low_points[b],low_points[3]*[.16,.43,.78,1][b])
                impact=np.exp(-((fall-.66)/.152)**2)
                for j in (0,1,2,4):
                    p[panel('C',j,b)]+=Z*shift+Y*impact*[25,62,89,116][b]
def support(p,r,name):
    # glTF interpolates local rotations. Bound the chord error at the sole halfway between keys.
    def midpoint(k):
        j=index(k)
        if parent[k]:
            b=index(parent[k])
            Q=r[:,b].transpose(0,2,1)
            loc=np.einsum('tij,tj->ti',Q,p[:,j]-p[:,b])
            rot_=Q@r[:,j]
            P,R=midpoint(parent[k])
        else:
            loc,rot_=p[:,j],r[:,j]
            P,R=0,np.broadcast_to(I,(len(p)-1,3,3))
        q=Rotation.from_matrix(rot_).as_quat()
        sign=np.where((q[:-1]*q[1:]).sum(1)<0,-1.,1.)
        return P+np.einsum('tij,tj->ti',R,(loc[1:]+loc[:-1])*.5),R@Rotation.from_quat(q[1:]+sign[:,None]*q[:-1]).as_matrix()
    for side,(s,sign) in enumerate(sides):
        foot=s+'Foot'
        toe=s+'Toe0'
        take=sec['legs'][side]
        i=np.array(take)[V[take,2]<70]
        for _ in range(2):
            z=np.zeros((len(p)-1,len(i)))
            for k in (foot,toe):
                x,m=midpoint(k)
                w=(W[i]*(J[i]==index(k))).sum(1)
                z+=((m[:,2]@(V[i]-base[k]).T)+x[:,2,None])*w
            gap=np.maximum(.22-z.min(1),0)
            up=np.maximum(np.r_[0,gap],np.r_[gap,0])*1.04
            if name in loops:up[0]=up[-1]=max(up[0],up[-1])
            for k in (foot,toe):p[:,index(k),2]+=up
def bake(name):
    if name=='Dead':
        p,r=bake('Death')
        return (np.repeat(v[-1:],frames['Dead']+1,axis=0) for v in (p,r))
    a=tracks(name)
    poses=[pose(a,i) for i in range(len(a['t']))]
    drape(a,poses)
    p=np.array([[p[k] for k in bones] for p,r in poses])
    r=np.array([[r[k] for k in bones] for p,r in poses])
    # Blend complete world poses at transitions, including cloth and the finger chains.
    if name in ('Attack','Cast','Hit','Death'):
        standby=tracks('Standing')
        start=pose(standby,0)
        drape(standby,[start])
        pos,rotations=start
        for i in range(len(p)):
            distance=i if name=='Death' else min(i,len(p)-1-i)
            w=smooth(distance/(3 if name=='Hit' else 5))
            if w==1:continue
            for j,k in enumerate(bones):
                p[i,j]=mix(pos[k],p[i,j],w)
                r[i,j]=lerp(rotations[k],r[i,j],w)
                if 'Finger' in k:
                    b=index(parent[k])
                    p[i,j]=p[i,b]+r[i,b]@(base[k]-origins[b])
                if k.startswith('Hair'):
                    p[i,j]+=r[i,index('Spine3')]@Y*((14 if name=="Hit" else 5)*np.sin(np.pi*w)*(int(k[-1])/4)**2)
            if name=='Hit':
                # The blended forearm axis can drift off its elbow-to-wrist line during recoil.
                e,h,c=map(index,['R_Forearm','R_Hand','R_ForearmTwist'])
                restore=swing(unit(r[i,c]@(origins[h]-origins[e])),unit(p[i,h]-p[i,e]))
                for j,k in enumerate(bones):
                    if j in (c,h) or k.startswith('R_Finger'):
                        pivot=p[i,e if j==c else h]
                        p[i,j]=pivot+restore@(p[i,j]-pivot)
                        r[i,j]=restore@r[i,j]
    support(p,r,name)
    if name in loops:
        p[-1],r[-1]=p[0],r[0]
    return p,r
