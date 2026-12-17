#!/usr/bin/env python3
"""Body upload without the cape (Outlaw step 4, 2026-12-11: tiers A and B lose the cloak): the body upload
texturing/uv_rob1_body_upload.glb (LOD0 body primitive on the rob1 layout, the same 8128 triangles in the same order as
the base's Thief #0) minus the cape triangles of scripts/cloak_cut.py (computed on rob.json "before_glb", which has
the skin) and the vertices only they use. The hood and short mantle stay; UVs, positions and normals are untouched (Meshy original UV).
Usage (project folder): nocloak_upload.py [<out glb>]   (default texturing/uv_rob1_body_nocloak_upload.glb)"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
from glb import Glb  # noqa: E402
from cloak_cut import cape_masks  # noqa: E402

CFG = json.load(open(HERE / 'rob.json'))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'texturing' / 'uv_rob1_body_nocloak_upload.glb'
src = Glb(str(HERE / CFG['before_glb']))
cape = cape_masks(src)[(0, 0)]
pr0 = src.doc['meshes'][0]['primitives'][0]
P0 = src.accessor(pr0['attributes']['POSITION']).astype(float)
T0 = src.accessor(pr0['indices']).reshape(-1, 3)

up = Glb(str(HERE / CFG['upload']))
pr = up.doc['meshes'][0]['primitives'][0]
P = up.accessor(pr['attributes']['POSITION']).astype(float)
T = up.accessor(pr['indices']).reshape(-1, 3)
assert len(T) == len(T0), (len(T), len(T0))
c0 = P0[T0].mean(1)
c1 = P[T].mean(1)
err = np.abs(c0 - c1).max()
assert err < 1e-4, f'upload triangles differ from the base LOD0 order (max centroid error {err})'
keep = T[~cape]
used, remap = np.unique(keep, return_inverse=True)       # vertices of the cape only go too (no stray points)
for name, acc in pr['attributes'].items():
    up.set_accessor(acc, up.accessor(acc)[used])
up.set_accessor(pr['indices'], remap.reshape(-1))
up.save(str(out))
print(f'upload triangles {len(T)}, cape removed {int(cape.sum())}, kept {len(keep)}; vertices {len(P)} -> '
      f'{len(used)} (centroid match {err:.1e} m) -> {out}')
