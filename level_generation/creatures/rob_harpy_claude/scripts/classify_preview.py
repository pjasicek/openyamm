"""Preview add_region-style HSV classes on a dumped base-colour atlas: each class painted in its own colour over the
darkened atlas, with its share of the atlas printed. Read only.

    classify_preview.py <base.png> <out.png> '<json list of [name, {"hue":[..],"sat":[..],"val":[..]}]>' [--half W]"""
import json
import sys

import numpy as np
from PIL import Image

base = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float64) / 255
hsv = np.asarray(Image.open(sys.argv[1]).convert('RGB').convert('HSV'), np.float64) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
classes = json.loads(sys.argv[3])
pal = [(255, 0, 0), (0, 255, 0), (0, 80, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255), (255, 128, 0)]
vis = (base * 0.3 * 255).astype(np.uint8)
for i, (name, r) in enumerate(classes):
    hl, hh = r.get('hue', [0, 360]); sl, sh = r.get('sat', [0, 1]); vl, vh = r.get('val', [0, 1])
    hue_ok = (h >= hl) & (h <= hh) if hl <= hh else (h >= hl) | (h <= hh)
    sel = hue_ok & (s >= sl) & (s <= sh) & (v >= vl) & (v <= vh)
    vis[sel] = pal[i % len(pal)]
    print(f'{name}: {sel.mean() * 100:.1f} % of the atlas')
Image.fromarray(vis).save(sys.argv[2])
print('WROTE', sys.argv[2])
