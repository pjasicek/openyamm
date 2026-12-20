"""Fitting extremes only, no action keys. Matrices and corrective offsets drive the disposable rig."""
from fit import *
import sys
I=np.eye(3)
X=[1,0,0]
def rotate(axis,degrees):return R(axis,np.radians(degrees))

def relax(q,idx,steps,amount=.46):
    from scipy.sparse import coo_matrix
    a,b=T.ravel(),np.roll(T,1,1).ravel()
    graph=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(q),len(q))).tocsr()[idx]
    count=graph.sum(axis=1).A
    for _ in range(steps):q[idx]+=amount*((graph@q)/count-q[idx])

def study(name):
    q=V.copy()
    transforms=[]
    assigned=np.zeros(len(q),int)
    def pose(indices,Q,src,dst):
        if not len(indices):return
        idx=list(indices)
        m=np.eye(4)
        m[:3,:3]=Q
        m[:3,3]=dst-Q@src
        transforms.append(m)
        q[idx]=(V[idx]-src)@Q.T+dst
        assigned[idx]=len(transforms)
    sword=None
    for side,arm in enumerate(s['arms']):
        flip=np.diag([1-2*side,1,1])
        sign=flip[0,0]
        wrist=flip@base
        frame=flip@B
        Q=I
        dst=wrist
        if name in ('high','cut','out'):
            if name=='out' and side:continue
            if name!='out' and side==0:continue
            shoulder=np.array([184*sign,17,1252])
            elbow=V[arm[7]].mean(0)
            upper,fore,blade={
                'high':([-.83,-.27,.48],[-.18,-.21,.96],[.91,-.22,.31]),
                'cut':([.05,-1,-1.34],[.90,.17,-.37],[.34,-.78,-.60]),
                'out':([1,-.12,.06],[1,-.28,-.04],None)}[name]
            U=swing(elbow-shoulder,upper)
            newElbow=shoulder+U@(elbow-shoulder)
            if name=='cut':newElbow+=np.array([77,-155,-45])
            Q=swing(wrist-elbow,fore)
            if blade:
                v=unit(np.array(blade))
                w=unit(np.array(fore)-np.dot(v,fore)*v)
                Q=np.array([w,v,np.cross(w,v)]).T@(frame@axes).T
            if name=='cut':Q=swing(Q@(wrist-elbow),fore)@Q
            dst=newElbow+Q@(wrist-elbow)
            handQ=Q
            if name=='cut':
                handQ=swing(Q@frame@axes[:,1],v)@Q
                assert np.degrees(Rotation.from_matrix(handQ@Q.T).magnitude())<30
            for i,row in enumerate(arm):
                if i>=11:
                    pose(row,Q,elbow,newElbow)
                    continue
                a=[.27,.55,.81,.97,1,1,1,1,1,1,1][i]
                b=[0,0,0,0,.03,.13,.31,.52,.71,.87,1][i]
                c=V[row].mean(0)
                A=Rotation.from_rotvec(Rotation.from_matrix(U).as_rotvec()*a).as_matrix()
                M=Rotation.from_rotvec(Rotation.from_matrix(Q@A.T).as_rotvec()*b).as_matrix()@A
                center=shoulder+A@(c-shoulder)+(newElbow-shoulder-U@(elbow-shoulder))*a
                center=center*(1-b)+(newElbow+Q@(c-elbow))*b
                if i<4:
                    center+=np.array([sign*58,-26,4] if name=='cut' else [sign*31,-3,25])*(1-i/4)
                pose(row,M,c,center)
            # Carry both rails of the armhole and its shoulder strap together.
            ids=np.arange(s['head'],s['holes'][1][-1]+1)
            ids=ids[V[ids,0]*sign>114]
            for k in ids:
                x,y,z=V[k]
                t=np.clip((x*sign-114)/66,0,1)
                if name=='cut':delta=[sign*5*t,-25*t,-2*t]
                else:delta=[sign*5*t,-3*t,(25 if name=='high' else 17)*t]
                q[k]+=delta
            if name=='cut':
                relax(q,np.ravel(arm[:11]),10)
                for i,row in enumerate(arm[:8]):
                    q[row,0]-=[40,50,53,52,43,33,19,9][i]
                # Recover muscle volume after smoothing the inside elbow.
                for i,row in enumerate(arm[:11]):
                    c=q[row].mean(0)
                    t=[1.0,1.10,1.15,1.24,1.32,1.32,1.27,1.19,1.19,1.13,1.06][i]
                    q[row]=c+t*(q[row]-c)
                    q[row,0]-=[10,20,19,17,14,9,4,0,0,0,0][i]
                    q[row,1]-=[0,5,11,16,14,10,6,0,0,0,0][i]
                    # The section control carries each translation. Only the local shape change is a corrective.
                    m=transforms[assigned[row[0]]-1]
                    m[:3,3]=q[row].mean(0)-m[:3,:3]@V[row].mean(0)
            else:
                relax(q,np.ravel(arm[:4]),4,.34)
                if name=='high':
                    for i,row in enumerate(arm[:4]):
                        q[row,2]+=[10,13,9,4][i]
            if name=='cut':
                # Divide the bend across the leather on either side of the wrist.
                hinge=Rotation.from_matrix(handQ@Q.T).as_rotvec()
                dst=dst+Q@unit(wrist-elbow)*10
                pose(arm[-1],Rotation.from_rotvec(.51*hinge).as_matrix()@Q,wrist,dst-Q@unit(wrist-elbow)*4)
            pose(s['hands'][side],handQ,wrist,dst)
            Q=handQ
        if name=='closed' or side and name in ('high','cut'):
            closed,controls=close()
            ids=s['hands'][side]
            lookup=dict(zip(hand,ids))
            for keys,M,src,target in controls:
                pose([lookup[k] for k in keys],Q@frame@M@frame.T,frame@src+wrist,Q@frame@target+dst)
            q[ids]=closed[hand]@frame.T@Q.T+dst
            if side:
                sword=np.eye(4)
                sword[:3,:3]=Q@frame@axes
                sword[:3,3]=Q@frame@origin+dst
    if name.startswith('look'):
        pitch=35 if name.endswith('up') else -35
        turn=60 if 'L' in name else -60
        pivot=np.array([0,-25,1405])
        M=rotate([0,0,1],turn)@rotate(X,-pitch)
        pose(range(s['head']),M,pivot,pivot)
        # The cheek return moves rigidly with the jaw. Settle the flexible mail onto the bound edge.
        lift=30 if pitch<0 else 0
        transforms[-1][2,3]+=lift
        q[:s['head'],2]+=lift
        hood=np.unique(T[tags=='Coif'])
        rim=np.intersect1d(hood,np.unique(T[tags=='Binding']))
        assigned[rim]=0
        assigned[s['bound']]=0
        rim=np.union1d(rim,np.unique(T[(tags=='Binding')&(T.max(1)<s['head'])]))
        rim=np.union1d(rim,np.unique(T[(tags=='Rivet')&(V[T[:,0],2]<1410)&(T.max(1)<s['head'])]))
        assigned[rim]=0
        q[rim]=V[rim]
        q[s['bound']]=V[s['bound']]
        free=np.setdiff1d(hood,np.r_[rim,T[tags=='Gusset'].flatten()])
        relax(q,free,16 if pitch>0 else 9)
    if name=='stride':
        for side,groups in enumerate(s['legs']):
            hip=np.array([(1-2*side)*109,5,850])
            knee=V[groups["704"]].mean(0)+[0,35,0]
            angle=[-40,34][side]
            bend=[4,38.52][side]
            A=rotate(X,angle)
            C=rotate(X,bend)
            dst=hip+A@(knee-hip)
            for d,row in groups.items():
                d=int(d)
                if d<=661:pose(row,A,hip,hip)
                elif d>=729:pose(row,C,knee,dst)
                else:pose(row,rotate(X,(angle+bend)/2),knee,dst)
            for k in np.unique(T[tags=='Rivet']):
                if V[k,2]<700 and V[k,0]*hip[0]>0:pose([k],rotate(X,(angle+bend)/2),knee,dst)
            if not side:
                ankle=V[groups['945']].mean(0)
                pose(s['feet'][side],I,ankle,dst+C@(ankle-knee))
            else:
                pose(s['feet'][side],C,knee,dst)
        for j,panel in enumerate(s['panels']):
            for i,(a,b) in enumerate(panel[1:]):
                pivot=np.array([0,-109 if j==0 else 109,966])
                for col in range(len(a)):
                    t=np.clip((col-5)/7,0,1)
                    amount=([-34*t,29*t][j])*min(1,(i+1)/3)
                    pose([a[col],b[col]],rotate(X,amount),pivot,pivot)
    root=np.eye(4)
    if name=='stride':
        drop=q[:,2].min()
        for m in [root]+transforms:m[2,3]-=drop
        q[:,2]-=drop
    np.savez(W/f'fit_{name}.npz',v=q,mat=np.array([root]+transforms),group=assigned,
             hand=sword@np.linalg.inv(weapon['frame']) if sword is not None else np.empty(0))
for name in sys.argv[1:] or ['closed','high','out','cut','stride','lookLup','lookRdown']:study(name)
