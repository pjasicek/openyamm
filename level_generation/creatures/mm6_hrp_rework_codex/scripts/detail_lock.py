"""Protect the rejected near trial's high-error source contours before the next MeshLab step."""
from pathlib import Path
import numpy as np,sys
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared'),str(P.parent/'claude_shared/floor')]
from glb_pose import Model,Glb
from detached_parts_audit import closest_on_triangles
def distances(v,surf):
    tree=cKDTree(surf.mean(1));ids=tree.query(v,k=24)[1]
    near=surf[ids].reshape(-1,3,3);cp,b=closest_on_triangles(np.repeat(v,24,axis=0),*near.transpose(1,0,2))
    return np.linalg.norm(cp.reshape(len(v),24,3)-v[:,None],axis=-1).min(1)
src=Model(Glb(P/'work/before_rework/mm6_hrp.glb'));trial=Model(Glb(P/'work/reduced.glb'))
for k,name in [(0,'body'),(2,'wings')]:
    st=src.primitives[k]['triangles'];tt=trial.primitives[k]['triangles'];keep=np.zeros(len(st),bool)
    for clip,t in [('Attack',1.181),('Dead',0),('Hit',.1875),(None,0)]:
        def posed(m):return m.skinned_positions(m.world(m.sample(clip,t) if clip else {}))[k][0]
        a,b=posed(src),posed(trial);s=a[st];targ=b[tt]
        dv=np.minimum(distances(a,targ),cKDTree(b).query(a)[0]);bad=distances(s.mean(1),targ)>.0058
        bad|=dv[st].max(1)>.0062
        wrong=targ.mean(1)[distances(targ.mean(1),s)>.0062]
        if len(wrong):bad|=cKDTree(wrong).query(s.mean(1))[0]<.025
        keep|=bad
    np.save(P/f'work/lock_{name}.npy',keep)
    print(name,keep.sum())
