"""Dwarf hammer blow in the fighter's proportions. Z up, -Y forward, mm."""
from motion import *
from scipy.ndimage import gaussian_filter1d
src=work.parents[3]/'assets_source/worlds/mm9/models/mm9_dwarf.glb'
donor=Model(Glb(src))
clips={'Attack':'AttackMelee'}
stance=frame('Standing',0)
ix=keys.index
prior=dict(np.load(work/'s7/Attack.npz'))
cx=ix(chest)
def pitch(v):return np.degrees(np.arctan2(-v[1],v[2]))
def yaw(v):return np.degrees(np.arctan2(v[1],v[0]))
def delta(a,b):return (a-b+180)%360-180
def yp(v):
    x,y,z=unit(v)
    return np.degrees([np.arctan2(x,-y),np.arcsin(z)])
def direction(heading,angle):
    return rz(heading)@rx(-angle)@(-I[1])

# Dwarf keys 20-30 contain the cast. Retain the gather, then let him settle into the bend.
retime=PchipInterpolator([0,17,31,40,44,47,49,51,53,56,60,67,75,82,90],
                         [0,10,19,20,21,23.3,25.6,28.6,32,36,41,49,57,72,90])
def sample_time(k,t):return retime(t*60)/60
@lru_cache(None)
def track(k):
    clip=clips[k]
    indices=[5,12,3,10,1,8,58,14,35,56,54,53]
    assert [donor.glb.json['nodes'][i]['name'] for i in indices]==[
        'Bip01 '+j for j in ('L Thigh','R Thigh','L Calf','R Calf','L Foot','R Foot',
                             'Neck','Head','L UpperArm','R UpperArm','R Forearm','R Hand')]
    times=np.linspace(0,1.5,91)
    data=np.array([donor.world(donor.sample(clip,t))[indices,:3,3]@C.T for t in times])
    return CubicSpline(times,gaussian_filter1d(data,.72,axis=0,mode='nearest'))

def body(i):
    t=i/60
    w=ease(t/.48)*ease((1.5-t)/.33)
    lt,rt,lc,rc,lf,rf,neck,head,left,right,elbow,hand=track('Attack')(sample_time('Attack',t))
    # There is no separate pelvis node. Use the hip line and the two leg bends.
    root=(lt+rt)/2
    up=unit(neck-root)
    side=unit(np.cross(up,left-right))
    A=np.stack([np.cross(side,up),side,up],1)
    bend,roll,turn=Rotation.from_matrix(A).as_euler('xyz',degrees=True)
    turn*=.83*w
    twist=yaw(lt-rt)*.56*w
    slope=pitch(up)*w
    shins=(pitch(lc-lf)+pitch(rc-rf))/2
    load=ease((shins+4)/24)*w
    flex=max(0,pitch(lc-lf)-pitch(lt-lc))*w
    p=Pose()
    center=np.array([32*load-14*ease(-turn/34),18*ease(-turn/34)-99*load,
                     975-54*load-.94*flex])
    p.put(pelvis,rz(twist),center)
    for s,target in enumerate([plant(s,0,(-6,29)[s],0,152) for s in range(2)]):
        cloth(p,s,solve(p,s,target))
    knee=min(pitch(p.R[ix(b+'Thigh')][:,2]) for b in sides)
    fold=ease((-knee-6)/43)
    p.put('Gusset',rx(-12*fold),p.at(pelvis,H['Gusset'])+[0,15*fold,26*fold+abs(twist)*.66+4*load])
    p.put('Sword',rz(twist)@ry(-abs(twist)*.4+3.7*load),p.at(pelvis,H['Sword'])+[-.78,0,0])
    trunk(p,1.02*bend*w,turn)
    for bone,parent,part in [('B_Spine',pelvis,.87),('B_Spine1','B_Spine',.62),(chest,'B_Spine1',0)]:
        p.put(bone,rx(slope*part)@p.R[ix(bone)],p.at(parent,H[bone]))
    B=p.R[cx]@ry(roll*w*.32)
    p.put(chest,B)
    nod=np.clip(pitch(head-neck)-bend,-27,20)*w
    for j,parent,f in [('B_Neck',chest,.5),('B_Head','B_Neck',1)]:
        p.put(j,B@rz(-turn*.85*f)@rx(nod*f),p.at(parent,H[j]))
    # Carry the installed shield and its entire arm in the new chest frame.
    D=B@prior['R'][i,cx].T
    for j,name in enumerate(keys):
        if name=='Shield' or (name.startswith('B_L_') and name[4:].startswith(
                ('Clavicle','Plate','UpperArm','Forearm','Hand','Finger','Sleeve'))):
            p.put(name,D@prior['R'][i,j],p.X[cx]+D@(prior['X'][i,j]-prior['X'][i,cx]))
    # Translate the shoulder along the donor clavicle. The arm is solved by direction.
    top=A.T@unit(elbow-right)
    low=unit(hand-elbow)
    slide=np.clip(((right-neck)@A)[1]*1000,-60,60)
    start=H['B_R_UpperArm']+w*np.array([-22,slide*.4,9])
    return p,p.at(chest,start),top,low,w

edge=unit(ref['Axe'][np.argmin(ref['Axe'][:,0])]*[1,1,0])
axes=np.stack([edge,np.cross(edge,I[2]),I[2]],1)
gripBasis=handR[1].T@mount[1]@axes
chop=np.stack([-I[2],-I[0],-I[1]],1)
def weapon(yaw,pitch,roll):
    return rz(yaw)@rx(-pitch)@ry(roll)@chop

@lru_cache(None)
def controls():
    d=np.load(work/'s8/chop.npz')
    return CubicSpline(d['knots'],d['v'],bc_type='clamped')

def take(i):
    if i in (0,90):return stance
    p,start,_,_,w=body(i)
    b=sides[1]
    B=p.R[cx]
    ua,up,hy,hp,roll,bend,side=controls()(i)
    elbow=289*direction(ua,up)
    lift=ease((elbow[2]+246)/242)
    top=aim(H[b+'Forearm']-H[b+'UpperArm'],elbow)
    rotation=mix(I,rot(unit(elbow)*55*lift)@top,ease(min(i,90-i)/13))
    M=weapon(hy,hp,roll)
    F=M@ry(-bend)@rz(side)@I[0]
    Q=M@gripBasis.T
    p.arm(1,start+B@elbow,F,Q,shoulder=(start,B@rotation))
    # Feed the axial rotation progressively through the mail to the rigid bracer.
    u,v=b+'UpperArm',b+'Forearm'
    L=B.T@p.R[ix(v)]
    axis=unit(H[v]-H[u])
    tip_axis=L@axis
    top=aim(axis,elbow)
    twist=Rotation.from_matrix(top.T@L).as_quat()
    angle=delta(np.degrees(2*np.arctan2(twist[:3]@axis,twist[3])),0)
    if angle<0:angle+=360
    spread=ease(w/.93)
    pivot=p.X[ix(v)]
    for row,tau in zip(range(3,7),[.25,.45,.67,.87]):
        name=b+'Sleeve'+str(row)
        j1=ix(name)
        M=aim(elbow,tip_axis)@top
        D=mix(top,M,tau)@rot(axis*angle*(.20*(1-tau)+tau))
        center=pivot+B@mix(top,M,(1+tau)/2)@(H[name]-H[v])
        p.put(name,mix(p.R[j1],B@D,spread),arc(p.X[j1],center,spread))
    return p

if __name__=='__main__':
    seq=[take(i) for i in range(91)]
    np.savez(work/'s8/Attack.npz',X=[p.X for p in seq],R=[p.R for p in seq])
