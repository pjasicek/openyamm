"""Tier A wears the Meshy hair cap (work/heads/hair/build_cap.py, attached by attach_parts.py): the base's own hair
shell (one loose part of LOD0, about 344 triangles weighted to B_Head, y 1.33-1.52 m in the bind pose) is hidden on
tier A. Every primitive of every mesh (LOD0-3 and the shadow meshes) is split in two: the body without the shell, and
the shell, sharing the primitive's vertex accessors. The shell primitive keeps the source's material and its variant
mapping for tiers B and C (their hair under the hood); tier A maps it to Elf_Hidden (alphaMode MASK, base colour
alpha 0: every fragment discarded, in the colour and the shadow passes; as rob_dwarf's hide_horns_c.py). On the far
LODs a triangle is the shell's when the nearest LOD0 vertex of each of its corners is a shell vertex.

Run on the body after fix_variant_maps.py, before attach_parts.py. Usage: hide_old_hair_a.py <in glb> <out glb>"""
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
VA = next(i for i, v in enumerate(variants) if v.endswith('_a'))
skin = doc['skins'][0]
jn = [doc['nodes'][j].get('name') for j in skin['joints']]


def components(P, T):
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    n = weld.max() + 1
    a = np.r_[weld[T[:, 0]], weld[T[:, 1]], weld[T[:, 2]]]
    b = np.r_[weld[T[:, 1]], weld[T[:, 2]], weld[T[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    return lab[weld]


body = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
pr0 = doc['meshes'][body]['primitives'][0]
P0 = g.accessor(pr0['attributes']['POSITION'])
T0 = g.accessor(pr0['indices']).reshape(-1, 3)
J0 = g.accessor(pr0['attributes']['JOINTS_0'])
lab = components(P0, T0)
shell_v = np.zeros(len(P0), bool)
found = 0
for c in np.unique(lab):
    v = lab == c
    q = P0[v]
    tris = int(v[T0[:, 0]].sum())
    lo, hi = q.min(0), q.max(0)
    head = np.mean(J0[v, 0] == jn.index('B_Head'))
    if 300 < tris < 400 and lo[1] > 1.30 and hi[1] < 1.53 and head > 0.5:
        shell_v |= v
        found += 1
        print('OLD HAIR component', c, 'triangles', tris, 'y', lo[1].round(3), hi[1].round(3))
assert found == 1, f'expected one old hair shell, found {found}'
tree = cKDTree(P0)

mats = doc['materials']
HID = next((i for i, mt in enumerate(mats) if mt['name'] == 'Elf_Hidden'), None)
if HID is None:
    mats.append({'name': 'Elf_Hidden', 'alphaMode': 'MASK', 'alphaCutoff': 0.5,
                 'pbrMetallicRoughness': {'baseColorFactor': [1.0, 1.0, 1.0, 0.0], 'metallicFactor': 0.0}})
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
            is_s = shell_v[T].all(1)
        else:
            _, near = tree.query(P)
            is_s = shell_v[near][T].all(1)
        if not is_s.any():
            new.append(pr)
            continue
        rest = copy.deepcopy(pr)
        rest['indices'] = index_accessor(T[~is_s], pr['indices'])
        shell = copy.deepcopy(pr)
        shell['indices'] = index_accessor(T[is_s], pr['indices'])
        maps = shell['extensions']['KHR_materials_variants']['mappings']
        for m in maps:
            m['variants'] = [v for v in m['variants'] if v != VA]
        maps[:] = [m for m in maps if m['variants']]
        maps.append({'material': HID, 'variants': [VA]})
        new += [rest, shell]
        report[mesh['name']] = int(is_s.sum())
    mesh['primitives'] = new
g.save(OUT)
print('OLD HAIR hidden on tier A', report, '->', OUT)
