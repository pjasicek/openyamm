#!/usr/bin/env python3
"""Lane L6: paint eyeballs that Meshy painted as skin (the eye looks shut): sclera, iris and pupil by the angle from
each eyeball's gaze (sphere-fit centre; straight ahead turned --gaze-out outward), with a soft limbus and a little shading toward the rim.
Pieces are LOD0 dump pieces (l6_head_shells.py). Reads and overwrites textures/rob_<t>_raw_graded.png (the input kept
once as rob_<t>_raw_graded_preeyes.png). Run last before l6_build.sh (after l6_skin_smooth.py).
Usage: l6_eyes.py <family> <tier> <piece> [<piece> ...] [--iris R G B] [--iris-deg 24] [--pupil-deg 9] [--gaze-out 0.2]"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('tier')
ap.add_argument('pieces', type=int, nargs='+')
ap.add_argument('--iris', type=float, nargs=3, default=[78, 52, 34])
ap.add_argument('--iris-deg', type=float, default=24)
ap.add_argument('--pupil-deg', type=float, default=9)
ap.add_argument('--gaze-out', type=float, default=0.2)
a = ap.parse_args()
HERE = CREATURES / f'rob_{a.family}_claude'
T = HERE / 'textures'
src = T / f'rob_{a.tier}_raw_graded.png'
keep = T / f'rob_{a.tier}_raw_graded_preeyes.png'
if not keep.exists():
    shutil.copyfile(src, keep)
col = np.asarray(Image.open(keep).convert('RGB'), np.float32)
S = col.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
xyz = np.load(HERE / 'work' / 'uv_rob1.npz')['xyz']
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
w = d['weld']
wt = w[d['tri']]
n = int(w.max()) + 1
rr = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cc = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rr)), (rr, cc)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
cov = tri_id >= 0
out = col.copy()
sclera = np.array([228, 220, 210], np.float32)
iris = np.array(a.iris, np.float32)
pupil = np.array([14, 10, 8], np.float32)

# eyeball centres by sphere fit; the gaze turns --gaze-out outward (x, away from the pair's middle) from straight
# ahead: the bases set the eyeballs slightly medial to the lid openings, so a straight gaze reads cross-eyed
# (crossbowman, 2026-12-11: 0 cross-eyed, 0.42 too far out, 0.2 reads straight)
fits = []
for p in a.pieces:
    tris = np.nonzero(tl == p)[0]
    v = np.unique(xyz[tris].reshape(-1, 3), axis=0)
    A = np.c_[2 * v, np.ones(len(v))]
    fits.append((p, np.linalg.lstsq(A, (v ** 2).sum(1), rcond=None)[0][:3]))
mid_x = np.mean([c[0] for _, c in fits])
fits = [(p, c, np.array([np.sign(c[0] - mid_x) * a.gaze_out, 0.03, 1.0]) /
         np.linalg.norm([a.gaze_out, 0.03, 1.0]), 0) for p, c in fits]
for p, centre, gaze, nvis in fits:
    m = np.zeros(tri_id.shape, bool)
    m[cov] = tl[tri_id[cov]] == p
    ys, xs = np.nonzero(m)
    t = tri_id[ys, xs]
    pos = (xyz[t] * bary[ys, xs][:, :, None]).sum(1)
    dvec = pos - centre
    dvec /= np.linalg.norm(dvec, axis=1, keepdims=True) + 1e-12
    ang = np.degrees(np.arccos(np.clip(dvec @ gaze, -1, 1)))
    k_iris = np.clip((a.iris_deg + 1.5 - ang) / 3.0, 0, 1)[:, None]
    k_pupil = np.clip((a.pupil_deg + 1.0 - ang) / 2.0, 0, 1)[:, None]
    shade = np.clip(1.0 - (ang - 30) / 120, 0.55, 1.0)[:, None]
    c = sclera * shade
    c = c * (1 - k_iris) + iris * (0.8 + 0.2 * np.clip(ang / a.iris_deg, 0, 1))[:, None] * k_iris
    # a darker limbus ring
    ring = np.exp(-((ang - a.iris_deg) / 2.0) ** 2)[:, None]
    c = c * (1 - 0.35 * ring)
    c = c * (1 - k_pupil) + pupil * k_pupil
    out[ys, xs] = c
    print(f'piece {p}: texels {len(ys)}, centre {centre.round(3)} gaze {gaze.round(2)}, iris share {float((ang < a.iris_deg).mean()):.2f}')
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(src)
print('EYES', a.family, a.tier, a.pieces)
