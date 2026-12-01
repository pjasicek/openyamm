#!/usr/bin/env python3
"""A rigid attachment GLB with new LOD0-LOD3 index buffers, every level a subset of the installed LOD0 vertices
(position, normal, UV copied byte for byte; mpqem.py MP_RIGID=1 steps). The LOD0 mesh and its `openyamm_lods` meshes
keep their names, materials and KHR_materials_variants mappings; nothing else changes (images, materials, variants,
nodes). Usage: rigid_pack.py <installed.glb> <out.glb> <lod0.npz> <lod1.npz> <lod2.npz> <lod3.npz>"""
import copy
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbpack as G  # noqa: E402

src, out = sys.argv[1:3]; levels = [np.load(p)['p0'].astype(np.int64) for p in sys.argv[3:7]]
doc, binary = G.read(src)
node = next(n for n in doc['nodes'] if 'mesh' in n)
m0 = doc['meshes'][node['mesh']]; assert len(m0['primitives']) == 1
lods = m0['extras']['openyamm_lods']; assert len(lods) == 3
p0 = copy.deepcopy(m0['primitives'][0]); counts = []
for level, (mi, T) in enumerate(zip([node['mesh']] + lods, levels)):
    mesh = doc['meshes'][mi]; old = mesh['primitives'][0]
    prim = copy.deepcopy(p0)
    prim['material'] = old['material']
    if 'extensions' in old:
        prim['extensions'] = copy.deepcopy(old['extensions'])
    used = np.unique(T); remap = -np.ones(doc['accessors'][p0['attributes']['POSITION']]['count'], np.int64)
    remap[used] = np.arange(len(used))
    for sem, i in list(p0['attributes'].items()):
        rows = G.raw_rows(doc, binary, i)[used]
        prim['attributes'][sem] = G.append(doc, binary, doc['accessors'][i], rows)
        G.set_minmax(doc, binary, prim['attributes'][sem])
    ct = 5123 if len(used) < 65536 else 5125
    prim['indices'] = G.append(doc, binary, {'componentType': ct, 'type': 'SCALAR'},
                               remap[T].reshape(-1).astype(np.uint16 if ct == 5123 else np.uint32).reshape(-1, 1))
    mesh['primitives'] = [prim]; counts.append(len(T))
doc, binary = G.compact(doc, binary)
G.write(out, doc, binary)
print('RIGIDPACK', Path(out).name, 'LOD0-3', counts)
