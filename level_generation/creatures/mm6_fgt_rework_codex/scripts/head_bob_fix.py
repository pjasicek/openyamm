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
            planted = ankle+lift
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
    times = np.unique(np.r_[times,np.linspace(0,duration,193)].astype('float32')).astype(float)
    poses = np.array([model.world(model.sample(gait,t)) for t in times])
    pelvis = poses[:,ns['Bip01 Pelvis'],1,3]
    phase = 4*np.pi*times/duration
    periodic = np.stack((np.cos(phase),np.sin(phase)),axis=1)
    peak = np.linalg.lstsq(periodic[:-1],pelvis[:-1]-pelvis[:-1].mean(),rcond=None)[0]
    wave = periodic @ (peak / np.linalg.norm(peak))
    target = pelvis[:-1].mean() + .5*travel*wave
    chains = bob_fix.legs(model)
    rest = model.primitives[0]['positions']
    sides=[1 if ' L ' in model.glb.json['nodes'][foot]['name'] else -1 for _,_,foot in chains]
    soles=[(rest[:,1]<.24)&(s*rest[:,0]>0) for s in sides]
    def clouds(m, worlds):
        vertices=[m.skinned_positions(w)[0][0] for w in worlds]
        return [np.stack([v[mask] for v in vertices]) for mask in soles]
    if gait=='Walking':
        # Heel strike and toe-off allow a full bound stride without pulling the fighter down into a crouch.
        from scipy.interpolate import PchipInterpolator
        roll=PchipInterpolator([-.5,-.35,-.255,-.12,.06,.18,.255,.32,.5],[0,-4,-20,-9,0,24,39,10,0])
        for leg,(_,_,foot) in enumerate(chains):
            signed_phase=(times/duration-(.972 if sides[leg]==1 else .472)+.5)%1-.5
            ids=[foot,*model.glb.json['nodes'][foot].get('children',[])]
            for w,angle in zip(poses,roll(signed_phase)):
                turn=Rotation.from_euler('x',angle,degrees=True).as_matrix();pivot=w[foot,:3,3].copy()
                for j in ids:
                    w[j,:3,3]=pivot+turn@(w[j,:3,3]-pivot);w[j,:3,:3]=turn@w[j,:3,:3]
    original=clouds(model,poses)
    phase=times/duration
    # Ground velocity is constant while any material point bears weight. Account for boot roll
    # by integrating the displacement of the same low vertices on each pair of adjacent samples.
    strides={'Walking':1.602,'Running':3.057208760057976,'Sprint':3.7784}
    windows={'Walking':[(.972,.252),(.472,.252)],'Running':[(.047,.096),(.534,.11)],'Sprint':[(.891,.105),(.407,.091)]}
    goals=[]
    for side,points in zip(sides,original):
        center,half=windows[gait][0 if side==1 else 1]
        u=(phase-center+.5)%1-.5
        order=np.argsort(u); order=order[np.r_[True,np.diff(u[order])>1.e-7]]
        x=u[order];pts=points[order];floor=pts[:,:,1].min(1)
        support=np.abs(x)<=half+.005; sel=np.where(support)[0]
        t=x[sel];a=pts[sel[:-1]];b=pts[sel[1:]]
        mid=(a[:,:,1]+b[:,:,1])*.5
        weights=np.exp(-(mid-mid.min(1,keepdims=True))/.0012);weights/=weights.sum(1,keepdims=True)
        measured=np.einsum('nv,nvk->nk',weights,b-a)[:,[0,2]]
        wanted=np.column_stack([np.zeros(len(t)-1),-strides[gait]*np.diff(t)])
        correction=np.vstack([np.zeros(2),np.cumsum(wanted-measured,axis=0)])
        correction-=np.trapezoid(correction,t,axis=0)/(t[-1]-t[0])
        wrap=np.where(u<t[0],u+1,u)
        outside=wrap>t[-1]
        horizontal=np.column_stack([np.interp(u,t,col) for col in correction.T])
        # Return the leg gently to its original swing path, with continuous velocity at toe-off and heel-strike.
        from scipy.interpolate import CubicHermiteSpline
        dt=min(.075,(1+t[0]-t[-1])*.30)
        vel0=(correction[1]-correction[0])/(t[1]-t[0])
        vel1=(correction[-1]-correction[-2])/(t[-1]-t[-2])
        spline=CubicHermiteSpline([t[-1],t[-1]+dt,1+t[0]-dt,1+t[0]],
                                  [correction[-1],[0.,0.],[0.,0.],correction[0]],
                                  [vel1,[0.,0.],[0.,0.],vel0])
        horizontal[outside]=spline(wrap[outside])
        if gait=='Walking':
            # Centre the toe and heel reaches about the hip instead of preserving the old sliding plant's offset.
            leg=sides.index(side);hip,_,ankle=chains[leg]
            span=poses[:,ankle,2,3]-poses[:,hip,2,3]+horizontal[:,1]
            bias=.5*(span.min()+span.max())
            horizontal[:,1]-=bias
        floor=points[:,:,1].min(1)
        swing=np.clip((np.abs(u)-half)/.08,0,1)
        swing=swing*swing*(3-2*swing)
        floor_goal=np.maximum(floor,.025)*swing if gait=='Walking' else np.maximum(floor,0)*swing
        # Both endpoints describe exactly the same support point.
        goals.append((horizontal,floor_goal))
    shifts=np.stack([np.column_stack((h[:,0],y-p[:,:,1].min(1),h[:,1])) for (h,y),p in zip(goals,original)],axis=1)
    for leg,(thigh,calf,foot) in enumerate(chains):
        hip,knee,ankle=(poses[:,i,:3,3] for i in (thigh,calf,foot))
        length=np.linalg.norm(hip-knee,axis=1)+np.linalg.norm(knee-ankle,axis=1)
        span=hip-(ankle+shifts[:,leg])
        upper=np.sqrt(np.maximum(0,(.9999*length)**2-np.sum(span[:,[0,2]]**2,axis=1)))-span[:,1]
        target-=max(0,np.max(target-pelvis-upper+.007))
    for iteration in range(10):
        fixed=plant_legs(g,gait,times,poses,chains,target-pelvis,shifts)
        rebuilt=Model(fixed)
        observed=clouds(rebuilt,(rebuilt.world(rebuilt.sample(gait,t)) for t in times))
        errors=[]
        for (h,y),want,got in zip(goals,original,observed):
            low=got[:,:,1];weights=np.exp(-(low-low.min(1,keepdims=True))/.0012);weights/=weights.sum(1,keepdims=True)
            horizontal=h-np.einsum('nv,nvk->nk',weights,got-want)[:,[0,2]]
            errors.append(np.column_stack([horizontal[:,0],y-low.min(1),horizontal[:,1]]))
        error=np.stack(errors,axis=1)
        if np.max(abs(error))<.00015:break
        shifts+=error
    print(gait,'pelvis before/after, average lowering, worst boot target error mm',
          np.ptp(pelvis),np.ptp(target),np.mean(pelvis-target),1000*np.max(abs(error)),flush=True)
    assert np.max(abs(error))<.0015,(gait,np.max(abs(error)))
    return fixed

def fix_gaits(g):
    for gait, travel in [('Walking', .027), ('Running', .061), ('Sprint', .062)]:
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
