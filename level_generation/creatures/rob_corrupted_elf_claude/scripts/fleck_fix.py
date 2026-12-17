"""Corrupted Elf C: the blond fleck on the left side of the neck under the jaw (body_head_paint.py's --fill3d copied
the hair lock's colour onto neck texels no master saw). Body texels whose surface lies in a box (glTF metres) and whose
colour is hair-like (Lab b* above the skin's by --db or more) take the colour of the nearest skin texel in 3D (in the
box, not hair-like) plus their own fine detail. Writes <out png> and <out png>_fix.png (before/after crops of the box's
texels' bounding square).

Usage: fleck_fix.py <viewer glb> <head paint png> <out png> --box x0,x1,y0,y1,z0,z1 [--db 8]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import labcolor  # noqa: E402
import proj_views as pv  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('png')
ap.add_argument('out')
ap.add_argument('--box', required=True)
ap.add_argument('--db', type=float, default=8.0)
args = ap.parse_args()
box = [float(v) for v in args.box.split(',')]
g = Glb(args.glb)
doc = g.doc
mats = [m['name'] for m in doc['materials']]
body_mesh = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = next(p for p in doc['meshes'][body_mesh]['primitives'] if mats[p['material']].startswith('M154_'))
P = g.accessor(prim['attributes']['POSITION']).astype(float)
T = g.accessor(prim['indices']).reshape(-1, 3)
UV = g.accessor(prim['attributes']['TEXCOORD_0']).astype(float)
N = g.accessor(prim['attributes']['NORMAL']).astype(float)
img = np.asarray(Image.open(args.png).convert('RGB'), dtype=float) / 255
S = img.shape[0]
cen = P[T].mean(1)
inb = ((cen[:, 0] >= box[0] - 0.02) & (cen[:, 0] <= box[1] + 0.02) & (cen[:, 1] >= box[2] - 0.02)
       & (cen[:, 1] <= box[3] + 0.02) & (cen[:, 2] >= box[4] - 0.02) & (cen[:, 2] <= box[5] + 0.02))
have, TP, _, gl = pv.texels(S, P, T[inb], UV, N, values=P)      # gl: glTF positions per texel
yy, xx = np.nonzero(have)
inside = ((gl[:, 0] >= box[0]) & (gl[:, 0] <= box[1]) & (gl[:, 1] >= box[2]) & (gl[:, 1] <= box[3])
          & (gl[:, 2] >= box[4]) & (gl[:, 2] <= box[5]))
col = img[yy, xx]
lab = labcolor.rgb2lab(col)
b_skin = np.median(lab[inside, 2])
hair = inside & (lab[:, 2] > b_skin + args.db)
skin = inside & ~hair
print(f'box texels {int(inside.sum())}, skin b* median {b_skin:.1f}, hair-like {int(hair.sum())}')
if hair.any() and skin.any():
    blur = np.stack([ndimage.gaussian_filter(img[..., c], 2) for c in range(3)], -1)
    detail = (img - blur)[yy[hair], xx[hair]]
    _, nn = cKDTree(gl[skin]).query(gl[hair], k=12)
    base = blur[yy[skin][nn], xx[skin][nn]].mean(1)
    out = img.copy()
    out[yy[hair], xx[hair]] = np.clip(base + detail, 0, 1)
    # the gutter texels next to the fixed ones: dilate by 2 texels from the fixed colour
    fixed = np.zeros(img.shape[:2], bool)
    fixed[yy[hair], xx[hair]] = True
    ring = ndimage.binary_dilation(fixed, iterations=2) & ~have
    _, (iy, ix) = ndimage.distance_transform_edt(~fixed, return_indices=True)
    out[ring] = out[iy[ring], ix[ring]]
else:
    out = img
Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)).save(args.out)
y0, y1, x0, x1 = yy[inside].min(), yy[inside].max() + 1, xx[inside].min(), xx[inside].max() + 1
pad = 16
c0 = (slice(max(y0 - pad, 0), y1 + pad), slice(max(x0 - pad, 0), x1 + pad))
a = Image.fromarray((img[c0] * 255).astype(np.uint8))
b = Image.fromarray((np.clip(out[c0], 0, 1) * 255).astype(np.uint8))
sc = max(1, 400 // max(a.size))
a, b = a.resize((a.width * sc, a.height * sc), Image.NEAREST), b.resize((b.width * sc, b.height * sc), Image.NEAREST)
row = Image.new('RGB', (a.width * 2 + 8, a.height), (40, 40, 40))
row.paste(a, (0, 0))
row.paste(b, (a.width + 8, 0))
row.save(args.out[:-4] + '_fix.png')
print('WROTE', args.out)
