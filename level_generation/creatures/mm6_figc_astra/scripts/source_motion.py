"""Only skeleton targets are sampled from the installed actor."""
from pathlib import Path
import numpy as np
import sys,json
work=Path(__file__).resolve().parents[1]/'work'
sys.path.insert(0,str(work.parents[1]/'claude_shared/floor'))
from glb_pose import Model,Glb
C=np.array([[1,0,0],[0,0,-1],[0,1,0]])
if __name__=='__main__':
    old=Model(Glb(work/'before_install/mm6_figc.glb'))
    roles=json.loads((work/'inputs.json').read_text())['clips_s']
    nodes=old.glb.json['nodes']
    data={'names':[nodes[i]['name'] for i in old.joints]}
    for role,d in roles.items():
        t=np.linspace(0,d,round(60*d)+1)
        w=np.array([old.world(old.sample(role,a))[old.joints] for a in t])
        data[role]=w[:,:,:3,3]@C.T*1000
        data[role+'R']=C@w[:,:,:3,:3]@C.T
    np.savez(work/'source.npz',**data)
