"""Anatomical stations in Blender millimetres. FHP frames stay in world space until baking."""
from grip import *
from math import sin,cos,pi,radians
W2=out/'s2'
W2.mkdir(exist_ok=True)
target=P/'export/mm7_m322_astra.glb'
donor=Model(Glb(C/'mm9_peasantf8_claude/source/mm9_lib/pfemale.glb'))
roles=dict(Standing=('stand1',60),Walking=('Walk',35),Jog=('run',23),Fidget=('Fidget4',283),
           Hit=('Wince2',15),Death=('Die1',109),Dead=('Die1',30))
conv=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
I=np.eye(3)
def rot(d,degree): return Rotation.from_rotvec(unit(np.asarray(d))*radians(degree)).as_matrix()
def rx(a):return rot(I[0],a)
def ry(a):return rot(I[1],a)
def rz(a):return rot(I[2],a)
def blend(a,b,t):return Rotation.from_rotvec(t*Rotation.from_matrix(b@a.T).as_rotvec()).as_matrix()@a
def swing(a,b):
    a,b=unit(a),unit(b)
    return Rotation.from_quat([*np.cross(a,b),1+a@b]).as_matrix()
def ease(v,a,b):
    t=np.clip((v-a)/(b-a),0,1)
    return t*t*(3-2*t)
def source(k,t):
    w=np.array(donor.world(donor.sample(k,t) if k else {}))
    w[:,:3]=conv@w[:,:3]
    w[:,:3,3]*=1000
    w[:,:3,:3]=Rotation.from_matrix(w[:,:3,:3]).as_matrix()
    return w
rest,stand=source(None,0),source('stand1',0)
sides=[('Left',1),('Right',-1)]
digits=['Thumb','Index','Middle','_Ring','Pinky']
# Bake the opposed hand in the bind mesh so every joint can remain editable around the real shaft.
v=V.astype(float).copy()
def closed():
    # Carry the pads past the centre line of the broad handle. The extra arc is
    # distributed over all three phalanges. Leave room for the thumb on top.
    q=wrap()
    centre=np.array([0,-41,74])
    for k,path in enumerate(paths):
        arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff([local[r].mean(0) for r in path],axis=0),axis=1))]
        for j,row in enumerate(path[1:],1):
            if k:
                q[row]=(q[row]-centre)@rx(np.degrees(.247*arc[j]/33)).T+centre
                normal=(q[row].mean(0)-centre)*[0,1,1]
                q[row]+=unit(normal)*[0,.98,.90,.77,.34][k]*min(j/3,1)
            else:
                q[row,1]-=12*np.clip((j-2.6)/4.4,0,1)**1.95
    return q
v[ht]=closed()[ht]@axes+info['wrist']
mirror=surface['mirror']
basis3=Rotation.from_matrix(axes.T).as_matrix()
staff_axes=basis3@ry(-90-np.degrees(.17))
H,B,parent,frame,src,proportions={},{},{},{},{},{}
def bone(k,p,a,b,j=None):
    assert k not in H and (p is None or p in H)
    H[k],B[k],parent[k]=np.array(a,float),np.array(b,float),p
    d=B[k]-H[k]
    if j is not None:
        src[k]=j
        end={1:38,58:60,64:66}.get(j,j+1)
        line=rest[end,:3,3]-rest[j,:3,3]
        frame[k]=swing(line,d)@rest[j,:3,:3]
        proportions[k]=np.linalg.norm([line,d],axis=1).round(2).tolist()
    else:frame[k]=swing(I[1],d)

bone('Pelvis',None,[0,0,966],[0,0,1090],1)
bone('B_Spine','Pelvis',B['Pelvis'],[0,0,1200],38)
bone('Ribs','B_Spine',B['B_Spine'],[0,0,1300],39)
bone('Chest','Ribs',B['Ribs'],[0,8,1460],40)
bone('B_Neck','Chest',B['Chest'],[0,7,1540],41)
bone('B_Head','B_Neck',B['B_Neck'],[0,0,1710],42)
bone('Hair','Chest',[0,104,1550],[0,131,1290])
rings={}
for sd,s in sides:
    flip=np.array([s,1,1])
    j=61 if s>0 else 55
    leg=70 if s>0 else 67
    bone(sd+'Thigh','Pelvis',flip*[83,2,966],flip*[135,-11,545])
    bone(sd+'Shin',sd+'Thigh',B[sd+'Thigh'],flip*[207,36,101],leg)
    bone(sd+'Knee',sd+'Thigh',B[sd+'Thigh'],flip*[145,-1,494])
    bone(sd+'Foot',sd+'Shin',B[sd+'Shin'],flip*[247,-117,20],leg+1)
    bone(sd+'Shoulder','Chest',flip*[34,-6,1405],flip*[155,16,1389],j)
    bone(sd+'Arm',sd+'Shoulder',B[sd+'Shoulder'],flip*[253,20,1167],j+1)
    bone(sd+'ForeArm',sd+'Arm',B[sd+'Arm'],flip*info['wrist'],j+2)
    bone(sd+'Elbow',sd+'Arm',B[sd+'Arm'],H[sd+'ForeArm']*.8+B[sd+'ForeArm']*.2)
    bone(sd+'Twist',sd+'ForeArm',H[sd+'ForeArm'],B[sd+'ForeArm'])
    rings[sd]=paths if s>0 else [[mirror[r] for r in path] for path in paths]
    line=np.array([v[p[0]].mean(0) for p in rings[sd][1:]])
    bone(sd+'Hand',sd+'ForeArm',B[sd+'ForeArm'],line.mean(0),j+3)
    y=unit(line.mean(0)-H[sd+'Hand'])
    z=s*unit(np.cross(line[-1]-line[0],y))
    frame[sd+'Hand']=np.array([np.cross(y,z),y,z]).T
    for d,path in zip(digits,rings[sd]):
        p=sd+'Hand'
        pivots=[v[path[i]].mean(0) for i in ([0,2,5,-1] if d=='Thumb' else [0,3,6,-1])]
        for m,(a,b) in enumerate(zip(pivots,pivots[1:]),1):
            k=sd+d+str(m)
            bone(k,p,a,b)
            p=k
grip_origin=H['LeftHand']+basis3@[0,-41,74]
bone('Sword','LeftHand',grip_origin,grip_origin+70*staff_axes[:,2])
frame['Sword']=staff_axes@conv
keys=list(H)
J={k:i for i,k in enumerate(keys)}
par=np.array([J.get(p,-1) for p in parent.values()])
heads=np.array(list(H.values()))
frames=np.array(list(frame.values()))
def region(*names):
    return np.unique(T[np.isin(tags,names)])
weights=np.zeros((len(v),len(keys)))
def spread(ids,names,at,knots):
    # Piecewise linear ramps with a common centre on both sides of each garment seam.
    for k,col in zip(names,np.eye(len(names))):
        weights[ids,J[k]]=np.interp(at,knots,col)
def clear(ids):weights[ids]=0
x,y,z=V.astype(float).T
spread(slice(None),['Pelvis','B_Spine','Ribs','Chest','B_Neck','B_Head'],z,
       [1030,1140,1240,1437,1500,1540])
for sd,s in sides:
    ids=np.flatnonzero((s*x>0)&(z<1050)&(s*x<306))
    clear(ids)
    spread(ids,[sd+k for k in ['Foot','Shin','Knee','Thigh']]+['Pelvis'],
           z[ids]-np.clip((z[ids]-700)/180,0,1)*np.minimum(s*x[ids]*.32,48),
           [143,456,545,643,982])
    # Keep the calf on the shin until the boot cuff, with only a short ankle transition.
    mask=ids[z[ids]<454]
    clear(mask)
    spread(mask,[sd+'Foot',sd+'Shin'],z[mask],[127,218])
    # At the crotch, share the load of both hips with the pelvis.
    pelvis=ease(z[ids],862,1015)*ease(s*x[ids],93,0)
    weights[ids]*=1-pelvis[:,None]
    weights[ids,J['Pelvis']]+=pelvis
    ids=region('Arm','Wrap','Guard','Hand','Nail','Edge')
    ids=ids[(x[ids]*s>105)&(z[ids]>690)]
    clear(ids)
    a,e,w=(H[sd+name] for name in ['Arm','ForeArm','Hand'])
    axis=unit(w-e)
    t=(V[ids]-e)@axis
    d=np.linalg.norm(w-e)
    # Tilt the ramp to follow the shoulder cap, not a horizontal cut at the armpit.
    station=(V[ids]-a)@unit([s*.93,0,-.37])
    outer=ease(x[ids]*s,116,216)*.88+.12*ease(station,-18,80)
    spread(ids,[sd+k for k in ['Arm','Elbow','ForeArm','Twist','Hand']],t,[-70,0,51,d-49,d+29])
    sh=ease(t,-58,-152)*(1-outer)
    sh[np.isin(ids,region("Vest","Skin"))]=1
    weights[ids]*=1-sh[:,None]
    weights[ids,J[sd+'Shoulder']]=sh*ease(x[ids]*s,94,152)
    weights[ids,J['Chest']]=sh*(1-ease(x[ids]*s,94,152))
    ids=region('Hand','Nail')
    ids=ids[x[ids]*s>0]
    clear(ids)
    spread(ids,[sd+'Twist',sd+'Hand'],(V[ids]-w)@axis,[-49,29])
    for name,path in zip(digits,rings[sd]):
        ids=np.concatenate(path)
        clear(ids)
        spread(ids,[sd+'Hand']+[sd+name+str(k) for k in range(1,4)],
               np.repeat(np.arange(len(path)),list(map(len,path))),[-1,1,4 if name=='Thumb' else 5,7])
hair=region('Hair')
clear(hair)
# Let the rear surface shed the turn gradually, keeping the roots with the scalp.
flow=ease(y[hair],86,124)
neck=ease(z[hair],1435-85*flow,1522)
crown=ease(z[hair],1506-33*flow,1564+19*flow)
weights[hair,J['Hair']]=(1-neck)*(1-crown)
weights[hair,J['B_Neck']]=neck*(1-crown)
weights[hair,J['B_Head']]=crown
face=region('Face','Ear','Lip','Lash','Brow','Eye','Pupil','Iris','Limbus')
clear(face)
weights[face,J['B_Head']]=1
assert np.allclose(weights.sum(1),1) and np.count_nonzero(weights,axis=1).max()<=4
idx=np.argsort(-weights,axis=1)[:,:4]
wt=np.take_along_axis(weights,idx,axis=1)
assert len(keys)<=110
def skin(r,x,ids=slice(None)):
    ids2=idx[ids]
    a=r[ids2]
    return np.sum(wt[ids,:,None]*(x[ids2]+np.einsum('nkij,nkj->nki',a,v[ids,None]-heads[ids2])),axis=1)
if __name__=='__main__':
    print(len(keys),proportions)
    assert np.allclose(skin(np.repeat(I[None],len(keys),0),heads),v)
    print('staff',staff_axes, 'rest middle',H['LeftMiddle1']-H['LeftHand'])
