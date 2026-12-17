"""Draw a creature GLB's LOD0 bind-pose vertices (mesh space, as add_region.py's `bounds` use them) from the front (x/y)
and the side (z/y) with a labelled coordinate grid, each vertex coloured by its base-colour texel, to pick model-space
boxes for add_region.py. Read only.

    mesh_axes.py <model.glb> <out.png> [--mesh 0] [--px 900]"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('out')
ap.add_argument('--mesh', type=int, default=0)
ap.add_argument('--px', type=int, default=900)
ap.add_argument('--box', help='x0,y0,z0,x1,y1,z1: draw only vertices inside (a zoomed view)')
a = ap.parse_args()
doc, binary = xt.read(a.glb)
pts, cols = [], []
for prim in doc['meshes'][a.mesh]['primitives']:
    pos = ar.accessor(doc, binary, prim['attributes']['POSITION'])
    uv = ar.accessor(doc, binary, prim['attributes']['TEXCOORD_0'])
    mat = doc['materials'][prim['material']]
    if 'baseColorTexture' not in mat.get('pbrMetallicRoughness', {}):
        continue                                  # an untextured glow part (the cerberus maws)
    tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
    img = np.asarray(Image.open(io.BytesIO(ar.image_bytes(doc, binary, doc['textures'][tex]['source']))).convert('RGB'))
    h, w = img.shape[:2]
    px = np.clip((uv[:, 0] * w).astype(int), 0, w - 1)
    py = np.clip((uv[:, 1] * h).astype(int), 0, h - 1)
    pts.append(pos)
    cols.append(img[py, px])
pts = np.concatenate(pts)
cols = np.concatenate(cols)
if a.box:
    b = np.array([float(v) for v in a.box.split(',')])
    keep = np.all((pts >= b[:3]) & (pts <= b[3:]), axis=1)
    pts, cols = pts[keep], cols[keep]
lo, hi = pts.min(0), pts.max(0)
print('bounds min', lo.round(3), 'max', hi.round(3))
span = (hi - lo).max()
S = a.px / span
pad = 40
views = [('front x/y', 0, 1), ('side z/y', 2, 1)]
sheet = Image.new('RGB', ((a.px + 2 * pad) * 2, a.px + 2 * pad), (90, 90, 90))
d = ImageDraw.Draw(sheet)
order = np.argsort(pts[:, 2])
for vi, (name, ax, ay) in enumerate(views):
    ox = vi * (a.px + 2 * pad) + pad
    d.text((ox, 5), name, fill=(255, 255, 0))
    step = 10 ** np.floor(np.log10(span / 4))
    for g in np.arange(np.floor(lo[ax] / step) * step, hi[ax] + step, step):
        x = ox + (g - lo[ax]) * S
        d.line([(x, pad), (x, pad + a.px)], fill=(60, 120, 170))
        d.text((x + 2, pad + 2), f'{g:.3g}', fill=(200, 220, 255))
    for g in np.arange(np.floor(lo[ay] / step) * step, hi[ay] + step, step):
        y = pad + a.px - (g - lo[ay]) * S
        d.line([(ox, y), (ox + a.px, y)], fill=(60, 120, 170))
        d.text((ox + 2, y + 2), f'{g:.3g}', fill=(200, 220, 255))
    idx = order if ax == 0 else np.argsort(-pts[:, 0])
    for i in idx:
        x = ox + (pts[i, ax] - lo[ax]) * S
        y = pad + a.px - (pts[i, ay] - lo[ay]) * S
        d.point((x, y), fill=tuple(int(c) for c in cols[i]))
sheet.save(a.out)
print('WROTE', a.out)
