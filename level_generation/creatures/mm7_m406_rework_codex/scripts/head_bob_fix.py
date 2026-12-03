"""Smooth the floor-following pelvis at the gait's double-step frequency, preserving both foot transforms."""
import argparse
import copy
import sys
from pathlib import Path
from common import Glb, Model, SHARED, np, names, unit, swing, Rotation

sys.path.insert(0,str(SHARED/'postprocess'))
import bob_fix

def plant_legs(g, gait, times, poses, chains, offsets, foot_lifts):
    """Use a forward knee pole through toe-off where the original straight knee changes bend plane."""
    fixed = copy.deepcopy(g)
    m = Model(fixed)
    bob_fix.floor_fix.shift_roots(m, gait, list(times), list(offsets))
    up = np.array([0.,1.,0.])
    for leg,(thigh,calf,foot) in enumerate(chains):
        rotations = {j: [] for j in (thigh,calf,foot)}
        for w,dy,lift in zip(poses,offsets,foot_lifts[:,leg]):
            hip,knee,ankle = (w[j,:3,3] for j in (thigh,calf,foot))
            length_a,length_b = np.linalg.norm(knee-hip),np.linalg.norm(ankle-knee)
            moved = hip+up*dy
            planted = ankle+up*lift
            axis = unit(planted-moved)
            dist = np.linalg.norm(planted-moved)
            along = (length_a**2 - length_b**2 + dist**2)/(2*dist)
            old_axis = unit(ankle-hip)
            old_bend = knee-hip-np.dot(knee-hip,old_axis)*old_axis
            left,right = [w[c[0],:3,3] for c in chains]
            forward = unit(np.cross(left-right,up))
            if forward[2] < 0: forward = -forward
            # At full extension a submillimetre bend flips side. Use the anatomical front there.
            strength = np.clip(np.dot(old_bend,forward)/.07,0,1)
            pole = (1-strength)*forward+strength*unit(old_bend)
            bend = unit(pole-np.dot(pole,axis)*axis)
            target = moved+along*axis+np.sqrt(max(0,length_a**2-along**2))*bend
            thigh_w = swing(knee-hip,target-moved) @ w[thigh,:3,:3]
            calf_w = swing(ankle-knee,planted-target) @ w[calf,:3,:3]
            for j,mat in [(thigh,w[m.parent[thigh],:3,:3].T@thigh_w),
                          (calf,thigh_w.T@calf_w),(foot,calf_w.T@w[foot,:3,:3])]:
                rotations[j].append(mat)
        for j,mats in rotations.items():
            qs=Rotation.from_matrix(np.array(mats)).as_quat()
            for i in range(1,len(qs)):
                if qs[i]@qs[i-1]<0: qs[i]*=-1
            bob_fix.set_rotation(m,gait,j,times,qs)
    return fixed


def fix(g, gait, travel):
    model = Model(g)
    ns = names(g)
    duration = max(model.clip_times(gait))
    # Keep every authored key; four subdivisions also retain ankles midway through sharp landings.
    times = np.asarray(model.clip_times(gait))
    times = np.r_[np.concatenate([np.linspace(a,b,9)[:-1] for a,b in zip(times,times[1:])]),duration]
    poses = np.array([model.world(model.sample(gait,t)) for t in times])
    pelvis = poses[:,ns['Bip01 Pelvis'],1,3]
    phase = 4*np.pi*times/duration
    periodic = np.stack((np.cos(phase),np.sin(phase)),axis=1)
    peak = np.linalg.lstsq(periodic[:-1],pelvis[:-1]-pelvis[:-1].mean(),rcond=None)[0]
    wave = periodic @ (peak / np.linalg.norm(peak))
    target = pelvis[:-1].mean() + .5*travel*wave
    # Lower both peaks together if a straight leg would otherwise have to stretch.
    chains = bob_fix.legs(model)
    for thigh,calf,foot in chains:
        hip,knee,ankle = (poses[:,i,:3,3] for i in (thigh,calf,foot))
        length = np.linalg.norm(hip-knee,axis=1) + np.linalg.norm(knee-ankle,axis=1)
        span = hip-ankle
        upper = np.sqrt(np.maximum(0,(.9999*length)**2-np.sum(span[:,[0,2]]**2,axis=1)))-span[:,1]
        target -= max(0,np.max(target-pelvis-upper+.007))
    # The shoe does not follow the ankle rigidly. Up to 45% of a heel vertex follows the calf.
    # Solve per-foot sole height on the actual skin and keep the ankle on the original fore/aft path.
    rest = model.primitives[0]['positions']
    soles = [(rest[:,1]<.24)&(s*rest[:,0]>0) for s in (1,-1)]
    if not ' L ' in model.glb.json['nodes'][chains[0][-1]]['name']: soles.reverse()
    def sole_heights(m,worlds):
        return np.array([[points[mask,1].min() for mask in soles]
                         for w in worlds for points,_ in [m.skinned_positions(w)[0]]])
    goal=sole_heights(model,poses)
    # The first floor pass grounded authored keys only. The interpolated sprint toe drops 34 mm between them.
    goal=np.maximum(goal,0)
    if gait=='Walking':
        goal-=goal.min(axis=1,keepdims=True)
    foot_lifts=goal-sole_heights(model,poses)
    for iteration in range(7):
        fixed = plant_legs(g,gait,times,poses,chains,target-pelvis,foot_lifts)
        m = Model(fixed)
        observed = sole_heights(m,(m.world(m.sample(gait,t)) for t in times))
        error = goal-observed
        if np.max(abs(error))<.00015: break
        foot_lifts+=error
    assert np.max(abs(error)) < .0008, (gait,np.max(abs(error)))
    test = Model(fixed)
    drift = max(np.linalg.norm(test.world(test.sample(gait,t))[ft,:3,3]-w[ft,:3,3])
                for ft in [ch[-1] for ch in chains] for t,w in zip(times,poses))
    assert drift < .08, (gait,drift)
    print(gait, 'pelvis range before/after',np.ptp(pelvis),np.ptp(target),'key ankle drift',drift)
    return fixed

def fix_gaits(g):
    for gait, travel in [('Walking', .059), ('Jog', .065), ('Running', .074), ('Sprint', .088)]:
        g = fix(g, gait, travel)
    bob_fix.prune_samplers(g)
    return g


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    assert args.source.resolve() != args.out.resolve()
    fix_gaits(Glb(args.source)).write(args.out)
