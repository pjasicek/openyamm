#!/usr/bin/env python3
"""Per colour LOD and shadow LOD of every mesh node: triangles and the bind-pose bounding box shortfall against LOD0
(mm; the coarsest LOD's bounds feed picking, and a lost top feature lowers the native-height checks). Height = max y.
    lod_bounds.py <glb> ...   (hh_tyrant_armour_reduce_mr/scripts/lod_bounds.py, extended to shadow chains)"""
import sys
from pathlib import Path
import numpy as np
import cape_lib  # noqa: F401
from xeen_tiers import read
from swap_cape import raw
for f in sys.argv[1:]:
    doc, b = read(f)
    for node in doc['nodes']:
        if 'mesh' not in node:
            continue
        m0 = node['mesh']; ex = doc['meshes'][m0].get('extras') or {}
        for label, chain in (('colour', [m0] + ex.get('openyamm_lods', [])), ('shadow', ex.get('openyamm_shadow_lods', []))):
            if not chain:
                continue
            boxes, counts = [], []
            for i in chain:
                pts = np.concatenate([raw(doc, b, p['attributes']['POSITION'])[np.unique(raw(doc, b, p['indices']))]
                                      for p in doc['meshes'][i]['primitives']])
                boxes.append((pts.min(0), pts.max(0)))
                counts.append(sum(raw(doc, b, p['indices']).size // 3 for p in doc['meshes'][i]['primitives']))
            lo0, hi0 = boxes[0] if label == 'colour' else boxes[0]
            short = [max(float((lo - lo0).max()), float((hi0 - hi).max())) * 1000 for lo, hi in boxes]
            print('%-24s %-6s tris %s  height %s  bbox shortfall vs level 0 (mm) %s' % (
                Path(f).name, label, counts, ' '.join('%.4f' % hi[1] for lo, hi in boxes),
                ' '.join('%.1f' % s for s in short[1:])))
