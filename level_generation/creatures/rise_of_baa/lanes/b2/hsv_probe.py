"""Lane B2: hue/saturation/value percentiles of a family's graded paint per dominant-bone group, to set region
rules (b2_regions.py, scripts/tier_regions.json). Groups by bone-name substrings given as name=sub1+sub2 ...
Usage: hsv_probe.py <family> <paint letter, or a png on the layout> <group=sub+sub> [...] [--cfg texpass.json]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
args = [a for a in sys.argv[1:] if not a.startswith('--cfg')]
cfg = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--cfg=')), 'texpass.json')
family, paint = args[:2]
HERE = CREATURES / f'rob_{family}_claude'
layout_path = HERE / json.loads((HERE / cfg).read_text())['layout']
before = json.loads((HERE / cfg).read_text()).get('before', 'work/lod0_before.npz')
r = np.load(HERE / 'work' / f'raster2048_{layout_path.stem}.npz')
tri = r['tri_id']
d = np.load(HERE / before)
names = d['joint_names']
dom = d['joints'][np.arange(len(d['joints'])), np.argmax(d['weights'], 1)]
tri_bone = names[dom[d['tri'][:, 0]]]
img = Image.open(paint if paint.endswith('.png') else HERE / 'textures' / f'rob_{paint}_raw_graded.png').convert('RGB').resize((2048, 2048))
hsv = np.asarray(img.convert('HSV'), np.float64) / 255
cov = tri >= 0
for spec in args[2:]:
    gname, subs = spec.split('=', 1)
    subs = subs.split('+')
    ok_tri = np.array([any(s.lower() in str(b).lower() for s in subs) for b in tri_bone])
    sel = cov & ok_tri[np.maximum(tri, 0)]
    if not sel.any():
        print(gname, 'no texels')
        continue
    h, s, v = hsv[sel][:, 0] * 360, hsv[sel][:, 1], hsv[sel][:, 2]
    q = lambda a: ' '.join(f'{x:.2f}' for x in np.percentile(a, [5, 25, 50, 75, 95]))
    hh = np.histogram(h, bins=12, range=(0, 360))[0]
    print(f'{gname}: {int(sel.sum())} texels | S p5..p95 {q(s)} | V {q(v)} | hue hist/30deg {list(hh)}')
