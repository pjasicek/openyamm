from pathlib import Path
import numpy as np,sys,json
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from glb_pose import Glb,Model
g=Glb(p/'export/mm7_m242.glb');m=Model(g)
pr=m.primitives[0];f=pr['triangles'];v=pr['positions'];jn=np.array([g.json['nodes'][i]['name'] for i in m.joints]);dom=jn[pr['joints'][np.arange(len(v)),pr['weights'].argmax(1)]]
out={}
for s in 'LR':
 for clip in m.clips:
    arm=np.where((dom[f]==f'B_{s}_Forearm').all(1))[0];body=np.where(~np.array([np.isin(q,[n for n in jn if n.startswith(f'B_{s}_')]).any() for q in dom[f]]))[0];hits=set()
    for t in np.linspace(0,m.clip_times(clip)[-1],1 if clip=='Dead' else 24):
        x=m.skinned_positions(m.world(m.sample(clip,t)))[0][0]
        def tree(sel):return BVHTree.FromPolygons(x.tolist(),f[sel].tolist(),all_triangles=True)
        for i,j in tree(arm).overlap(tree(body)):hits.add((arm[i],body[j]))
    targets={}
    for i,j in hits:
        key=','.join(sorted(set(dom[f[j]])))
        targets.setdefault(key,[]).append(v[f[j]].mean(0))
    out[s+'_'+clip]={k:dict(pairs=len(a),minimum=np.min(a,axis=0).round(3).tolist(),maximum=np.max(a,axis=0).round(3).tolist()) for k,a in targets.items()}
(p/'work/contact-targets.json').write_text(json.dumps(out,indent=2))
