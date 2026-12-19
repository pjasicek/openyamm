"""World-space transfer to the measured section rig. Positions in mm, frames at 60 Hz."""
from take6 import *
from scipy.ndimage import gaussian_filter1d
chosen=dict(Walking=walks[4],Jog=runs[2],Running=runs[1],Attack=blows[0],Cast=casts[4],Hit=hits[1],Death=falls[2])
stride=dict(Walking=1375.,Jog=1954.,Running=1760.)
# Source frames at the start of heel contact and departure of the toe.
plants=dict(Walking=((7.5,26.8),(24.8,44.3)),Jog=((6.5,13.3),(17.3,23.8)),Running=((5.4,12.7),(16.4,23.8)))
timing={
 'Attack':([0,8,27,34,41,46,49,54,60,67,73],[0,2,7.3,9,11.3,13.65,15.2,20,26,32,36]),
 'Cast':([0,10,24,34,40,47,51,55,64,73],[0,1.6,3.8,5.2,6,7.9,10,17,23,30]),
 'Hit':([0,3,7,14,24,37,45],[0,1.4,3.8,6,9,12.2,15]),
 'Death':([0,5,11,18,26,35,43,48,54,60,69,79,85],[0,7,15,32,46,55,61,64,68,76,87,101,109])}
base=np.load(work/'motion.npz')
rest=np.load(work/'actions.npz')
x0,r0=base['StandingX'][0]*1000,base['StandingR'][0]
rigidpole=wood@C@axes[staff].T
def curve(a,x,y):return PchipInterpolator(x,y)(np.clip(a,x[0],x[-1]))
def span(t,a,b):return ease((t-a)/(b-a))
def window(t,a,b,c,d):return span(t,a,b)-span(t,c,d)
def normrange(v):return (v-v.min())/np.ptp(v)
def soft(x,k):return k*np.tanh(x/k)
def loadtake(role):
    p,r=source(chosen[role])
    n=roles[role]
    t=np.arange(n+1)
    gait=role in stride
    at=np.linspace(0,len(p)-1,n+1) if gait else curve(t,*timing[role])
    def resample(x):
        if gait:
            x=x.copy()
            x[-1]=x[0]
        v=CubicSpline(np.arange(len(p)),x,bc_type='periodic' if gait else 'not-a-knot')(at)
        if gait:return np.vstack([gaussian_filter1d(v[:-1],.75,axis=0,mode='wrap'),gaussian_filter1d(v[:-1],.75,axis=0,mode='wrap')[:1]])
        return gaussian_filter1d(v,.83,axis=0)
    return at,resample(p),np.array([resample(angles(r[:,j])) for j in range(len(r[0]))]).transpose(1,0,2)
def contact_foot(side,pitch):
    # Roll on the actual convex sole, integrating the no-slip contact point.
    j=legs[side][-1]
    vs=V[(W[:,j]==1)&(V[:,2]<155)]-heads[j]
    q=turn(x=pitch)
    v=vs@q.T
    z=-v[:,2].min()
    ph=np.linspace(0,np.radians(pitch),25)
    height=-np.min(np.outer(vs[:,1],np.sin(ph))+np.outer(vs[:,2],np.cos(ph)),axis=0)
    return q,np.array([0.,-np.mean((height[1:]+height[:-1])/2)*ph[-1],z-134])
def feet(role,p,a,at):
    t=np.arange(len(p))
    running=role in ('Jog','Running')
    targets=[]
    for s,leg in enumerate(legs):
        j=12+s*8
        sg=1-2*s
        pitch=a[:,j,0].copy()
        shift=np.zeros((len(t),3))
        if role in stride:
            start,end=plants[role][s]
            N=at[-1]
            duration=(end-start)/N
            phase=((at-start)/N)%1
            g=sat((phase-duration)/(1-duration))
            pitch=soft(pitch,86 if running else 58)
            pitch*=np.minimum(1,abs(pitch)/4)
            # During swing follow the captured ankle relative to the hip.
            raw=p[:,j]-p[:,0]
            y=raw[:,1]-raw[:,1].mean()
            fy=y*(670 if running else 697)/np.ptp(y)
            back=(phase-duration*.5)*stride[role]
            nextstep=back-stride[role]
            roll=np.array([contact_foot(s,b)[1] for b in pitch])
            easeout=span(g,0,.39)
            easein=span(g,.67,1.)
            shift[:,1]=(back+roll[:,1])*(1-easeout)+fy*(easeout-easein)+(nextstep+roll[:,1])*easein
            shift[:,0]=-sg*(14 if running else 21)+(raw[:,0]-raw[:,0].mean())*.44*(easeout-easein)
            air=p[:,j,2]-p[:,j,2].min()
            shift[:,2]=(np.maximum(35,air-roll[:,2]) if running else np.maximum(37,air-roll[:,2]))*window(g,0,.25,.78,1.)
            if running:shift[:,2]+=58*window(g,.08,.28,.59,.79)
        elif role=='Attack':
            foot=window(t,6,41,57,72) if s==0 else window(t,38,53,56,70)
            pitch*=span(t,0,8)*(1-span(t,63,73))
            if s==0:
                move=window(t,14,41,59,72)
                shift[:,1]=-308*move
                shift[:,0]=42*move
                shift[:,2]=69*window(t,11,26,34,41)+54*window(t,58,64,65,73)
            else:shift[:,1]=0
        elif role=='Cast':
            pitch*=0
        elif role=='Hit':
            lift=window(t,0,7,15,26) if not s else t*0.
            shift[:,2]=lift*68
            pitch=pitch*lift
        else:
            pitch*=0
        result=[]
        for i,k in enumerate(t):
            q,d=contact_foot(s,pitch[i])
            if role in stride:d[1]=0
            result.append((x0[leg[-1]]+shift[i]+d,q))
        targets.append(list(zip(*result)))
    for i in range(len(t)):
        low=min(z[0][i][2]-(contact_foot(s,angles(z[1][i][None])[0,0])[1][2]+134) for s,z in enumerate(targets))
        for z in targets:z[0][i][2]-=max(0,low-15)
    return targets

def body(role,at,p,a):
    n=len(p);t=np.arange(n)
    gait=role in stride
    run=role in ('Jog','Running')
    P0=p[:,0].copy()
    sh=heading(p[:,7]-p[:,15])
    # Condense the captured lumbar, thoracic and clavicle chains into one weighted spine.
    back=a[:,1]*.13+a[:,2]*.23+a[:,3]*.64
    yaw=.77*sh+.23*back[:,2]
    h=a[:,0].copy()
    headrot=.25*a[:,4]+.75*a[:,5]
    blendin=np.ones(n)
    if gait:
        h-=h.mean(0)
        P0-=P0.mean(0)
        P0[:,2]-=44 if run else 31
        P0[:,0]*=1.3
        P0[:,0]+=-2.5*h[:,1]
        yaw-=yaw.mean()
        if not run:yaw+=.83*(p[:,9,1]-p[:,17,1]-(p[:,9,1]-p[:,17,1]).mean())/46
        back[:,0]+= (10 if run else 3.7)-back[:,0].mean()
        back[:,1]-=back[:,1].mean()
        headrot-=headrot.mean(0)
        headrot[:,0]+=4 if run else 0
    else:
        P0-=P0[0].copy()
        if role=='Attack':
            # Convert the two-handed revolving cut into a one-handed blow on the forward line.
            h[:,2]=(h[:,2]+54)*.405
            h[:,0]-=h[0,0]
            yaw=(yaw+58)*.32-11
            back[:,0]=back[:,0]-15+11*span(at,10,16)
            P0[:,0]+=34*span(at,9,17)
            P0[:,2]-=2
            headrot[:,0]-=23
            headrot[:,2]=yaw*.24
            blendin=window(t,0,13,60,73)
        if role=='Cast':
            h[:,2]+=31
            yaw=(yaw+48)*.82
            back[:,0]=back[:,0]-22+12*span(at,6,9)
            headrot[:,0]-=30
            headrot[:,2]=yaw*.25
            blendin=window(t,0,13,55,73)
        if role=='Hit':
            h[:,2]+=41
            yaw=yaw+60
            back[:,0]-=24
            back[:,1]-=6
            headrot[:,0]-=21
            headrot[:,2]+=10
            blendin=window(t,0,6,32,45)
        if role=='Death':
            h[:,2]+=56*(1-span(at,8,50))
            yaw+=54*(1-span(at,4,36))
            back[:,0]-=29*(1-span(at,0,12))
            headrot[:,0]-=11*(1-span(at,5,25))
            P0[:,1]+=134*span(at,42,66)
            P0[:,2]-=195*span(at,29,60)
            blendin=span(t,0,5)
    back[:,2]=yaw
    tr=[]
    for i,b in enumerate(blendin):
        Q=turn(*(b*h[i]))
        S=turn(*(b*back[i]))
        H=turn(*(b*headrot[i]))
        if role=='Death':
            Q=death_hips(at[i],Q,S)
            S=S@turn(x=3*span(at[i],69,76))
            H=H@turn(x=-4.5*span(at[i],69,76))
        # Neck and head share the rotation around the virtual pivot inside the rolled collar.
        rel=Rotation.from_matrix(S.T@H).as_rotvec()
        H=S@rot(np.radians(soft(np.degrees(rel),np.array([25.,18.,39.]))))
        if role=='Death':
            H=H@turn(x=-10*span(i,56,62)+3*window(i,62,64,65,68))
        origin=x0[hips]+P0[i]*b
        x=x0.copy()
        q=r0.copy()
        for j in range(1,len(x)):
            q[j]=Q
            x[j]=origin+Q@(x0[j]-x0[hips])
        center=origin+blend(Q,S,.32)@(heads[spine]-heads[hips])
        if role in ('Hit','Death'):
            # Seat the belt on the waist, rotating about the highest belt loop.
            fac=window(i,17,23,36,43) if role=='Hit' else window(i,27,35,48,54)
            center+=fac*(origin+Q@[0,2,131]-S@[0,0,35]-center)
        x[spine]=center
        q[spine]=S
        x[neck]=center+S@(heads[neck]-heads[spine])
        q[neck]=blend(S,H,.5)
        q[head]=q[hair]=H
        for j in [head,hair]:
            par=parent[j]
            x[j]=x[par]+q[par]@(heads[j]-heads[par])
        for j in cloth[:2]:
            x[j]=center+S@(heads[j]-heads[spine])
            q[j]=S
        for j,(z,l) in enumerate(tails):
            carried=1. if gait else b
            x[z]+=Q@[0,-10*carried,0]
            x[l]+=Q@[0,-(48 if gait else 56)*carried,0]
        tr.append((x,q))
    return tr,blendin
def death_hips(k,q,s):
    return blend(q,s,.62*span(k,48,70))@turn(x=-29*window(k,41,60,62,69))
def fit_leg(x,q,s,knee,ankle,orient):
    upper,hem,thigh,shin,foot=legs[s]
    sg=1-2*s
    q[foot]=orient
    x[foot]=ankle
    Q=q[hips]
    H=x[hips]+Q@[sg*124,17,0]
    D=ankle-H
    # Fit the knee in the captured bend plane. The boot is rigid below the cuff.
    L=length(D)
    direction=unit(D)
    plane=knee-H-dot(knee-H,direction)*direction
    bend=Q@[.16*sg,-1,0]
    polevec=bend-dot(bend,direction)*direction
    mid=unit(plane+polevec*160)
    fold=sat((845-L)/102)
    upperLen,lowerLen=466.-42*fold,352.-10*fold
    along=(L*L+upperLen**2-lowerLen**2)/(2*L)
    ideal=H+direction*along+mid*np.sqrt(max(0.,upperLen**2-along**2))
    knee+=fold*(ideal-knee)
    k0=x[hips]+Q@(heads[shin]-heads[hips])
    high=(Q.T@(knee-k0))[2]
    knee-=Q[:,2]*max(0,high-163)*.78
    x[shin]=knee
    local=Q.T@(knee-(x[hips]+Q@(heads[shin]-heads[hips])))
    # Skirt drapes over the moving thigh. Move the lining forward with it.
    x[upper]+=Q@[0,.08*local[1],0]
    x[hem]+=Q@[0,.14*local[1],.125*local[2]]
    d=align(Q@(heads[shin]-heads[thigh]),knee-x[hem])@Q
    c=align(Q@(heads[foot]-heads[shin]),ankle-knee)@Q
    q[thigh]=blend(Q,d,.12)
    q[shin]=blend(d,c,.39)
    x[thigh]=x[hem]+Q@(heads[thigh]-heads[hem]+np.array([.32*local[0],.30*local[1],.40*local[2]]))
    x[thigh]+=Q@[sg*12*fold,0,-.16*max(0,local[2]-135)]
    # The lining is shared at the crotch. Keep both sides of that seam together.
    if s==1:
        row=[j[1] for j in legs]
        offsets=x[row]-(x[hips]+(heads[row]-heads[hips])@Q.T)
        corr=offsets.mean(0)-offsets
        x[row]+=.72*corr
        for z,leg in enumerate(legs):
            x[leg[2]]+=.72*corr[z]

def legs_fit(role,poses,p,a,at,fade):
    targets=feet(role,p,a,at)
    for i,(x,q) in enumerate(poses):
        for s,leg in enumerate(legs):
            sg=1-2*s;j=11+8*s
            ankle=targets[s][0][i]
            orient=targets[s][1][i]
            hip=x[hips]+q[hips]@[114*sg,18,0]
            # Hinge plane and heel kick both come from the captured thigh / calf.
            bend=p[i,j]-(p[i,j-1]+p[i,j+1])/2
            bend-=unit(ankle-hip)*dot(unit(ankle-hip),bend)
            bend[0]=sg*max(8,bend[0]*sg)
            knee=.57*ankle+.43*hip+np.array([13*sg,0,-23])+bend
            if role not in stride:
                offset=hip-x0[hips]-[114*sg,18,0]
                knee=x0[leg[-2]]+offset*.44+(ankle-x0[leg[-1]])*.56
                knee+=np.array([sg*27,-1,0])*fade[i]
                knee+=np.array([0,-max(0,-offset[2])*.81,0])
                knee+=np.array([bend[0]*.24,bend[1]*.25,0])*fade[i]
            if role=='Death':
                knee,ankle,orient=fall_feet(i,s,x,p,a,at,knee,ankle)
            fit_leg(x,q,s,knee,ankle,orient)
        if role=='Death':
            landing(i,x,q,at[i])

def landing(i,x,q,k):
    for s,leg in enumerate(legs):
        u,h,t,j,a=leg
        # The boot toe follows the tibia while it tucks under the collapsing body.
        rot=align(heads[a]-heads[j],x[a]-x[j])
        amount=window(k,40,54,63,71)
        q[a]=blend(q[a],rot,amount)
        footz=((V[W[:,a]==1]-heads[a])@q[a].T)[:,2].min()
        x[a,2]=max(-footz,x[a,2])
        if s==0:
            x[t]+=q[hips]@[0,0,-34*window(i,46,48,52,54)]
def fall_feet(i,s,x,p,a,at,knee,ankle):
    sg=1-2*s
    k=at[i];j=11+8*s
    origin=x[hips]
    load=span(k,32,58)
    land=span(k,56,68)
    fall=span(k,44,64)
    roll=span(k,75,93)
    dx=p[i,j+1]-p[i,0]
    ankle1=origin+np.array([sg*max(180,dx[0]*sg),dx[1],dx[2]])
    angle=-86*land+np.clip(a[i,j+1,0]+88,-24,36)*land+22*window(k,41,57,59,68)
    ort=turn(angle,sg*24*land,-sg*17*land)
    footV=V[W[:,legs[s][-1]]==1]-heads[legs[s][-1]]
    ground=-(footV@ort.T)[:,2].min()
    ankle+=fall*(ankle1-ankle)
    ankle[:2]+=window(k,44,59,65,84)*np.array([sg*116,-255 if s else -99])
    ankle[2]=ground+land*max(0,p[i,j+1,2]-p[-1,j+1,2])
    if not s:ankle[2]+=span(k,54,62)*(1-land)*36
    knee1=origin+(p[i,j]-p[i,0])
    knee1[0]=origin[0]+sg*max(135,(knee1[0]-origin[0])*sg)
    knee1[2]=max(99,knee1[2])
    knee1[0]=sg*144+origin[0]+(knee1[0]-(sg*144+origin[0]))*span(k,59,68)
    knee+=(knee1-knee)*load
    return knee,ankle,ort

def armcontrols(role,p,a,at,fade):
    # Source elbow and wrist excursions relative to the moving ribcage.
    n=len(p)
    local=mv(trans(Rotation.from_euler('xyz',a[:,3],degrees=True).as_matrix())[:,None],p-p[:,0,None])
    reach=[]
    for s in (0,1):
        j=7+s*8
        el=local[:,j+1]-local[:,j]
        wrist=local[:,j+2]-local[:,j]
        fwd=.53*el[:,1]+.47*wrist[:,1]
        swing=normrange(fwd)
        y=normrange(wrist[:,1])
        height=normrange(wrist[:,2])
        col=a[:,j-1]-a[:,3]
        reach.append(np.stack([swing,y,height,col[:,2]-col[0,2],normrange(el[:,2])],axis=1))
    return np.array(reach)
def armfit(role,i,s,x,q,drive,k,b):
    sg=1-2*s
    ids=limbs[s];S=q[spine]
    a,e,h=ids[0],ids[4],ids[-1]
    swing,y,z,clav,high=drive
    walk=role=='Walking'
    gait=role in stride
    load=0.
    # Drape follows the swept upper arm. Carry and elevated deltoid frames
    # are the two measured physical fits of the rig.
    X=heads.copy();R=np.tile(I,(len(X),1,1))
    arm=0.
    if not s:
        if gait:
            arm=(-33+60*swing if walk else -47+65*swing)
            bend=-7-6*z if walk else -37-18*z
        elif role=='Cast':
            load=span(k,1.3,6.9)*(1-span(k,17,28))
            arm=-11*(1-load)*b
            bend=-24*b*(1-load)
        elif role=='Attack':
            arm=(-40+78*normrange_attack(k,swing))*b
            bend=-20*b
        elif role=='Hit':
            arm=(-44+71*swing)*b
            bend=-17*b
        else:
            arm=(-56+82*swing)*b
            bend=-23*b
        arm+=.12*soft(clav,26)*b
        arms(X,R,s,load,np.zeros(3),arm+1.5,-6*(1-load),0,0)
        if role=='Cast':
            # Turn the released forearm and palm out from the lifted guard.
            release=span(k,5.7,8.35)*load
            g=turn(x=67*release)
            X[h]=X[e]+g@(X[h]-X[e])
            R[h]=g@R[h]
        if role=='Death':
            alpha=span(k,19,64)
            g=turn(x=12*span(k,66,85),y=-32*alpha)
            pivot=np.array([238,0,1331])
            for j in [a,e,h]:
                X[j]=pivot+g@(X[j]-pivot)
                R[j]=g@R[j]
        g=turn(x=bend)
        X[h]=X[e]+g@(X[h]-X[e])
        R[h]=g@R[h]
        X[e]+=[9+32*load,-8,-7-35*load]
        if role=='Cast':X[h]=X[e]+unit(X[h]-X[e])*min(246,length(X[h]-X[e]))
        if gait:X[e,0]+=6*span(arm,13,22)
    else:
        if gait:
            arm=-21+37*swing if walk else -43+68*swing
            tilt=-8+16*(1-y) if walk else 27+24*(1-y)
            rise=55+37*z if walk else 0
            poleturn=-4 if walk else -10
            roll=0 if walk else -23
        elif role=='Attack':
            # The captured sweep is redirected into the enemy. Drive the fist
            # after the hips and the ferrule after the fist.
            slash=span(k,10.15,15.8)
            arm=b*(20*swing-8-51*slash)
            tilt=b*(-31*span(k,0,8)+132*slash+7*window(k,15,19,23,29))
            rise=62*b
            poleturn=-26*b*slash
            roll=-44*b*slash
        elif role=='Cast':
            arm=b*(-29+40*swing)
            tilt=b*(-21-12*z+59*span(k,5,9))
            rise=65*b
            poleturn=0
            roll=-8*b
        elif role=='Hit':
            arm=(-32+49*swing)*b
            tilt=(-12-29*z)*b
            rise=9*b
            poleturn=0
            roll=-10*b
        else:
            arm=(-43+61*swing)*b
            tilt=(-33-14*z)*b
            rise=20*b
            poleturn=0
            roll=0
        arm+=.12*soft(clav,26)*b
        arms(X,R,s,0,np.zeros(3),arm,0,0,0)
        X[e]+=[-40,-21,-28]
        X[e,2]+=rise
        # The hand follows the forearm. The cuff rolls about the handle plane.
        G=turn(x=tilt,z=poleturn)@turn(z=roll)
        if role=='Death':
            g=turn(y=14*span(k,16,63))
            X[e]=[-238,0,1331]+g@(X[e]-[-238,0,1331])
            R[a]=g@R[a]
            G=blend(g@G,turn(x=0,z=-58),span(k,46,74))
        R[h]=G
        X[h]=X[e]+G@(x0[h]-x0[e])
        if role=='Hit':
            G=turn(x=-59*span(i,0,8)*(1-span(i,22,45)),y=5*b,z=-10*b)
            R[h]=G
            X[h]=X[e]+G@(x0[h]-x0[e])
        if role=='Attack':
            G=blend(G,S.T@turn(x=85+9*span(k,15.2,20))@turn(z=-42),window(k,10,15,23,34))
            R[h]=G
            X[h]=X[e]+G@(x0[h]-x0[e])
        if role not in ('Death','Hit'):
            grip=X[h]+G@(heads[staff]-heads[h])
            low=(x[spine]+S@(grip-heads[spine]))[2]+(rigidpole@(S@G).T)[:,2].min()
            if low<4:
                delta=S.T@[0,0,4-low]
                X[h]+=delta
                X[e]+=delta
                X[cloth[3][2],2]+=2.2*delta[2]
    pivot=np.array([sg*238,0,1331])
    top=pivot+[sg*(34+45*load),-73*load,-71+86*load]
    X[a]=top+.17*(X[e]-top)
    if role=='Death':
        delta=unit(X[e]-X[a])*min(0,(137 if s else 113)-length(X[e]-X[a]))
        X[e]+=delta;X[h]+=delta
    k1,ang=arc(-sg*(R[a]@f[s][0])[:,2],unit(X[e]-X[a]))
    R[a]=spin(k1,ang*.45)@R[a]
    if role not in stride and not (role=='Cast' and not s):
        # Match the exact standing grip and shoulder at transitions.
        if role=='Hit' and s:b=window(i,0,2,43,45)
        for j in [a,e,h]:
            X[j]=x0[j]-[10,0,0]+b*(X[j]-x0[j]+[10,0,0])
            R[j]=blend(r0[j],R[j],b)
    for j in [*cloth[s+2],holes[s][0],a,e,h]:
        x[j]=x[spine]+S@(X[j]-heads[spine])
        q[j]=S@R[j]
    if s and role!='Death':
        low=(x[h]+q[h]@(heads[staff]-heads[h]))[2]+(rigidpole@q[h].T)[:,2].min()
        if low<.15:
            extra=.15-low
            x[h,2]+=extra
            x[e,2]+=extra*(.18 if role=='Hit' else .65)
            x[a,2]+=extra*.11
    return load
def normrange_attack(k,swing):
    return .27*swing+.73*span(k,11,16)
def close_arm(s,x,q,load,prior):
    ids=limbs[s];h=ids[-1]
    q[ids[12:15]]=q[h]
    x[ids[12:15]]=x[h]+(heads[ids[12:15]]-heads[h])@q[h].T
    p,r=x[ids],q[ids]
    prior=flex(p,r,f[s],1-2*s,prior,pi*s)
    x[ids],q[ids]=p,r
    for j in [sockets[s]]+sum(chain[s*5:s*5+5],[]):
        par=parent[j]
        x[j]=x[par]+q[par]@(heads[j]-heads[par])
        q[j]=q[par]
        if not s:q[j]=q[par]@blend(r0[par].T@r0[j],I,load)
    return prior
def land_staff(x,q,k):
    # Seek the ground with the ferrule as the knees give. The wrist follows
    # the bent elbow, keeping the clamped fist in its measured grip.
    a,e,h=limbs[1][0],limbs[1][4],hands[1]
    weight=span(k,48,76)
    v=q[h]
    q0=v.copy()
    # Relax the forearm onto the ground from the outside.
    if weight:
        v=blend(v,turn(x=-88.11,z=-14)@turn(z=-94),weight)
        old=x[h].copy()
        x[h]=x[e]+v@(x0[h]-x0[e])
        x[h,2]+=(54-x[h,2])*weight
        x[e,2]+=(133-x[e,2])*weight
        x[e]+=weight*np.array([13.,4.,0.])
        x[h]+=weight*np.array([-11.,4.,0.])
    for _ in range(4):
        p=x[h]+v@(heads[staff]-heads[h])
        low=p[2]+(rigidpole@v.T)[:,2].min()
        axis=v[:,2]
        if low>=0:break
        z=sat((p[2]-.5)/1165)
        radial=unit(np.array([*axis[:2],0.])+[.00001,.001,0])
        if k<63:radial=unit(radial+[.13*(1-span(k,25,48)),0,0])
        new=radial*np.sqrt(1-z*z)+[0,0,z]
        v=align(axis,new)@v
    x[h]+=(v-q0)@(x0[h]-x0[e])*(1-weight)
    # The upper arm stays on the deltoid arc as the elbow meets the floor.
    off=x[e]-x[a]
    delta=unit(off)*min(0.,126-length(off))*span(k,54,67)
    x[e]+=delta
    x[h]+=delta
    low=x[h,2]+(v@(heads[staff]-heads[h]))[2]+(rigidpole@v.T)[:,2].min()
    x[h,2]+=max(.1-low,(.1-low)*weight)
    handlow=x[h,2]+((V[5584:6006]-heads[h])@v.T)[:,2].min()
    x[h,2]+=max(.2-handlow,0)
    q[h]=v
    elbow=x[e].copy()
    close_arm(1,x,q,0,None)
    gap=.1-skin(x,q)[5388:,2].min()
    if gap>0:
        x[h,2]+=gap
        x[e]=elbow
        close_arm(1,x,q,0,None)
    attach(x,q)
def transfer(role):
    at,p,a=loadtake(role)
    poses,b=body(role,at,p,a)
    legs_fit(role,poses,p,a,at,b)
    ctrl=armcontrols(role,p,a,at,b)
    prior=[None,None]
    for i,(x,q) in enumerate(poses):
        for s in (0,1):
            load=armfit(role,i,s,x,q,ctrl[s,i],at[i],b[i])
            prior[s]=close_arm(s,x,q,load,prior[s])
        attach(x,q)
        if role=='Death':
            x[1:,2]-=skin(x,q)[:,2].min()
            land_staff(x,q,at[i])
    X,R=map(np.array,zip(*poses))
    if role in stride:
        X[-1]=X[0];R[-1]=R[0]
    else:
        X[0]=x0;R[0]=r0
        if role!='Death':X[-1]=x0;R[-1]=r0
    return X,R
def saveclip(role,X,R):
    np.savez(w/(role+'_pose.npz'),X=X,R=R)
    v=np.array([skin(x,q) for x,q in zip(X,R)],dtype='f')
    p=np.array([stick(x,q) for x,q in zip(X,R)],dtype='f')
    np.save(w/(role+'_skin.npy'),v)
    np.save(w/(role+'_stick.npy'),p)
    check(role,X,R,v,p)
def check(role,X,R,v,p):
    tris=T[(T.max(1)>=4770)&~np.isin(tags,['Nail','Hand'])]
    a,b=np.unique(np.sort(np.vstack([tris[:,j] for j in ([0,1],[0,2],[1,2])]),1),axis=0).T
    strain=length(v[:,a]-v[:,b])/length(rest['v'][a]-rest['v'][b])/1000
    steps=Rotation.from_matrix((R[1:]@trans(R[:-1])).reshape(-1,3,3)).magnitude().reshape(-1,len(keys))
    def worst(val):return np.unravel_index(val.argmax(),val.shape)
    i,j=worst(strain)
    u,d=worst(steps)
    print(role,'floor',np.round([v[:,:,2].min(),v[:,:,2].min(1).max(),p[:,:,2].min()],2),
        'stretch',round(strain.max(),2),i,a[j],b[j],'step',round(np.degrees(steps.max()),1),u,keys[d],
        'twist',round(np.ptp(heading(X[:,limbs[0][0]]-X[:,limbs[1][0]]))),
        'ranges',np.rint(np.ptp(X[:,[spine,*hands],1],0)),
        'tip',round(length(np.diff(X[:,club],axis=0)).max()*.06,1),flush=True)
if __name__=='__main__':
    for role in sys.argv[1:] or chosen:
        X,R=transfer(role)
        saveclip(role,X,R)
        if role=='Death':saveclip('Dead',np.repeat(X[-1:],3,axis=0),np.repeat(R[-1:],3,axis=0))
