#!/usr/bin/env python3
"""Tiers A and B of the Outlaw have no cloak (user, 2026-12-11); tier C keeps it. The cape is scripts/cloak_cut.py's
(the LOD0 cloak piece minus the hood and short mantle; far LODs and shadow meshes by the nearest LOD0 vertex; head-set
primitives never). Every primitive holding cape triangles (LOD0-3 and the shadow meshes) is split in two, sharing the
primitive's vertex accessors: the rest, unchanged, and the cape. The cape primitive's default material and its tier A
and B mappings are a hidden copy of its own default material (Thief_Hidden from Thief_A, Thief_LOD2_Hidden from
Thief_A_LOD2, ...: alphaMode MASK and base colour alpha 0, so every fragment is
discarded, in the colour and the shadow passes); tier C keeps its own material. As rob_dwarf_claude's hide_horns_c.py.

Run on the final body (after the far-LOD repair and fix_variant_maps), before the viewer and gates.
Usage: hide_cape_ab.py <in glb> <out glb>"""
import copy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from cloak_cut import cape_masks  # noqa: E402

SRC, OUT = sys.argv[1:3]
g = Glb(SRC)
doc = g.doc
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
VA, VB, VC = (variants.index(f'rob_outlaw_{t}') for t in 'abc')
mats = doc['materials']
assert not any(m['name'].endswith('_Hidden') for m in mats), 'already split'
hidden_of = {}


def hidden_material(src):
    """A hidden copy of the primitive's own default material (Thief_A, or Thief_A_LOD2/LOD3 on the far LODs, so the
    cape keeps its own LOD's maps and the UV audits check it against the right charts)."""
    if src not in hidden_of:
        h = copy.deepcopy(mats[src])
        h['name'] = mats[src]['name'].replace('_A', '', 1) + '_Hidden'
        h['alphaMode'] = 'MASK'
        h['alphaCutoff'] = 0.5
        h.setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = [1.0, 1.0, 1.0, 0.0]
        mats.append(h)
        hidden_of[src] = len(mats) - 1
    return hidden_of[src]


def index_accessor(values, like):
    a = copy.deepcopy(doc['accessors'][like])
    doc['bufferViews'].append({'buffer': 0, 'byteLength': 0, 'target': 34963})
    a['bufferView'] = len(doc['bufferViews']) - 1
    a.pop('byteOffset', None)
    doc['accessors'].append(a)
    i = len(doc['accessors']) - 1
    g.set_accessor(i, values.reshape(-1))
    return i


masks = cape_masks(g)
report = {}
for mi, mesh in enumerate(doc['meshes']):
    new = []
    for pi, pr in enumerate(mesh['primitives']):
        m = masks.get((mi, pi))
        if m is None:
            new.append(pr)
            continue
        T = g.accessor(pr['indices']).reshape(-1, 3)
        rest = copy.deepcopy(pr)
        rest['indices'] = index_accessor(T[~m], pr['indices'])
        cape = copy.deepcopy(pr)
        cape['indices'] = index_accessor(T[m], pr['indices'])
        hid = hidden_material(pr.get('material', 0))
        cape['material'] = hid
        maps = cape['extensions']['KHR_materials_variants']['mappings']
        for mp in maps:
            mp['variants'] = [v for v in mp['variants'] if v not in (VA, VB)]
        maps[:] = [mp for mp in maps if mp['variants']]
        assert any(VC in mp['variants'] for mp in maps), f'{mesh["name"]}/{pi}: no tier C material'
        maps.append({'material': hid, 'variants': [VA, VB]})
        new += [rest, cape]
        report[f"{mesh['name']}/{pi}"] = (int(len(T)), int(m.sum()))
    mesh['primitives'] = new
g.save(OUT)
for k, (n, c) in report.items():
    print(f'{k:24s} triangles {n:6d}  cape (hidden on A, B) {c:5d}')
print('CAPE hidden on tiers A and B ->', OUT)
