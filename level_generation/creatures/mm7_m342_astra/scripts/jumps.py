"""Speed of hips, chest, head, hands, blade tip per 1/60 s: finds one-frame jumps that a peak table hides."""
import sys,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R.parent/'claude_shared/floor'))
from glb_pose import Glb,Model
p=sys.argv[1]; m=Model(Glb(p)); N={n.get('name'):i for i,n in enumerate(m.nodes if hasattr(m,'nodes') else m.glb.json['nodes'])}
def f(*k): return next((N[x] for x in k if x in N),None)
J=dict(hips=f('FHP Pelvis','B_Pelvis'),chest=f('FHP Spine2','B_Spine2'),head=f('FHP Head','B_Head'),rh=f('FHP R Hand','B_R_Hand'),lh=f('FHP L Hand','B_L_Hand'),sw=f('Dagger'))
for c in sys.argv[2:]:
    T=float(np.max(m.clip_times(c))); ts=np.arange(0,T+1e-6,1/60); P={k:[] for k in J}; P['tip']=[]
    for t in ts:
        W=m.world(m.sample(c,float(t))); 
        for k,i in J.items(): P[k].append(np.asarray(W[i])[:3,3])
        P['tip'].append((np.asarray(W[J['sw']])@np.array([.086566,.080024,-.298584,1]))[:3])
    P={k:np.array(v) for k,v in P.items()}; print('\n',c,'%.2f'%T,'s; t | m/s:',' '.join(P),'| hips y, chest lean, tip height, hand height')
    for a in range(0,len(ts)-1):
        v=[np.linalg.norm(P[k][a+1]-P[k][a])*60 for k in P]; d=P['chest'][a]-P['hips'][a]
        print('%.3f '%ts[a],' '.join('%5.1f'%x for x in v),'| %.2f %4.0f %.2f %.2f'%(P['hips'][a][1],np.degrees(np.arctan2(np.hypot(d[0],d[2]),d[1])),P['tip'][a][1],P['rh'][a][1]))
