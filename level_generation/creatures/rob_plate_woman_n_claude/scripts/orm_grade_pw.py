"""Metal grade of one tier's metal-roughness map (2026-12-11, value against Maestro's stand frames in the review viewer,
value_vs_maestro.py, target 0.9-1.05): Meshy's metallic near 1 on low roughness rendered the plates as a dark mirror
(v2: C 1.47 and black with gold, B 1.12; A 0.91 kept). Metallic x M and roughness floored at R, from the map compose_pw.py
wrote (kept once as textures/pw_<t>_metal_rough_meshy_1k.png, so a rerun grades from it, never twice). Trials on the
v2 viewer GLBs (work/grade/, scripts/value_try.sh): B M 0.85 R 100 -> 1.02; C M 0.7 R 110 -> 0.96 (0.85/100 1.11,
0.5/128 0.85). Run head_set_pw.py <t> afterwards: the head set re-samples this map.
Usage: orm_grade_pw.py <t> <M> <R>"""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image

T = Path(__file__).resolve().parents[1] / 'textures'
t, M, R = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
cur, keep = T / f'pw_{t}_metal_rough_1k.png', T / f'pw_{t}_metal_rough_meshy_1k.png'
if not keep.exists():
    shutil.copy(cur, keep)
o = np.asarray(Image.open(keep).convert('RGB')).astype(np.float32)
o[..., 2] *= M; o[..., 1] = np.maximum(o[..., 1], R)
Image.fromarray(np.clip(o + 0.5, 0, 255).astype(np.uint8)).save(cur)
print(f'ORMGRADE {t}: metallic x {M}, roughness >= {R}: metal median {np.median(o[..., 2]):.0f}, '
      f'rough median {np.median(o[..., 1]):.0f}')
