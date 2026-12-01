#!/usr/bin/env python3
"""Bounding boxes of every LOD of a rigid attachment (mm), against its LOD0. Usage: prop_bounds.py <glb>..."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio
for p in sys.argv[1:]:
    d, b = bglbio.read(p); m0 = d['nodes'][0]['mesh']
    lv = [m0] + d['meshes'][m0]['extras']['openyamm_lods']
    B = [np.concatenate([q['POSITION'] for q in bglbio.prims(d, b, i)]) for i in lv]
    lo0, hi0 = B[0].min(0), B[0].max(0)
    print(Path(p).name, 'LOD0 size mm', ((hi0 - lo0) * 1000).round(1), '| LOD1-3 max bound loss mm',
          [float(np.maximum(lo - lo0, hi0 - hi).max().round(4) * 1000) for lo, hi in ((x.min(0), x.max(0)) for x in B[1:])])
