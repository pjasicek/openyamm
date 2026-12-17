"""Re-pack a part npz's LOD0 UV islands with sparrow (claude_shared/sparrow_pack.py) for the atlas gate (the A hair cap's
xatlas charts used 52 % of the square). Geometry, skin and triangles are unchanged, so paint projected from the same
renders stays valid.

LOD0: islands are the connected triangle sets through shared vertices (xatlas splits vertices on seams); each moves
rigidly (rotation, translation, sparrow's one scale) and its transform is fitted from its old to its new UVs. Far LODs:
each triangle takes the transform of the LOD0 island holding its centroid UV (else the nearest LOD0 triangle's), and a
vertex used by triangles of several islands is split. With --texture <old png> <new png> the old texture is carried
over: each new texel inside an island samples the old texture at its old UV (bilinear), the gutters take the nearest
island texel.

Usage: repack_cap.py <in npz> <out npz> [--size 1024] [--sep 4] [--seconds 30] [--runs 4] [--texture old.png new.png]"""
import argparse
import os
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SH = Path(__file__).resolve().parents[2] / 'claude_shared'
ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('--size', type=int, default=1024)
ap.add_argument('--sep', type=float, default=4)
ap.add_argument('--seconds', type=int, default=30)
ap.add_argument('--runs', type=int, default=4)
ap.add_argument('--texture', nargs=2, default=None)
args = ap.parse_args()
z = dict(np.load(args.src))
nl = sum(1 for k in z if k.endswith('_outer_positions'))
UV0 = z['lod0_outer_uv'].astype(float)
T0 = z['lod0_outer_triangles'].reshape(-1, 3).astype(np.int64)
n0 = len(UV0)
a = np.r_[T0[:, 0], T0[:, 1], T0[:, 2]]
b = np.r_[T0[:, 1], T0[:, 2], T0[:, 0]]
_, vlab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n0, n0)), directed=False)
tlab = vlab[T0[:, 0]]
_, tlab = np.unique(tlab, return_inverse=True)
ni = tlab.max() + 1
print('LOD0 islands', ni)

tmp = Path(args.dst).resolve().with_suffix('.sparrow')
tmp.mkdir(exist_ok=True)
np.savez(tmp / 'in.npz', uv=UV0[T0], island=tlab)
env = dict(os.environ, TMPDIR=str(tmp))
out = subprocess.run([str(SH / 'sparrow_venv' / 'py' / 'bin' / 'python'), '-I', str(SH / 'sparrow_pack.py'),
                      str(tmp / 'in.npz'), str(tmp / 'out.npz'), '--size', str(args.size), '--sep', str(args.sep),
                      '--seconds', str(args.seconds), '--runs', str(args.runs), '--sparrow',
                      str(SH / 'sparrow_venv' / 'bin' / 'sparrow')], capture_output=True, text=True, env=env, cwd=tmp)
print('\n'.join(l for l in out.stdout.splitlines() if l.startswith('SPARROW')))
if out.returncode:
    raise SystemExit('sparrow failed: ' + out.stderr[-1500:])
packed = np.load(tmp / 'out.npz')['uv'].reshape(-1, 3, 2)

# per island: similarity transform old -> new (least squares on its corners: new = A old + t)
A = np.zeros((ni, 2, 2))
t = np.zeros((ni, 2))
worst = 0.0
for i in range(ni):
    sel = tlab == i
    src = UV0[T0[sel]].reshape(-1, 2)
    dst = packed[sel].reshape(-1, 2)
    M = np.c_[src, np.ones(len(src))]
    sol, *_ = np.linalg.lstsq(M, dst, rcond=None)
    A[i], t[i] = sol[:2].T, sol[2]
    worst = max(worst, float(np.abs(M @ sol - dst).max()))
print(f'island transforms fitted, worst corner error {worst * args.size:.3f} px')


def owner(uvs):
    """LOD0 island holding each UV point (barycentric test; else the nearest LOD0 triangle centroid's island)"""
    P0 = UV0[T0]
    v0, v1 = P0[:, 1] - P0[:, 0], P0[:, 2] - P0[:, 0]
    den = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]
    good = np.abs(den) > 1e-14
    res = np.zeros(len(uvs), np.int64)
    cen = P0.mean(1)
    for k, p in enumerate(uvs):
        w = p - P0[:, 0]
        b1 = np.where(good, (w[:, 0] * v1[:, 1] - w[:, 1] * v1[:, 0]) / np.where(good, den, 1), -9)
        b2 = np.where(good, (v0[:, 0] * w[:, 1] - v0[:, 1] * w[:, 0]) / np.where(good, den, 1), -9)
        inside = (b1 >= -1e-6) & (b2 >= -1e-6) & (b1 + b2 <= 1 + 1e-6)
        if inside.any():
            res[k] = tlab[np.flatnonzero(inside)[0]]
        else:
            res[k] = tlab[np.argmin(np.linalg.norm(cen - p, axis=1))]
    return res


res = dict(z)
for li in range(nl):
    U = z[f'lod{li}_outer_uv'].astype(float)
    F = z[f'lod{li}_outer_triangles'].reshape(-1, 3).astype(np.int64)
    isl = tlab if li == 0 else owner(U[F].mean(1))
    pairs, inv = np.unique(np.c_[F.reshape(-1), np.repeat(isl, 3)], axis=0, return_inverse=True)
    newF = inv.reshape(-1, 3).astype(np.uint32)
    uv = np.einsum('kij,kj->ki', A[pairs[:, 1]], U[pairs[:, 0]]) + t[pairs[:, 1]]
    for key in ('positions', 'normals', 'joints', 'weights'):
        res[f'lod{li}_outer_{key}'] = z[f'lod{li}_outer_{key}'][pairs[:, 0]]
    res[f'lod{li}_outer_uv'] = uv.astype(np.float32)
    res[f'lod{li}_outer_triangles'] = newF.reshape(z[f'lod{li}_outer_triangles'].shape)
    print(f'LOD{li}: vertices {len(U)} -> {len(pairs)}, triangles {len(F)}, islands used {len(np.unique(isl))}')
np.savez(args.dst, **res)
print('WROTE', args.dst)

if args.texture:
    old = np.asarray(Image.open(args.texture[0]).convert('RGB'), dtype=float)
    H, Wd = old.shape[:2]
    S = args.size
    isl_img = np.full((S, S), -1, np.int64)
    newUV = res['lod0_outer_uv'].astype(float)
    NT = res['lod0_outer_triangles'].reshape(-1, 3).astype(np.int64)
    # island per new texel: rasterise LOD0's new triangles
    for k, tri in enumerate(NT):
        p = newUV[tri] * S - 0.5
        x0, x1 = int(np.floor(p[:, 0].min())), int(np.ceil(p[:, 0].max()))
        y0, y1 = int(np.floor(p[:, 1].min())), int(np.ceil(p[:, 1].max()))
        xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1, S - 1) + 1), np.arange(max(y0, 0), min(y1, S - 1) + 1))
        q = np.c_[xs.ravel(), ys.ravel()].astype(float)
        m = np.array([[p[1, 0] - p[0, 0], p[2, 0] - p[0, 0]], [p[1, 1] - p[0, 1], p[2, 1] - p[0, 1]]])
        if abs(np.linalg.det(m)) < 1e-12:
            continue
        l12 = np.linalg.solve(m, (q - p[0]).T).T
        ok = (l12 >= -0.05).all(1) & (l12.sum(1) <= 1.05)
        isl_img[ys.ravel()[ok], xs.ravel()[ok]] = tlab[k]
    yy, xx = np.nonzero(isl_img >= 0)
    i = isl_img[yy, xx]
    nuv = np.c_[(xx + 0.5) / S, (yy + 0.5) / S]
    Ainv = np.linalg.inv(A[i])
    ouv = np.einsum('kij,kj->ki', Ainv, nuv - t[i])
    coords = [ouv[:, 1] * H - 0.5, ouv[:, 0] * Wd - 0.5]
    img = np.zeros((S, S, 3))
    for c in range(3):
        img[yy, xx, c] = ndimage.map_coordinates(old[..., c], coords, order=1, mode='nearest')
    _, (iy, ix) = ndimage.distance_transform_edt(isl_img < 0, return_indices=True)
    img = img[iy, ix]
    Image.fromarray(np.clip(img + 0.5, 0, 255).astype(np.uint8)).save(args.texture[1])
    print('WROTE', args.texture[1])
