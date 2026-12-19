"""Final transfer from MM9. Use the same mage arm sections, rolling soles and leg solver as the library tests."""
from donors6 import *
import transfer6 as lib
lib.plants.update(Walking=((21.7,38.2),(6.9,22.7)),Jog=((3.5,7.45),(10.9,15.1)),Running=((3.5,7.45),(10.9,15.1)))
timing={
 'Attack':([0,10,23,32,38,42,45,50,55,60,67,73],[0,2,5.7,8,10.6,12.5,13.4,15.25,18,22,26,30]),
 'Cast':([0,12,22,33,39,45,50,54,60,66,73],[0,4,8.5,12,15,18,21,24,30,40,51]),
 'Hit':([0,3,7,13,22,32,45],[0,4,8,11,17,25,33]),
 'Death':([0,5,10,17,26,34,41,48,54,61,68,77,85],[0,4,6,9,13,16,19,22,24,27,31,39,39])}
def sample(role):
    p,r=mm9(pairs[role][int(role=='Cast')])
    t=np.arange(roles[role]+1)
    gait=role in stride
    at=np.linspace(0,len(p)-1,len(t)) if gait else curve(t,*timing[role])
    def smooth(x):
        if gait:x[-1]=x[0]
        v=CubicSpline(np.arange(len(x)),x,bc_type='periodic' if gait else 'not-a-knot')(at)
        if gait:
            y=gaussian_filter1d(v[:-1],.72,axis=0,mode='wrap')
            return np.concatenate([y,y[:1]])
        return gaussian_filter1d(v,.77,axis=0)
    a=angles(r.reshape(-1,3,3)).reshape(len(r),-1,3)
    p=smooth(p)
    a=smooth(np.unwrap(a,period=360,axis=0))
    if role=='Cast':
        # Retain the actual first 16 frames of the Lich King's reach and skip his hold.
        lance,orient=mm9(pairs[role][0])
        frame=curve(at,[0,12,15,18,21,24,30,40,51],[0,0,2,7,12,16,39,47,60])
        fraction=window(at,13,21,27,45)
        thrust=CubicSpline(np.arange(len(lance)),lance-lance[:,0,None])(frame)
        p[:,15:18]+=fraction[:,None,None]*(thrust[:,15:18]+p[:,0,None]-p[:,15:18])
        a[:,0,2]+=fraction*curve(frame,np.arange(len(lance)),angles(orient[:,0])[:,2])
        a[:,3,2]+=fraction*curve(frame,np.arange(len(lance)),angles(orient[:,3])[:,2])
    return at,p,a
def trunk(role,at,p,a):
    n=len(p);t=np.arange(n)
    gait=role in stride
    h=a[:,0].copy()
    back=.15*a[:,1]+.2*a[:,2]+.65*a[:,3]
    back[:,2]=heading(p[:,7]-p[:,15])+a[:,3,2]-angles(triad(p[:,7]-p[:,15],p[:,4]-p[:,2]))[:,2]
    if role=='Death':back[:,2]=a[:,3,2]
    headrot=.25*a[:,4]+.75*a[:,5]
    P0=p[:,0]-p[0,0]
    if gait:
        run=role!='Walking'
        blendin=np.ones(n)
        P0-=P0.mean(0)
        P0[:,2]-=52 if run else 39
        P0[:,1]+=(p[:,3,1]-p[:,0,1])-(p[:,3,1]-p[:,0,1]).mean()
        h-=h.mean(0)
        h[:,2]*=-1.38
        h[:,0]+=6 if run else 1
        P0[:,0]+=4.6*h[:,2]
        back-=back.mean(0)
        back[:,0]+=10 if run else 3.2
        headrot-=headrot.mean(0)
        headrot[:,0]+=4 if run else 0
    elif role=='Attack':
        blendin=window(t,0,11,63,73)
        drive=window(at,7,16,23,30)
        P0[:,1]-=114*drive
        P0[:,2]-=54*drive
        h[:,2]+=19*window(at,1,6,8,14)-23*window(at,9,14,19,28)
        h[:,2]*=-1
        back[:,2]*=-1
        back[:,1]*=-1
        headrot[:,2]=.34*back[:,2]
    elif role=='Cast':
        blendin=window(t,0,10,65,73)
        P0[:,1]-=84*window(at,12,21,26,41)
        headrot[:,2]=.43*back[:,2]
    elif role=='Hit':
        blendin=window(t,0,3,33,45)
        P0[:,2]-=108*window(at,1,8,16,29)
    else:
        blendin=span(t,0,4)
        P0[:,1]+=369*span(at,5,19)
        P0[:,2]-=88*span(at,6,18)
    tr=[]
    for i,b in enumerate(blendin):
        Q=turn(*(b*h[i]))
        S=turn(*(b*back[i]))
        H=turn(*(b*headrot[i]))
        if role=='Death':
            k=at[i]
            # Settle the trailing shoulder, then tip the head to the ground.
            S=S@turn(x=-6*span(k,21,25))
            H=S@turn(x=16*window(k,10,18,22,28)-39*span(k,23,27),z=-21*span(k,15,29))
            S=S@turn(x=-1*span(k,30,38)-3.4*span(k,22,27)+1.55*window(k,23,27,31,37))
        if not gait:
            diff=Rotation.from_matrix(S.T@Q).as_rotvec()
            Q=S@rot(np.radians(soft(np.degrees(diff),[16,15,32])))
        # Neck and head share the rotation around the virtual pivot inside the rolled collar.
        rel=Rotation.from_matrix(S.T@H).as_rotvec()
        H=S@rot(np.radians(soft(np.degrees(rel),np.array([25.,18.,39.]))))
        origin=x0[hips]+P0[i]*b
        x=x0.copy()
        q=r0.copy()
        for j in range(1,len(x)):
            q[j]=Q
            x[j]=origin+Q@(x0[j]-x0[hips])
        center=origin+blend(Q,S,.32)@(heads[spine]-heads[hips])
        x[spine]=center
        q[spine]=S
        x[neck]=center+S@(heads[neck]-heads[spine])
        q[neck]=blend(S,H,.5)
        q[head]=q[hair]=H
        for j in [head,hair]:
            par=parent[j]
            x[j]=x[par]+q[par]@(heads[j]-heads[par])
            if j==head and role=='Death':
                x[j,2]-=12*span(k,22,27)+7*span(k,29,39)
        for j in cloth[:2]:
            x[j]=center+S@(heads[j]-heads[spine])
            q[j]=S
        for j,(z,l) in enumerate(tails):
            carried=1. if gait else b
            x[z]+=Q@[0,-10*carried,0]
            x[l]+=Q@[0,-(48 if gait else 56)*carried,0]
        tr.append((x,q))
    return tr,blendin

def actionlegs(role,poses,p,a,at,fade):
    if role in stride:
        legs_fit(role,poses,p,a,at,fade)
        return
    for i,(x,q) in enumerate(poses):
        k=at[i]
        for s,leg in enumerate(legs):
            sg=1-2*s;j=11+8*s
            ankle=x0[leg[-1]].copy()
            orient=I
            if role in ('Attack','Cast'):
                # Land the leading heel before the shoulders drive through.
                start,stop,back,finish=(8,33,59,72) if role=='Attack' else (14,32,57,72)
                move=window(i,start,stop,back,finish)
                if not s:
                    ankle+=[40*move,(-363 if role=='Attack' else -417)*move,0]
                    ankle[2]+=85*window(i,start-1,start+7,stop-9,stop)+66*window(i,back-1,back+6,finish-6,finish)
                    orient,d=contact_foot(s,17*window(i,start,start+6,start+7,stop-6)-12*window(i,stop-9,stop-3,stop,stop+5))
                    ankle+=d
                else:
                    orient,d=contact_foot(s,27*window(i,34,49,54,65))
                    ankle+=d
            if role=='Hit' and not s:
                ankle+=np.array([.22,.77,.71])*(p[i,j+1]-p[0,j+1])*window(i,1,8,27,39)
                ankle[2]=max(134,ankle[2])
            hip=x[hips]+q[hips]@[114*sg,18,0]
            offset=hip-x0[hips]-[114*sg,18,0]
            knee=x0[leg[-2]]+offset*.44+(ankle-x0[leg[-1]])*.56
            bend=p[i,j]-(p[i,j-1]+p[i,j+1])/2
            knee+=np.array([sg*27,-1,0])*fade[i]
            knee+=np.array([0,-max(0,-offset[2])*.81,0])
            knee+=np.array([bend[0]*.24,bend[1]*.25,0])*fade[i]
            if role=='Death':
                land=span(k,7,20)
                fall=span(k,6,15)
                dx=p[i,j+1]-p[i,0]
                target=x[hips]+dx
                ankle+=(target-ankle)*fall
                if not s:
                    ankle+=span(k,23,36)*np.array([60,126,0])
                angle=-82*land+26*window(k,6,10,13,21)
                orient=turn(angle,sg*19*land,-sg*11*land)
                if not s:orient=turn(z=33*span(k,23,36))@orient
                ground=-((V[W[:,leg[-1]]==1]-heads[leg[-1]])@orient.T)[:,2].min()
                ankle[2]=ground+max(0,p[i,j+1,2]-p[-1,j+1,2])*span(k,6,14)
                knee1=x[hips]+p[i,j]-p[i,0]
                knee+=(knee1-knee)*span(k,5,13)
            fit_leg(x,q,s,knee,ankle,orient)

def arm(role,i,s,x,q,drive,k,b):
    if role in stride:return armfit(role,i,s,x,q,drive,k,b)
    sg=1-2*s
    ids=limbs[s];S=q[spine]
    a,e,h=ids[0],ids[4],ids[-1]
    swing,y,z,clav,high=drive
    X=heads.copy();R=np.tile(I,(len(X),1,1))
    pivot=np.array([sg*238,0,1331])
    load=0.
    if role=='Attack':
        load=window(k,.6,6.1,10.7,16.3)
        if not s:load=window(k,.7,6,12,19)
    if role=='Cast' and not s:load=.59*window(k,2,9,24,37)
    if role in ('Hit','Death') and not s:load=.22*z*b
    arms(X,R,s,load,np.zeros(3),0,0,0,0)
    # Drape the mantle over the moving shoulder cap.
    group=cloth[s+2]
    X[group]=heads[group]+(X[group]-heads[group])*[.86,.68,.78]
    def sweep(g):
        for j in [a,e,h]:
            X[j]=pivot+g@(X[j]-pivot)
            R[j]=g@R[j]
    def forearm(g):
        X[h]=X[e]+g@(X[h]-X[e])
        R[h]=g@R[h]
    if not s:
        if role=='Attack':
            sweep(turn(-17*window(k,10,16,19,27),-7*(1-load)))
        elif role=='Cast':
            sweep(turn(-18*window(k,14,20,25,34),-14,0))
            forearm(turn(-31*window(k,12,20,25,39)))
        else:
            sweep(turn((-21+45*swing)*b,-54*z*b-12*b))
            forearm(turn(x=-32*b))
            if role=='Death':
                relax=span(k,14,27)
                sweep(turn(y=-29*span(k,14,24)))
                # Let the outstretched free arm slap down across the shoulder line.
                sweep(turn(x=21*relax))
        if role=='Death':
            weight=span(k,13,28)
            g=turn(x=27,y=-48)
            for j in [a,e,h]:
                X[j]+=(pivot+g@(heads[j]-pivot)-X[j])*weight
                R[j]=blend(R[j],g,weight)
            load*=1-weight
        X[e]+=[15+19*load,-8,-10-31*load]
        if role=='Death':
            X[h]=X[e]+R[h]@unit(A[30]-A[4])*245
        else:X[h]=X[e]+unit(X[h]-X[e])*min(246,length(X[h]-X[e]))
    else:
        if role=='Attack':
            power=window(k,10,15.2,21,29)
            sweep(turn(x=-42*power-9*window(k,4,8,9,12)))
            aim=S.T@turn(x=83+24*span(k,15,19),z=18)@turn(z=-42)
            raised=turn(x=-9,y=12,z=-2.55)@D[31]
            # Use a fixed intermediate wrist frame to choose the same arc throughout.
            G=blend(I,raised,window(k,.6,6.1,18,29))
            mid=turn(x=-29,y=-43,z=-7)@turn(z=-1)
            G=blend(G,mid,window(k,10,13.2,17,28))
            G=blend(G,aim,window(k,12,15.2,21,28))
            X[e]+=[-32*(1-load),-12,-25*load+36*power]
        elif role=='Cast':
            reach=window(k,13,20,26,43)
            high=window(k,3,11,13,20)
            sweep(turn(x=-78*reach+6*high))
            G=turn(x=-74*high,y=-11*high)
            G=blend(G,S.T@turn(x=64,z=20)@turn(z=-34),reach)
            X[e]+=[-43,-21-46*reach,42+71*high+85*reach]
        elif role=='Hit':
            sweep(turn(x=-32+48*swing,y=24*high))
            G=turn(x=-55*span(k,0,8),z=-35*high)
            X[e]+=[-33,-25,-17]
        else:
            sweep(turn(x=-18+48*swing,y=29*span(k,4,13)))
            G=turn(x=(-39-15*z)*span(k,1.7,6.6),z=-36*span(k,6,14))
            X[e]+=[-31,-21,-21]
        R[h]=G
        X[h]=X[e]+G@(x0[h]-x0[e])
    top=pivot+[sg*(34+45*load),-73*load,-71+86*load]
    X[a]=top+.17*(X[e]-top)
    if not s and role=='Attack':
        # Support the shaft with the open fingers across the gather.
        X[h,1]-=window(k,4,6,9,10.5)*(4.7+11*(1-span(k,6,8)))
    if s and role=='Attack':
        X[a]+=[0,0,8*window(k,11,13,14,15)]
        X[e,0]-=24*window(k,2,4,13.4,15)
        X[h,0]-=24*window(k,2,4,13.4,15)
    if s and role=='Cast':
        X[a]+=[-16*reach,-52*reach,64*reach]
    delta=unit(X[e]-X[a])*min(0,(139 if s else 113)-length(X[e]-X[a]))
    X[e]+=delta;X[h]+=delta
    Z=group[-1]
    X[Z,2]=max(X[Z,2],heads[Z,2]+3.05*(X[a,2]-1250)+.95*max(0,X[e,2]-1255))
    if role=='Death' and not s:
        X[Z,2]+=125*span(k,18,26)
    k1,ang=arc(-sg*(R[a]@f[s][0])[:,2],unit(X[e]-X[a]))
    R[a]=spin(k1,ang*.45)@R[a]
    for j in [*group,holes[s][0],a,e,h]:
        u=x0[j]-[10,0,0]
        x[j]=x[spine]+S@(u+b*(X[j]-u)-heads[spine])
        q[j]=S@blend(r0[j],R[j],b)
    if s and role!='Death':
        low=(x[h]+q[h]@(heads[staff]-heads[h]))[2]+(rigidpole@q[h].T)[:,2].min()
        if low<.15:
            extra=.15-low
            x[h,2]+=extra
            x[e,2]+=extra*.69
            x[a,2]+=extra*.19
    return load

def perform(role):
    at,p,a=sample(role)
    poses,b=trunk(role,at,p,a)
    actionlegs(role,poses,p,a,at,b)
    ctrl=armcontrols(role,p,a,at,b)
    prior=[None,None]
    for i,(x,q) in enumerate(poses):
        for s in (0,1):
            load=arm(role,i,s,x,q,ctrl[s,i],at[i],b[i])
            if role!="Death" or not s:prior[s]=close_arm(s,x,q,load,prior[s])
        attach(x,q)
        if role=='Death':
            # Keep the trailing skirt down under the pelvis through the shoulder roll.
            v=skin(x,q)
            gap=v[3372:3545,2].min()-v[:3372,2].min()
            for u,hem,thigh,j,foot in legs:
                x[hem,2]-=min(78,max(0,gap))*span(at[i],20,27)
                x[thigh,2]-=.52*min(78,max(0,gap))*span(at[i],20,27)
            v=skin(x,q)
            x[1:,2]-=v[:4770,2].min()
            # Lower the open hand until the outside fingers brush the ground.
            a,e,h=np.array(limbs[0])[[0,4,-1]]
            v=skin(x,q)
            down=-v[4770:5388,2].min()
            shift=max(down,down*span(at[i],20,27))
            x[h,2]+=shift
            x[e,2]+=shift*.34
            x[e]=x[a]+unit(x[e]-x[a])*min(106,length(x[e]-x[a]))
            x[h]=x[e]+unit(x[h]-x[e])*min(247,length(x[h]-x[e]))
            q[h]=align(q[h]@unit(A[30]-A[4]),x[h]-x[e])@q[h]
            close_arm(0,x,q,0,None)
            x[h,2]+=max(0,.1-skin(x,q)[4770:5388,2].min())
            close_arm(0,x,q,0,None)
            for leg in legs:
                j=leg[-1]
                extra=x[j,2]+((V[W[:,j]==1]-heads[j])@q[j].T)[:,2].min()
                x[j,2]-=extra*span(at[i],19,25)
            land_staff(x,q,at[i]*2.98)
    X,R=map(np.array,zip(*poses))
    if role in stride:
        X[-1]=X[0];R[-1]=R[0]
    else:
        X[0]=x0;R[0]=r0
        if role!='Death':X[-1]=x0;R[-1]=r0
    return X,R
if __name__=='__main__':
    for role in sys.argv[1:] or chosen:
        X,R=perform(role)
        saveclip(role,X,R)
        if role=='Death':saveclip('Dead',np.repeat(X[-1:],3,axis=0),np.repeat(R[-1:],3,axis=0))
