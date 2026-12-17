"""T2R face graft (rob_monk, lane B1, 2026-12-12): a recessed face inside the monk's hood.

Donor: the MM6 Sorcerer (assets_source/worlds/mm6/models/mm6_sor1.glb, read only): its head skin shell (dark short
beard and moustache painted on it; no hair, no neck) and the front caps of its two eyeballs. The two rigs share the
B_ skeleton, so the donor face is carried by the bone frames: v' = Hmonk @ S @ inv(Hdonor) @ v (B_Head bind
matrices), S = uniform scale about the head bone, then a set-back along the monk head's forward axis and a lift.
The result is trimmed to the hood cavity in the bind pose: triangles in front of the face plate (plate front + gap)
whose vertices keep `margin` from the hood and plate and `body_margin` from the rest (robe, cowl, hands), lie on the
cavity side of the hood (even crossings to a cavity anchor) and above `chin` (the neck, which met the robe collar in
Attack and Cast), then the largest connected skin piece and the eye caps in front. Small holes of the donor skin
(inner eye corners, nostrils: its eyeballs' backs covered them) are closed, and the face is decimated to `target`
(decimate.py, outline kept).

Writes work/face_graft.npz (the face: V, N, UV, T in monk bind space, donor triangle ids) and, with --write,
work/source_mm6_mnk1.glb = base/mm6_mnk1.glb with the face appended to the Monk LOD0 primitive (100 % B_Head,
same material; donor UVs as a placeholder, welded across the donor's seams by the decimation, so they are garbage
until the head layout is redone). Nothing else in the GLB changes.

Usage: face_graft.py [--scale S] [--back M] [--lift M] [--margin M] [--body-margin M] [--gap M] [--chin Y]
       [--eye-cut M] [--hole M] [--target N] [--write]
Accepted (2026-12-12): --scale 0.9 --lift -0.025 --back -0.01 --chin 1.452 --eye-cut 0.002 --target 850 --write"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import facelib as fl  # noqa: E402

BASE = HERE / 'base' / 'mm6_mnk1.glb'
DONOR = REPO / 'assets_source' / 'worlds' / 'mm6' / 'models' / 'mm6_sor1.glb'
OUT_GLB = HERE / 'work' / 'source_mm6_mnk1.glb'
OUT_NPZ = HERE / 'work' / 'face_graft.npz'
CAVITY_ANCHOR = np.array([-0.005, 1.52, 0.08])   # bind pose, inside the hood between the plate and the opening

ap = argparse.ArgumentParser()
ap.add_argument('--scale', type=float, default=0.86)
ap.add_argument('--back', type=float, default=0.0, help='set-back (m) along -forward of the monk head')
ap.add_argument('--lift', type=float, default=0.0, help='lift (m) along the monk head up axis')
ap.add_argument('--side', type=float, default=0.0, help='shift (m) along world x')
ap.add_argument('--margin', type=float, default=0.004, help='bind clearance to the hood and the plate (both head-carried)')
ap.add_argument('--body-margin', type=float, default=0.015, help='bind clearance to the rest of the body (robe, cowl, hands: B_Spine2 and arms; the head moves against them)')
ap.add_argument('--gap', type=float, default=-0.015, help='keep skin with z above the plate front + gap (eye sockets reach behind it)')
ap.add_argument('--chin', type=float, default=-1.0, help='drop skin below this monk-world y (neck)')
ap.add_argument('--target', type=int, default=0, help='decimate the face to this many triangles (0: no)')
ap.add_argument('--hole', type=float, default=0.04, help='fill boundary loops with a smaller perimeter (m)')
ap.add_argument('--eye-cut', type=float, default=-0.001, help='eye caps: triangles in front of eye centre z + this')
ap.add_argument('--write', action='store_true')
a = ap.parse_args()


def head_bind(g):
    d = g.doc
    s = d['skins'][0]
    names = [d['nodes'][j]['name'] for j in s['joints']]
    ibm = g.accessor(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    k = names.index('B_Head')
    return np.linalg.inv(ibm[k]), k


def pieces(V, T):
    _, weld = np.unique(V.round(6), axis=0, return_inverse=True)
    weld = weld.ravel()
    wt = weld[T]
    n = int(weld.max()) + 1
    rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)),
                                  directed=False)
    return lab[wt[:, 0]]


# ---- donor
dg = Glb(DONOR)
dd = dg.doc
dpr = dd['meshes'][0]['primitives'][0]
dat = dpr['attributes']
DV = dg.accessor(dat['POSITION']).astype(float)
DN = dg.accessor(dat['NORMAL']).astype(float)
DUV = dg.accessor(dat['TEXCOORD_0']).astype(float)
DT = dg.accessor(dpr['indices']).reshape(-1, 3).astype(np.int64)
Hd, dk = head_bind(dg)
hw = np.zeros(len(DV))
for js, ws in (('JOINTS_0', 'WEIGHTS_0'), ('JOINTS_1', 'WEIGHTS_1')):
    J = dg.accessor(dat[js]).astype(int)
    W = dg.accessor(dat[ws]).astype(float)
    hw += np.where(J == dk, W, 0).sum(1)
head_t = np.nonzero((hw[DT] > 0.5).all(1))[0]
lab = pieces(DV, DT[head_t])
ids, cnt = np.unique(lab, return_counts=True)
order = ids[np.argsort(-cnt)]
skin_t = head_t[lab == order[0]]                         # face/skull skin (1595)
eye_ids = [i for i in order if cnt[ids == i][0] < 200]  # the two eyeballs (139 each)
eye_t = []
for i in eye_ids:
    t = head_t[lab == i]
    c = DV[DT[t]].reshape(-1, 3).mean(0)
    cen = DV[DT[t]].mean(1)
    eye_t.append(t[cen[:, 2] > c[2] + a.eye_cut])           # front cap only
eye_t = np.concatenate(eye_t) if eye_t else np.zeros(0, int)

# ---- monk
mg = Glb(BASE)
Hm, mk = head_bind(mg)
S = np.diag([a.scale, a.scale, a.scale, 1.0])
M = Hm @ S @ np.linalg.inv(Hd)
# monk head axes in world: the head's local axes are columns of Hm[:3,:3]; forward = the column closest to +z
R = Hm[:3, :3]
fwd = R[:, np.argmax(np.abs(R[2, :]))] * np.sign(R[2, np.argmax(np.abs(R[2, :]))])
up = R[:, np.argmax(np.abs(R[1, :]))] * np.sign(R[1, np.argmax(np.abs(R[1, :]))])
shift = -a.back * fwd + a.lift * up + np.array([a.side, 0, 0])
Vw = (np.c_[DV, np.ones(len(DV))] @ M.T)[:, :3] + shift
Rn = M[:3, :3] / a.scale
Nw = DN @ Rn.T
Nw /= np.maximum(np.linalg.norm(Nw, axis=1, keepdims=True), 1e-12)

# body obstacles: every Monk LOD0 triangle except the face plate
pl = np.load(HERE / 'work' / 'face_piece_labels.npy')
mpr = mg.doc['meshes'][0]['primitives'][0]
MV = mg.accessor(mpr['attributes']['POSITION']).astype(float)
MT = mg.accessor(mpr['indices']).reshape(-1, 3).astype(np.int64)
body_T = MT[pl != 8]
hood_T = MT[pl == 7]
plate_T = MT[pl == 8]
plate_front = MV[np.unique(plate_T)][:, 2].max()

cand = np.concatenate([skin_t, eye_t])
cv = np.unique(DT[cand])
dist, _ = fl.min_dist(Vw[cv], MV, hood_T)
rest_T = MT[(pl != 7) & (pl != 8)]
rdist, _ = fl.min_dist(Vw[cv], MV, rest_T)
pdist0, _ = fl.min_dist(Vw[cv], MV, plate_T)
cross = fl.seg_tri_hits(Vw[cv], np.repeat(CAVITY_ANCHOR[None], len(cv), 0), MV, hood_T)
okv = np.zeros(len(DV), bool)
okv[cv] = ((dist > a.margin) & (rdist > a.body_margin) & (pdist0 > a.margin) & (cross % 2 == 0)
           & (Vw[cv, 2] > plate_front + a.gap) & (Vw[cv, 1] > a.chin))
keep_skin = skin_t[okv[DT[skin_t]].all(1)]
lab2 = pieces(DV, DT[keep_skin])
ids2, cnt2 = np.unique(lab2, return_counts=True)
keep_skin = keep_skin[lab2 == ids2[cnt2.argmax()]]
keep_eye = eye_t[okv[DT[eye_t]].all(1)] if len(eye_t) else eye_t
keep = np.concatenate([keep_skin, keep_eye])
used = np.unique(DT[keep])
remap = np.full(len(DV), -1)
remap[used] = np.arange(len(used))
FV, FN, FUV, FT = Vw[used], Nw[used], DUV[used], remap[DT[keep]]
# the donor's skin has small holes at the inner eye corners and nostrils (its eyeballs' backs filled them); close
# every boundary loop under `hole` perimeter with a fan, wound as the vertex normals
from face_loops import loops  # noqa: E402
ls, wid, _ = loops(FV, FT)
first = np.full(wid.max() + 1, -1)
first[wid[::-1]] = np.arange(len(wid))[::-1]
fills = []
for loop, per, _ in ls:
    if per < a.hole and len(loop) >= 3:
        vi = first[loop]
        for k in range(1, len(vi) - 1):
            tri = [vi[0], vi[k], vi[k + 1]]
            n = np.cross(FV[tri[1]] - FV[tri[0]], FV[tri[2]] - FV[tri[0]])
            fills.append(tri if n @ FN[tri].sum(0) >= 0 else [tri[0], tri[2], tri[1]])
if fills:
    FT = np.vstack([FT, np.array(fills)])
print(f'hole fill: {len(fills)} triangles in {sum(1 for _, p, _ in ls if p < a.hole)} loops under {a.hole * 100} cm')
if a.target and len(FT) > a.target:
    from decimate import decimate  # noqa: E402
    n_before = len(FT)
    FV, FN, FUV, FT = decimate(FV, FN, FUV, FT, a.target)
    print(f'decimated {n_before} -> {len(FT)} triangles (QEM half-edge collapse, outline kept)')
fdist, _ = fl.min_dist(FV, MV, hood_T)
pdist, _ = fl.min_dist(FV, MV, plate_T)
bdist, _ = fl.min_dist(FV, MV, body_T)
hits = fl.intersections(FV, FT, MV, body_T)
lo, hi = FV.min(0), FV.max(0)
print(f'donor head tris {len(head_t)}: skin {len(skin_t)}, eye caps {len(eye_t)}')
print(f'face: tris {len(FT)} (skin {len(keep_skin)}, eyes {len(keep_eye)}), verts {len(FV)}; box {lo.round(3)} '
      f'.. {hi.round(3)} size {(hi - lo).round(3)}')
print(f'bind clearance: hood min {fdist.min() * 1000:.1f} mm, body min {bdist.min() * 1000:.1f} mm, plate min '
      f'{pdist.min() * 1000:.1f} mm, intersections with the body {hits}; plate front z {plate_front:.3f}')
print(f'scale {a.scale} back {a.back} lift {a.lift} side {a.side} margin {a.margin} body margin {a.body_margin} '
      f'gap {a.gap}; head fwd '
      f'{fwd.round(3)} up {up.round(3)}')
np.savez(OUT_NPZ, V=FV, N=FN, UV=FUV, T=FT, donor_tris=keep, scale=a.scale, back=a.back, lift=a.lift, side=a.side,
         margin=a.margin, body_margin=a.body_margin, gap=a.gap, M=M, shift=shift)

if a.write:
    g = Glb(BASE)
    d = g.doc
    pr = d['meshes'][0]['primitives'][0]
    at = pr['attributes']
    n0 = d['accessors'][at['POSITION']]['count']
    nf = len(FV)
    J0 = np.zeros((nf, 4), np.uint8)
    J0[:, 0] = mk
    W0 = np.zeros((nf, 4), np.float32)
    W0[:, 0] = 1.0
    new = {'POSITION': FV, 'NORMAL': FN, 'TEXCOORD_0': FUV, 'JOINTS_0': J0, 'WEIGHTS_0': W0,
           'JOINTS_1': np.zeros((nf, 4), np.uint8), 'WEIGHTS_1': np.zeros((nf, 4), np.float32)}
    assert set(new) == set(at), (sorted(at), sorted(new))
    for key, arr in new.items():
        old = g.accessor(at[key])
        g.set_accessor(at[key], np.concatenate([old, np.asarray(arr).astype(old.dtype)]))
    idx = g.accessor(pr['indices']).reshape(-1, 3)
    g.set_accessor(pr['indices'], np.concatenate([idx, FT + n0]).reshape(-1).astype(idx.dtype))
    g.save(OUT_GLB)
    print('wrote', OUT_GLB, 'Monk LOD0 tris', len(idx) + len(FT), 'verts', n0 + nf)
