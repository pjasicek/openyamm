"""Choose the smallest return arc that clears the actual guard after the right-hand release."""
from pathlib import Path
import numpy as np,sys,json,subprocess,os,shutil
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'));import run_gates as gg
work=p/'work/correction1';sw=gg.load_meshes(gg.Glb(p/'work/before_rework/mm8_m404_sword.glb'))
obs=[BVHTree.FromPolygons(s.rest.tolist(),s.faces.tolist(),all_triangles=True) for s in sw]
def build(delta):
    subprocess.run(['/usr/bin/python3',str(p/'scripts/release_trials.py'),'selected'],env={**os.environ,'A9_GUARD_ARC':json.dumps(delta)},check=True)
results=[]
for v in ([0,0,-.018],[0,0,-.032],[0,0,-.048],[0,.025,-.025],[0,-.025,-.025],[-.015,.035,-.035],[0,.048,-.048]):
    build(v);rig=gg.Glb(work/'unhook.glb');anim=next(a for n,a,_,_ in rig.clips() if n=='Death')
    t=np.linspace(.391,.456,165);W=rig.pose(anim,t);rel=(gg.C@np.linalg.inv(W[:,rig.names['Socket_Sword']]))[:,None]@W
    hits=[]
    for mi,m in enumerate(gg.load_meshes(rig)):
        mask=m.weight(['B_R_Hand','B_R_Finger*','B_R_Forearm*'])>.3
        vi,inv=np.unique(m.faces[mask[m.faces].all(1)],return_inverse=True);faces=inv.reshape(-1,3).tolist()
        base=np.einsum('nkij,nj->nki',m.bind[m.joints[vi]],np.c_[m.vertices[vi],np.ones(len(vi))])*m.weights[vi,:,None]
        rows=[]
        for tt,w in zip(t,rel):
            q=np.einsum('vkij,vkj->vi',w[m.skin_nodes[m.joints[vi]],:3],base)
            pairs=obs[mi%4].overlap(BVHTree.FromPolygons(q.tolist(),faces,all_triangles=True))
            if pairs:rows.append([float(tt),len(pairs)])
        hits.append(rows)
    score=sum(sum(r[1] for r in rows) for rows in hits);results.append(dict(arc=v,faces_by_time=hits,score=score))
    if not score:break
best=min(results,key=lambda x:x['score'])
if best!=results[-1]:build(best['arc'])
(work/'guard-choice.json').write_text(json.dumps(dict(selected=best['arc'],trials=results),indent=2))
shutil.copyfile(work/'unhook.glb',p/'export/mm8_m404.glb')
