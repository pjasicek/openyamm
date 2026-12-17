#!/usr/bin/env python3
"""The Outlaw's hands per tier (L1, 2026-12-11: references_hd/head/[tier_b|tier_c]/hands_ref.png, 3x crops of the
body masters' hands: A and B bare skin under brown bracers, C black gloves). The MPFB hands live in the body set and
Meshy paints them near white (as in the rebuild, mm6_thf_rebuild_claude: "hands toned to the face's skin"). After
compose_tier.py, on textures/rob_<t>_raw_graded.png: texels of hand triangles (layout raster; triangles whose three
corners are dominated by the hand, finger, thumb or digit joints) get the reference's colour: the median of the
reference's skin (A, B: saturation 0.18-0.6, value > 0.45, hue 5-40 deg) or glove (C: value 0.06-0.45, saturation
< 0.25) pixels, times the texel's own relative lightness (value / the hand texels' median) to the power DETAIL,
feathered 2 px into the neighbouring texels of the wrist.
Usage (project folder): hands_tone.py <tier> [...]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
CFG = json.load(open(HERE / 'rob.json'))
DETAIL = {'a': 0.7, 'b': 0.7, 'c': 1.0}
REF = {'a': HERE / 'references_hd/head/hands_ref.png', 'b': HERE / 'references_hd/head/tier_b/hands_ref.png',
       'c': HERE / 'references_hd/head/tier_c/hands_ref.png'}
KEYS = ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')

d = np.load(HERE / 'work' / 'lod0_before.npz')
jn = d['joint_names']
dom = jn[d['joints'][np.arange(len(d['joints'])), np.argmax(d['weights'], 1)]]
is_hand = np.array([any(k in str(n) for k in KEYS) and 'Ybase' not in str(n) for n in dom])
lay = np.load(HERE / CFG['layout'])
hand_tri = is_hand[d['tri']].all(1)
r = np.load(HERE / 'work' / 'raster2048.npz')
tri = r['tri_id']
cov = tri >= 0
mask = np.zeros(tri.shape, bool)
mask[cov] = hand_tri[tri[cov]]
print('hand triangles', int(hand_tri.sum()), 'of', len(hand_tri), 'texels', int(mask.sum()))


def hsv(rgb):
    img = Image.fromarray(np.clip(rgb * 255, 0, 255).round().astype(np.uint8)).convert('HSV')
    return np.asarray(img, np.float64) / 255


for t in sys.argv[1:]:
    ref = np.asarray(Image.open(REF[t]).convert('RGB'), np.float64) / 255
    h = hsv(ref)
    if t == 'c':
        sel = (h[..., 2] > 0.06) & (h[..., 2] < 0.45) & (h[..., 1] < 0.25)
    else:
        hue = h[..., 0] * 360
        sel = (h[..., 1] > 0.18) & (h[..., 1] < 0.6) & (h[..., 2] > 0.45) & (hue > 5) & (hue < 40)
    target = np.median(ref[sel], 0)
    p = HERE / 'textures' / f'rob_{t}_raw_graded.png'
    col = np.asarray(Image.open(p).convert('RGB'), np.float64) / 255
    v = col.max(-1)
    rel = np.clip(v / max(float(np.median(v[mask])), 1e-4), 0.2, 2.5) ** DETAIL[t]
    new = np.clip(target[None, None] * rel[..., None], 0, 1)
    w = ndimage.gaussian_filter(mask.astype(np.float64), 1.0)
    w = np.where(mask, 1.0, np.where(ndimage.binary_dilation(mask, iterations=2) & cov, w, 0.0))
    out = col * (1 - w[..., None]) + new * w[..., None]
    Image.fromarray(np.clip(out * 255, 0, 255).round().astype(np.uint8)).save(p)
    print(f'{t}: reference pixels {int(sel.sum())}, hand colour {np.round(target * 255).astype(int).tolist()}, '
          f'paint median before {np.round(np.median(col[mask], 0) * 255).astype(int).tolist()} after '
          f'{np.round(np.median(out[mask], 0) * 255).astype(int).tolist()}')
