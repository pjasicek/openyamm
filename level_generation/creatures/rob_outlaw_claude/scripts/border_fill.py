#!/usr/bin/env python3
"""Pale seams after the texel edits (found on the grip close-ups, 2026-12-11): hands_tone.py, skin_grade.py and
hood_lining.py edit the texels whose CENTRE lies in a selected triangle (work/raster2048.npz, head1_raster1024.npz),
but gutter_fill.py counts a texel as island when any triangle touches it, so the chart-border texels kept the old
paint and bilinear lookups at the seams read it: dashed pale lines along the UV seams of A's and B's hands and B's
hood lining (A body +78 luminance on the arm borders, B body +27, B head +45).

Fix, last of the texel edits (before build_candidate.sh): on the body (layout work/uv_rob1.npz, raster2048) or head
(work/uv_head1.npz, head1_raster1024) paint of each tier, every texel a triangle touches (gutter_fill's conservative
coverage) whose centre is in no triangle takes the colour of the nearest texel centred in a triangle.
Usage (project folder): border_fill.py body|head <tier> [...]   (--check: report only)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
from gutter_fill import coverage  # noqa: E402

SETS = {'body': ('work/uv_rob1.npz', 'work/raster2048.npz', 'textures/rob_{t}_raw_graded.png'),
        'head': ('work/uv_head1.npz', 'work/head1_raster1024.npz', 'textures/rob_head_{t}_raw_graded.png')}
args = [a for a in sys.argv[1:] if not a.startswith('--')]
layout, raster, pattern = SETS[args[0]]
uv = np.load(HERE / layout)['uv']
tri = np.load(HERE / raster)['tri_id']
H, W = tri.shape
centre = tri >= 0
border = coverage(uv, H, W) & ~centre
_, (iy, ix) = ndimage.distance_transform_edt(~centre, return_indices=True)
for t in args[1:]:
    p = HERE / pattern.format(t=t)
    col = np.asarray(Image.open(p).convert('RGB')).copy()
    assert col.shape[:2] == (H, W), (p, col.shape)
    near = col[iy, ix]
    Y = lambda c: c.astype(np.float64) @ np.array([0.2126, 0.7152, 0.0722])  # noqa: E731
    diff = Y(col[border]) - Y(near[border])
    print(f'{args[0]} {t}: {int(border.sum())} border texels; luminance minus nearest centred texel: mean '
          f'{diff.mean():+.1f}, > 30 brighter {int((diff > 30).sum())}, > 30 darker {int((diff < -30).sum())}')
    if '--check' not in sys.argv:
        col[border] = near[border]
        Image.fromarray(col).save(p)
        print('WROTE', p)
