"""T2R goatee split (lane B1): per-triangle facts around the chin of the base LOD0 (texture luminance at the centre,
B_Head weight, dominant bones), to choose the goatee region. Writes the candidate dark set to --out (npy of tri ids).
Usage: t2r_chin_probe2.py <glb> --out <npy> [--lum 60]"""
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import tp  # noqa: E402

g = Glb(sys.argv[1])
out = sys.argv[sys.argv.index('--out') + 1]
lum_max = float(sys.argv[sys.argv.index('--lum') + 1]) if '--lum' in sys.argv else 60.0
doc = g.doc
pr = doc['meshes'][0]['primitives'][0]
pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
uv = g.accessor(pr['attributes']['TEXCOORD_0']).astype(np.float64)
J = g.accessor(pr['attributes']['JOINTS_0']).astype(np.int64)
W = tp.weights_float(g.accessor(pr['attributes']['WEIGHTS_0']))
tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
names = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
mat = doc['materials'][pr['material']]
im = np.asarray(g.image(doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                .convert('RGB')).astype(float)
_, weld = np.unique(np.round(pos, 7), axis=0, return_inverse=True)
weld = weld.ravel()
wt = weld[tri]
n = weld.max() + 1
r = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
c = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
cen = pos[tri].mean(1)


def lum_at(t, bary=(1 / 3, 1 / 3, 1 / 3)):
    u = (uv[tri[t]] * np.array(bary)[:, None]).sum(0)
    x = int(np.clip(u[0] % 1 * im.shape[1], 0, im.shape[1] - 1))
    y = int(np.clip(u[1] % 1 * im.shape[0], 0, im.shape[0] - 1))
    return im[y, x] @ np.array([0.299, 0.587, 0.114])


lum = np.array([lum_at(t) for t in range(len(tri))])
hb = names.index('B_Head')
hw = np.where(J == hb, W, 0).sum(1)
region = (tl == 0) & (cen[:, 1] > 1.68) & (cen[:, 1] < 1.84) & (np.abs(cen[:, 0]) < 0.08) & (cen[:, 2] > 0.0)
dark = region & (lum < lum_max)
print('region tris', int(region.sum()), 'dark', int(dark.sum()))
for band in np.arange(1.70, 1.84, 0.01):
    m = dark & (cen[:, 1] >= band) & (cen[:, 1] < band + 0.01)
    if m.any():
        print(f'y {band:.2f} dark {int(m.sum()):3d} x {cen[m, 0].min():+.3f}..{cen[m, 0].max():+.3f} '
              f'z {cen[m, 2].min():+.3f}..{cen[m, 2].max():+.3f} headw {hw[tri[m]].mean():.2f}')
# bones used by the dark set
vs = np.unique(tri[dark])
tot = {}
for v in vs:
    for j, w in zip(J[v], W[v]):
        if w > 0:
            tot[names[j]] = tot.get(names[j], 0) + w
print('bones on dark verts', {k: round(v, 1) for k, v in sorted(tot.items(), key=lambda kv: -kv[1])})
# bones around (non-dark region verts)
vs2 = np.setdiff1d(np.unique(tri[region & ~dark]), vs)
tot = {}
for v in vs2:
    for j, w in zip(J[v], W[v]):
        if w > 0:
            tot[names[j]] = tot.get(names[j], 0) + w
print('bones on light region verts', {k: round(v, 1) for k, v in sorted(tot.items(), key=lambda kv: -kv[1])})
np.save(out, np.nonzero(dark)[0])
np.save(out.replace('.npy', '_lum.npy'), lum)
print('skin joints', names)
