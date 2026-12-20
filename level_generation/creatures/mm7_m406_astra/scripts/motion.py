"""World-space retarget, rigid plate controls and plant constraints. Millimetres, Z up."""
from donors import *

def normal(v):return v/np.maximum(norm(v)[...,None],1e-8)
def arm_frame(y,x):
    y=normal(y)
    z=normal(np.cross(x,y))
    return np.stack((np.cross(y,z),y,z),axis=-1)
def fromfile(role,suffix=''):
    d=dict(np.load(W/f'donor_{role}{suffix}.npz'))
    return (dict(zip(d['names'],d['pos'].swapaxes(0,1))),dict(zip(d['names'],d['rot'].swapaxes(0,1))),d['t'])
def skin(x,r):
    a=x-mv(r,heads)
    return sum((mv(r[ix],V)+a[ix])*w[:,None] for ix,w in zip(idx.T,weights.T))

def gait(role,side,f,src):
    # The donor's midstance, measured from the ankle passing below the hip.
    walking=role=='Walking'
    phase=f/(2*roles[role])
    u=(phase-.5*side-(0 if walking else .398)+.5)%1-.5
    support=.239 if walking else .162
    v=(abs(u)-support)/(.5-support)
    swing=smooth(v)
    y=stride[role]*(u-.5*np.sign(u)*swing)
    lift=max(0,src[2]-163)
    z=(lift*(.74 if walking else .58)+28)*smooth(v*2)
    if not walking:z*=.085+.915*smooth((abs(u)-.25)/.105)
    pitch=.24 if walking else .56
    return y,z,pitch*smooth(4*v)*np.sin((u%1-.1)*np.pi*2)

def strike(time,src,handQ,rest):
    # Fit the clan soldier's sword progression to an overhead plane. Measure phase on his
    # hand and weapon mount together, so wrist rotation contributes to the downstroke.
    hand=src['R Hand']
    mount=src['Ybasesword']
    track=hand+90*normal(mount-hand)
    arc=gaussian_filter1d(np.r_[0,np.cumsum(norm(np.diff(track,axis=0)))],3.1)
    span=(arc-arc[45])/(arc[49]-arc[30])
    theta=.63*span+6.51*(time-.75)-.116
    theta+=.255*(np.tanh((time-.725)/.028)-np.tanh(.025/.028))
    theta=-3.23+np.logaddexp(0,6*(theta+3.23))/6
    theta=1.08-np.logaddexp(0,6*(1.08-theta))/6
    lean=.285+.685*smooth((time-.69)/.09)
    travel=np.stack([np.sin(lean),np.zeros(len(time)),-np.cos(lean)],axis=1)
    direction=np.sin(theta[:,None])*travel-np.cos(theta[:,None])*Y
    edge=np.cos(theta[:,None])*travel+np.sin(theta[:,None])*Y
    amt=smooth((time-.17)/.228)*(1-smooth((time-.84)/.29))
    Q=handQ.copy()
    f=np.empty_like(hand)
    for i,k in enumerate(amt):
        Q[i]=rotmix(handQ[i],arm_frame(direction[i],edge[i])@blade.T,k)
        reach=R(Q[i]@blade[:,1],.39*k)@(Q[i]@rest)
        f[i]=unit(reach+(.42+.048*smooth((time[i]-.7)/.1))*k*(Q[i]@blade[:,1]))
    return Q,f

def action(role):
    p,q,times=fromfile(role)
    time=np.arange(len(times))/60
    n=len(time)
    pos=np.zeros((n,len(keys),3))
    mat=np.tile(I,(n,len(keys),1,1))
    moving=role in stride
    dying=role=='Death'
    attack=role=='Attack'
    if moving or attack:pc,qc,_=fromfile(role,'_clan')
    clan=smooth((time-.08)/.25)*(1-smooth((time-.86)/.34))
    if attack:
        # Dook plants in place. Project his shoulder turn into travel and a lead-foot plant.
        step=smooth((times-.083)/.145)*(1-smooth((times-.383)/.16))
        thrust=smooth((time-.683)/.084)*(1-smooth((times-.343)/.192))
    else:thrust=step=np.zeros(n)
    shoulder={}
    directions={}
    hand_axis={}
    for j,l in enumerate(sides):
        vec=lambda g,a,b:normal(g[l+a]-g[l+b])
        u=vec(p,'Forearm','UpperArm')
        f=vec(p,'Hand','Forearm')
        a=vec(p,'Index1','Pinky1')
        if moving:
            mix=.42 if j==0 else .18
            u=normal((1-mix)*u+mix*vec(pc,'Forearm','UpperArm'))
            f=normal((1-mix)*f+mix*vec(pc,'Hand','Forearm'))
        if attack and j:
            def blend(d,x):return normal(d+(x-d)*clan[:,None])
            u=blend(u,vec(pc,'Forearm','UpperArm'))
            f=blend(f,vec(pc,'Hand','Forearm'))
            a=blend(a,vec(pc,'Index1','Pinky1'))
        directions[l]=(u,f)
        hand_axis[l]=a
        shoulder[l]=np.zeros((n,3))
    for frame,t in enumerate(time):
        def setbone(k,x,r):
            pos[frame,index[k]]=x
            mat[frame,index[k]]=r
        def at(k):return pos[frame,index[k]]
        def rot(k):return mat[frame,index[k]]
        def attached(k,v):return at(k)+rot(k)@(v-H(k))
        def donor(k):return p[k][frame]
        def orient(k):return q[k][frame]
        def follow(k,l):setbone(k,attached(l,H(k)),rot(l))
        settle=smooth((t-.59)/.34) if dying else 0
        power=thrust[frame]
        travel=(donor('Pelvis')-[0,48,963])*.935
        if moving:
            travel[1]=0
            if role!='Walking':
                travel[2]+=.18*(travel[2]-np.mean(p['Pelvis'][:,2]-963))
            travel[2]-=52 if role=='Walking' else 58
        if dying:travel[2]*=.974
        travel+=np.array([0,-451,-121])*power
        hip=H('Pelvis')+travel
        def grounded(r):
            return rotmix(I,swing(r@Z,Y),settle*.985)@r if dying else r
        setbone('Pelvis',hip,grounded(orient('Pelvis')))
        for k,last in zip(chain[1:],chain):
            a=grounded(orient(k))
            if moving:
                a=rotmix(a,qc[k][frame],.68 if role=='Walking' else .2)
            if attack:
                a=R(Z,np.arctan2(a[1,0],a[0,0])*.057)@a
            x=attached(last,H(k))
            setbone(k,x,a)
        for j,l in enumerate(sides):
            sign=1-2*j
            # Reconstruct the shoulder socket relative to the upper spine to retain clavicle travel.
            a=l+'Clavicle'
            rotator=rot('Spine3')
            x=attached('Spine3',H(a))
            turn=rotmix(orient(a),qc[a][frame],clan[frame]) if attack and j else orient(a)
            if attack and j:
                x+=clan[frame]*(pc[a][frame]-pc['Spine3'][frame]-H(a)+H('Spine3'))*.22
            setbone(a,x,rotmix(rotator,turn,.25))
            sh=attached(a,H(l+'UpperArm'))
            shoulder[l][frame]=sh
            thigh,shin,foot=[l+k for k in ['Thigh','Calf','Foot']]
            ankle=H(foot).copy()
            ankle[:2]=[sign*151,37-sign*62]
            footQ=I
            if moving:
                y,z,pitch=gait(role,j,frame,donor(foot))
                ankle[:2]=[sign*133,39+y]
                footQ=R(X,pitch)
                ankle[2]=z-((V[s['feet'][j]]-H(foot))@footQ.T)[:,2].min()
            if attack and not j:
                ankle[1]-=500*step[frame]
                ankle[2]+=107*(4*step[frame]*(1-step[frame]))
            if dying:
                f=smooth((t-.05)/.43)
                ankle=(1-f)*ankle+f*(donor(foot)*.902-[0,0,58])
                footQ=rotmix(I,orient(foot),f)
                ankle=ankle*(1-settle)+settle*(hip+np.array([sign*165,-775,-47]))
                footQ=rotmix(footQ,grounded(orient(foot)),settle)
            if role=='Hit' and not j:
                ankle[1]+=(donor(foot)[1]-p[foot][0,1])*.8
                ankle[2]+=max(0,donor(foot)[2]-p[foot][0,2])*.63
            root=attached('Pelvis',H(thigh))
            # The knee plane follows the donor. Foot locking fixes the end of the chain.
            axis=unit(ankle-root)
            e=donor(shin)-(donor(thigh)+donor(foot))/2
            bend=(1-settle)*np.array([.12*sign,-1.,0.])+settle*Z
            bend+=.002*e
            bend=unit(bend-axis*(axis@bend))
            hi=norm(H(shin)-H(thigh))
            lo=norm(H(foot)-H(shin))
            dist=norm(ankle-root)
            cosine=np.clip((lo**2+dist**2-hi**2)/(2*lo*dist),.68,.9998)
            knee=ankle+lo*(-axis*cosine+bend*np.sqrt(1-cosine**2))
            up=swing(H(shin)-H(thigh),knee-root)
            down=swing(H(foot)-H(shin),ankle-knee)
            mid=rotmix(up,down,.5)
            setbone(thigh,knee+up@(H(thigh)-H(shin)),up)
            setbone(shin,knee,down)
            setbone(l+'Calf_h',knee,mid)
            setbone(foot,ankle,footQ)
            for toe in ['Toe0','Toe01']:follow(l+toe,foot)
            for side in ['F','B']:
                for edge in ['','S']:
                    name='Skirt_'+edge+side+l[0]
                    pivot=H(name)
                    v=rot('Pelvis').T@up
                    angle=np.arctan2(v[2,1],v[2,2])
                    a=min(0,angle) if side=='F' else max(0,angle)
                    b=rot('Pelvis')@R(X,a*.94)
                    skew=rot('Pelvis')@Y*((-1 if side=='F' else 1)*min(48,abs(a)*55))
                    if dying and side=='F':
                        # During the fall, use the actual knee pitch in the pelvis frame as the skirt guide.
                        v=rot('Pelvis').T@(knee-root)
                        ang=np.arctan2(v[1],-v[2])
                        f=smooth((t-.29)/.16)*(1-smooth((t-.72)/.18))
                        b=rot('Pelvis')@R(X,a*.94*(1-f)+min(0,ang)*f)
                        skew+=rot('Pelvis')@(-Y*24+Z*32*min(1,-ang)*(1-smooth((t-.54)/.08)))*f
                    setbone(name,attached('Pelvis',pivot)+skew,b)
                    # Pull the hem in on the recovering leg, retaining the flare at the seam.
                    hem=name+'_Hem'
                    ref=np.array([sign*125,-130 if side=='F' else 139,700])
                    local=up.T@(attached(name,ref)-knee)+H(shin)
                    drift=sign*125-local[0]
                    target=-114 if side=='F' else 131
                    # Give the wing of a raised poleyn room at the outer corner.
                    if edge and side=='F':target-=np.clip((680-local[2])*.34,0,29)
                    if edge and side=='B' and role=='Hit':target+=23
                    offset=target-local[1]
                    fall=smooth((t-.36)/.12)*(1-smooth((t-.75)/.14)) if dying else 0
                    blend=1-.91*fall
                    if role=='Hit' and side=='B':
                        blend*=1-.96*smooth((t-.05)/.1)*(1-smooth((t-.5)/.17))
                    pull=up@np.array([np.clip(drift,-52,52)*.7,np.clip(offset,-80,80),np.clip((633-local[2])*.47,0,54) if side=='F' else 0])
                    setbone(hem,attached(name,H(hem))+blend*pull,b)
        if frame==n-1 and (moving or role=='Standing'):
            pos[-1]=pos[0]
            mat[-1]=mat[0]
    for j,l in enumerate(sides):
        sign=1-2*j
        u,f=directions[l]
        sh=shoulder[l]
        if attack and j:
            project=smooth((time-.687)/.071)*(1-smooth((time-.88)/.22))
            sh+=project[:,None]*[12,-170,22]
        pivot=H(l+'UpperArm')
        e=elbow[j]
        w=wrist[j]
        rest=unit(w-e)
        m=neutral if j else I
        baseQ=mat[:,index['Spine3']]
        # Space for the rolled armhole and inside elbow during a high raise.
        outward=baseQ[:,:,0]*sign
        side=np.clip((.31-dot(outward,u)),0,.55)
        u=normal(u+outward*side[:,None]*.44)
        u=normal(u+.22*outward)
        if attack:
            high=np.clip((p['R Hand'][:,2]-1100)/410,0,1)[:,None]
            if j:
                # Bring the donor's outward upper arm into the vertical plane of the cut.
                lift=clan*(1-smooth((time-.53)/.22))
                sh+=lift[:,None]*[86,27,109]
                sh[:,2]-=24*lift*smooth((time-.394)/.085)
                u=normal(mv(Rotation.from_rotvec(lift[:,None]*Y*1.14).as_matrix(),u)-lift[:,None]*1.83*Y-lift[:,None]*.405*X)
                reach=clan-lift
                u=normal(u+reach[:,None]*[.13,-1.48,1.58])
            else:
                u=normal(u+.59*high*X)
                f=normal(f+.91*high*X)
        if dying:
            fade=smooth((time-.63)/.32)[:,None]
            u=normal(u*(1-fade*Z)+fade*Z*-.09)
            f=normal(f*(1-fade*Z)+fade*Z*-.085)
        if moving or role=='Hit':
            # Leave clearance for the swinging glove alongside the open panel and the cuisse.
            gap=.23 if role=='Walking' else .17
            f=normal(f+gap*sign*X)
        if role=='Fidget' and j:
            # Keep some flexion in the elbow at the end of the outward flourish.
            angle=np.arccos(np.clip(dot(u,f),-1,1))
            amount=np.maximum(0,np.radians(19)-angle)
            u=normal(u+amount[:,None]*normal(dot(u,f)[:,None]*u-f))
        centers=sh+u*norm(e-pivot)
        wrists=centers+f*norm(w-e)
        if j:
            direction=hand_axis[l].copy()
            if not moving:
                # Carry across the chest where the hand is low and close to its rest station.
                a=1-smooth(norm(p['R Hand']-[-370,-130,1067])/335)
                direction=normal(direction+a[:,None]*[.63,.18,.04])
            if dying:
                a=smooth((time-.63)/.32)
                direction[:,2]=(1-a)*direction[:,2]-.09*a
            # Keep the direction on the thumb side with the wrist close to neutral.
            through=dot(f,direction)
            direction=normal(direction-(through-np.clip(through,-.33,.16))[:,None]*f)
            handQ=arm_frame(f,direction)@arm_frame(rest,blade[:,1]).T
            if attack:
                handQ,f=strike(time,pc,handQ,rest)
                flex=smooth((time-.17)/.228)*(1-smooth((time-.84)/.29))
                wrists=centers+f*(norm(w-e)+12*flex[:,None])
        else:
            axis=hand_axis[l]
            handQ=arm_frame(f,axis)@arm_frame(rest,-B[:,0]).T
        previous=0.
        for frame,t in enumerate(time):
            dst=centers[frame]
            fore=f[frame]
            body=baseQ[frame]
            U=swing(body@(e-pivot),u[frame])@body
            Q=handQ[frame]
            A=swing(Q@rest,fore)@Q
            # Unwrap axial rotation through the raise and recovery. Independently taking
            # the shortest elbow rotation at each sample would flip the skin at 180 degrees.
            rel=Rotation.from_matrix(A@U.T).as_quat()
            roll=2*np.arctan2(rel[:3]@u[frame],rel[3])
            previous=roll+2*np.pi*round((previous-roll)/(2*np.pi))
            share=.45*previous*smooth(t/.3)*smooth((time[-1]-t)/.38) if attack and j else 0
            U=R(u[frame],share)@U
            joint=l+'UpperArm'
            setbone(joint,sh[frame],U)
            setbone(l+'Forearm',dst,A@m.T)
            setbone(l+'Hand',wrists[frame]+(Q@(anchor-w) if j else 0),Q@m.T)
            for d in digits:
                for k in range(1,4):follow(l+d+str(k),l+'Hand')
            if j:follow('Sword',l+'Hand')
            for i,row in enumerate(s['arms'][j][:11]):
                if i==4:continue
                a=[.17,.37,.65,.88,1,1,1,1,1,1,1][i]
                b=[0,0,0,0,0,.12,.28,.46,.64,.82,1][i]
                c=raw[row].mean(0)
                D=rotmix(body,swing(body@(e-pivot),u[frame])@body,a)
                D=R(unit(D@(e-pivot)),share*a)@D
                M=rotmix(D,A,b)
                center=(sh[frame]+D@(c-pivot))*(1-b)+(dst+A@(c-e))*b
                center+=outward[frame]*np.interp(i,[0,1,3,4,10],[13,16,5,0,0])
                setbone(l+'UpperArm_'+str(i),center,M@(twist(i).T if j else I))
    if role=='Standing' or moving:
        pos[-1]=pos[0]
        mat[-1]=mat[0]
    return pos,mat

# Measure from the lining of both leaves to each cuisse. Free corners can swing out.
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles
def panel_data(j):
    leg=sum([row for d,row in s['legs'][j].items() if int(d)<=661],[])
    # Include the plate above the top cuisse ring, up to the shared saddle.
    leg+=s['hiprows'][-1]
    faces=T[np.isin(T,leg).all(1)]
    points=[sum([l[:8] if b==1-j else l[-8:] for a,l in p[-3:]],[]) for b,p in enumerate(s['panels'])]
    return np.array(points),faces
sections=list(map(panel_data,range(2)))
def gap(v,j):
    ids,t=sections[j]
    pts=v[ids.ravel()]
    a,b,c=v[t].transpose(1,0,2)
    from scipy.spatial import cKDTree
    _,near=cKDTree((a+b+c)/3).query(pts,k=16)
    dst=np.repeat(pts,16,axis=0)
    k=near.ravel()
    hit,_=closest_on_triangles(dst,a[k],b[k],c[k])
    d=hit-dst
    d=d.reshape(2,-1,3)
    return d[np.arange(2),norm(d).argmin(1)]
def settle_cloth(pos,mat,body,role):
    for j,l in enumerate(sides):
        offsets=np.zeros((len(body),2,3))
        for i,v in enumerate(body):
            for b,d in enumerate(gap(v,j)):
                if norm(d)>38:offsets[i,b]=unit(d)*(norm(d)-38)
        offsets=gaussian_filter1d(offsets,.5,axis=0,mode='nearest')
        for b,f in enumerate(['F','B']):
            ix=[index['Skirt_'+a+f+l[0]+'_Hem'] for a in ('','S')]
            # Allow the knees to go past the hem when the hips roll back onto the ground.
            pull=1
            if role=='Death':
                t=np.arange(len(body))/60
                release=smooth((t-.46)/.14)*(1-smooth((t-.63)/.11))
                pull=(1-.7*release)[:,None,None] if f=='F' else 0
            pos[:,ix]+=pull*offsets[:,b,None]
            upper=[index['Skirt_'+a+f+l[0]] for a in ('','S')]
            pos[:,upper]+=offsets[:,b,None]*(1.18 if role=='Death' else .85)
        for i,v in enumerate(body):
            if offsets[i].any():body[i]=skin(pos[i],mat[i])

def save():
    data=dict(names=[full(k) for k in keys],parent=parent,h=heads/1000,basis=axes,weights=dense,bind=V/1000)
    for role in roles:
        if role=='Dead':
            pos=np.repeat(pos[-1:],61,0)
            mat=np.repeat(mat[-1:],61,0)
        else:
            pos,mat=action(role)
        if role in ('Attack','Fidget','Hit','Death'):
            for end in ([0] if role=='Death' else [0,-1]):
                for i in range(5):
                    a=1-smooth(i/5)
                    k=(end-i if end else i)
                    pos[k]+=a*(start-pos[k])
                    mat[k]=np.array([rotmix(x,y,a) for x,y in zip(mat[k],initial)])
        # Recompose rigid descendants after easing the world targets into the common stand.
        for i,k in enumerate(keys):
            if k=='Sword' or any(a in k for a in digits+['Toe']):
                a=parent[i]
                mat[:,i]=mat[:,a]
                pos[:,i]=pos[:,a]+mv(mat[:,a],heads[i]-heads[a])
        body=np.array([skin(x,r) for x,r in zip(pos,mat)])
        if role!='Dead':settle_cloth(pos,mat,body,role)
        if role in stride or role=='Standing':
            pos[-1]=pos[0]
            body[-1]=body[0]
        prop=weapon['v']@trans(mat[:,-1]@axes[-1])+pos[:,-1,None]
        floor=np.minimum(body[:,:,2].min(1),prop[:,:,2].min(1))
        if role=='Death':
            for q in [pos,body,prop]:q[:,:,2]-=floor[:,None]
        if role=='Standing':
            start,initial=pos[0],mat[0]
        data[role+'X']=pos/1000
        data[role+'R']=mat
        np.save(W/(role+'_skin.npy'),body.astype('f'))
        np.save(W/(role+'_prop.npy'),prop.astype('f'))
        print(role,np.round([floor.min(),floor.max(),body[:,:,2].max()]),flush=True)
    np.savez(W/'motion.npz',**data)
if __name__=='__main__':save()
