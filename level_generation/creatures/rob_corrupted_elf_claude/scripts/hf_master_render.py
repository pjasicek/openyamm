"""Head-fix lane: the base renders Codex paints the head masters on (paint-only masters over our own geometry), from the
exact meshes uploaded to Meshy, orthographic, soft light, transparent background, 2x supersampled, colour-coded:
skin, the scalp (A: under the hair; B: the hood's dark red lining cap; C: blond hair under the hood), A's hair and ears.
Views 01_front, 02_back, 03_left (his left side: he faces image left), 04_right (he faces image right) and
00_three_quarter (his right side, 40 degrees). cameras.json beside them.
Usage: hf_master_render.py <tier a|b|c> <head_w npz> <hairears_w npz> <out dir> [--res 1024] [--span 0.34]
       [--centre -0.007,1.455,0.02] [--hairline spec as hf_hair.py]"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hf_raster as HR  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('tier')
ap.add_argument('head')
ap.add_argument('hair')
ap.add_argument('out')
ap.add_argument('--res', type=int, default=1024)
ap.add_argument('--span', type=float, default=0.34)
ap.add_argument('--centre', default='-0.007,1.455,0.02')
ap.add_argument('--x0', type=float, default=-0.007)
ap.add_argument('--zc', type=float, default=0.015)
ap.add_argument('--hairline', default='0:1.530,30:1.527,55:1.512,72:1.497,95:1.497,105:1.462,180:1.462')
a = ap.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
SKIN = np.array([226, 186, 158.0])
SCALP = {'a': np.array([196, 160, 98.0]), 'b': np.array([112, 28, 32.0]), 'c': np.array([196, 160, 98.0])}[a.tier]
HAIR = np.array([196, 160, 98.0])
HLx = np.array([float(kv.split(':')[0]) for kv in a.hairline.split(',')])
HLy = np.array([float(kv.split(':')[1]) for kv in a.hairline.split(',')])


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


h = np.load(a.head)
HP, HT = h['P'].astype(float), h['T'].astype(int)
phi = np.degrees(np.arctan2(HP[:, 0] - a.x0, HP[:, 2] - a.zc))
f = HP[:, 1] - np.interp(np.abs(phi), HLx, HLy)
w = smoothstep(-0.002, 0.004, f)
# B and C: the hood covers the neck's back and sides; the coif reaches down behind the ears there too
vcol = SKIN[None] * (1 - w[:, None]) + SCALP[None] * w[:, None]
items = [{'P': HP, 'T': HT, 'vcol': vcol}]
if a.tier == 'a':
    r = np.load(a.hair)
    RP, RT, part = r['P'].astype(float), r['T'].astype(int), r['part']
    vc = np.tile(HAIR, (len(RP), 1))
    ear_v = np.unique(RT[part == 1])
    vc[ear_v] = SKIN
    items.append({'P': RP, 'T': RT, 'vcol': vc})
C = [float(v) for v in a.centre.split(',')]
views = {'00_three_quarter': 40, '01_front': 0, '02_back': 180, '03_left': 90, '04_right': -90}
cams = {}
for name, ang in views.items():
    col, al = HR.render(items, ang, a.res * 2, a.span, C, light=(-0.25, 0.45, 0.85), alpha=True, amb=0.62, key=0.45)
    rgba = np.dstack([col, (al * 255).astype(np.uint8)])
    im = Image.fromarray(rgba, 'RGBA').resize((a.res, a.res), Image.LANCZOS)
    arr = np.asarray(im).copy()
    arr[arr[..., 3] < 16] = 0
    Image.fromarray(arr, 'RGBA').save(out / f'{name}.png')
    th = math.radians(ang)
    cams[name] = {'angle_deg': ang, 'view_dir_gltf': [-math.sin(th), 0.0, -math.cos(th)]}
json.dump({'tier': a.tier, 'res': a.res, 'span_m': a.span, 'centre_gltf': C, 'orthographic': True,
           'note': 'hf_raster: model turned by angle about y, camera on +z looking -z; image right = rotated +x',
           'cameras': cams}, open(out / 'cameras.json', 'w'), indent=1)
print('WROTE', out)
