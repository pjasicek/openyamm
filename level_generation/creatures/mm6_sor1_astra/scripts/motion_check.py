"""Compare angular steps on matching world axes at a common sampling rate."""
from motion import *
from scipy.spatial.transform import Slerp
def jerk(R,t,duration):
    q=np.arange(0,duration,1/48)
    rt=Slerp(t,Rot.from_matrix(R))(q)
    step=np.degrees((rt[1:]*rt[:-1].inv()).as_rotvec())
    return np.array([np.linalg.norm(r,axis=1).max() for r in (step,np.diff(step,axis=0))])
report={}
for role,(src,n) in clips.items():
    if role=='Dead':continue
    V0,G,_=sample(role)
    actual=np.load(W/(role+'_bake.npy'))
    t=np.linspace(0,n/30,len(G))
    dt=times(role,2)
    other={}
    for b in ['Head']+[s+' '+x for s in sides for x in ('UpperArm','Forearm','Hand','Foot')]:
        donor=kn.index('L Finger0' if b=='L Hand' else b)
        ours=jerk(actual[:,index[b],:3,:3],t,t[-1])
        king_step=jerk(G[:,donor],dt,dt[-1])
        other[b]=[ours.round(1).tolist(),king_step.round(1).tolist()]
    report[role]=other
    print(role,'Astra/King max step and delta',np.max(np.array(list(other.values())),axis=0).ravel())
(out/'rotation_steps.json').write_text(json.dumps(report,indent=2))
