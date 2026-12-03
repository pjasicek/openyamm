"""Hydra keep set and texture-aware trials on the installed GLB's own vertex indices."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

PROJECT = Path(__file__).resolve().parents[1]
WORK = PROJECT / 'work'
sys.path.insert(0, str(PROJECT.parent / 'xeen_giant_reduce_claude/scripts'))
sys.path.insert(0, str(PROJECT.parents[2] / 'tools'))
import mpqem
from glb_pose import Glb, Model
from build_actor_lods import append_accessor, write_glb

source = WORK / 'before_rework/mm7_m266.glb'
doc, binary = mpqem.glbio.read(source)
mesh = next(m for m in doc['meshes'] if m['name'] == 'M266')
body, heads = mpqem.glbio.prims(doc, binary, doc['meshes'].index(mesh))
assert (body['material'], heads['material']) == ('Hydra_A', 'HydraHeads_A')
tri = body['T']
pos = body['POSITION'].astype(float)
joints, weights = body['JOINTS_0'], body['WEIGHTS_0']
model = Model(Glb(source))
names = np.array([doc['nodes'][i]['name'] for i in model.joints])
bone = names[joints[range(len(joints)), weights.argmax(axis=1)]]
head_j = heads['JOINTS_0']
head_bone = names[head_j[np.arange(len(head_j)), heads['WEIGHTS_0'].argmax(axis=1)]]
assert set(np.unique(head_bone)) == {f'Head{i}' for i in range(1, 6)}
n = len(tri) + len(heads['T'])
keep = np.zeros(len(tri), bool)
counts = {'head_primitive': len(heads['T'])}
def protect(label, faces):
    counts[label] = int((faces & ~keep).sum())
    keep[:] |= faces

def influenced(test):
    active = np.array([test(s) for s in names])[joints] & (weights > 0)
    return active.any(axis=1)[tri].any(axis=1)

protect('head lofts, four feet, full tail', influenced(lambda s: s.startswith(('Head','HindPaw','FrontPaw','Tail'))))
optimistic = int((~keep).sum())
protect('neck roots', influenced(lambda s: s.startswith('Neck') and s.endswith('_00')))
# Keep the dorsal spines, claws and short fragments identified in the first reduction.
unique, topo = np.unique(pos, axis=0, return_inverse=True)
tf = topo.reshape(-1)[tri]
edges = np.concatenate((tf[:,[0,1]], tf[:,[1,2]], tf[:,[2,0]]))
_, components = connected_components(coo_matrix((np.ones(len(edges)), edges.T), shape=(len(unique),)*2), directed=False)
labels = components[tf[:,0]]
small = np.bincount(labels)[labels] <= 40
for label in np.unique(labels):
    select = labels == label
    if np.linalg.norm(np.ptp(pos[tri[select]].reshape(-1,3), axis=0)) < .09:
        small[select] = True
protect('small components', small)
# Preserve the historical split seams even if only one side belongs to the free subset.
signatures = [tuple(sorted((int(j),float(w)) for j,w in zip(js,ws) if w)) for js,ws in zip(joints,weights)]
split = np.zeros(len(pos),bool)
for a,b in cKDTree(pos).query_pairs(1e-6):
    if signatures[a] != signatures[b]:
        split[[a,b]] = True
protect('split seams', split[tri].any(1))
protect('thigh spot', (np.linalg.norm(pos - [-.4132,.3783,.0822],axis=1)<.03)[tri].any(1))
# Bound each free triangle by a sphere when looking for foreign head vertices within the old 25 mm clearance.
free = np.flatnonzero(~keep)
contact, floor = np.zeros(len(tri),bool), np.zeros(len(tri),bool)
poses = []
for clip in model.clips:
    duration = model.clip_times(clip)[-1]
    for time in np.unique(np.append(np.arange(0,duration,1/60),duration)):
        (x,_), (h,_) = model.skinned_positions(model.world(model.sample(clip,time)))
        if clip in ('Death','Dead'):
            floor |= (x[tri,1] <= min(x[:,1].min(),h[:,1].min()) + .006).any(1)
        tr = x[tri[free]]
        center = tr.mean(1)
        radius = np.linalg.norm(tr-center[:,None,:],axis=2).max(1)
        for k in range(1,6):
            other = ~(np.char.startswith(bone[tri[free]],f'Neck{k}_')).all(1)
            dist,_ = cKDTree(h[head_bone == f'Head{k}']).query(center)
            contact[free] |= other & (dist <= radius + .025)
    for time in np.unique(np.append(np.arange(0,duration,.1),duration)):
        poses.append(model.skinned_positions(model.world(model.sample(clip,time)))[0][0])
protect('foreign head clearance',contact)
protect('corpse contact',floor)
np.save(WORK/'body_keep.npy',keep)
print('KEEP',counts,'free',int((~keep).sum()),'optimistic free before neck roots',optimistic,flush=True)
mpqem.CHART.update(mpqem.chart_masks([body]))
mpqem.W5 = 4
textures = [ndimage.gaussian_filter(np.asarray(Image.open(WORK/'tiers'/f'tex_Hydra_A_m266_{tier}.png'),np.float32),
                                    (1.5,1.5,0)) for tier in 'abc']
stats = {}
idx = mesh['extras']['openyamm_shadow_lods'][0]
s0 = doc['meshes'][idx]['primitives'][0]
shadow = mpqem.glbio.acc(doc,binary,s0['indices']).ravel()
head_offset = len(pos)
assert np.array_equal(shadow,np.concatenate([tri.ravel(),heads['T'].ravel()+head_offset]))
for ratio in (.8,.5,.2):
    # Present only the free patch. Its open boundary remains fixed, including vertices shared with the keep set.
    solver = mpqem.Prim('Hydra_A/0',pos,body['TEXCOORD_0'].astype(float),tri[~keep],joints,weights,
                        np.asarray(poses),np.zeros((~keep).sum(),bool),tex=textures,seams=True)
    logs = []
    patch,_ = solver.run(ratio,logs)
    assert solver.dropped == 0
    reduced = np.concatenate([tri[keep],patch])
    # Preserve the source rows and vertex attributes of every kept face verbatim.
    assert np.array_equal(tri[keep],reduced[:keep.sum()])
    d,b = mpqem.glbio.read(source)
    b = bytearray(b)
    for prim, indices in [(d['meshes'][0]['primitives'][0],reduced.ravel()),
                           (d['meshes'][idx]['primitives'][0],np.r_[reduced.ravel(),heads['T'].ravel()+head_offset])]:
        a = dict(d['accessors'][prim['indices']])
        a.update(count=len(indices),min=[int(indices.min())],max=[int(indices.max())])
        prim['indices'] = append_accessor(d,b,a,indices.astype(mpqem.glbio.DT[a['componentType']]).tobytes())
    label = f'r{round(100*ratio)}'
    write_glb(WORK/f'{label}.glb',d,bytes(b))
    total = len(reduced)+len(heads['T'])
    stats[label] = dict(triangles=total,removed=n-total,solver=logs)
    print(label,total,logs,flush=True)
assert n == 13946 and optimistic < np.ceil(n*.15)
(WORK/'ladder.json').write_text(json.dumps(dict(source_faces=n,keep=counts,free=int((~keep).sum()),
    optimistic_free=optimistic,required_removal=int(np.ceil(n*.15)),guard_poses=len(poses),steps=stats),indent=2)+'\n')
