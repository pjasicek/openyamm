"""T2R face graft, shadow copies: l6_head_split.py reorders each shadow LOD's faces by its colour LOD's head flags,
index for index, so the shadow meshes must carry the face too. In the base, Monk_Shadow is Monk byte for byte, and
Monk_LOD1_Shadow is Monk_LOD1 with its positions tucked inside LOD0 (lod_repair_claude splice_lods.tuck_shadow:
push = clip(signed distance to the nearest LOD0 vertex along its normal + 2 mm, 0, 15 mm) inwards). This appends
to Monk_Shadow the colour primitive's appended face (all 7 attributes, the same indices) and to Monk_LOD1_Shadow the
LOD1 face tucked by the same rule against the grafted LOD0, in work/source_mm6_mnk1.glb (rewritten in place;
refused unless both shadow primitives are still the base's). Run after face_graft.py --write and face_lod1.py --write.
Usage: face_shadow.py"""
import os
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
BASE = HERE / 'base' / 'mm6_mnk1.glb'
SRC = HERE / 'work' / 'source_mm6_mnk1.glb'
MARGIN = {1: 0.002}

bg, g = Glb(BASE), Glb(SRC)
d = g.doc
ex = d['meshes'][0]['extras']
pairs = [(0, ex['openyamm_shadow_lods'][0]), (ex['openyamm_lods'][0], ex['openyamm_shadow_lods'][1])]
lod0 = d['meshes'][0]['primitives'][0]
ref = g.accessor(lod0['attributes']['POSITION']).astype(float)
nrm = g.accessor(lod0['attributes']['NORMAL']).astype(float)
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
tree = cKDTree(ref)
for level, (ci, si) in enumerate(pairs):
    cp, sp = d['meshes'][ci]['primitives'][0], d['meshes'][si]['primitives'][0]
    bsp = bg.doc['meshes'][si]['primitives'][0]
    bcp = bg.doc['meshes'][ci]['primitives'][0]
    for key in sp['attributes']:
        if not np.array_equal(g.accessor(sp['attributes'][key]), bg.accessor(bsp['attributes'][key])):
            sys.exit(f'{d["meshes"][si]["name"]} {key} is not the base\'s (already done?); re-run face_graft.py '
                     '--write and face_lod1.py --write first')
    n0 = bg.doc['accessors'][bcp['attributes']['POSITION']]['count']
    t0 = bg.doc['accessors'][bcp['indices']]['count'] // 3
    ns = d['accessors'][sp['attributes']['POSITION']]['count']
    assert ns == n0, (d['meshes'][si]['name'], ns, n0)
    face = {k: g.accessor(cp['attributes'][k])[n0:] for k in cp['attributes']}
    ftri = g.accessor(cp['indices']).reshape(-1, 3)[t0:].astype(np.int64) - n0   # face-local
    assert ftri.min() == 0 and ftri.max() == len(face['POSITION']) - 1
    pos = face['POSITION'].astype(float)
    if level > 0:
        _, near = tree.query(pos)
        signed = np.einsum('ij,ij->i', pos - ref[near], nrm[near])
        push = np.clip(signed + MARGIN[level], 0.0, 0.015)
        pos = pos - nrm[near] * push[:, None]
        print(f'{d["meshes"][si]["name"]}: face tucked {push.min() * 1000:.2f}-{push.max() * 1000:.2f} mm')
    face['POSITION'] = pos.astype(np.float32)
    for key in sp['attributes']:
        old = g.accessor(sp['attributes'][key])
        g.set_accessor(sp['attributes'][key], np.concatenate([old, face[key].astype(old.dtype)]))
    idx = g.accessor(sp['indices']).reshape(-1, 3)
    g.set_accessor(sp['indices'], np.concatenate([idx, ftri + ns]).reshape(-1).astype(idx.dtype))
    print(f'{d["meshes"][si]["name"]}: +{len(pos)} vertices, +{len(ftri)} triangles -> {len(idx) + len(ftri)} '
          f'(colour {d["meshes"][ci]["name"]} {g.doc["accessors"][cp["indices"]]["count"] // 3})')
tmp = SRC.with_suffix('.tmp.glb')
g.save(tmp)
os.replace(tmp, SRC)
print('wrote', SRC)
