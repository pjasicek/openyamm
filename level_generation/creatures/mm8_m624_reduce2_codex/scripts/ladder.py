"""Second Naga ladder on installed vertex indices, using the chart-, texture- and pose-aware Xeen reducer."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

project = Path(__file__).resolve().parents[1]
work = project / 'work'
sys.path.insert(0, str(project.parent / 'xeen_giant_reduce_claude/scripts'))
sys.path.insert(0, str(project.parents[2] / 'tools'))
import mpqem
from build_actor_lods import append_accessor, write_glb
from glb_pose import Glb, Model

source = work / 'before_rework/mm8_m624.glb'
model = Model(Glb(source))
doc, binary = mpqem.glbio.read(source)
body, = mpqem.glbio.prims(doc, binary, 0)
faces, pos, uv = body['T'], body['POSITION'].astype(float), body['TEXCOORD_0'].astype(float)
joints, weights = body['JOINTS_0'], body['WEIGHTS_0']
names = np.array([doc['nodes'][i]['name'] for i in model.joints])
verts, inv = np.unique(pos.round(6), axis=0, return_inverse=True)
tf = inv.reshape(-1)[faces]
edges = np.concatenate([tf[:, [0,1]], tf[:, [1,2]], tf[:, [0,2]]])
_, labels = connected_components(coo_matrix((np.ones(len(edges)), edges.T), shape=(len(verts),)*2), directed=False)
piece = labels[tf[:,0]]
small_piece = np.bincount(piece)[piece] <= 200
counts = {}
keep = np.zeros(len(faces),bool)

def protect(reason, mask):
    counts[reason] = dict(total=int(mask.sum()), additional=int((mask & ~keep).sum()))
    keep[:] |= mask

def mass(test):
    return (np.array([test(str(s)) for s in names])[joints] * weights).sum(1)

protect('six hands, fingers, grafts and grips', (mass(lambda s: s.endswith(('_Hand','_Sword')) or
    any(f in s for f in ('thumb','index','middle','ring','pinky')))[faces] > 0).any(1))
protect('head, neck, hair and strand tips', (mass(lambda s: s in ('Head','Neck') or s.startswith('Hair'))[faces] > 0).any(1))
protect('serpent coils', (mass(lambda s: s.startswith('Serpent'))[faces] > 0).any(1))
# Cuffs cover the joins of the replaced hands. Keep each complete cuff and decorative ring.
protect('cuffs, bands, earrings and eyes', small_piece)
# Allow arm shafts far from bends. Preserve blended joints at the elbow/shoulder and the six shoulder junctions.
arm = mass(lambda s: s.endswith(('_Shoulder','_UpperArm','_Forearm')))
dominant = names[joints[np.arange(len(pos)),weights.argmax(1)]]
rigid_shaft = (np.char.endswith(dominant,'_Forearm') | np.char.endswith(dominant,'_UpperArm')) & (weights.max(1) >= .95)
protect('shoulder and elbow deformation', (arm[faces] > .5).any(1) & ~rigid_shaft[faces].all(1))
# Keep painted gold costume edges using the first pass's hue and saturation test.
img = np.asarray(Image.open(work/'tiers/tex_Naga_A_naga_a.png').convert('HSV'))
bary = np.random.default_rng(1).dirichlet((1,1,1),9)
coords = np.einsum('sk,fkc->fsc',bary,uv[faces]) % 1
h,s,v = img[(coords[:,:,1]*img.shape[0]).astype(int),(coords[:,:,0]*img.shape[1]).astype(int)].transpose(2,0,1)/255
protect('painted gold trim', ((h>.10)&(h<.18)&(s>.55)&(v>.55)).mean(1)>.5)
signatures = [tuple(sorted((int(j),float(w)) for j,w in zip(js,ws) if w)) for js,ws in zip(joints,weights)]
split = np.zeros(len(pos),bool)
for a,b in cKDTree(pos).query_pairs(1e-6):
    if signatures[a] != signatures[b]:
        split[[a,b]] = True
protect('coincident seams with different weights', split[faces].any(1))
poses, floor = [], np.zeros(len(faces),bool)
for clip in model.clips:
    end = model.clip_times(clip)[-1]
    for time in np.unique(np.append(np.arange(0,end,.1),end)):
        (x,_), = model.skinned_positions(model.world(model.sample(clip,time)))
        poses.append(x)
        floor |= (x[faces,1] < x[:,1].min()+.006).any(1)
protect('floor contact',floor)
free = ~keep
np.save(work/'keep.npy',keep)
print('KEEP',counts,'free',free.sum(),flush=True)
mpqem.CHART.update(mpqem.chart_masks([body]))
mpqem.W5 = 4
textures = [ndimage.gaussian_filter(np.asarray(Image.open(work/'tiers'/f'tex_Naga_A_naga_{tier}.png'),np.float32),
                                    (1.5,1.5,0)) for tier in 'abc']
report = dict(source=len(faces),required=int(np.ceil(.15*len(faces))),protected=int(keep.sum()),free=int(free.sum()),
              regions=counts,guard_poses=len(poses),steps={})
shadow = doc['meshes'][0]['extras']['openyamm_shadow_lods'][0]
assert np.array_equal(faces,mpqem.glbio.prims(doc,binary,shadow)[0]['T'])
for ratio in (.8,.5,.2):
    solver = mpqem.Prim(body['material']+'/0',pos,uv,faces[free],joints,weights,np.asarray(poses),
                        np.zeros(free.sum(),bool),tex=textures,seams=True)
    logs = []
    patch,_ = solver.run(ratio,logs)
    assert solver.dropped == 0
    reduced = np.concatenate([faces[keep],patch])
    label = f'r{round(100*ratio)}'
    d,b = mpqem.glbio.read(source)
    b = bytearray(b)
    for i in (0,shadow):
        prim = d['meshes'][i]['primitives'][0]
        acc = dict(d['accessors'][prim['indices']])
        acc.update(count=int(reduced.size),min=[int(reduced.min())],max=[int(reduced.max())])
        prim['indices'] = append_accessor(d,b,acc,reduced.astype(mpqem.glbio.DT[acc['componentType']]).tobytes())
    write_glb(work/f'{label}.glb',d,bytes(b))
    report['steps'][label] = dict(count=int(len(reduced)),removed=int(len(faces)-len(reduced)),log=logs)
    print(label,report['steps'][label],flush=True)
(work/'ladder.json').write_text(json.dumps(report,indent=2)+'\n')
