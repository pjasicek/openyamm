#!/usr/bin/env python3
"""Per LOD of each fitted part: triangles and how far its bounding box falls short of LOD0's on any side (mm of the
fitted model; the coarsest LOD's bounds feed picking): lod_bounds.py <glb>..."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose
for f in sys.argv[1:]:
    g = glb_pose.Glb(f)
    m0 = g.json['nodes'][0]['mesh']
    chain = [m0] + (g.json['meshes'][m0].get('extras') or {}).get('openyamm_lods', [])
    boxes, counts = [], []
    for i in chain:
        pts = np.concatenate([g.accessor(p['attributes']['POSITION']) for p in g.json['meshes'][i]['primitives']])
        boxes.append((pts.min(0), pts.max(0)))
        counts.append(sum(g.accessor(p['indices']).size // 3 for p in g.json['meshes'][i]['primitives']))
    lo0, hi0 = boxes[0]
    short = [max(float((lo - lo0).max()), float((hi0 - hi).max())) * 1000 for lo, hi in boxes]
    print(f'{Path(f).name:26s} tris {counts}  bbox shortfall vs LOD0 (mm) ' + ' '.join(f'{s:.1f}' for s in short[1:]))
