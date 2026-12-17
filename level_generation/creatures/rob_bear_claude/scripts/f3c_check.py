"""Audit the F3c bear against its pre-change backup, including the reduced heel caps."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'claude_shared/floor'))
from glb_pose import Glb


def check_heel(glb, mesh):
    prim = mesh['primitives'][0]
    pos = glb.accessor(prim['attributes']['POSITION'])
    points, inv = np.unique((pos * 1e5).round().astype(int), axis=0, return_inverse=True)
    faces = inv.ravel()[glb.accessor(prim['indices']).astype(int).reshape(-1, 3)]
    edges = Counter(tuple(sorted((a, b))) for face in faces for a, b in zip(face, np.roll(face, 1)))
    bare = np.array([v for edge, count in edges.items() if count == 1 for v in edge], dtype=int)
    for centre in [[-.175, .07, -.335], [.15, .07, -.435]]:
        radius = np.linalg.norm(points / 1e5 - centre, axis=1)
        assert np.any(radius < .09), mesh['name']
        assert np.all(radius[bare] >= .09), (mesh['name'], centre)
    print(mesh['name'], len(faces), 'triangles, no open edges at either heel')


def clip_channels(glb):
    for anim in glb.json['animations']:
        for channel in anim['channels']:
            target = channel['target']
            sampler = anim['samplers'][channel['sampler']]
            key = (anim['name'], glb.json['nodes'][target['node']]['name'], target['path'], sampler.get('interpolation', 'LINEAR'))
            yield key, tuple(glb.accessor(sampler[k]).tobytes() for k in ('input', 'output'))


def failed(gates, path):
    data = json.loads(gates.read_text())
    assert data['assets'][0]['sha256'] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert data['counts']['UNVERIFIED'] <= 472 and data['counts']['PASS'] >= 24
    return {(r['gate'], r['lod']): r['worst'] for r in data['gates'] if r['status'] == 'FAIL'}


work = project / 'work/f3c'
before, after = work / 'rob_bear_before_f3c.glb', project / 'export/rob_bear.glb'
old, new = Glb(before), Glb(after)
assert len(new.json['animations']) == 8
assert dict(clip_channels(old)) == dict(clip_channels(new))
assert old.json['skins'][0]['joints'] == new.json['skins'][0]['joints']
assert np.array_equal(old.accessor(old.json['skins'][0]['inverseBindMatrices']),
                      new.accessor(new.json['skins'][0]['inverseBindMatrices']))
print('Eight clips and bind transforms unchanged')
src, dst = (g.json['meshes'][0]['primitives'][0] for g in [old, new])
assert np.array_equal(old.accessor(src['indices']), new.accessor(dst['indices']))
for key in ['TEXCOORD_0', 'WEIGHTS_0', 'JOINTS_0']:
    assert np.array_equal(old.accessor(src['attributes'][key]), new.accessor(dst['attributes'][key])), key
a, b = old.accessor(src['attributes']['POSITION']), new.accessor(dst['attributes']['POSITION'])
moved = (a != b).any(1)
assert moved.any() and np.all(a[moved, 2] > 0) and np.all(a[moved, 1] > .026)
print('LOD0 indices, UVs and weights unchanged. Only wrist positions moved.')
for mesh in new.json['meshes']:
    check_heel(new, mesh)
prior = failed(work / 'gates_f3b/run/gates.json', before)
current = failed(project / 'review/gates/run/gates.json', after)
assert all(key in prior and value <= prior[key] * 1.01 for key, value in current.items()), current
print('Generic gate flags', prior, '->', current)

