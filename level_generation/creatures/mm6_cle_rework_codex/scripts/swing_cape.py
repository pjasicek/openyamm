"""Swing the running cape around its collar to clear the back legs without lengthening the fabric."""
import numpy as np
from mathutils import Quaternion
import run_gates as geo

def fit(body,out,clip_index,frames,poses,posed,parts,cloth):
    chest=body.names['Bip01 Spine2']
    centre=np.r_[0.,-.055,1.30,1.]
    chest_delta=poses[:,chest]@np.linalg.inv(body.rest[chest])
    pivots=(chest_delta@centre[:,None])[:,:3,0]
    axes=chest_delta[:,:3,0]
    levels=[]
    for mesh,surface,ids,weights in parts:
        terms=[]
        for slot in range(mesh.weights.shape[1]):
            w=mesh.weights[:,slot]*np.isin(mesh.skin_nodes[mesh.joints[:,slot]],cloth)
            terms.append((mesh.joints[:,slot],w))
        levels.append(terms)
    def rocker(t):
        result=[]
        for (mesh,surf,ids,w),terms in zip(parts,levels):
            palette=poses[t,mesh.skin_nodes]@mesh.bind
            arm=np.zeros_like(mesh.vertices)
            for joints,amount in terms:
                matrices=palette[joints]
                v=np.einsum('vij,vj->vi',matrices[:,:3,:3],mesh.vertices)+matrices[:,:3,3]-pivots[t]
                arm+=v*amount[:,None]
            result.append(arm)
        return result
    arms=[rocker(t) for t in range(len(frames))]
    def settle(t,start):
        best=(np.inf,start)
        for angle in np.r_[np.arange(start,1.13,.027),1.13]:
            rotation=np.array(Quaternion(axes[t].tolist(),angle).to_matrix())
            change=rotation-np.eye(3);worst=0.
            for base,arm,(mesh,surface,ids,w) in zip(posed[t],arms[t],parts):
                moved=base+arm@change.T
                surface.build(moved)
                worst=max(worst,geo.penetration(surface,moved[ids])[0])
            if worst<1.10:return angle
            if worst<best[0]:best=(worst,angle)
        return best[1]
    swing=np.array([settle(t,0.) for t in range(len(frames))])
    for _ in range(2):
        for t in range(1,len(frames)):swing[t]=max(swing[t],swing[t-1]-.025)
        for t in reversed(range(len(frames)-1)):swing[t]=max(swing[t],swing[t+1]-.025)
        swing=np.array([settle(t,angle) for t,angle in enumerate(swing)])
    swing[-1]=swing[0]
    rotations=np.array([np.array(Quaternion(axis.tolist(),angle).to_matrix()) for axis,angle in zip(axes,swing)])
    edited=out.json['animations'][clip_index];times=out.append_accessor(frames,'SCALAR')
    for node in cloth:
        parent=body.parents[node]
        if parent in cloth:continue
        origin=pivots+(rotations@(poses[:,node,:3,3]-pivots)[:,:,None]).squeeze(2)
        world=poses[:,node].copy()
        world[:,:3,:3]=rotations@world[:,:3,:3];world[:,:3,3]=origin
        local=np.linalg.inv(poses[:,parent])@world
        q=np.roll(geo.quaternion(local[:,:3,:3]),-1,axis=1)
        q*=np.r_[1,np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))][:,None]
        for path,kind,values in [('rotation','VEC4',q),('translation','VEC3',local[:,:3,3])]:
            target={'node':node,'path':path}
            sampler={'input':times,'output':out.append_accessor(values,kind),'interpolation':'LINEAR'}
            chan=next((x for x in edited['channels'] if x['target']==target),None)
            if chan:edited['samplers'][chan['sampler']]=sampler
            else:
                edited['channels'].append({'sampler':len(edited['samplers']),'target':target})
                edited['samplers'].append(sampler)
    return round(float(np.degrees(swing.max())),2)
