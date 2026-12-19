"""One weight field for the editable rig and the audit export. Blender axes, mm."""
from source_motion import *
from scipy.spatial.transform import Rotation
from collections import Counter
import ctypes
I=np.eye(3)
def rot(v):
    return Rotation.from_rotvec(np.radians(v)).as_matrix()
def rx(a):return rot([a,0,0])
def ry(a):return rot([0,a,0])
def rz(a):return rot([0,0,a])
def unit(a):return a/np.linalg.norm(a)
def aim(a,b):
    v=np.cross(unit(a),unit(b))
    return Rotation.from_rotvec(unit(v)*np.arccos(np.clip(unit(a)@unit(b),-1,1))).as_matrix() if v@v>1e-14 else I
def mix(a,b,t):
    return a@Rotation.from_rotvec(t*Rotation.from_matrix(a.T@b).as_rotvec()).as_matrix()
def mv(a,b):return (a@b[...,None])[...,0]
def trans(a):return a.swapaxes(-1,-2)
def dot(a,b):return (a*b).sum(-1)
def mag(x):return np.linalg.norm(x,axis=-1)

spec=json.loads((work/'inputs.json').read_text())
roles=spec['clips_s']
d=dict(np.load(work/'surface.npz'))
grasp=dict(np.load(work/'grasp.npz'))
ref=dict(np.load(work/'reference.npz'))
V=d['v'].copy()
T=d['tri'].copy()
tags=d['tags']
keys=list(spec['joints'])
parent=[keys.index(v['parent']) if v['parent'] in keys else -1 for v in spec['joints'].values()]
H={k:np.array(j['bind_mm']) for k,j in spec['joints'].items()}
W=np.zeros((len(V),110))
def add(name,par,point):
    parent.append(keys.index(par))
    keys.append(name)
    H[name]=np.array(point,float)
def setwt(ids,name,weight=1):
    W[ids]=0
    W[ids,keys.index(name)]=weight
def blend(ids,a,b,t):
    setwt(ids,a,1-t)
    W[ids,keys.index(b)]=t
def ids(a,b):
    return np.arange(a,b)
pelvis='B_Pelvis'
chest='B_Spine2'
H.update(B_Pelvis=[0,0,974],B_Spine=[0,0,1096],B_Spine1=[0,0,1210],B_Spine2=[0,0,1330],
         B_Neck=[0,0,1478],B_Head=[0,0,1540])
setwt(slice(None),pelvis)
setwt(slice(0,1772),'B_Head')
for j in range(20):
    k=ids(4371+24*j,4395+24*j)
    if j<6:
        t=[.93,.74,.5,.24,.1,0][j]
        blend(k,chest,'B_Neck',min(t*2,1))
        if t>.5:blend(k,'B_Neck','B_Head',t*2-1)
    if 6<=j<=10:blend(k,chest,'B_Spine1',[0,.05,.35,.64,.85][j-6])
    if 11<=j<=14:blend(k,'B_Spine1',pelvis,[.53,.81,.95,1][j-11])
for k in range(4851,4943):
    closest=4371+np.argmin(mag(V[k]-V[4371:4851]))
    W[k]=W[closest]
props=['Shield','Axe']
handR=[]
offset=[]
mount=[]
sides=['B_L_','B_R_']
panelroot=[5319,5223]
pivot=[0,0,860]
for s,(b,name) in enumerate(zip(sides,props)):
    sign=grasp['signs'][s]
    side=sign[0]
    A=d['regions'][s]
    base=grasp['base']*sign
    H.update({b+'UpperArm':sign*[210,6,1398],b+'Clavicle':sign*[94,4,1410],
              b+'Forearm':sign*[329,18,1135],b+'Hand':base,b+'Thigh':sign*[107,0,870],
              b+'Calf':sign*[170,7,503],b+'Foot':sign*[218,16,121],b+'Toe0':sign*[236,-123,32],
              b+'UpperArmTwist':sign*[260,14,1260],b+'ForearmTwist':sign*[379,-6,1044]})
    add(b+'Plate',b+'Clavicle',sign*[169,27,1455])
    setwt(ids(4975+s*124,5099+s*124),b+'Plate')
    if s:add(b+'Shoulder',b+'Clavicle',V[A[:12]].mean(0))
    for j,w in enumerate((1,.68,.32)):
        blend(A[j*12:12*j+12],b+'UpperArm',b+'Shoulder' if s else b+'Clavicle',w)
    for j in range(3,8):
        ring=A[j*12:12*j+12]
        key=b+'Sleeve'+str(j)
        add(key,b+'UpperArm',V[ring].mean(0))
        setwt(ring,key)
    setwt(A[96:228],b+'ForearmTwist')
    setwt(A[228:],b+'Hand')
    V[A[228:]]=grasp['v'][A[228:]]
    for i,rings in enumerate(grasp['digits'][5*s:5*s+5]):
        bones=[k for k in keys if k.startswith(b+'Finger'+str(i))]
        for j,k in enumerate(bones):
            H[k]=V[rings[[0,3,6][j]]].mean(0)
            for u in range(3*j,3*j+3 if j<2 else 10):
                setwt(rings[u],k)
                if j and u==3*j:blend(rings[u],bones[j-1],k,.48)
    data=np.load(work/(name+'.npz'))
    # The prop axes must come out in glTF coordinates even though our rest bones are Blender bones.
    frame=data['frame']
    handR.append(frame@grasp['basis'].T@np.diag(sign))
    fit=np.linalg.lstsq(np.c_[ref[name],np.ones(len(ref[name]))],data['local']@frame.T,rcond=None)[0]
    offset.append(fit[-1])
    mount.append(Rotation.from_matrix(fit[:3].T).as_matrix())
    assert np.max(abs(ref[name]@mount[s].T+offset[s]-data['local']@frame.T))<.001
    H[name]=base+handR[s].T@offset[s]
    rows=d['stations'][s]
    thigh,knee,shin,foot=[b+k for k in ['Thigh','Knee','Calf','Foot']]
    add(knee,shin,H[shin])
    add(b+'Fold',shin,H[shin]+sign*[0,66,0])
    leg=ids(rows.min(),[3839,4371][s])
    leg=leg[V[leg,0]*side>0]
    setwt(leg,shin)
    setwt(leg[V[leg,2]<122],foot)
    setwt(leg[V[leg,2]>550],thigh)
    setwt(rows[:5],thigh)
    hiprow=np.r_[3351:3364] if not s else np.r_[3351,3881:3892,3363]
    for j in range(1,12):
        blend(hiprow[j],pelvis,thigh,.37)
    blend(rows[0],pelvis,thigh,.38)
    blend(rows[0,7:],pelvis,thigh,np.array([.33,.33,.4,.4,.47]))
    setwt(rows[11:18],shin)
    setwt(rows[-1],foot)
    setwt(rows[6:10],knee)
    blend(rows[5],thigh,knee,.5)
    blend(rows[10],knee,shin,.5)
    blend(rows[4,5:8],thigh,knee,.18)
    for tag,bone in [('Thigh',thigh),('Knee',knee),('Shin',shin),('Calf',shin)]:
        pick=np.unique(T[tags==tag])
        pick=pick[V[pick,0]*side>0]
        setwt(pick,bone)
        rim=T[(tags=='Trim')&np.isin(T,pick).any(1)]
        setwt(np.unique(rim),bone)
    shoes=np.unique(T[np.isin(tags,['Steel','Trim','Sole'])])
    setwt(shoes[(V[shoes,0]*side>0)&(shoes>=[3673,4196][s])&(shoes<[3848,4371][s])],foot)
    setwt(rows[17],shin)
    blend(rows[18],shin,foot,.54)
    for rear in (0,1):
        a=panelroot[s]+rear*192
        root=b+('Back' if rear else 'Front')
        for j in range(4):
            k=root+str(j)
            add(k,root+str(j-1) if j else pelvis,[side*90,(-1+2*rear)*124,[926,832,738,638][j]])
            row=ids(a+12*(3+j),a+12*(4+j if j<3 else 8))
            setwt(row,k)
for a,b in d['tips']:W[a]=W[b]
add('Gusset',pelvis,[0,0,782])
setwt([3351,3363,3364,3365,3366,3367,3368],'Gusset')
add('Sword',pelvis,[197,-35,970])
setwt(slice(5607,5743),'Sword')
W=W[:,:len(keys)]
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
assert np.allclose(weights.sum(1),1) and len(keys)<=110
heads=np.array([H[k] for k in keys],float)
axes=np.tile(I,(len(keys),1,1))
for k in props:axes[keys.index(k)]=C
for k in keys:
    if 'Finger' in k:
        j=keys.index(k)
        a=heads[j+1]-heads[j] if j+1<len(keys) and parent[j+1]==j else heads[j]-heads[parent[j]]
        axes[j]=aim(I[1],a)
def skin(X,R):
    q=np.zeros_like(V)
    for j,w in zip(idx.T,weights.T):
        ok=w>0
        q[ok]+=(X[j[ok]]+mv(R[j[ok]],V[ok]-heads[j[ok]]))*w[ok,None]
    return q
def points(X,R):
    return np.vstack([skin(X,R)]+[ref[name]@R[keys.index(name)].T+X[keys.index(name)] for name in props])
T[np.isin(tags,['Hand','Nail'])]=grasp['faces']
tris=np.ascontiguousarray(np.vstack([T,ref['Shield_f']+len(V),ref['Axe_f']+len(V)+len(ref['Shield'])]),np.int32)
labels=np.r_[tags.astype('<U16'),np.repeat(props,[len(ref[k+'_f']) for k in props])]
for lo,hi,tag in [(1772,3312,'Arm'),(3312,4371,'Leg'),(4975,5223,'Plate'),(5223,5607,'Panel'),(5607,5743,'Sword'),(5743,6015,'Sash')]:
    mask=(T.min(1)>=lo)&(T.min(1)<hi)
    if tag in ['Leg','Arm']:mask&=np.isin(tags,['Lining','Steel','Trim','Strap','Mail'])
    labels[np.where(mask)[0]]=tag
lib=ctypes.CDLL(str(work/'pairs.so')).pairs
lib.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_int]
def hits(q):
    q=np.ascontiguousarray(q,np.float64)
    out=np.empty((4000,2),np.int32)
    n=lib(len(tris),q.ctypes.data,tris.ctypes.data,len(T),len(T)+len(ref['Shield_f']),out.ctypes.data,len(out))
    assert n>=0
    return out[:n]
if __name__=='__main__':
    print(len(keys),len(V),[r.round(2) for r in handR])
    for s,k in enumerate(sides):
        rows=d['stations'][s]
        for j in range(19):print(j,' '.join(keys[i][4:] for i in idx[rows[j],0]))
        if not s:break
    print('rest',hits(np.vstack([V,ref['Shield']+3000,ref['Axe']-3000]))[:10])
