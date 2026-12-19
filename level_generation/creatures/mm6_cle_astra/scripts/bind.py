"""Anatomical stations in authoring mm. One scale conversion at the Blender/glTF boundary."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator

# Shared time map for the body, cloth and the contact phase of the fall, in sixtieths.
fall_time=PchipInterpolator([0,16,24,30,39,48,57,65,75,87,100,105],
                            [0,16,29,50,60,67,74,78,83,94,101,105])
P=Path(__file__).resolve().parents[1]
work=P/'work'
scale=1578/1750
surface=np.load(work/'surface.npz')
V=surface['v'].astype(float)
T,tags=surface['tri'],surface['tags']
prop=np.load(work/'staff.npz')
pole=prop['v']/scale
s=json.loads((work/'sections.json').read_text())
rings=json.loads((work/'rings.json').read_text())
pairs={int(k):i for k,i in s['pairs'].items()}
start=s['arms']
size=(len(V)-start)//2
V[start:start+size]=np.load(work/'fists.npy')[start:start+size]
# Use the closed-hand diagonal across the middle finger web.
web=s['arms']+387
a,b,c,d=web,web+97,web+98,web+12
pair=np.where(np.isin(T,[a,b,c,d]).all(1))[0]
assert len(pair)==2
T[pair]=[[a,b,d],[d,b,c]]
I=np.eye(3)
def unit(q):return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1.e-10)
def trans(q):return np.swapaxes(q,-1,-2)
def mv(r,p):return (r@np.asarray(p)[...,None])[...,0]
def dot(a,b):return np.sum(a*b,axis=-1)
def rot(axis,degrees):return Rotation.from_euler(axis,degrees,degrees=True).as_matrix()
def swing(a,b):
    a,b=unit(a),unit(b)
    cross=np.cross(a,b)
    return Rotation.from_rotvec(unit(cross)*np.arccos(dot(a,b).clip(-1,1))[...,None]).as_matrix()
def blend(a,b,f):
    return a@Rotation.from_rotvec(Rotation.from_matrix(trans(a)@b).as_rotvec()*np.asarray(f)[...,None]).as_matrix()
def frame(y,up):
    y=unit(y)
    x=unit(np.cross(y,up))
    return np.stack((x,y,np.cross(x,y)),axis=-1)
hand_axis=unit(np.array([.048,-.262,-.964]))
normal=unit(np.cross(hand_axis,[.26,.97,.04]))
basis=np.stack([np.cross(normal,hand_axis),normal,hand_axis],axis=1)
grip=np.array([0,-15.5125/scale-15.06,94])
keys=[]
parent=[]
H={}
rows=np.zeros((len(V),110))
def add(k,p,h):
    parent.append(keys.index(p) if p else -1)
    H[k]=np.array(h,dtype=float)
    keys.append(k)
    return k
def weight(ids,k,j=None,f=0.):
    rows[ids]=0
    rows[ids,keys.index(k)]=1-np.asarray(f)
    if j:rows[ids,keys.index(j)]=f
add('Hips',None,[0,0,878])
add('Spine02','Hips',[0,0,1048])
add('Spine01','Spine02',[0,0,1170])
add('Spine','Spine01',[0,0,1290])
add('neck','Spine',[0,-12,1498])
add('Head','neck',[0,-15,1531])
weight(slice(None),'Hips')
weight(slice(0,s['head']),'Head')
for row,f in zip(s['neck'],[1,.74,.36,0]):weight(row,'Spine','neck',f)
a=s['neck'][-1][-1]+1
b=s['leg'][0][0]
ids=np.arange(a,b)
weight(ids,'Hips','Spine01',np.clip((V[ids,2]-1098)/107,0,1))
ids=ids[V[ids,2]>1205]
weight(ids,'Spine01','Spine',np.clip((V[ids,2]-1205)/65,0,1))
weight(np.unique(T[tags=='Ankh']),'Spine')
sides=['Left','Right']
digits=['Thumb','Index','Middle','Ring','Pinky']
nails=json.loads((work/'nails.json').read_text())
for l,side in enumerate(sides):
    sign=np.array([1-2*l,1,1])
    add(side+'UpLeg','Hips',sign*[97,0,860])
    add(side+'Knee',side+'UpLeg',sign*[139,-6,486])
    add(side+'Leg',side+'Knee',H[side+'Knee'])
    add(side+'Foot',side+'Leg',sign*[176,9,106])
    add(side+'ToeBase',side+'Foot',sign*[191,-91,24])
    ids=np.arange(b,min(pairs))
    ids=ids[V[ids,0]*sign[0]>0]
    z=V[ids,2]
    for j,k,name,next_,f in [(852,720,'Hips','UpLeg',1),(720,490,'UpLeg','Knee',1),
                              (490,386,'Knee','Leg',1),(386,125,'Leg','Foot',1)]:
        use=(z<=j)&(z>k)
        limit=min(j,k+100)
        weight(ids[use],side+name if name!='Hips' else name,side+next_,np.clip((limit-z[use])/(limit-k),0,1))
    ids=ids[z<=125]
    weight(ids,side+'Foot',side+'ToeBase',np.clip((-V[ids,1]-69)/40,0,1))
    add(side+'Shoulder','Spine',sign*[186,0,1325])
    add(side+'Arm',side+'Shoulder',sign*[202,0,1310])
    add(side+'Elbow',side+'Arm',sign*[261,10,1149])
    add(side+'ForeArm',side+'Elbow',sign*[268,10,1131])
    add(side+'Twist',side+'ForeArm',sign*[302,-13,1010])
    add(side+'Hand',side+'Twist',sign*[322,-34,914])
    add(side+'Mantle','Spine',sign*[203,0,1370])
    for j,(k,m,f) in enumerate([('Shoulder','Arm',0),('Shoulder','Arm',.10),('Shoulder','Arm',.46),
             ('Arm','Elbow',.21),('Arm','Elbow',.68),('Elbow','ForeArm',.125),('Elbow','ForeArm',.69),
             ('ForeArm','Twist',.69),('ForeArm','Twist',.86),('ForeArm','Twist',1)]):
        weight(np.array(s['sleeve'][j])+l*size,side+k,side+m,f)
    row=np.array(s['sleeve'][6])+l*size
    rows[row]*=.86
    rows[row,keys.index(side+'Twist')]=.14
    weight(slice(s['sleeve'][10][0]+l*size,start+(l+1)*size),side+'Twist')
    weight(slice(s['sleeve'][18][0]+l*size,start+(l+1)*size),side+'Hand')
    # Leave an anatomical wrist between the rigid bracelet and the start of the palm.
    for j in range(7,18):
        amount=min(10,2+(j-7)*4)
        V[np.array(s['sleeve'][j])+l*size]+=unit(H[side+'Elbow']-H[side+'Hand'])*amount
    weight(np.array(s['sleeve'][18])+l*size,side+'Twist',side+'Hand',.744)
    for i,digit in enumerate(digits):
        path=rings[5*l+i]
        p=side+'Hand'
        cuts=[0,4,7] if i==0 else [1,4,7]
        for j,c in enumerate(cuts):
            k=add(side+digit+str(j+1),p,V[path[c]].mean(0))
            for u in range(c,cuts[j+1] if j<2 else len(path)):
                weight(path[u],p,k,.5 if u==c else 1.)
            p=k
for v,k in nails:rows[v]=rows[k]
# Spread the inside thigh deformation over the crotch seam.
for l,side in enumerate(sides):
    offset=l*(min(pairs)-b)//2
    for i in np.array(s['leg'][0])+offset:
        weight([i],'Hips',side+'UpLeg',np.clip((abs(V[i,0])-92)/108,0,.52))
    for i in np.array(s['leg'][1])+offset:
        weight([i],'Hips',side+'UpLeg',np.clip(.65+abs(V[i,0])/320,0,1))
add('Staff','LeftHand',H['LeftHand']+basis@grip)
add('Socket_Staff_Head','Staff',H['Staff']+[0,0,470.5/scale])
add('Socket_Palm_R','RightHand',H['RightHand']+[-1,1,1]*(basis@[0,-22,73]))
for row in s['cape'][:8]:
    for k in row:
        x,y,z=V[k]
        weight(k,'Spine',('Left' if x>0 else 'Right')+'Mantle',np.clip((abs(x)-102)/102,0,1))
chains=[]
def drape(name,root,grid,lanes,levels):
    # Twin layers share influences exactly. The slit ends have independent chains.
    for i,col in enumerate(lanes):
        p=root
        for j,r in enumerate(levels):
            p=add(f'{name}_{i}_{j}',p,V[grid[r][round(col*(len(grid[r])-1)/(len(grid[0])-1))]])
    for r,row in enumerate(grid):
        f=np.interp(r,[0]+levels,[-1,0,1,2,3])
        j=int(np.floor(f))
        for c,k in enumerate(row):
            a=np.interp(c*(len(grid[0])-1)/(len(row)-1),lanes,np.arange(len(lanes)))
            if name=='Cloak' and r==levels[-1] and c in (12,22,32):
                # Round the three high/low points as the cloth settles across the boots.
                rows[k]=0
                for lane,b in zip(range(int(a)-1,int(a)+2),(.065,.87,.065)):
                    rows[k,keys.index(f'Cloak_{lane}_3')]=b
                continue
            if c<=2:a=0
            if c>=len(row)-3:a=len(lanes)-1
            i=int(a)
            rows[k]=0
            for u,alpha in ((i,1-a+i),(i+1,a-i)):
                for v,beta in ((j,1-f+j),(j+1,f-j)):
                    if alpha*beta>0:
                        key=root if v<0 else f'{name}_{u}_{v}'
                        rows[k,keys.index(key)]+=alpha*beta
    chains.append((name,lanes,levels))
for name,panel in zip(('Front','Back'),s['panels']):
    drape(name,'Hips',panel,[1,5,9],[1,2,3,5])
drape('Cloak','Spine',s['cape'][8:],[0,6,11,16,22],[1,2,4,6])
cape=s['cape']
rim=cape[7][21:]+cape[7][:12]+[r[0] for r in cape[8:-1]]+cape[-1]+[r[-1] for r in cape[-2:7:-1]]
assert len(rim)==len(s['hem'])
for col in (0,1,2,20,21,22):
    rows[cape[-2][col]]=rows[cape[-1][2*col]]
rows[s['hem']]=rows[rim]
# Bias the lower lining along the panel depth so a sharp bend cannot roll the return under.
for side,panel in zip((-1,1),s['panels']):
    for row in panel[2:]:
        for k in row:
            V[pairs[k]]=V[k]-[0,4.8*side,0]
for k,j in pairs.items():rows[j]=rows[k]
for i,r in enumerate(s['tongue'][3:]):
    weight(r,add('Tab'+str(i),'Hips' if i==0 else 'Tab0',V[r].mean(0)))
# Tie the loose retaining loop to the movement of the strap.
bridge=s['tongue'][-1][-1]+1
for j in range(2,6):
    weight(slice(bridge+4*j,bridge+4*j+4),'Hips','Tab0',[0,0,.21,.43,.43,.23][j])
heads=np.array(list(H.values()))
axes=np.broadcast_to(I,(len(keys),3,3)).copy()
for i,k in enumerate(keys):
    children=[j for j,p in enumerate(parent) if p==i]
    if children:
        vec=heads[children[0]]-heads[i]
        if np.linalg.norm(vec)>1:axes[i]=frame(vec,I[1] if abs(unit(vec)[1])<.9 else I[2])
W=rows[:,:len(keys)]
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
assert len(keys)<=110 and np.allclose(weights.sum(1),1)
roles=dict(Standing=240,Walking=48,Jog=42,Attack=68,Cast=68,Hit=45,Fidget=100,Death=105,Dead=2)
def skin(x,r):
    return sum((mv(r[j],V-heads[j])+x[j])*w[:,None] for j,w in zip(idx.T,weights.T))
if __name__=='__main__':print('bind',len(keys),np.bincount(np.count_nonzero(W,axis=1)))
