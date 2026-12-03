from pathlib import Path
import numpy as np,sys,json
from mathutils import Quaternion,Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from glb_pose import Glb,Model
g=Glb(p/'export/mm7_m242.glb');m=Model(g);n={q['name']:i for i,q in enumerate(g.json['nodes'])}
pr=m.primitives[0];f=pr['triangles'];v=pr['positions'];jn=np.array([g.json['nodes'][i]['name'] for i in m.joints]);dom=jn[pr['joints'][np.arange(len(v)),pr['weights'].argmax(1)]]
out={}
for s in 'LR':
 arm=np.array([x.startswith('B_'+s+'_') for x in dom])
 fore=np.array([x.startswith('B_'+s+'_') and not 'UpperArm' in x and not 'Clavicle' in x for x in dom])
 ii,ff=np.unique(f[fore[f].all(1)],return_inverse=True);ff=ff.reshape(-1,3).tolist()
 body=f[~arm[f].any(1)].tolist()
 for clip in m.clips:
    settings=[(lat,front,ang) for lat,front in [(1,0),(.7,.7),(0,1),(-.7,.7)] for ang in [0,6,12,18,24,30,40]]
    scores=np.zeros((len(settings),3))
    for t in np.linspace(0,m.clip_times(clip)[-1],1 if clip=='Dead' else round(m.clip_times(clip)[-1]*9)+1):
        w=m.world(m.sample(clip,t));x=m.skinned_positions(w)[0][0];target=BVHTree.FromPolygons(x.tolist(),body,all_triangles=True)
        origin=w[n[f'B_{s}_UpperArm'],:3,3];wrist=w[n[f'B_{s}_Hand'],:3,3]
        delta=wrist-origin;delta/=np.linalg.norm(delta);rel=x[ii]-origin
        for k,(lat,front,ang) in enumerate(settings):
            direction=np.array([lat*(1 if s=='L' else -1),0.,front])
            axis=np.cross(delta,direction);axis/=max(np.linalg.norm(axis),1e-6)
            rot=np.array(Quaternion(Vector(axis.tolist()),np.radians(ang)).to_matrix())
            pts=rel@rot.T+origin
            tree=BVHTree.FromPolygons(pts.tolist(),ff,all_triangles=True)
            count=len(tree.overlap(target));scores[k]+=[count>0,count,0]
            vals=[target.find_nearest(Vector(z),.021)[3] for z in pts[::4]]
            scores[k,2]+=sum(a is not None and a<.012 for a in vals)
    out[s+'_'+clip]=[[*key,*row.tolist()] for key,row in zip(settings,scores)]
(p/'work/elbow-sweep.json').write_text(json.dumps(out))
