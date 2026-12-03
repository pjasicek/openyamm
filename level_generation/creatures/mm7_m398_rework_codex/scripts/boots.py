"""Fit the donor's step to the rigid MM7 boots with two-bone IK in glTF coordinates."""
import numpy as np
from scipy.spatial.transform import Rotation


def direction(a):
    return a / np.linalg.norm(a)


def swing(a,b):
    return Rotation.align_vectors([direction(b)],[direction(a)])[0].as_matrix()


def boot_data(rig):
    rest = rig.world({})
    idx = {n['name']:i for i,n in enumerate(rig.glb.json['nodes'])}
    mesh = rig.primitives[0]
    vertices = mesh['positions']
    result = {}
    for side in 'LR':
        thigh,calf,foot,toe = [idx['Bip01 '+side+' '+part] for part in ('Thigh','Calf','Foot','Toe0')]
        foot_joints = [rig.joints.index(i) for i in [foot,toe]]
        weight = (mesh['weights']*np.isin(mesh['joints'],foot_joints)).sum(axis=1)
        boot = vertices[weight>.3]
        sole = np.unique(boot[boot[:,1]<boot[:,1].min()+.005],axis=0)
        along = sole[:,2]
        forward = sole[along>=np.quantile(along,.7)].mean(0)-sole[along<=np.quantile(along,.3)].mean(0)
        yaw = -np.arctan2(forward[0],forward[2])
        level = Rotation.from_rotvec([0,yaw,0]).as_matrix() @ rest[foot,:3,:3]
        result[side] = (thigh,calf,foot,toe,level,rest[foot,1,3]-boot[:,1].min())
    return result


def fit_step(rig, pose, k, w, boots, role):
    nodes = rig.glb.json['nodes']
    hip = next(i for i in rig.joints if nodes[i]['name']=='Bip01 Pelvis')
    if role in ('Jog','Running','Sprint'):
        # Keep the donor's full heel strike and toe-off; its model had outward-turned boots.
        for _,(u,l,f,toe,level,ground) in boots.items():
            forward = w[f,:3,:3] @ level.T @ [0.,0.,1.]
            pitch = np.arctan2(-forward[1],np.linalg.norm(forward[[0,2]]))
            rf = Rotation.from_rotvec([pitch,0.,0.]).as_matrix() @ level
            pose[nodes[f]['name']][1][k] = Rotation.from_matrix(w[l,:3,:3].T @ rf).as_quat()
            pose[nodes[toe]['name']][1][k] = rig.rest[toe][1]
        return
    targets = {}
    ankle_heights = {s:w[f,1,3]-ground for s,(_,_,f,_,_,ground) in boots.items()}
    pelvis_shift = np.inf
    for side,(u,l,f,toe,level,ground) in boots.items():
        sh,knee,ankle = w[[u,l,f],:3,3]
        a,b = np.linalg.norm(knee-sh),np.linalg.norm(ankle-knee)
        clearance = max(0,ankle_heights[side]-min(ankle_heights.values()))
        if role=='Standing':
            lift = 0.
        elif role=='Walking':
            lift = .106*np.tanh(clearance/.145)
        else:
            lift = .18*np.tanh(clearance/.21)
        target = ankle.copy()
        target[1] = ground+lift
        if role=='Walking':
            target[2] += .15*(ankle[2]-sh[2])
        targets[side] = target
        horizontal = np.linalg.norm((target-sh)[[0,2]])
        # Move the common pelvis only as far as the two planted legs can reach.
        reachable_y = np.sqrt(max(.01,(.985*(a+b))**2-horizontal**2))
        pelvis_shift = min(pelvis_shift,target[1]+reachable_y-sh[1])
    pose[nodes[hip]['name']][0][k,1] += pelvis_shift
    for side,(u,l,f,toe,level,ground) in boots.items():
        sh,knee,ankle = w[[u,l,f],:3,3].copy()
        sh[1] += pelvis_shift; knee[1] += pelvis_shift; ankle[1] += pelvis_shift
        a,b = np.linalg.norm(knee-sh),np.linalg.norm(ankle-knee)
        ray = direction(targets[side]-sh)
        d = np.clip(np.linalg.norm(targets[side]-sh),abs(a-b)+1e-5,a+b-1e-5)
        pole = knee-sh-ray*((knee-sh)@ray)
        along = (a*a+d*d-b*b)/(2*d)
        solved = sh+ray*along+direction(pole)*np.sqrt(max(0,a*a-along*along))
        upper = swing(knee-sh,solved-sh)
        lower = swing(upper@(ankle-knee),sh+ray*d-solved) @ upper
        ru,rl = upper@w[u,:3,:3],lower@w[l,:3,:3]
        # Pitch the raised toe a little, then settle the sole flat for the planted phase.
        pitch = -.15*(targets[side][1]-ground)/.18
        rf = Rotation.from_rotvec([pitch,0,0]).as_matrix() @ level
        for i,parent_rot,desired in [(u,w[rig.parent[u],:3,:3],ru),(l,ru,rl),(f,rl,rf)]:
            pose[nodes[i]['name']][1][k] = Rotation.from_matrix(parent_rot.T@desired).as_quat()
        pose[nodes[toe]['name']][1][k] = rig.rest[toe][1]
