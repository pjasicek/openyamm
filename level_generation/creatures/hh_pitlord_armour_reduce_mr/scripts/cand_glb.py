#!/usr/bin/env python3
"""LOD0-only candidate GLB for renders: cand_glb.py <part> <tag> -> work/cand/pl_<part>_<tag>.glb"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_build import build
HERE = Path(__file__).resolve().parents[1]
part, tag = sys.argv[1:3]
d = np.load(HERE / f'work/{part}_{tag}.npz')
(HERE / 'work/cand').mkdir(exist_ok=True)
out = HERE / f'work/cand/pl_{part}_{tag}.glb'
build(HERE / f'work/before/export/pl_{part}.glb', [(d['verts'], d['faces'], d['wuv'])], out)
print('CAND', out, len(d['faces']))
