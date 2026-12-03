"""Find a small wrist deflection after release using intersecting skinned triangles and a smooth time window."""
from pathlib import Path
import json,sys,numpy as np
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
g=gg.Glb(p/'work/polish-input.glb');mesh=gg.load_meshes(g)[0];r='R';joint=g.names['B_R_Hand']
def section(mask):
    tris=mesh.faces[mask[mesh.faces].all(1)];ix,inv=np.unique(tris,return_inverse=True)
    return ix,inv.reshape(-1,3).tolist()
body=section(mesh.weight(['B_*_UpperArm*','B_*_Forearm*','B_*_Finger*','B_*_Hand','B_*_Clavicle'])<.2)
arm=section(mesh.weight(['B_R_Hand','B_R_Finger*'])>.78)
def smooth(t):
    x=np.clip(t,0,1);return x*x*(3-2*x)
a=next(v for v in g.doc['animations'] if v['name']=='Attack');ts=np.linspace(.96,1.22,38);ws=g.pose(a,ts);frames=[]
for t,w in zip(ts,ws):
    v=mesh.posed(w);bt=BVHTree.FromPolygons(v[body[0]].tolist(),body[1],all_triangles=True)
    S=w[joint,:3,3];frames.append((w[joint,:3,:3],v[arm[0]]-S,S,bt,smooth((t-.94)/.075)*(1-smooth((t-1.17)/.09))))
def cost(axis,degree):
    counts=[]
    for rot,rel,center,tree,gain in frames:
        global_axis=gg.unit(rot@axis);q=np.array(Quaternion(global_axis, np.radians(degree*gain)).to_matrix())
        tri=BVHTree.FromPolygons((center+rel@q.T).tolist(),arm[1],all_triangles=True)
        counts.append(len(tree.overlap(tri)))
    return (sum(c>0 for c in counts),max(counts),sum(counts),degree)
dirs=[gg.unit(np.array([x,y,z],float)) for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1) if abs(x)+abs(y)+abs(z) in (1,2)]
before=cost(dirs[0],0);best=(before,dirs[0])
for degree in (5,10,15,20,25,30):
    for axis in dirs:
        score=cost(axis,degree)
        if score<best[0]:best=(score,axis)
    if not best[0][0]:break
(p/'review/wrist-repair.json').write_text(json.dumps(dict(before=before,after=best[0],local_axis=best[1].tolist(),degrees=best[0][-1],start=.94,rise=.075,end=1.17,fall=.09),indent=2))
