"""Tier C (Dwarf Warleader, Maestro xm1033) has no horns on the helm (coordinator 2026-12-11). The base's two horns
are separate pieces of LOD0 (connected components of about 210 triangles each, |x| 0.05-0.22 m, y 1.15-1.40 m in the
bind pose). Every primitive of every mesh (LOD0-3 and the shadow meshes) is split in two: the body without the horns,
and the horns, sharing the primitive's vertex accessors. The horn primitive keeps the source's material and its
variant mapping for tiers A and B; tier C maps it to Dwarf_Hidden (a copy of tier C's material with alphaMode MASK and
base colour alpha 0: every fragment is discarded, in the colour and the shadow passes). On the far LODs a triangle is
a horn's when it belongs to a disconnected part identified by its nearest LOD0 horn vertices.

Run on the final body (after the LOD repair's swap_lod0_maps and fix_variant_maps), before the viewer and gates.
Usage: hide_horns_c.py <in glb> <out glb>"""
import copy
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

SRC, OUT = sys.argv[1:3]
g = Glb(SRC)
doc = g.doc
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
VC = variants.index('rob_dwarf_c')


def components(P, T):
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    n = weld.max() + 1
    a = np.r_[weld[T[:, 0]], weld[T[:, 1]], weld[T[:, 2]]]
    b = np.r_[weld[T[:, 1]], weld[T[:, 2]], weld[T[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    return lab[weld]


# LOD0: the horn components
body = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
pr0 = doc['meshes'][body]['primitives'][0]
P0 = g.accessor(pr0['attributes']['POSITION'])
T0 = g.accessor(pr0['indices']).reshape(-1, 3)
lab = components(P0, T0)
horn_v = np.zeros(len(P0), bool)
for c in np.unique(lab):
    v = lab == c
    q = P0[v]
    tris = int(np.isin(T0[:, 0], np.flatnonzero(v)).sum())
    lo, hi = q.min(0), q.max(0)
    if 150 < tris < 300 and lo[1] > 1.1 and hi[1] > 1.35 and min(abs(lo[0]), abs(hi[0])) > 0.04:
        horn_v |= v
        print('HORN component', c, 'triangles', tris, 'x', lo[0].round(3), hi[0].round(3), 'y', lo[1].round(3), hi[1].round(3))
tree = cKDTree(P0)

# the hidden material
mats = doc['materials']
c_name = next(m['name'] for m in mats if m['name'].startswith('Dwarf_C'))
hidden = copy.deepcopy(next(m for m in mats if m['name'] == c_name))
hidden['name'] = 'Dwarf_Hidden'
hidden['alphaMode'] = 'MASK'
hidden['alphaCutoff'] = 0.5
hidden.setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = [1.0, 1.0, 1.0, 0.0]
mats.append(hidden)
HID = len(mats) - 1


def index_accessor(values, like):
    a = copy.deepcopy(doc['accessors'][like])
    view = {'buffer': 0, 'byteLength': 0, 'target': 34963}
    doc['bufferViews'].append(view)
    a['bufferView'] = len(doc['bufferViews']) - 1
    a.pop('byteOffset', None)
    doc['accessors'].append(a)
    i = len(doc['accessors']) - 1
    g.set_accessor(i, values.reshape(-1))
    return i


report = {}
for mesh in doc['meshes']:
    new = []
    for pr in mesh['primitives']:
        P = g.accessor(pr['attributes']['POSITION'])
        T = g.accessor(pr['indices']).reshape(-1, 3)
        if mesh is doc['meshes'][body] and pr is pr0:
            is_h = horn_v[T].all(1)
        else:
            _, near = tree.query(P)
            is_h = horn_v[near][T].all(1)
            if is_h.any():
                parts = components(P, T)[T[:, 0]]
                ids = np.unique(parts[is_h])
                assert len(ids) == 2, mesh['name']
                is_h = np.isin(parts, ids)
        if not is_h.any():
            new.append(pr)
            continue
        rest = copy.deepcopy(pr)
        rest['indices'] = index_accessor(T[~is_h], pr['indices'])
        horns = copy.deepcopy(pr)
        horns['indices'] = index_accessor(T[is_h], pr['indices'])
        maps = horns['extensions']['KHR_materials_variants']['mappings']
        for m in maps:
            m['variants'] = [v for v in m['variants'] if v != VC]
        maps[:] = [m for m in maps if m['variants']]
        maps.append({'material': HID, 'variants': [VC]})
        new += [rest, horns]
        report[mesh['name']] = int(is_h.sum())
    mesh['primitives'] = new
g.save(OUT)
print('HORNS hidden on tier C', report, '->', OUT)
