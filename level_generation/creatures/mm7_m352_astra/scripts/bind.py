"""MM9 peasantm1 joint frames and four-influence skin, in Blender millimetres."""
from takes import *
src=np.load(work/'surface.npz')
V,T,tags=src['v'].astype(float),src['tri'],src['tags']
sections=json.loads((work/'sections.json').read_text())
paths=np.array(json.loads((work/'rings.json').read_text()),dtype=object)
first=sections['arms']
size=(len(V)-first)//2
sleeves=sections['sleeve']
def parts(*labels):return set(np.unique(T[np.isin(tags,labels)]))
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def dot(a,b):return (a*b).sum(-1)
def trans(a):return np.swapaxes(a,-1,-2)
def mv(a,b):return (a@np.asarray(b)[...,None])[...,0]
def mix(a,b,t):return a+(b-a)*t
def sat(x):return np.clip(x,0,1)
def ease(x):
    w=sat(x)
    return w*w*(3-2*w)
def rot(v):
    v=np.asarray(v)
    return Rotation.from_rotvec(v.reshape(-1,3)).as_matrix().reshape(v.shape+(3,))
def log(R):
    return Rotation.from_matrix(R.reshape(-1,3,3)).as_rotvec().reshape(R.shape[:-1])
def blend(A,B,t):return rot(log(B@trans(A))*np.asarray(t)[...,None])@A
def swing(a,b):
    a,b=unit(np.asarray(a)),unit(np.asarray(b))
    axis=np.cross(a,b)
    return rot(unit(axis)*np.arctan2(np.linalg.norm(axis,axis=-1),dot(a,b))[...,None])
def full(k):
    return {'Scene Root':'Scene Root','Spine1':'B_Spine','Neck':'B_Neck','Head':'B_Head'}.get(k,'Bip01 '+k)

o=model('peasantm1')
nodes=[label(n.get('name','')) for n in o.glb.json['nodes']]
rest=o.world({})
keys=[]
parent=[]
basis=[]
H={}
def bone(k,p,h):
    parent.append(keys.index(p) if p else -1)
    keys.append(k)
    H[k]=np.array(h,float)
    basis.append(Rotation.from_matrix(C@rest[nodes.index(k),:3,:3]).as_matrix() if k in nodes else I)
bone('Scene Root',None,[0,14,882])
for k,p,z in zip(spine,['Scene Root',*spine],[951,1075,1208,1315,1397,1491]):
    bone(k,p,[0,0,z])
for j in range(3):
    for k,x in [('L',93),('B',0),('R',-93)]:
        bone('Hair'+k+str(j),'Head' if j==0 else 'Hair'+k+str(j-1),[x,46 if x else 115,1500-j*(45 if x else 78)])
bone('Strap','Spine',[112,-115,1000])
bone('Strap2','Strap',[133,-118,913])
for n,side in enumerate(sides):
    s=1-2*n
    for name,p,x,y,z in [('Thigh','Spine',91,8,880),('Calf',side+'Thigh',112,10,496),
                         ('Foot',side+'Calf',143,51,106),('Toe0',side+'Foot',167,-74,15),
                         ('Clavicle','Spine3',65,7,1325),('UpperArm',side+'Clavicle',181,16,1281),
                         ('Forearm',side+'UpperArm',270,22,1053),('Hand',side+'Forearm',351,-11,918)]:
        bone(side+name,p,[s*x,y,z])
    for d,digit in enumerate(digits):
        chain=paths[5*n+d]
        anchor=V[np.array(chain,int)].mean(1)
        p=side+'Hand'
        for j,r in enumerate([0,3,6] if d==0 else [0,3,5]):
            k=side+digit+str(j+1)
            bone(k,p,anchor[r])
            p=k
    for i in range(5):
        bone(side+'UpperArmCap'+str(i),side+'UpperArm',V[np.array(sleeves[i])+size*n].mean(0))
    for i in range(4):
        bone(side+'UpperArmInside'+str(i),side+'UpperArm',H[side+'UpperArm'])
    bone(side+'UpperArmSeam',side+'Clavicle',H[side+'UpperArm'])
    bone(side+'UpperArmCuff',side+'Forearm',H[side+'Forearm'])
    for j in range(2):
        bone(side+'Twist'+str(j),side+'Forearm',mix(H[side+'Forearm'],H[side+'Hand'],.4+.4*j))
    for j in range(3):
        bone(side+'Knee'+str(j),side+'Calf',H[side+'Calf'])
    for k,x,y in [('F',85,-120),('S',162,0),('B',85,120)]:
        a='Skirt'+k+side[0]
        bone(a,'Spine',[x*s,y,963])
        bone(a+'2',a,[x*s,y,830])
for sign,k in [(1,'L'),(-1,'R')]:
    bone('Drape'+k,'Spine3',[sign*69,105,1380])
assert len(keys)<=110
axes=np.array(basis)
heads=np.array(list(H.values()))
W=np.zeros((len(V),len(keys)))
def put(i,k,w=1.):W[i,keys.index(k)]+=w
def between(i,a,b,w):
    put(i,a,1-w)
    put(i,b,w)
def chain(i,ks,t):
    j=min(len(ks)-2,max(0,int(t)))
    between(i,ks[j],ks[j+1],sat(t-j))
rigid=parts('Face','Brow','Beard','Eye','Pupil','Iris','Limbus','Lash','Lip','Ear','Forelock')
locks=parts('Hair')-rigid
strap=parts('Strap','Hole')
clothing=parts('Skirt','Binding','Lining')
feet=parts('Turn','Sole','Shoe')
pants=parts('Trousers')
neck=parts('Neck')
for i,(x,y,z) in enumerate(V[:first]):
    side=sides[int(x<0)]
    if i in rigid or (i<sections['head'] and z>1482 and (y<27 or z>1518)):put(i,'Head')
    elif i in neck or i==2277 or (i<sections['head'] and y<61 and abs(x)<62 and z<1477):
        back=ease((y-6)/60)
        front=1.
        for j,row in enumerate(sections['neck']):
            if i in row:front=[.95,.705,.29][j] if y>-48 else [1,.62,.22][j]
        t=mix(front,sat((z-1421)/58),back)
        chain(i,['Spine3','Neck','Head'],2*t)
    elif i in locks:
        # Keep the ear roots and the inside wall at the same turn as the outside.
        u=sat((z-1418)/75)
        u=max(u,sat((z-1426)/56)*sat((98-y)/61))
        if z<1431 and y<12:u*=ease((z-1426)/13)
        if 28<y<75 and abs(x)<55 and z<1478:
            u=mix(u,sat((z-1421)/58),ease((75-y)/16))
        if 27<y<65 and abs(x)<60 and 1460<z<1480:
            u=mix(u,sat((z-1421)/58),.7)
        k='Hair'+('B' if abs(x)<54 else side[0])
        j=min(2,int(sat((1520-z)/87)*3))
        put(i,'Head',sat(2*u-1)*.86)
        put(i,'Neck',1-abs(2*u-1))
        put(i,k+str(j),sat(2*u-1)*.14)
        w=sat(1-2*u)
        rear=ease((y-28)/50)
        end=ease((1426-z)/78)*rear
        put(i,'Spine3',w*(1-end))
        for sign,c in [(1,'L'),(-1,'R')]:
            put(i,'Drape'+c,w*end*sat(.5+sign*x/167))
    elif i<sections['head']:put(i,'Head')
    elif i in strap:between(i,'Strap','Strap2',ease((965-z)/95))
    elif z>=985:
        chain(i,['Spine','Spine1','Spine2','Spine3'],np.interp(z,[1034,1090,1200,1290],[0,1,2,3]))
    elif i in feet or z<160:put(i,side+'Foot')
    elif i in pants and z>571:
        between(i,side+'Thigh','SkirtS'+side[0]+'2',sat((z-564)/100))
    elif i in pants:
        chain(i,[side+k for k in ['Foot','Calf','Knee2','Knee1','Knee0','Thigh']],
              np.interp(z,[155,229,411,497,570,646],[0,1,2,3,4,5]))
    elif i in clothing:
        front='F' if y<0 else 'B'
        # Share the front and back centre seams between the two leg panels.
        a=sat((abs(x)-76)/89)
        u=sat(.5+x/172)
        panels=[('Skirt'+front+'L',u),('Skirt'+front+'R',1-u)] if a==0 else [
                ('Skirt'+front+side[0],1-a),('SkirtS'+side[0],a)]
        for k,w in panels:
            t=sat((940-z)/203)
            put(i,k,w*(1-t))
            put(i,k+'2',w*t)
    else:raise ValueError((i,V[i]))
# Ease the front of the binding down with the throat on a combined turn and nod.
# The inner seam carries the movement. Leave the outside of the yoke on Spine3.
inner=sections['neck'][-1][-1]+1
for row,share in [(sections['neck'][-1],.505),(range(inner,inner+28),.133),
                  (range(inner+56,inner+196),.052)]:
    for i in row:
        tilt=mix(W[i,5],share,sat((20-V[i,1])/36))
        W[i]=0
        between(i,'Spine3','Neck',tilt)
for i in sections['neck'][1]:
    change=.066*sat((5-V[i,1])/25)
    W[i,5]+=change
    W[i,6]-=change
assert W.min()>=0
# Small weight transfers on the two closely spaced turns behind the left helix.
for i,share in [(808,.025),(2277,.044)]:
    assert i in locks and W[i,6]>share
    W[i,6]-=share
    W[i,5]+=share
for n,side in enumerate(sides):
    offset=n*size
    for i in sections['armholes'][n]:
        W[i]=0
        put(i,side+'UpperArmSeam')
    for j in range(5):
        for i,k in enumerate(sleeves[j]):
            if j<4:
                f=sat((.36-np.cos(i*np.pi/8))/.94)
                between(k+offset,side+'UpperArmCap'+str(j),side+'UpperArmInside'+str(j),f)
            else:put(k+offset,side+'UpperArmCap'+str(j))
    end=sleeves[-1][-1]+1+offset
    put(np.arange(sleeves[5][0]+offset,end),side+'UpperArmCuff')
    for j,row in enumerate(np.split(np.arange(end,end+92),[12,24,36,48,60,76])):
        chain(row,[side+k for k in ('Forearm','Twist0','Twist1','Hand')],[0,.2,.6,1,1.8,2.4,2.8][j])
    put(np.arange(end+92,first+offset+size),side+'Hand')
    for d,digit in enumerate(digits):
        for j,row in enumerate(paths[5*n+d]):
            # The webs are shared. They remain on the metacarpal.
            if j==0 and d:continue
            u=([.16,.65,.95,1.5,2,2.1,2.5,3,3,3] if d==0 else [0,.82,1,1.5,1.95,2.45,2.88,3,3])[j]
            W[row]=0
            chain(row,[side+'Hand']+[side+digit+str(k) for k in (1,2,3)],u)
# The two surfaces of each thin tab must move as one, including both centre tabs.
bottom=np.flatnonzero((V[:,2]<752)&(V[:,2]>724)&np.isin(np.arange(len(V)),list(parts('Skirt','Binding'))))
tab0=bottom.min()
assert len(bottom)==64
for tab in range(16):
    roots=tab0+tab*2+np.array([0,1,33,32])
    ends=tab0+64+tab*4+np.arange(4)
    # The split is between tabs. Keep both faces of each tab parallel as the legs part.
    W[roots[2:]]=W[roots[1::-1]]
    W[ends]=0
    put(ends,'SkirtS'+('L' if V[ends[0],0]>0 else 'R')+'2')
    W[roots]=mix(W[roots].mean(0),W[ends],.17)
    for i in roots:
        W[i,np.argsort(-W[i])[4:]]=0
        W[i]/=W[i].sum()
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
def skin(X,R,ids=None):
    ii=idx if ids is None else idx[ids]
    v=V if ids is None else V[ids]
    w=weights if ids is None else weights[ids]
    return np.einsum('ij,ijk->ik',w,mv(R[ii],v[:,None]-heads[ii])+X[ii])
if __name__=='__main__':
    print(len(keys),len(V))
    assert np.max(abs(skin(heads,np.tile(I,(len(keys),1,1)))-V))<1e-5
