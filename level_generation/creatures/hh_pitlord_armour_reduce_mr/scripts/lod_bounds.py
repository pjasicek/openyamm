#!/usr/bin/env python3
"""Every LOD's bounding box against LOD0 (thin top features, spike tips): lod_bounds.py <glb>...
Prints the largest shrink of any box face per LOD in mm (part/node space)."""
import sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__file__))
import preview
for p in sys.argv[1:]:
    g = preview.glb_pose.Glb(p)
    m0 = next(m for m in g.json['meshes'] if m.get('extras', {}).get('openyamm_lods'))
    chain = [m0] + [g.json['meshes'][i] for i in m0['extras']['openyamm_lods']]
    boxes = []
    for mesh in chain:
        pts = np.concatenate([g.accessor(q['attributes']['POSITION']) for q in mesh['primitives']])
        boxes.append((pts.min(0), pts.max(0)))
    lo0, hi0 = boxes[0]
    out = []
    for lo, hi in boxes[1:]:
        out.append(round(float(max((lo - lo0).max(), (hi0 - hi).max())) * 1000, 1))
    print(p.split('/')[-1], 'LOD0 size mm', ((hi0 - lo0) * 1000).round(0).tolist(), 'max shrink per LOD1-3 mm', out)
