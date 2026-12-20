"""Stage 2b checks in millimetres. Measure joint axes, actual rib silhouettes and the moving shoulder plane."""
from aim import *
record={}
target=out/('s6' if s6 else 's2c')
def motion(name):
    data=np.load(work/(name+'_poses.npz'))
    return data['X']*1000,data['R']
def joint(x,k):return x[:,keys.index(k)]
def slope(v):return np.degrees(np.arctan2(v[...,1],v[...,2]))
def pitch(x,r):
    return np.array([slope(joint(x,'Spine2')-joint(x,'Pelvis')),
                     slope(joint(r,'Spine2')[:,:,2]),slope(joint(r,'Head')[:,:,2])])
x,r=motion('Hit')
spread=joint(x,'L Hand')[:,0]-joint(x,'R Hand')[:,0]
i=int(spread.argmax())
a=pitch(x,r)-pitch(*motion('Standing'))[:,0,None]
q=np.load(work/('s6/Hit_reimport.npy' if s6 else 'Hit_actual.npy'))
drift=float(np.linalg.norm(q[:,sorted(feet)]-q[0,sorted(feet)],axis=2).max())
record['Hit']=dict(duration=(len(x)-1)/60,peak_s=i/60,span_mm=float(spread[i]),
                   trunk_deg=float(a[0,i]),chest_deg=float(a[1,i]),head_deg=float(a[2,i]),
                   recovery_deg=a[:,-1].tolist(),shoe_motion_mm=drift)
x,r=motion('Jog')
q=np.load(work/('s6/Jog_reimport.npy' if s6 else 'Jog_actual.npy'))
rib=[i for i in parts('Bodice') if 1180<=V[i,2]<=1270]
record['Jog']={}
for side,sign in zip(sides,[1,-1]):
    offsets=sign*joint(x,side+'Forearm')[:,0]-(sign*q[:,rib,0]).max(axis=1)
    hand=joint(x,side+'Hand')[:,1]-joint(x,'Pelvis')[:,1]
    record['Jog'][side.strip()]=dict(elbow_gap_mm=[float(offsets.min()),float(offsets.max())],
                                    hand_fore_aft_mm=[float(hand.min()),float(hand.max())])
record['strength']={}
for role in ('Hit','Jog'):
    strength=[]
    for source in ('old','new'):
        p,_,_=fetch(source,role,np.linspace(0,1,61))
        line=p['L UpperArm']-p['R UpperArm']
        strength.append([float(np.linalg.norm(np.ptp(p['Spine2'],axis=0))),
                         float(np.degrees(np.ptp(np.unwrap(np.arctan2(line[:,1],line[:,0])))))])
    record['strength'][role]=dict(installed=strength[0],candidate=strength[1])
    assert np.all(np.array(strength[1])>=strength[0])
print(record,flush=True)
(target/'gesture.json').write_text(json.dumps(record,indent=2))
assert i/60<=.30 and a[0,i]>=15 and a[1,i]>=15 and a[2,i]>=25 and abs(a[:,-1]).max()<.01 and drift<1
for d in record['Jog'].values():
    assert d['elbow_gap_mm'][1]<=100 and d['hand_fore_aft_mm'][0]<0<d['hand_fore_aft_mm'][1]
assert (W[[j for j in hair if V[j,2]>=1463],keys.index('Head')]==1).all()
assert V[list(parts('Face','Ear')),2].min()>1463
# Vertical plane through both shoulders’ front edges. Yaw follows the actual armholes.
rim=[np.asarray([j for j in row if V[j,2]>1320]) for row in sections['armhole']]
locks=T[tags=='Hair']
def shape(p):
    e=np.roll(p,-1,axis=-2)-p
    length=np.linalg.norm(e,axis=-1)
    u=e/length[...,None]
    return length,np.degrees(np.arccos((-dot(u,np.roll(u,1,axis=-2))).clip(-1,1)))
length,corner=shape(V[locks])
turn={}
for role in ('Standing','Walk2'):
    x,r=motion(role)
    stretch=shear=0.
    total=0
    for frame,(joints,axes) in enumerate(zip(x,r)):
        q=turns(joints,axes)
        left,right=[q[:,row[np.argmin(V[row,1])],:2] for row in rim]
        normal=(left-right)[:,::-1]*[-1,1]
        ahead=np.einsum('ki,kni->kn',normal,q[:,:,:2]-left[:,None])<=0
        pose,face_id=np.nonzero(ahead[:,locks].any(2))
        d,b=shape(q[pose[:,None],locks[face_id]])
        total+=len(d)
        stretch=max(stretch,float(np.max(d/length[face_id])))
        shear=max(shear,float(np.max(abs(b-corner[face_id]))))
    turn[role]=dict(poses=len(x)*len(angles),triangles=total,stretch=stretch,shear_deg=shear)
    print(role,turn[role],flush=True)
(target/'hair.json').write_text(json.dumps(turn,indent=2))
if s6:assert all(d['stretch']<=1.00001 and d['shear_deg']<.001 for d in turn.values())
assert all(d['stretch']<=1.4 and d['shear_deg']<=25 for d in turn.values())
