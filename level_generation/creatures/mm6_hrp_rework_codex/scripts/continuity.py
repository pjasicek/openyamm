from pathlib import Path
import numpy as np,sys,json
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
sys.path.append(str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
m=Model(Glb(P/'export/mm6_hrp.glb'));g=m.glb.json;names=[n['name'] for n in g['nodes']];out={}
def step(q):
    rot=R.from_matrix(q.reshape(-1,3,3)).as_quat().reshape(q.shape[:2]+(4,))
    return np.degrees(2*np.arccos(np.clip(abs((rot[1:]*rot[:-1]).sum(2)),0,1)))
jn=np.array([names[j] for j in m.joints]);marks=['LWing0','LWing1','LWing2','LToe1','RToe1','Hips','Socket_Palm_Right','Socket_Palm_Left']
for role in m.clips:
    end=max(m.clip_times(role));ts=np.linspace(0,end,round(end*96)+1)
    w=np.array([m.world(m.sample(role,t)) for t in ts]);p=w[:,:,:3,3][:,[names.index(n) for n in marks]]
    qstep=step(w[:,m.joints,:3,:3]);i,j=np.unravel_index(qstep.argmax(),qstep.shape)
    info=dict(max_joint_step_deg=float(qstep[i,j]),joint=jn[j],time=float(ts[i]),fps=96)
    info['step_deg_around_peak']=[round(float(v),3) for v in qstep[max(i-3,0):i+4,j]]
    if len(ts)>3:
        rotations=R.from_matrix(w[:,m.joints,:3,:3].reshape(-1,3,3)).as_quat().reshape(len(ts),len(m.joints),4)
        qa=R.from_quat(rotations[:-1].reshape(-1,4));qb=R.from_quat(rotations[1:].reshape(-1,4))
        rv=np.degrees((qa.inv()*qb).as_rotvec()).reshape(len(ts)-1,len(m.joints),3)
        lengths=np.linalg.norm(rv,axis=2)
        cosine=(rv[:-1]*rv[1:]).sum(2)/np.maximum(lengths[:-1]*lengths[1:],1.e-10)
        info['frame_reversals_over_5deg_and_135deg']=int(((cosine<-.7071)&(lengths[:-1]>5)&(lengths[1:]>5)).sum())
    if role in ('Standing','Walking','Running','Fidget'):
        a,b=p[1]-p[0],p[-1]-p[-2]
        info['loop_position_delta_m']=float(np.linalg.norm(p[-1]-p[0],axis=1).max())
        info['loop_velocity_jump_m_s']=float(np.linalg.norm(a-b,axis=1).max()*96)
    if role=='Cast':
        i=np.abs(ts-1.09).argmin();info['open_hand']={}
        for s in 'LR':
            indices=[names.index(s+'Finger'+str(j)+'b') for j in range(5)]
            v=w[:,:,:3,3][:,indices];spread=np.linalg.norm(v[:,1]-v[:,4],axis=1)
            info['open_hand'][s]=dict(index_to_pinky_at_entry_mm=float(1000*spread[0]),index_to_pinky_at_release_mm=float(1000*spread[i]))
    if role in ('Standing','Dead'):
        xx=m.skinned_positions(w[0]);points=np.concatenate([x for x,t in xx])
        info['visible_height_world_units']=float(np.ptp(points[:,1])*100)
        if role=='Dead':
            owners=np.concatenate([jn[a['joints'][np.arange(len(a['joints'])),a['weights'].argmax(1)]] for a in m.primitives])
            info['support_height_mm']={p:round(float(1000*points[np.char.startswith(owners,p),1].min()),2) for p in ['LWing','RWing','LToe','RToe','Head']}
    out[role]=info
(P/'review/motion/continuity.json').write_text(json.dumps(out,indent=2))
