"""Measure the ladder's two-way vertex-to-surface metric on the final index buffers, at 30 Hz."""
from pathlib import Path
import json
import sys
import numpy as np
from mathutils.bvhtree import BVHTree

p = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from glb_pose import Model, Glb
src = Glb(p/'work/before_rework/mm7_m266.glb')
model = Model(src)
attrs = [pr['attributes'] for pr in src.json['meshes'][0]['primitives']]
offset = len(model.primitives[0]['positions'])
def triangles(glb):
    body, head = glb.json['meshes'][0]['primitives']
    return np.concatenate([glb.accessor(body['indices']),glb.accessor(head['indices'])+offset]).astype(int).reshape(-1,3)
before = triangles(src)
# Match the weight-aware weld used by the Hydra reduction ladder so UV seam duplicates don't bias percentiles.
keys = []
for pr in model.primitives:
    for pt,joints,weights in zip(pr['positions'],pr['joints'],pr['weights']):
        keys.append((tuple(pt),tuple(sorted((int(j),round(float(w),6)) for j,w in zip(joints,weights) if w))))
unique = {}
topo = np.array([unique.setdefault(key,len(unique)) for key in keys])
report = {}
for tag in ('r80','r20'):
    g = Glb(p/f'work/{tag}.glb')
    assert [pr['attributes'] for pr in g.json['meshes'][0]['primitives']] == attrs
    assert g.bin[:len(src.bin)] == src.bin and g.json['animations'] == src.json['animations']
    tri = triangles(g)
    used = set(topo[tri.ravel()])
    drop = np.array([i for i in np.unique(before.ravel()) if topo[i] not in used])
    _, ix = np.unique(topo[drop],return_index=True)
    drop = drop[ix]
    zero_count = len(used)*2   # Surviving vertices lie on both surfaces in every pose.
    maximum = 0
    worst = None
    samples = []
    for clip in model.clips:
        end = model.clip_times(clip)[-1]
        for t in np.unique(np.append(np.arange(0,end,1/30),end)):
            x = np.concatenate([positions for positions,_ in model.skinned_positions(model.world(model.sample(clip,t)))])
            tree = BVHTree.FromPolygons(x,tri,all_triangles=True)
            err = np.array([1000*tree.find_nearest(x[i])[3] for i in drop])
            samples.append(err)
            if err.max() > maximum:
                maximum = float(err.max())
                v = int(drop[err.argmax()])
                body = model.primitives[0]
                assert v < len(body['positions'])
                j = body['joints'][v,body['weights'][v].argmax()]
                worst = dict(clip=clip,time=round(t,4),body_vertex=v,
                             rest=body['positions'][v].round(5).tolist(),posed=x[v].round(5).tolist(),
                             bone=src.json['nodes'][model.joints[j]]['name'])
    values = np.asarray(samples)
    all_err = np.append(values.ravel(),np.zeros(zero_count*len(samples)))
    report[tag] = dict(poses=len(samples),dropped_welded_vertices=len(drop),p99_mm=float(np.percentile(all_err,99)),
                       dropped_p99_mm=float(np.percentile(values,99)),max_mm=maximum,worst=worst)
    print(tag,report[tag],flush=True)
(p/'review/gates/deviation.json').write_text(json.dumps(report,indent=2)+'\n')
