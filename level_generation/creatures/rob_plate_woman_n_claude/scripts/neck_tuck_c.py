"""Tier C: tuck the body's neck top inside the closed helm's own neck (2026-12-11, v8; the orchestrator's v7 review:
"C's neck at the back shows torn/jagged pieces in c_head_back").

Cause: tier C wears A's body (part 1), whose neck rises to 0.84 m (Blender frame) to meet A's head; C's head mesh
(part 21, the helm with its own neck column down to 0.72-0.76) sits on it with a narrower neck, so A's neck top, cut
ragged where A's head was split off, stood outside C's neck at the back and sides up to the helm (slivers and teeth
1-3 cm out). Here every body-material vertex near the neck axis is pulled inside C's neck column: unchanged below
Z_LO, fully inside (C's neck radius at that azimuth and height minus MARGIN) from Z_HI up, blended between, so the
body's collar slopes into the neck and its ragged edge is hidden. Runs on the export GLB, after the repack (positions
only; UVs, weights and triangles untouched).
Args: <in glb> <out glb> [--zlo 0.745] [--zhi 0.785] [--margin 0.004] [--report json]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--zlo', type=float, default=0.745); ap.add_argument('--zhi', type=float, default=0.785)
ap.add_argument('--margin', type=float, default=0.004); ap.add_argument('--rmax', type=float, default=0.115)
ap.add_argument('--report')
a = ap.parse_args()

g = Glb(a.inp); J = g.json
lift = next(n for n in J['nodes'] if n.get('name') == 'MM9_Rig')['translation'][1]
mats = [m['name'] for m in J['materials']]
prims = J['meshes'][0]['primitives']
body = next(p for p in prims if mats[p['material']] == 'PlateWoman_C')
head = next(p for p in prims if mats[p['material']] == 'PlateWomanHead_C')


def blender(P):
    return np.c_[P[:, 0], -P[:, 2], P[:, 1] - lift]


PB = g.accessor(body['attributes']['POSITION']); B = blender(PB)
H = blender(g.accessor(head['attributes']['POSITION']))
C = np.array([0.0, 0.08])
# C's neck radius per azimuth (15 deg) and height (1 cm), from the head mesh's vertices: the largest radius in the bin
# (its outer surface), bins without vertices filled along the azimuth, then the smaller of each bin and its neighbours
# (a conservative inside)
NA, z0, dz, NZ = 24, 0.70, 0.01, 22
rh = np.linalg.norm(H[:, :2] - C, axis=1); ah = np.arctan2(H[:, 0], H[:, 1] - C[1])
ia = ((ah + np.pi) / (2 * np.pi) * NA).astype(int) % NA; iz = np.round((H[:, 2] - z0) / dz).astype(int)
R = np.full((NZ, NA), np.nan)
ok = (iz >= 0) & (iz < NZ) & (rh < 0.13)
for zi, ai, r in zip(iz[ok], ia[ok], rh[ok]):
    R[zi, ai] = r if np.isnan(R[zi, ai]) else max(R[zi, ai], r)
for zi in range(NZ):
    row = R[zi]
    if np.isnan(row).all(): continue
    k = np.where(~np.isnan(row))[0]
    R[zi] = np.interp(np.arange(NA), np.r_[k - NA, k, k + NA], np.r_[row[k], row[k], row[k]])
for zi in range(NZ):                                    # rows with no head vertex: the nearest row above
    if np.isnan(R[zi]).all():
        above = [z for z in range(zi + 1, NZ) if not np.isnan(R[z]).all()]
        if above: R[zi] = R[above[0]]
Rc = R.copy()
for zi in range(NZ):
    for ai in range(NA):
        Rc[zi, ai] = np.nanmin([R[z, x % NA] for z in (zi - 1, zi, zi + 1) if 0 <= z < NZ for x in (ai - 1, ai, ai + 1)])


def neck_r(p):
    a_ = (np.arctan2(p[:, 0], p[:, 1] - C[1]) + np.pi) / (2 * np.pi) * NA - 0.5
    zf = np.clip((p[:, 2] - z0) / dz, 0, NZ - 1)
    a0 = np.floor(a_).astype(int); fa = a_ - a0; z_0 = np.floor(zf).astype(int); fz = zf - z_0
    z_1 = np.minimum(z_0 + 1, NZ - 1)
    v = lambda zi, ai: Rc[zi, ai % NA]
    return ((1 - fz) * ((1 - fa) * v(z_0, a0) + fa * v(z_0, a0 + 1)) + fz * ((1 - fa) * v(z_1, a0) + fa * v(z_1, a0 + 1)))


r = np.linalg.norm(B[:, :2] - C, axis=1)
cand = (B[:, 2] > a.zlo) & (B[:, 2] < z0 + dz * (NZ - 1)) & (r < a.rmax)
nr = neck_r(B[cand]) - a.margin
w = np.clip((B[cand, 2] - a.zlo) / (a.zhi - a.zlo), 0, 1); w = w * w * (3 - 2 * w)
rc = r[cand]
target = np.where(rc > nr, rc + w * (nr - rc), rc)
moved = np.abs(target - rc) > 1e-5
scale = np.where(rc > 1e-6, target / np.maximum(rc, 1e-6), 1.0)
Bn = B.copy(); idx = np.where(cand)[0]
Bn[idx, 0] = C[0] + (B[idx, 0] - C[0]) * scale
Bn[idx, 1] = C[1] + (B[idx, 1] - C[1]) * scale
PN = PB.copy(); PN[:, 0] = Bn[:, 0]; PN[:, 2] = -Bn[:, 1]
body['attributes']['POSITION'] = g.append_accessor(PN, 'VEC3')
# smooth normals of the moved vertices from their faces (welded by position, so UV seams stay smooth)
I = g.accessor(body['indices']).astype(np.int64).reshape(-1, 3)
NB = g.accessor(body['attributes']['NORMAL']).copy()
_, wid = np.unique(np.round(PN * 1e5).astype(np.int64), axis=0, return_inverse=True); wid = wid.ravel()
fn = np.cross(PN[I[:, 1]] - PN[I[:, 0]], PN[I[:, 2]] - PN[I[:, 0]])
acc = np.zeros((wid.max() + 1, 3))
for k in range(3):
    np.add.at(acc, wid[I[:, k]], fn)
mv = np.zeros(len(PN), bool); mv[idx[moved]] = True
mvw = np.isin(wid, wid[mv])
nn = acc[wid[mvw]]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
NB[mvw] = nn
body['attributes']['NORMAL'] = g.append_accessor(NB, 'VEC3')
g.write(a.out)
d = np.abs(target - rc)[moved]
rep = {'moved': int(moved.sum()), 'max_cm': round(float(d.max()) * 100, 2) if len(d) else 0,
       'mean_cm': round(float(d.mean()) * 100, 2) if len(d) else 0, 'zlo': a.zlo, 'zhi': a.zhi, 'margin': a.margin}
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print('NECKTUCK', json.dumps(rep), '->', a.out)
