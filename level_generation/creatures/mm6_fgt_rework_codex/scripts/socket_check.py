"""Measure the unchanged grip in hand bind space, the free mace in world space, and the final right-hand strike."""
from common import *
import json
a=Model(Glb(BODY));b=Model(Glb(EXPORT));old=names(a.glb);new=names(b.glb)
A=a.world({})[old['B_R_Hand']];B=b.world({})[new['Bip01 R Hand']]
prop=Model(Glb(MACE)).primitives[0]['positions'];j=old['Mace'];assert j==new['Mace']
out={}
for c in a.clips:
    duration=max(b.clip_times(c));baseline=max(a.clip_times(c));held=[];free=[];angles=[];floor=[]
    for phase in np.unique(np.r_[np.linspace(0,1,145),np.asarray(b.clip_times(c))/duration]):
        wa=a.world(a.sample(c,phase*baseline));wb=b.world(b.sample(c,phase*duration))
        # The hand's skin transform, expressed on the same MM6 bind geometry, cancels any new forearm motion.
        if c=='Dead' or c=='Death' and phase>=8/46:
            delta=np.linalg.solve(wa[j],wb[j]);free.append(1000*np.linalg.norm(delta[:3,3]));angles.append(np.degrees(Rotation.from_matrix(delta[:3,:3]).magnitude()))
        else:
            dA=A@np.linalg.solve(wa[old['B_R_Hand']],wa[j]);dB=B@np.linalg.solve(wb[new['Bip01 R Hand']],wb[j]);delta=np.linalg.solve(dA,dB)
            held.append([1000*np.linalg.norm(delta[:3,3]),np.degrees(Rotation.from_matrix(delta[:3,:3]).magnitude())])
        floor.append(np.min((prop@wb[j,:3,:3].T+wb[j,:3,3])[:,1]))
    out[c]={'held_transform_max_mm_deg':np.max(held,axis=0).tolist() if held else None,'released_world_max_mm':max(free,default=0),'released_world_max_deg':max(angles,default=0),'mace_floor_mm':1000*min(floor)}
    if c=='Attack':
        times=np.arange(0,duration,1/480); socket=np.array([b.world(b.sample(c,t))[j] for t in times])
        head=(socket@np.array([0,.385,0,1]))[:,:3];v=np.gradient(head,times,axis=0)
        use=(times>.73)&(times<.97);k=np.where(use)[0][np.argmax(-v[use,0])]
        at=np.argmin(abs(times-.853));out[c].update(contact_s=.853,fastest_outward_s=times[k],max_outward_m_s=-v[k,0],at_contact_xyz=head[at].tolist(),at_contact_velocity=v[at].tolist(),sweep_xyz=head[use].round(5).tolist())
    print(c,{k:v for k,v in out[c].items() if k!='sweep_xyz'})
(ROOT/'review/gates/socket.json').write_text(json.dumps(out,indent=2))
