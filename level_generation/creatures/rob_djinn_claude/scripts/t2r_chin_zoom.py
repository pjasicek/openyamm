"""T2R goatee split (lane B1): close-up of the chin of a GLB's colour mesh (default Body.002), painter's-algorithm
triangles in front, three-quarter, profile and under views, coloured by the base colour texture at the triangle
centre (tier A material) or by a highlight set.
Usage: t2r_chin_zoom.py <glb> <out png> [--mesh NAME] [--hl tri_ids.npy] [--wire] [--hide hl] [--box y0 y1 half]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402


def arg(name, default=None, n=1):
    if name in sys.argv:
        i = sys.argv.index(name)
        return sys.argv[i + 1:i + 1 + n] if n > 1 else sys.argv[i + 1]
    return default


src, out = sys.argv[1], sys.argv[2]
mesh_name = arg('--mesh', 'Body.002')
g = Glb(src)
doc = g.doc
mi = [i for i, m in enumerate(doc['meshes']) if m.get('name') == mesh_name][0]
tris, poss, uvs, mats = [], [], [], []
off = 0
for pr in doc['meshes'][mi]['primitives']:
    p = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    t = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    tris.append(t + off)
    poss.append(p)
    uvs.append(g.accessor(pr['attributes']['TEXCOORD_0']).astype(np.float64))
    mats.append(np.full(len(t), pr['material']))
    off += len(p)
tri, pos, uv, mat = np.concatenate(tris), np.concatenate(poss), np.concatenate(uvs), np.concatenate(mats)
imgs = {}


def colour(t):
    m = int(mat[t])
    if m not in imgs:
        md = doc['materials'][m]
        ti = md['pbrMetallicRoughness']['baseColorTexture']['index']
        imgs[m] = np.asarray(g.image(doc['textures'][ti]['source']).convert('RGB'))
    im = imgs[m]
    c = uv[tri[t]].mean(0)
    x = int(np.clip(c[0] % 1.0 * im.shape[1], 0, im.shape[1] - 1))
    y = int(np.clip(c[1] % 1.0 * im.shape[0], 0, im.shape[0] - 1))
    return tuple(int(v) for v in im[y, x])


hl = set(np.load(arg('--hl')).tolist()) if arg('--hl') else set()
hide_hl = arg('--hide') == 'hl'
box = arg('--box', ['1.66', '1.87', '0.11'], 3)
y0, y1, half = float(box[0]), float(box[1]), float(box[2])
cen = pos[tri].mean(1)
sel = np.nonzero((cen[:, 1] > y0) & (cen[:, 1] < y1) & (np.abs(cen[:, 0]) < half) & (cen[:, 2] > -0.02))[0]
if hide_hl:
    sel = np.array([t for t in sel if t not in hl])
views = [('front', 0.0), ('three-quarter', 40.0), ('profile', 90.0), ('under', None)]
S = 600
img = Image.new('RGB', (S * len(views), S + 24), (60, 62, 66))
dr = ImageDraw.Draw(img)
mid = np.array([0.0, (y0 + y1) / 2, 0.08])
span = max(y1 - y0, 2 * half) * 1.1
light = np.array([0.3, 0.5, 0.8])
light /= np.linalg.norm(light)
for k, (name, deg) in enumerate(views):
    if deg is None:
        # from below and in front, looking up 50 degrees
        a = np.radians(50)
        R = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
    else:
        a = np.radians(deg)
        R = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]])
    q = (pos - mid) @ R.T
    nrm = np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    order = sel[np.argsort(q[tri[sel]][..., 2].mean(1))]
    for t in order:
        if nrm[t, 2] <= 0:
            continue
        shade = 0.35 + 0.65 * max(0.0, float(nrm[t] @ light))
        if t in hl and not hide_hl:
            base = (230, 120, 40)
        elif arg('--clay') is not None:
            base = (200, 196, 188)
        else:
            base = colour(t)
        c = tuple(int(v * shade) for v in base)
        pts = [(k * S + S / 2 + v[0] / span * S, 24 + S / 2 - v[1] / span * S) for v in q[tri[t]]]
        dr.polygon(pts, fill=c, outline=(0, 0, 0) if '--wire' in sys.argv else None)
    dr.text((k * S + 8, 4), f'{name}', fill=(255, 255, 255))
img.save(out)
print('wrote', out, 'tris drawn', len(sel))
