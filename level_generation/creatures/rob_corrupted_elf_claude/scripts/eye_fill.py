#!/usr/bin/env python3
"""Corrupted Elf tier A eyes (orchestrator review of capped_a2: a dark smear and a pale patch under each eye, a
doubled eye). The base head's skin is closed over the eyes and carries the painted eyes; the two eyeball parts
(48 triangles each, behind the skin) poke 2.6-3.9 mm through the lower lid (work/heads/hair/eye_holes.py), and their
own texels (lid and lash colours from the projection, faceted fill) show there as a patch with a dark top line.

Repaints the eyeball parts' texels in a head paint (body UV space) as the skin they poke through: every texel of an
eyeball triangle (plus a --gutter px ring) takes the colour of the nearest skin surface point in 3D (the head part's
triangles sampled on a barycentric grid), looked up through the skin's UVs in the same paint. The paint's mask gets
255 there so tier_head_bake.py writes it. Eyeball parts: loose parts of the body's LOD0 primitive within --box with
at most --max-tris triangles.

Usage: eye_fill.py <glb> <head png> <out png> [--box x0,x1,y0,y1,z0,z1] [--max-tris 80] [--gutter 3]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('png')
ap.add_argument('out')
ap.add_argument('--box', default='-0.06,0.05,1.43,1.48,0.09,0.14')
ap.add_argument('--max-tris', type=int, default=80)
ap.add_argument('--gutter', type=int, default=3)
a = ap.parse_args()
box = [float(v) for v in a.box.split(',')]

g = glb.Glb(a.glb)
mesh = next(m for m in g.doc['meshes'] if m['name'] == 'M154')
pr = mesh['primitives'][0]
pos = g.accessor(pr['attributes']['POSITION'])
uv = g.accessor(pr['attributes']['TEXCOORD_0'])
tri = g.accessor(pr['indices']).reshape(-1, 3)
key = np.round(pos / 1e-5).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.reshape(-1)
wt = weld[tri]
n = weld.max() + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
cen = pos[tri].mean(1)
inbox = ((cen[:, 0] > box[0]) & (cen[:, 0] < box[1]) & (cen[:, 1] > box[2]) & (cen[:, 1] < box[3])
         & (cen[:, 2] > box[4]) & (cen[:, 2] < box[5]))
counts = np.bincount(tl)
eyes = [c for c in np.unique(tl[inbox]) if counts[c] <= a.max_tris and np.all(inbox[tl == c])]
head = np.bincount(tl[cen[:, 1] > 1.45]).argmax()
print('eyeball parts', eyes, 'triangles', [int(counts[c]) for c in eyes], 'head part', head)

img = np.asarray(Image.open(a.png).convert('RGB')).astype(np.float32)
H, W, _ = img.shape
mask_path = a.png.replace('.png', '_mask.png')
mask = np.asarray(Image.open(mask_path).convert('L')).copy()

# skin samples: head triangles on an 8-step barycentric grid -> 3D point and colour through its UV
st = np.array([(i, j) for i in range(9) for j in range(9 - i)], np.float32) / 8
bc = np.stack([1 - st.sum(1), st[:, 0], st[:, 1]], 1)
ht = tri[tl == head]
sp = np.einsum('kc,tcd->tkd', bc, pos[ht]).reshape(-1, 3)
su = np.einsum('kc,tcd->tkd', bc, uv[ht]).reshape(-1, 2)
sx = np.clip((su[:, 0] % 1) * W, 0, W - 1).astype(int)
sy = np.clip((su[:, 1] % 1) * H, 0, H - 1).astype(int)
scol = img[sy, sx]
tree = cKDTree(sp)

out = img.copy()
done = np.zeros((H, W), bool)
for c in eyes:
    for t in tri[tl == c]:
        p3, q = pos[t], uv[t] * [W, H]
        x0, y0 = np.floor(q.min(0)).astype(int) - 1
        x1, y1 = np.ceil(q.max(0)).astype(int) + 1
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        P = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
        T = np.array([[q[0, 0] - q[2, 0], q[1, 0] - q[2, 0]], [q[0, 1] - q[2, 1], q[1, 1] - q[2, 1]]])
        if abs(np.linalg.det(T)) < 1e-9:
            continue
        l12 = np.linalg.solve(T, (P - q[2]).T).T
        l = np.column_stack([l12, 1 - l12.sum(1)])
        ok = np.all(l > -0.02, 1)
        px, py = xs.ravel()[ok], ys.ravel()[ok]
        inside = (px >= 0) & (px < W) & (py >= 0) & (py < H)
        px, py, lw = px[inside], py[inside], l[ok][inside]
        q3 = lw @ p3
        dd, j = tree.query(q3, k=6)
        w = 1 / np.maximum(dd, 1e-5)
        out[py, px] = (scol[j] * w[..., None]).sum(1) / w.sum(1)[:, None]
        done[py, px] = True
painted = done.sum()
ring = ndimage.binary_dilation(done, iterations=a.gutter) & ~done
_, (iy, ix) = ndimage.distance_transform_edt(~done, return_indices=True)
out[ring] = out[iy[ring], ix[ring]]
mask[done | ring] = 255
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(a.out)
Image.fromarray(mask).save(a.out.replace('.png', '_mask.png'))
print(f'eyeball texels repainted {painted}, gutter {ring.sum()} -> {a.out}')
