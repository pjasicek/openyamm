#!/usr/bin/env python3
"""Crossbowman (lane L6b, "helmets + crossbow"): take the base's pieces the new attachments replace off the body.

Pieces are LOD0's connected components as l6_head_split.dump_pieces numbers them on work/lod0_before.npz
(scripts/head_split.json): 7 the horned helmet, 5 and 18 its horns, 14 its spike (head set); 1 the bow string tube
(skinned to Bow and StringNock: the crossbow brings its own string); 6, 11, 16, 17 and 19-23 the back quiver and its
arrows.
- REMOVE on every tier: the old helmet, horns, spike (the new helmets cover the coif's rim; the skull under them is
  closed, work/l6b/head_probe.py) and the bow string. Their triangles leave the index buffers.
- HIDE per tier: the quiver on B (the kite shield on his back) and C (Maestro xm1006: no back quiver, a bolt case at
  the hip). Hidden as rob_dwarf_claude/scripts/hide_horns_c.py does: the primitive is split, the quiver part keeps
  the source material for tier A and maps B and C to Crossbowman_Hidden (alphaMode MASK, alpha 0).
Each triangle of each primitive (LOD0 body and head, LOD1-3, shadow LODs) is classed by its centroid's nearest LOD0
triangle centroid in the bind pose. Vote on the whole connected part before hiding the simplified quiver.
Run on the final body (after the LOD repair). Usage: xb_hide.py <in glb> <out glb>"""
import copy
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
from glb import Glb  # noqa: E402
from l6_head_split import dump_pieces  # noqa: E402
from quiver_parts import complete_parts

REMOVE = {7, 5, 18, 14, 1}
QUIVER = {6, 11, 16, 17, 19, 20, 21, 22, 23}
HIDE_ON = ['rob_crossbowman_b', 'rob_crossbowman_c']
SRC, OUT = sys.argv[1:3]

d = dict(np.load(HERE / 'work' / 'lod0_before.npz'))
pid = dump_pieces(d)
cent = d['pos'][d['tri']].mean(1)
tree = cKDTree(cent)
g = Glb(SRC)
doc = g.doc
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
HV = [variants.index(n) for n in HIDE_ON]
mats = doc['materials']
hidden = copy.deepcopy(mats[0])
hidden['name'] = 'Crossbowman_Hidden'
hidden['alphaMode'] = 'MASK'
hidden['alphaCutoff'] = 0.5
hidden.setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = [1.0, 1.0, 1.0, 0.0]
for k in ('normalTexture', 'occlusionTexture', 'emissiveTexture'):
    hidden.pop(k, None)
mats.append(hidden)
HID = len(mats) - 1


def index_accessor(values, like):
    a = copy.deepcopy(doc['accessors'][like])
    doc['bufferViews'].append({'buffer': 0, 'byteLength': 0, 'target': 34963})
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
        T = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
        dist, near = tree.query(P[T].mean(1))
        piece = pid[near]
        rm = np.isin(piece, list(REMOVE))
        qv = np.isin(piece, list(QUIVER)) & ~rm
        if qv.any():
            qv[~rm] = complete_parts(P, T[~rm], qv[~rm])
        keep = ~rm & ~qv
        rep = {'triangles': int(len(T)), 'removed': int(rm.sum()), 'quiver': int(qv.sum()),
               'max_match_mm': round(float(dist.max()) * 1000, 2)}
        report.setdefault(mesh.get('name', '?'), []).append(rep)
        if not rm.any() and not qv.any():
            new.append(pr)
            continue
        body = copy.deepcopy(pr)
        body['indices'] = index_accessor(T[keep].astype(np.uint32), pr['indices'])
        new.append(body)
        if qv.any():
            quiver = copy.deepcopy(pr)
            quiver['indices'] = index_accessor(T[qv].astype(np.uint32), pr['indices'])
            ext = quiver.setdefault('extensions', {}).setdefault('KHR_materials_variants', {'mappings': []})
            maps = ext['mappings']
            if not maps:  # no per-variant mapping: the primitive's own material for every tier
                maps.append({'material': pr['material'], 'variants': list(range(len(variants)))})
            for m in maps:
                m['variants'] = [v for v in m['variants'] if v not in HV]
            maps[:] = [m for m in maps if m['variants']]
            maps.append({'material': HID, 'variants': HV})
            new.append(quiver)
    mesh['primitives'] = new
g.save(OUT)
json.dump(report, open(HERE / 'work' / 'l6b' / 'hide_report.json', 'w'), indent=1)
for k, v in report.items():
    print('HIDE', k, v)
print('HIDE written', OUT)
