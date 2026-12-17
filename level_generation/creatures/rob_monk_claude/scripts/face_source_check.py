"""T2R face graft: the source differs from the base only by the face appended to the Monk LOD0 and Monk_LOD1
primitives and their shadow copies (Monk_Shadow = Monk; Monk_LOD1_Shadow = Monk_LOD1 but for the tucked
positions). Checks: clips and skin identical (clips_unchanged.signature); every other mesh's POSITION/JOINTS_0/
WEIGHTS_0 and triangles identical; in each grafted primitive every attribute (all 7) and the indices start with the
base's bytes and only append; the appended vertices are 100 % B_Head; the JSON outside accessors/bufferViews/buffers
identical.
Usage: face_source_check.py <base glb> <source glb>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rise_of_baa' / 'scripts'))
from glb import Glb  # noqa: E402
import clips_unchanged as cu  # noqa: E402

GRAFTED = ('Monk', 'Monk_LOD1', 'Monk_Shadow', 'Monk_LOD1_Shadow')
base, src = sys.argv[1], sys.argv[2]
a0, s0, m0 = cu.signature(base)
a1, s1, m1 = cu.signature(src)
bad = []
if a0 != a1:
    bad.append('clips differ')
if s0 != s1:
    bad.append('skin differs')
for name in m0:
    if name not in GRAFTED and m0[name] != m1.get(name):
        bad.append(f'mesh {name} differs')
g0, g1 = Glb(base), Glb(src)
names = [g1.doc['nodes'][j]['name'] for j in g1.doc['skins'][0]['joints']]
head = names.index('B_Head')
added = {}
for mname in GRAFTED:
    mi = [i for i, m in enumerate(g0.doc['meshes']) if m['name'] == mname][0]
    pr0, pr1 = g0.doc['meshes'][mi]['primitives'][0], g1.doc['meshes'][mi]['primitives'][0]
    n0 = g0.doc['accessors'][pr0['attributes']['POSITION']]['count']
    for key in pr0['attributes']:
        x0, x1 = g0.accessor(pr0['attributes'][key]), g1.accessor(pr1['attributes'][key])
        if not np.array_equal(x0, x1[:n0]):
            bad.append(f'{mname} {key}: base part changed')
    i0, i1 = g0.accessor(pr0['indices']), g1.accessor(pr1['indices'])
    if not np.array_equal(i0, i1[:len(i0)]):
        bad.append(f'{mname} indices: base part changed')
    J = g1.accessor(pr1['attributes']['JOINTS_0'])[n0:]
    W = g1.accessor(pr1['attributes']['WEIGHTS_0'])[n0:]
    W1 = g1.accessor(pr1['attributes']['WEIGHTS_1'])[n0:]
    av = g1.doc['accessors'][pr1['attributes']['POSITION']]['count'] - n0
    at = (len(i1) - len(i0)) // 3
    if av == 0 or at == 0:
        bad.append(f'{mname}: no face appended')
    if not ((J[:, 0] == head).all() and np.allclose(W[:, 0], 1) and np.allclose(W[:, 1:], 0)
            and np.allclose(W1, 0)):
        bad.append(f'{mname} face vertices not 100 % B_Head')
    added[mname] = (av, at, len(i0) // 3, len(i1) // 3)

# shadow copies (face_shadow.py): Monk_Shadow stays Monk byte for byte; Monk_LOD1_Shadow keeps Monk_LOD1's every
# attribute but POSITION and its indices (the positions are tucked inside LOD0, as in the base)
def prim(name):
    return [m for m in g1.doc['meshes'] if m['name'] == name][0]['primitives'][0]


for colour, shadow, same_pos in (('Monk', 'Monk_Shadow', True), ('Monk_LOD1', 'Monk_LOD1_Shadow', False)):
    cp, sp = prim(colour), prim(shadow)
    for key in cp['attributes']:
        if key == 'POSITION' and not same_pos:
            continue
        if not np.array_equal(g1.accessor(cp['attributes'][key]), g1.accessor(sp['attributes'][key])):
            bad.append(f'{shadow} {key} differs from {colour}')
    if not np.array_equal(g1.accessor(cp['indices']), g1.accessor(sp['indices'])):
        bad.append(f'{shadow} indices differ from {colour}')
strip = ('accessors', 'bufferViews', 'buffers')
d0 = {k: v for k, v in g0.doc.items() if k not in strip}
d1 = {k: v for k, v in g1.doc.items() if k not in strip}
for d in (d0, d1):   # images moved to other (repacked) buffer views: compare their bytes instead
    d['images'] = [{k: v for k, v in im.items() if k != 'bufferView'} for im in d.get('images', [])]
if json.dumps(d0, sort_keys=True) != json.dumps(d1, sort_keys=True):
    bad.append('glTF JSON outside accessors differs')
for i, im in enumerate(g0.doc.get('images', [])):
    if g0.view_bytes(im['bufferView']) != g1.view_bytes(g1.doc['images'][i]['bufferView']):
        bad.append(f'image {i} bytes differ')
parts = '; '.join(f'{m} appends {v} vertices and {t} triangles ({t0} -> {t1})' for m, (v, t, t0, t1) in added.items())
print(f'{Path(src).name} vs {Path(base).name}: {len(a0)} clips identical: {a0 == a1}; skin identical: {s0 == s1}; '
      f'other meshes identical: {all(m0[n] == m1.get(n) for n in m0 if n not in GRAFTED)}; {parts} '
      f'(base parts byte-identical), face weights 100 % B_Head; ' + ('OK' if not bad else 'FAIL'))
for b in bad:
    print('  ' + b)
sys.exit(1 if bad else 0)
