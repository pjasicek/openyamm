#!/usr/bin/env python3
"""Lane L6: crop of a family's head texture around its eye shells (l6_head_touch.eye_texels), with the eye mask
outlined, scaled x4. Usage: l6_eye_crop.py <family> <tier> <max component m> <out png> [texture name]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
fam, tier, ext, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
name = sys.argv[5] if len(sys.argv) > 5 else f'rob_head_{tier}_raw_graded.png'
sys.argv = [sys.argv[0], fam, tier]
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location('touch_mod', Path(__file__).with_name('l6_head_touch.py'))
src = Path(__file__).with_name('l6_head_touch.py').read_text().replace('\nmain()\n', '\n')
mod = {'__file__': str(Path(__file__).with_name('l6_head_touch.py')), '__name__': 'touch_mod'}
exec(compile(src, 'l6_head_touch.py', 'exec'), mod)
eye, n = mod['eye_texels'](ext)
img = np.asarray(Image.open(CREATURES / f'rob_{fam}_claude' / 'textures' / name).convert('RGB'))
ys, xs = np.nonzero(eye)
y0, y1, x0, x1 = max(ys.min() - 8, 0), ys.max() + 8, max(xs.min() - 8, 0), xs.max() + 8
crop = img[y0:y1, x0:x1].copy()
edge = eye[y0:y1, x0:x1] & ~np.pad(eye[y0:y1, x0:x1], 1)[1:-1, 1:-1].__and__(True)
Image.fromarray(crop).resize(((x1 - x0) * 4, (y1 - y0) * 4), Image.NEAREST).save(out)
print('WROTE', out, 'box', (x0, y0, x1, y1), 'eye tris', n)
