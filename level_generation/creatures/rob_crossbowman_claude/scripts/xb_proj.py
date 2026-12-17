#!/usr/bin/env python3
"""Crossbowman (lane L6b): L1's painted helmet views (references_hd/helmets/<set>/0[0-4]_*.png, painted over the
renders of work/l6b/renders_v2/<set>/: same orthographic cameras, cameras.json) projected onto a shell's UV chart.

Per texel of the part's UV layout (work/l6b/parts/<part>_uv.glb, bind pose, glTF coordinates; Blender's are x, -z, y):
its point and normal (barycentric); per view, the pixel it lands on; the texel is seen by a view when the render's ID
mask (<view>_id.png) shows this part's ID colour there (the ID render is the same geometry: the head, coif and the
other parts occlude exactly as they did) and the texel faces the camera (cos > 0.1). Colour: the views that see it,
weighted cos^4 (the squarest view dominates, no ghosting from the slightly different paint of two views at grazing
angles). Texels no view sees take their nearest seen texel's colour within the chart (gutter fill), then the whole
map is dilated so mip levels do not pull in black.
Writes references_hd/helmets/<part>_basecolor.png (1024 px), read by xb_attach.py. Prints the share of texels seen.
Usage: xb_proj.py <part> <set>          e.g. xb_proj.py helm_a a_head"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

SIZE = 1024
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
part, vset = sys.argv[1], sys.argv[2]
RD = HERE / 'work' / 'l6b' / 'renders_v2' / vset
MD = HERE / 'references_hd' / 'helmets' / vset
cams = json.load(open(RD / 'cameras.json'))
idc = np.array(cams['id_colours'][part], float) * 255

g = Glb(HERE / 'work' / 'l6b' / 'parts' / f'{part}_uv.glb')
pr = g.json['meshes'][0]['primitives'][0]
P = np.asarray(g.accessor(pr['attributes']['POSITION']), float)
N = np.asarray(g.accessor(pr['attributes']['NORMAL']), float)
UV = np.asarray(g.accessor(pr['attributes']['TEXCOORD_0']), float)
T = np.asarray(g.accessor(pr['indices'])).astype(np.int64).reshape(-1, 3)
Pb = np.c_[P[:, 0], -P[:, 2], P[:, 1]]
Nb = np.c_[N[:, 0], -N[:, 2], N[:, 1]]

# texels: rasterise each triangle in UV space, barycentric point and normal
tx, ty, tp, tn = [], [], [], []
for a, b, c in T:
    uv = UV[[a, b, c]] * SIZE
    x0, y0 = np.floor(uv.min(0)).astype(int)
    x1, y1 = np.ceil(uv.max(0)).astype(int)
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    px = np.c_[xs.ravel() + 0.5, ys.ravel() + 0.5]
    M = np.array([uv[1] - uv[0], uv[2] - uv[0]]).T
    if abs(np.linalg.det(M)) < 1e-9:
        continue
    l12 = np.linalg.solve(M, (px - uv[0]).T).T
    w = np.c_[1 - l12.sum(1), l12]
    inside = (w >= -1e-3).all(1)
    if not inside.any():
        continue
    w = w[inside]
    tx.append(xs.ravel()[inside])
    ty.append(ys.ravel()[inside])
    tp.append(w @ Pb[[a, b, c]])
    tn.append(w @ Nb[[a, b, c]])
tx, ty = np.concatenate(tx).clip(0, SIZE - 1), np.concatenate(ty).clip(0, SIZE - 1)
tp, tn = np.concatenate(tp), np.concatenate(tn)
tn /= np.linalg.norm(tn, axis=1, keepdims=True)

acc = np.zeros((len(tp), 3))
wsum = np.zeros(len(tp))
res = cams['resolution']
for v in VIEWS:
    cam = cams['cameras'][v]
    loc, f = np.array(cam['location']), np.array(cam['view_dir'], float)
    f /= np.linalg.norm(f)
    zc = -f
    up = np.array([0.0, 0.0, 1.0])
    yc = up - zc * (up @ zc)
    yc /= np.linalg.norm(yc)
    xc = np.cross(yc, zc)
    sc = res / cam['ortho_scale']
    d = tp - loc
    px = (d @ xc * sc + res / 2).astype(int).clip(0, res - 1)
    py = (res / 2 - d @ yc * sc).astype(int).clip(0, res - 1)
    idm = np.asarray(Image.open(RD / f'{v}_id.png').convert('RGBA'), float)
    own = (np.abs(idm[..., :3] - idc).max(-1) < 40) & (idm[..., 3] > 128)
    own = ndimage.binary_erosion(own, iterations=2)
    master = np.asarray(Image.open(MD / f'{v}.png').convert('RGBA'), float)
    cos = tn @ (-f)
    ok = own[py, px] & (cos > 0.1) & (master[py, px, 3] > 128)
    wv = np.where(ok, cos.clip(0, 1) ** 4, 0.0)
    acc += wv[:, None] * master[py, px, :3]
    wsum += wv
seen = wsum > 0
print(f'PROJ {part} from {vset}: {len(tp)} texels, seen {seen.mean():.3f}')
img = np.zeros((SIZE, SIZE, 3))
have = np.zeros((SIZE, SIZE), bool)
img[ty[seen], tx[seen]] = acc[seen] / wsum[seen, None]
have[ty[seen], tx[seen]] = True
# fill: unseen texels and the gutter from the nearest seen texel
_, (iy, ix) = ndimage.distance_transform_edt(~have, return_indices=True)
img = img[iy, ix]
out = HERE / 'references_hd' / 'helmets' / f'{part}_basecolor.png'
Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(out)
print('WROTE', out)
