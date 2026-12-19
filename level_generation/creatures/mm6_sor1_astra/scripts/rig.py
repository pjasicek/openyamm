"""LOD0 skin, helper frames and finger grip fitting. All calculations in Blender mm."""
from source import *
from scipy.spatial.transform import Rotation as Rot
from math import sin,cos,pi,radians
W=work/'s2'
W.mkdir(exist_ok=True)
out=P/'review/s2'
out.mkdir(exist_ok=True)
def load(name):return json.loads((work/(name+'.json')).read_text())
s=load('sections')
rings=load('rings')
mesh=np.load(work/'surface.npz')
V,tri,tags=mesh['v'].astype(float),mesh['tri'],mesh['tags']
# Close the sightline under the front corners without touching the rim, UVs or weights.
for j,outer,inner in [(8,(4.6,4.986),(4.6,1.452)),
                      (9,(10,16.396),(8,12.082))]:
    for rail,(dx,dz) in [(0,outer),(7,inner)]:
        ids=np.array(s['collar'][rail])[[10-j,10+j]]
        V[ids,0]+=np.sign(V[ids,0])*dx
        V[ids,2]-=dz
# Tuck the two tips inside the outer edge of the necklace. Keep the raised lip in place.
for rail,point in [(0,[57,-93.8,1415.5]),(7,[56,-87,1417.9])]:
    for end,sign in [(0,-1),(-1,1)]:
        V[s['collar'][rail][end]]=np.array(point)*[sign,1,1]
# Fit both rails to the yoke's own spokes. The lower edge follows the seam round the back.
neck=V[s['neck'][-1][5:20][::-1]]
yoke=V[s['chest'][0][5:20][::-1]]
for rail,reach,z in [
    (0,[.53,.63,.77,.88,1,1,1,1],[1450.338,1448.792,1446.32,1445.188,1444.219,1443.336,1442.335,1441.788]),
    (7,[.42,.52,.66,.76,.86,.85,.83,.82],[1452.638,1451.103,1448.563,1447.5,1447.098,1446.553,1445.889,1445.429])]:
    ids=s['collar'][rail][3:18]
    V[ids]=neck+(yoke-neck)*np.array(reach+reach[-2::-1])[:,None]
    V[ids,2]=z+z[-2::-1]
pole=np.load(work/'pole.npz')
wood,pfaces=pole['v'].astype(float),pole['tri']
closed=np.load(work/'closed.npy')
X,Y,Z=np.eye(3)
I=np.eye(3)
O=np.zeros(3)
def unit(v):return np.array(v)/max(1e-10,np.linalg.norm(v))
def turn(axis,a):return Rot.from_rotvec(unit(axis)*radians(a)).as_matrix()
def swing(a,b):
    a,b=unit(a),unit(b)
    v=np.cross(a,b)
    return turn(v,np.degrees(np.arctan2(np.linalg.norm(v),a@b)))
def mix(a,b,x):return (1-x)*np.asarray(a)+x*np.asarray(b)
def relative(R,t):return Rot.from_rotvec(Rot.from_matrix(R).as_rotvec()*t).as_matrix()
def frame(d,across):
    f=unit(d)
    n=unit(np.cross(f,across))
    return np.array([np.cross(n,f),n,f]).T
def center(row):return V[row].mean(0)
def rigid(r,t):
    m=np.eye(4)
    m[:3,:3]=r
    m[:3,3]=t
    return m
def at(r,p,q):return rigid(r,q-r@p)
def apply(m,v):return np.asarray(v)@m[:3,:3].T+m[:3,3]
B=np.array([383,-54,1012.])
H=unit([.566,-.289,-.776])
N=unit(np.cross(H,[.12,.99,-.06]))
A=np.cross(N,H)
basis=np.array([A,N,H]).T
grip=np.array([0,-13.8-15.06*.88,94*.88])
sides=['L','R']
signs=[np.ones(3),np.array([-1,1,1])]
digits=['Thumb','Index','Middle','Ring','Pinky']
_,axes=read(king)
kn=labels(king)
parents=[]
names=[]
bind=[]
index={}
weights=np.zeros((len(V),110))
def add(name,parent,origin,src=None):
    k=len(names)
    index[name]=k
    names.append('Bip01 '+name if name in kn or name=='L Hand' else name)
    parents.append(index[parent] if parent else -1)
    src=src or name
    bind.append(rigid(axes[kn.index(src)] if src in kn else I,origin))
    return k
def skin(ids,*pairs):
    weights[ids]=0
    for name,val in zip(pairs[::2],pairs[1::2]):weights[ids,index[name]]=val
def blend(ids,a,b,t):skin(ids,a,1-t,b,t)
pel=np.array([0.,0.,860.])
head=np.array([0.,-21,1537])
add('Pelvis',None,pel)
prev='Pelvis'
for name,z in zip(['Spine','Spine1','Spine2','Spine3','Neck','Head'],[970,1128,1240,1350,1460,1537]):
    add(name,prev,[0,-21 if name=='Head' else 0,z])
    prev=name
add('Collar','Spine3',[0,0,1440])
skin(np.arange(s['head']),'Head',1)
blend(s['neck'][0],'Neck','Head',.52)
skin(s['neck'][1],'Neck',1)
skin(s['neck'][2],'Spine3',1)
ids=np.arange(s['neck'][-1][-1]+1,s['legStart'])
for i in ids:
    z=V[i,2]
    if z>=1295:skin(i,'Spine3',1)
    elif z>=1170:blend(i,'Spine1','Spine3',(z-1170)/125)
    elif z>1100:skin(i,'Spine1',1)
    elif z>900:blend(i,'Pelvis','Spine1',.88)
    else:skin(i,'Pelvis',1)
# Weight the entire hardware islands rigidly.
skin(np.arange(s['armEnd'],len(V)),'Spine1',1)
skin(np.ravel(s['collar']),'Collar',1)
skin(np.arange(s['roses'][-1][-1]+1,len(V)),'Spine3',1)
offset=(s['armEnd']-s['arms'])//2
legs=[]
sleeves=[]
fists={}
fingers={}
closed_error=[]
for i,side in enumerate(sides):
    sign=signs[i]
    limb=np.arange(s['leg'][0][0],s['legEnd'])
    limb=limb[V[limb,0]*sign[0]>0]
    legs.append(limb)
    skin(np.arange(s['legStart'],s['leg'][0][0]),'Pelvis',1)
    thigh,knee,foot,khelp=[side+' '+n for n in ('Thigh','Calf','Foot','XhalfCalf')]
    add(thigh,'Pelvis',sign*[79,0,856])
    add(knee,thigh,sign*[110,-6,476])
    add(foot,knee,sign*[136,18,98])
    add(khelp,thigh,sign*[110,-6,476])
    for j in limb:
        z=V[j,2]
        if z>690:blend(j,thigh,"Pelvis",.82)
        elif z>550:blend(j,thigh,khelp,.43 if V[j,1]>35 else .13)
        elif z>465:blend(j,thigh,khelp,min(1,(556-z)/68))
        elif z>354:blend(j,knee,khelp,min(1,(z-354)/70))
        elif z>300:blend(j,knee,khelp,.56 if V[j,1]>24 else .13)
        elif z>207:skin(j,knee,1)
        elif z>103:blend(j,knee,foot,(207-z)/104)
        else:skin(j,foot,1)
    a,e,w=sign*[162,1,1355],sign*[263,0,1166],sign*B
    clav,arm,fore,hand,twist,wing,cap,elbow,bag,roll=[side+' '+n for n in
        ('Clavicle','UpperArm','Forearm','Hand','Twist','Wing','XhalfUpperArm','XhalfForearm','Bag','Gather')]
    add(clav,'Spine3',sign*[48,0,1390])
    add(arm,clav,a)
    add(fore,arm,e)
    add(hand,fore,w,side+' Hand' if i else 'L Finger0')
    add(twist,fore,w-sign*H*92)
    add(wing,clav,sign*[145,0,1438])
    add(cap,clav,a)
    add(elbow,arm,e)
    add(bag,fore,e)
    add(roll,fore,w-sign*H*122)
    rows=[np.array(r)+offset*i for r in s['sleeve']]
    sleeves.append(rows)
    # Re-space the compressed underarm seam down the same rows for the animation bind.
    side_span=np.array([0,0,0,0,.03,.19,.56,.9,1,.95,.62,.23,.05,0,0,0])
    path=np.stack([V[q] for q in rows[:8]])
    for r,dist in enumerate([8,24,40,33,23,11,4]):
        q=path[r+1:]-path[r]
        curve=np.cumsum(np.linalg.norm(np.diff(path[r:],axis=0),axis=-1),axis=0)
        for j,t in enumerate(side_span*dist):
            for ax in range(3):V[rows[r][j],ax]+=np.interp(t,np.r_[0,curve[:,j]],np.r_[0,q[:,j,ax]])
    skin(s['armholes'][i],clav,1)
    for j in (1,2,3,4,7):
        add(side+' Fold'+str(j),arm,center(rows[j]))
    skin(s['wings'][1-i],wing,1)
    for row,n in zip(rows,[cap,*[side+' Fold'+str(j) for j in (1,2,3,4)],elbow,bag,side+' Fold7',roll]+[twist]*10):
        skin(row,n,1)
    # Short edges on the armpit side of the rings share the shoulder motion.
    # Symmetric least-squares fit to limit edge stretch across the donor extremes.
    support=np.array([
        [0,0,0,43,48,80,53,73,75,60,46,70,36,16,0,0],
        [0,0,2,13,41,60,51,58,57,50,46,53,22,7,0,0],
        [0,0,0,14,33,37,42,48,48,41,43,37,23,4,0,0],
        [0,0,0,10,17,26,31,34,38,33,36,31,15,2,0,0],
        [0,0,0,1,5,10,12,14,15,15,18,18,10,0,0,0],
        [1,0,0,0,2,4,7,9,12,13,13,10,8,2,1,3]])*.01
    for row,b,fraction in zip(rows,[cap,side+' Fold1',side+' Fold2',side+' Fold3',side+' Fold4',elbow],support):
        blend(row,b,clav,fraction)
    skin(np.arange(rows[-1][-1]+1,s['arms']+offset*(i+1)),hand,1)
    for d,kind in enumerate(digits):
        path=np.array(rings[i*5+d])
        centers=V[path].mean(1)
        prev=hand
        ph=[]
        for j,k in enumerate([0,4,7] if not d else [0,3,5]):
            label=side+' '+kind+str(j+1)
            ph.append(add(label,prev,centers[k]))
            prev=label
        rows=path[int(d!=0):]
        ids=rows.ravel()
        # Fit three rigid sections to the measured closed pads. Invert the small residual at bind.
        alpha=np.interp(np.arange(len(rows)),[0,2,4,6,len(rows)-1],[0,.12,.95,1.85,2])
        if d:alpha=np.interp(np.arange(len(rows)),[0,1,3,5,7],[0,.12,.92,1.83,2])
        T=np.maximum(0,1-abs(alpha[:,None]-np.arange(3))).repeat(8,axis=0)
        weights[ids]=0
        weights[np.ix_(ids,ph)]=T
        M=[]
        for t in T.T:
            b=t/t.sum()
            f=b@V[ids]
            g=b@closed[ids]
            r=Rot.align_vectors((closed[ids]-g)*t[:,None],(V[ids]-f)*t[:,None])[0].as_matrix()
            M.append(at(r,f,g))
        M=np.array(M)
        for _ in range(5):
            mat=np.einsum('ij,jkl->ikl',T,M)
            diff=closed[ids]-np.einsum('nij,nj->ni',mat[:,:3,:3],V[ids])-mat[:,:3,3]
            M[:,:3,3]+=np.linalg.lstsq(T,diff,rcond=None)[0]
        fix=np.linalg.solve(mat[:,:3,:3],diff[:,:,None])[:,:,0]
        closed_error.append(np.linalg.norm(fix,axis=1).max())
        V[ids]+=fix
        for k,r in zip(ph,M):fists[k]=r
        fingers[i,d]=ph
    add('Socket_Palm_'+('Right' if i else 'Left'),hand,w+sign*(basis@[0,-10,62]))
add('B_Staff','R Hand',signs[1]*(B+basis@grip))
add('Socket_Staff_Head','B_Staff',bind[-1][:3,3]+Z*675)
# Arc interpolation keeps the facing and lining paired along the slit.
columns=[0,5,11,17,23,29,35,41,47,52]
nodes=[2,4,6]
chains=[]
for j,col in enumerate(columns):
    prev='Spine1'
    chain=[]
    for k in nodes:
        n=f'Robe_{j:02}_{k}'
        chain.append(add(n,prev,V[s['outer'][k][col]]))
        prev=n
    chains.append(chain)
for k,(row,lining) in enumerate(zip(s['outer'],s['inner'])):
    for j,(a,b) in enumerate(zip(row,lining)):
        group=[a,b]
        if j in (0,1,51,52):group.append(s['bands'][int(j>1)][k][min(j,52-j)])
        if k<=1:skin(group,'Spine1',1);continue
        u=np.interp(j,columns,np.arange(len(columns)))
        v=np.interp(k,nodes,np.arange(len(nodes)))
        for x in set([int(u),int(np.ceil(u))]):
            for y in set([int(v),int(np.ceil(v))]):
                weights[group,chains[x][y]]=(1-abs(x-u))*(1-abs(y-v))
bind=np.array(bind)
parents=np.array(parents)
assert len(names)<=110 and np.allclose(weights.sum(1),1) and (weights>0).sum(1).max()<=4
joints=np.argsort(-weights,axis=1)[:,:4]
weight=np.take_along_axis(weights,joints,axis=1)
vh=np.c_[V,np.ones(len(V))]
def skinning(palette,ids=slice(None)):
    m=np.einsum('nk,nkij->nij',weight[ids],palette[joints[ids],:3])
    return np.einsum('nij,nj->ni',m,vh[ids])
if __name__=='__main__':
    print(len(names),np.round(closed_error,2))
    print(len(legs[0]),len(legs[1]),s['legEnd']-s['legStart'],[center(a).round() for a in sleeves[0][:10]])
    for i in [0,1]:
        g=np.repeat(np.eye(4)[None],len(names),0)
        for k,r in fists.items():g[k]=r
        f=np.unique(np.concatenate([np.ravel(rings[i*5+d]) for d in range(5)]))
        print(np.abs(skinning(g,f)-closed[f]).max())
