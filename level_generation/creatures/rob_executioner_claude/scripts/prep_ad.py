#!/usr/bin/env python3
"""Archdevil Meshy uploads from the gated masters (coordinator + reviewers r2/r3, 2026-12-11):
- alpha < 16 -> 0 (00 carries a red low-alpha halo and ~8k haze pixels; every view has alpha 1-3 haze),
  alpha >= 240 -> 255, RGB zeroed under alpha 0;
- the halo: partial-alpha pixels (16..239) more than 3 px from the solid figure (alpha >= 240) are cleared too, so
  the Smart Topology silhouette is the figure's (the coil openings inside the horns are real and stay open).
- one skin tone: the profiles 03/04 (body, ~6-12 % brighter red than 01) and the head views 02-04 get a per-channel
  gain on their skin (red-dominant, opaque, soft-edged mask) so the skin median matches the matching 01_front's.
Writes the body views to <out>/ and the head views (head/clean 01-04 only; 00 is reference) to <out>/head/.
(scripts/prep_uploads.py is the devil's copy, not used here.)
Args: <references_hd dir> <out dir>"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
(out / 'head').mkdir(exist_ok=True)
jobs = [(src / f'{n}.png', out / f'{n}.png') for n in
        ('00_three_quarter', '01_front', '02_back', '03_left', '04_right')]
jobs += [(src / 'head' / 'clean' / f'{n}.png', out / 'head' / f'{n}.png') for n in
         ('01_front', '02_back', '03_left', '04_right')]
rep = {}


def skin(a):
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    return (al == 255) & (r > 90) & (r > 1.6 * g) & (r > 1.6 * b)


ref = {}
for s, d in jobs:
    a = np.asarray(Image.open(s).convert('RGBA')).astype(np.float32)
    al = a[..., 3]
    before = {'haze_lt16': int(((al > 0) & (al < 16)).sum()), 'partial': int(((al > 0) & (al < 240)).sum())}
    solid = (al >= 240).astype(np.uint8) * 255
    near = np.asarray(Image.fromarray(solid).filter(ImageFilter.MaxFilter(7))) > 0   # within 3 px of the figure
    al = np.where(al >= 240, 255, al)
    al = np.where(al < 16, 0, al)
    al = np.where((al < 255) & ~near, 0, al)
    a[..., 3] = al
    key = 'head' if 'head' in str(d.relative_to(out)) else 'body'
    m = skin(a)
    if d.name == '01_front.png':
        ref[key] = np.median(a[m][:, :3], 0)
    elif d.name in ('03_left.png', '04_right.png') or (key == 'head' and d.name == '02_back.png'):
        med = np.median(a[m][:, :3], 0); gain = ref[key] / np.maximum(med, 1)
        w = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., None] / 255
        a[..., :3] = a[..., :3] * (1 - w) + np.clip(a[..., :3] * gain, 0, 255) * w
        before['skin_gain'] = gain.round(3).tolist()
    a[..., :3][al == 0] = 0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(d)
    rep[str(d.relative_to(out))] = dict(before, after_partial=int(((al > 0) & (al < 255)).sum()),
                                         solid=int((al == 255).sum()), size=list(al.shape[::-1]))
json.dump(rep, open(out / 'prep_report.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
