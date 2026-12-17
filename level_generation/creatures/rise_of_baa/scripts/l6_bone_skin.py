#!/usr/bin/env python3
"""Lane L6: Lab mean of the skin-coloured texels (hue -15..45 deg, saturation 0.15..0.85, value 0.12..0.98) of the
LOD0 triangles weighted mostly to bones whose names contain a substring, in a UV-space image (as l6_bone_paint.py).
Shows the body paint's skin tone per body part (face under Head, Hand, Forearm). Usage:
l6_bone_skin.py <family> <bone substring> <image> [<image> ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'rob_crossbowman_claude' / 'scripts'))
from head_skin_grade import color, skin_mask  # noqa: E402

family, sub = sys.argv[1], sys.argv[2]
HERE = CREATURES / f'rob_{family}_claude'
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
names = list(d['joint_names'])
sel = np.array([sub.lower() in n.lower() for n in names])
w = np.zeros(len(d['pos']))
for k in range(d['joints'].shape[1]):
    w += d['weights'][:, k] * sel[d['joints'][:, k]]
tri_sel = w[d['tri']].mean(1) > 0.5
for image in sys.argv[3:]:
    rgba = np.asarray(Image.open(image).convert('RGBA'))
    r = np.load(HERE / 'work' / f'raster{rgba.shape[0]}.npz')
    tid = r['tri_id']
    m = tid >= 0
    m[m] = tri_sel[tid[m]]
    sk = m & skin_mask(rgba)
    lab = color.rgb2lab(rgba[..., :3] / 255.0)[sk]
    rgb = rgba[..., :3][sk].mean(0)
    print(f'{sub} {Path(image).name}: bone texels {int(m.sum())} skin {int(sk.sum())} Lab {lab.mean(0).round(1)} '
          f'RGB {rgb.round().tolist()}')
