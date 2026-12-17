"""Meshy views for a tier whose masters already carry no back part (tiers B and C, review round 4): copy 01-04 with
the RGB of fully transparent pixels zeroed. Usage: copy_views.py <tier masters dir> <out dir>"""
import sys, os, json, hashlib
import numpy as np
from PIL import Image

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
log = {}
for name in ('01_front.png', '02_back.png', '03_left.png', '04_right.png'):
    a = np.array(Image.open(os.path.join(src, name)).convert('RGBA'))
    clear = a[..., 3] == 0
    dirty = int((clear & (a[..., :3].max(-1) > 0)).sum())
    a[clear, :3] = 0
    Image.fromarray(a, 'RGBA').save(os.path.join(out, name))
    log[name] = {'size': list(a.shape[:2]), 'zeroed_px': dirty, 'opaque_px': int((a[..., 3] > 0).sum()),
                 'source_sha256': hashlib.sha256(open(os.path.join(src, name), 'rb').read()).hexdigest()}
    print(name, log[name])
json.dump(log, open(os.path.join(out, 'copy_views.json'), 'w'), indent=1)
