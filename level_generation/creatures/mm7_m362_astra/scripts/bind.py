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
    return k if k in ('Scene Root','Belt hanger') else 'Bip01 '+k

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
bone('Scene Root',None,[0,14,930])
for k,p,z in zip(spine,['Scene Root',*spine],[1005,1110,1230,1345,1473,1484]):
    bone(k,p,[0,0 if z<1430 else -30,z])
for j in range(2):
    for k,x in [('L',78),('B',0),('R',-78)]:
        bone('Hair'+k+str(j),'Head' if j==0 else 'Hair'+k+'0',[x,1 if x else 55,1590-j*57])
bone('Belt hanger','Spine',[146,-39,1065])
for n,side in enumerate(sides):
    s=1-2*n
    for name,p,x,y,z in [('Thigh','Spine',94,-10,920),('Calf',side+'Thigh',133,-18,548),
                         ('Foot',side+'Calf',183,15,104),('Toe0',side+'Foot',206,-126,15),
                         ('Clavicle','Spine3',68,7,1395),('UpperArm',side+'Clavicle',206,12,1352),
                         ('Forearm',side+'UpperArm',285,29,1137),('Hand',side+'Forearm',381,8,971)]:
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
        bone(a,'Spine',[x*s,y,1044])
        bone(a+'2',a,[x*s,y,870])
    for j in range(3):
        bone(side+'Puff'+str(j),side+'UpperArm',H[side+'Forearm'])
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
sword=range(sections['sword'],first)
feet=parts('Sole','Shoe')
pants=parts('Trousers','Boot','Turn')
neck=sections['neck']
# The approved weights were fitted before the lid and hair revision.
for i,(x,y,z) in enumerate(np.load(work/'base_v.npy')[:first].astype(float)):
    side=sides[int(x<0)]
    if i in sword:put(i,'Belt hanger')
    elif i in locks:
        f=ease((1635-z)/119)*ease((y+70)/52)*ease((z-1498)/29)
        k='Hair'+('B' if abs(x)<48 else side[0])
        put(i,'Head',1-f)
        u=ease((1565-z)/73)
        put(i,k+'0',f*(1-u))
        put(i,k+'1',u*f)
    elif i<sections['head']:put(i,'Head')
    elif neck[0][0]<=i<neck[-1][-1]+49:
        # The short nape carries the turn through the inside of the collar.
        row=(i-neck[0][0])//len(neck[0])
        front=[1.65,1.18,.85,.67,.24][row]
        rear=[1.99,1.95,1.65,1.44,.68][row]
        chain(i,['Spine3','Neck','Head'],mix(front,rear,ease((y+75)/68)))
    elif z>1010:
        between(i,'Spine','Spine3',sat((z-1133)/(143-69*ease((abs(x)-78)/45))))
    elif i in feet or z<160:put(i,side+'Foot')
    elif i in pants and z>=695 or 849<z<925 and abs(x)<1.5:
        between(i,'Spine',side+'Thigh',sat((904-z)/244)*(.22+.78*ease(abs(x)/78)) if z<900 else 0)
    elif i in pants or z<810:
        chain(i,[side+k for k in ['Foot','Calf','Knee2','Knee1','Knee0','Thigh']],
              np.interp(z,[151,225,465,527,608,714],[0,1,2,3,4,5]))
    elif z<850:
        put(i,'Spine')
    else:
        front='F' if y<-10 else 'B'
        a=sat((abs(x)-74)/89)
        u=sat(.5+x/152)
        panels=[('Skirt'+front+'L',u),('Skirt'+front+'R',1-u)] if a==0 else [
                ('Skirt'+front+side[0],1-a),('SkirtS'+side[0],a)]
        for k,w in panels:
            t=sat((967-z)/94)
            put(i,k,w*(1-t))
            put(i,k+'2',w*t)
for n,side in enumerate(sides):
    offset=n*size
    for i in sections['armholes'][n]:
        W[i]=0
        put(i,side+'UpperArmSeam')
    for j in range(5):
        for i,k in enumerate(sleeves[j]):
            if j<4:
                f=sat((.12-np.cos(i*np.pi/11))/.88)
                between(k+offset,side+'UpperArmCap'+str(j),side+'UpperArmInside'+str(j),f)
            else:put(k+offset,side+'UpperArmCap'+str(j))
    for j in range(5,15):
        spans=['UpperArmCap4','Puff0','Puff1','Puff2','UpperArmCuff','Twist1','Hand']
        chain(np.array(sleeves[j])+offset,[side+k for k in spans],[.42,.84,1.48,2.1,2.77,3.54,4,5,5,5.52][j-5])
    put(np.arange(sleeves[13][-1]+1+offset,sleeves[14][0]+offset),side+'Twist1')
    # Blend by distance across the pinched inner sleeve instead of following the ring index.
    for j in (5,6):
        for i,k in enumerate(sleeves[j]):
            u=np.cos(i*np.pi*2/len(sleeves[j]))
            w=sat((-u-.4)/.6)
            W[k+offset]=0
            chain(k+offset,[side+'UpperArmCap4',side+'Puff0'],[.42,.84][j-5]+[.14,-.126][j-5]*w)
    end=sleeves[-1][-1]+1+offset
    put(np.arange(end,first+offset+size),side+'Hand')
    for d,digit in enumerate(digits):
        for j,row in enumerate(paths[5*n+d]):
            # The webs are shared. They remain on the metacarpal.
            if j==0 and d:continue
            u=([.16,.65,.95,1.5,2,2.1,2.5,3,3,3] if d==0 else [0,.82,1,1.5,1.95,2.45,2.88,3,3])[j]
            W[row]=0
            chain(row,[side+'Hand']+[side+digit+str(k) for k in (1,2,3)],u)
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
