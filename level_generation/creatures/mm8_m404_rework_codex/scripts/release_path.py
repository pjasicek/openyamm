"""Find a continuous short palm withdrawal around the shaft and opposite hand using their physical triangles."""
from pathlib import Path
import numpy as np,sys,json
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
rig=gg.Glb(p/'work/correction1/seams.glb');m=gg.load_meshes(rig)[0];sw=gg.load_meshes(gg.Glb(p/'work/before_rework/mm8_m404_sword.glb'))[0]
a=next(v for v in rig.doc['animations'] if v['name']=='Death')
t=np.unique(np.r_[.1,np.linspace(.1,.13,19),np.linspace(.13,.16,8),[.104166667,.108333333,.125]])
t=np.unique(t.round(8))
def section(mask):
    f=m.faces[mask[m.faces].all(1)];vi,ff=np.unique(f,return_inverse=True)
    return vi,ff.reshape(-1,3).tolist()
def bvh(x,f):return BVHTree.FromPolygons(x.tolist(),f,all_triangles=True)
left=m.weight(['B_L_Hand','B_L_Finger*']);li,lf=section((left+m.weight(['B_L_Forearm*']))>.3)
ri,rf=section(m.weight(['B_R_Hand','B_R_Finger*','B_R_Forearm*'])>.3)
ob=bvh(sw.rest,sw.faces.tolist());t0=[];scores=[];grids=[];prev=None
for time,w in zip(t,rig.pose(a,t)):
    frame=gg.C@np.linalg.inv(w[rig.names['Socket_Sword']]);x=gg.transform(frame,m.posed(w))
    rr=bvh(x[ri],rf);q=x[li];weights=left[li,None]
    if abs(time-.1)<1e-8 or abs(time-.16)<1e-8:grid=np.zeros((1,3))
    else:
        # Keep a generous reachable envelope in the unwrapping direction while the arm is in motion.
        amp=min(1,(time-.1)/.008,(.16-time)/.012)
        vals=np.arange(-4,5)*.011*amp
        grid=np.stack(np.meshgrid(vals,vals,vals),axis=-1).reshape(-1,3)
        grid=grid[np.linalg.norm(grid,axis=1)<.056*amp+1e-9]
    cost=[]
    for d in grid:
        tree=bvh(q+weights*d,lf)
        pairs=tree.overlap(ob);hands=tree.overlap(rr)
        cost.append(len(pairs)+len(hands)*1.3)
    cost=np.asarray(cost);ids=np.argsort(cost+.10*np.linalg.norm(grid*1000,axis=1))[:90]
    grids.append(grid[ids]);scores.append(cost[ids]);t0.append(list(map(float,[time,cost[np.linalg.norm(grid,axis=1).argmin()],cost.min()])))
# Smoothest connected path across all permissible alternatives. Endpoints remain attached to the original action.
values=scores[0];backs=[]
for k in range(1,len(grids)):
    delta=np.linalg.norm(grids[k][:,None]-grids[k-1],axis=2)*1000
    dt=max(.0004,t[k]-t[k-1]);velocity=delta*.002/dt
    c=values[None,:]+.11*velocity**2
    ix=c.argmin(1);backs.append(ix)
    values=c[np.arange(len(ix)),ix]+scores[k]*1.7+.026*np.linalg.norm(grids[k]*1000,axis=1)**1.35
idx=[int(values.argmin())]
for b in backs[::-1]:idx.append(int(b[idx[-1]]))
idx=idx[::-1];sh=np.stack([g[i] for g,i in zip(grids,idx)])
(p/'work/correction1/release-path.json').write_text(json.dumps(dict(times=t.tolist(),shift_socket_Zup=sh.tolist(),baseline_min_pairs=t0,selected_pairs=[float(v[i]) for v,i in zip(scores,idx)]),indent=2))
