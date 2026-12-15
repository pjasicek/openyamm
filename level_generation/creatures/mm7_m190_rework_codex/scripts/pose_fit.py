"""Fit MM9 foot paths to the shorter shins and distribute wrist twist above the leather cuffs."""
from common import normalize
from scipy.spatial.transform import Rotation as R
import numpy as np

def turn(a,b):
    a=normalize(a);b=normalize(b);axis=np.cross(a,b)
    return R.from_rotvec(normalize(axis)*np.arctan2(np.linalg.norm(axis),np.dot(a,b))).as_matrix()

def toward(a,b,fraction):
    return a@R.from_rotvec(R.from_matrix(a.T@b).as_rotvec()*fraction).as_matrix()

def feet(model):
    p=model.primitives[0];names=[model.glb.json['nodes'][i]['name'] for i in model.joints]
    dominants=np.array(names)[p['joints'][np.arange(len(p['joints'])),p['weights'].argmax(1)]]
    return [np.array([side in name.replace('_',' ') and any(k in name for k in ('Foot','Toe','Calf')) for name in dominants])
            for side in (' R ',' L ')]

def wrists(target,rest,oi,side):
    pr='B_'+side+'_';f,h=oi[pr+'Forearm'],oi[pr+'Hand']
    parent=target[f,:3,:3];wrist=target[h,:3,:3]
    expected=parent@rest[f,:3,:3].T@rest[h,:3,:3]
    axis=normalize(parent@rest[f,:3,:3].T@(rest[h,:3,3]-rest[f,:3,3]))
    q=R.from_matrix(wrist@expected.T).as_quat()
    angle=2*np.arctan2(q[:3]@axis,q[3]);angle=(angle+np.pi)%(2*np.pi)-np.pi
    twist=.72*np.clip(angle,-2.05,2.05)
    target[f,:3,:3]=R.from_rotvec(axis*twist).as_matrix()@parent
    expected=target[f,:3,:3]@rest[f,:3,:3].T@rest[h,:3,:3]
    residual=R.from_matrix(expected.T@wrist).as_rotvec();size=np.linalg.norm(residual)
    cap=np.deg2rad(54);limit=cap+np.deg2rad(4)*np.tanh(max(size-cap,0)/np.deg2rad(4))
    corrected=expected@R.from_rotvec(residual*min(1,limit/max(size,1e-8))).as_matrix()
    delta=corrected@wrist.T
    for name,i in oi.items():
        if name==pr+'Hand' or name.startswith(pr+'Finger'):target[i,:3,:3]=delta@target[i,:3,:3]

def ground(local,rig,donor,sw,oi,di,masks,src_masks,role,phase):
    gait=role in ('Walking','Walk2','Running','Sprint')
    if gait:
        for s in 'RL':
            # Heel strike follows the donor ankle's forward extreme. Keep a steel sole level through stance.
            u=(phase-(.26 if s=='R' else .76))%1
            release=np.clip((u-.39)/.14,0,1)*np.clip((.99-u)/.14,0,1)
            w=rig.world(local);i=oi['B_'+s+'_Foot'];tip=oi['B_'+s+'_Toe0']
            bind=rig.world({});de=w[i,:3,:3]@bind[i,:3,:3].T
            yaw=np.arctan2(de[0,2],de[2,2])
            if role=='Walk2':yaw*=.25+.75*release
            level=R.from_euler('y',yaw).as_matrix()@bind[i,:3,:3]
            rot=toward(level,w[i,:3,:3],.1+.63*release)
            local[i][1]=R.from_matrix(w[rig.parent[i],:3,:3].T@rot).as_quat()
            local[tip][1]=rig.rest[tip][1]
    w=rig.world(local)
    if role=='Death':
        # During the fall the ankles follow the animation and the pelvis turns face down.
        goals=[w[oi['B_'+s+'_Foot'],:3,3] for s in 'RL']
        up=w[oi['B_Spine'],:3,3]-w[oi['B_Pelvis'],:3,3]
        solve_knees(local,rig,oi,w,goals,up)
        return
    pv=rig.skinned_positions(w)[0][0]
    sv=donor.skinned_positions(sw)[0][0]; hip=oi['B_Pelvis']
    lows=np.array([pv[mask,1].min() for mask in masks])
    src_lows=np.array([sv[mask,1].min() for mask in src_masks])
    free=np.maximum(src_lows-src_lows.min(),0)
    if not gait:
        if role=='Standing':free[:]=0
        else:free=np.maximum(free-.026,0)
    goals=[]
    for k,s in enumerate('RL'):
        pr='B_'+s+'_';a,b,e=[oi[pr+x] for x in ('Thigh','Calf','Foot')]
        goal=w[e,:3,3].copy()
        goal[1]+=free[k]-(lows[k]-lows.min())
        if gait:
            ref=sw[di['Bip01 '+s+' Foot'],:3,3]-sw[di['Bip01 Spine'],:3,3]
            u=(phase-(.26 if s=='R' else .76))%1
            # Keep the donor's step phase and excursion; seat the sole on its backward sweep.
            swing=max(0,np.sin(2*np.pi*(u-.5)))**1.25
            clearance={'Walking':.065,'Walk2':.073,'Running':.129,'Sprint':.155}[role]
            goal[1]+=clearance*swing-free[k]
            gain={'Walking':1.26,'Walk2':1.62,'Running':1.42,'Sprint':1.64}[role]
            along=ref[2]
            if role=='Walk2':
                # Preserve the measured donor extrema and phase while the planted boot sweeps at a steady speed.
                smooth_line=-.052+.148*np.arcsin(.985*np.cos(2*np.pi*(u-.022)))/np.arcsin(.985)
                along=.18*along+.82*smooth_line
            goal[2]=w[hip,2,3]+gain*along+.025
            if role in ('Running','Sprint'):
                # The donor's longer trailing step cannot reach from a proportionate MM7 hip height.
                # Preserve the central stance sweep and ease into the far ends of the shorter leg's reach.
                step=goal[2]-w[a,2,3]
                if abs(step)>.19:
                    goal[2]=w[a,2,3]+np.sign(step)*(.19+.115*np.tanh((abs(step)-.19)/.115))
        goals.append(goal)
    # Lower the pelvis only enough for both fixed-length limbs to reach the intended soles.
    lower=0
    for s,goal in zip('RL',goals):
        pr='B_'+s+'_';a,b,e=[oi[pr+x] for x in ('Thigh','Calf','Foot')]
        p,k,f=w[[a,b,e],:3,3];length=np.linalg.norm(k-p)+np.linalg.norm(f-k)-.009
        offset=goal-p;yr=np.sqrt(max(.0001,length**2-offset[0]**2-offset[2]**2))
        lower=max(lower,-offset[1]-yr)
    local[hip][0][1]-=lower
    solve_knees(local,rig,oi,rig.world(local),goals,[0.,1.,0.])

def solve_knees(local,rig,oi,w,goals,up):
    # Retargeting can reverse the donor bend even at rest. Aim both knees along the hips' heading.
    across=w[oi['B_L_Thigh'],:3,3]-w[oi['B_R_Thigh'],:3,3]
    forward=normalize(np.cross(across,up))
    for s,goal in zip('RL',goals):
        pr='B_'+s+'_';a,b,e=[oi[pr+x] for x in ('Thigh','Calf','Foot')]
        p,k,f=w[[a,b,e],:3,3]
        upper=np.linalg.norm(k-p);shin=np.linalg.norm(f-k)
        axis=normalize(goal-p);distance=min(np.linalg.norm(goal-p),upper+shin-.0001)
        knee_line=normalize(forward-axis*np.dot(forward,axis))
        x=(upper**2-shin**2+distance**2)/(2*distance)
        knee=p+axis*x+knee_line*np.sqrt(max(0,upper**2-x*x))
        ar=turn(k-p,knee-p)@w[a,:3,:3];br=turn(f-k,goal-knee)@w[b,:3,:3]
        local[a][1]=R.from_matrix(w[rig.parent[a],:3,:3].T@ar).as_quat()
        local[b][1]=R.from_matrix(ar.T@br).as_quat()
        local[e][1]=R.from_matrix(br.T@w[e,:3,:3]).as_quat()

def smooth_running_cycle(rig,poses,indices):
    """Fit the in-place run to the short MM7 legs with a continuous pelvis and planted steel soles."""
    from copy import deepcopy
    poses=poses[:-1]
    worlds=np.array([rig.world(p) for p in poses])
    hip=indices['B_Pelvis']
    chain=[[indices['B_'+side+'_'+part] for part in ('Thigh','Calf','Foot')] for side in 'RL']
    stance=rig.primitives[0]['positions']
    masks=[(stance[:,1]<.24)&(stance[:,0]*s>0) for s in (-1,1)]
    def sole(w):
        xyz=rig.skinned_positions(w)[0][0]
        return np.array([xyz[mask,1].min() for mask in masks])
    def periodic(data,keep):
        spectrum=np.fft.rfft(data,axis=0)
        spectrum[keep+1:]=0
        return np.fft.irfft(spectrum,n=len(data),axis=0)
    # A two-step hip cycle follows the donor timing, without following a straight-leg reach cusp.
    pelvis=worlds[:,hip,1,3]
    height=periodic(pelvis,2)
    feet=np.stack([worlds[:,c[2],:3,3] for c in chain],axis=1)
    target=feet.copy()
    target[:,:,[0,2]]=periodic(feet[:,:,[0,2]],8)
    for i,c in enumerate(chain):
        a,b,e=(worlds[:,j,:3,3] for j in c)
        length=np.linalg.norm(b-a,axis=1)+np.linalg.norm(e-b,axis=1)
        xz=target[:,i,[0,2]]-a[:,[0,2]]
        dy=np.sqrt(np.maximum(.001,(length-.009)**2-(xz*xz).sum(1)))
        height-=max(0.,np.max(height-pelvis+(a[:,1]-target[:,i,1])-dy))
    desired=np.array([sole(w) for w in worlds])
    desired=np.maximum(0,periodic(desired,5))
    desired-=desired.min(axis=1,keepdims=True)
    results=[]
    for n,(w,pose) in enumerate(zip(worlds,poses)):
        p=deepcopy(pose)
        lift=height[n]-pelvis[n]
        p[hip][0]+=np.linalg.solve(w[rig.parent[hip],:3,:3],[0,lift,0])
        forward=normalize(np.cross(w[indices['B_L_Thigh'],:3,3]-w[indices['B_R_Thigh'],:3,3],[0.,1.,0.]))
        soles=desired[n]-sole(w)
        for iteration in range(7):
            for leg,(th,ca,ft) in enumerate(chain):
                a,k,e=w[[th,ca,ft],:3,3]
                moved=a+[0,lift,0]
                tip=target[n,leg]+[0,soles[leg],0]
                length_a,length_b=np.linalg.norm(k-a),np.linalg.norm(e-k)
                distance=np.linalg.norm(tip-moved);direction=normalize(tip-moved)
                along=(length_a**2-length_b**2+distance**2)/(2*distance)
                pole=normalize(forward-direction*np.dot(forward,direction))
                new_k=moved+direction*along+pole*np.sqrt(max(0,length_a**2-along**2))
                upper=turn(k-a,new_k-moved)@w[th,:3,:3]
                shin=turn(e-k,tip-new_k)@w[ca,:3,:3]
                for j,mat in ((th,w[rig.parent[th],:3,:3].T@upper),(ca,upper.T@shin),(ft,shin.T@w[ft,:3,:3])):
                    p[j][1]=R.from_matrix(mat).as_quat()
            error=desired[n]-sole(rig.world(p))
            if np.max(np.abs(error))<.00015:break
            soles+=error
        results.append(p)
    return results+[results[0]]
