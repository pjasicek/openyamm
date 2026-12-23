"""Step 2a: which surface can ever be seen? Every rigid group is looked at from ~110 directions; seen vertices are marked and low.py drops the rest.
visible.py <group> ... -> work/v_<group>.npz with each part and its seen flags."""
import sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
SRC = {'chest': 'cuirass neck belt', 'pelvis': 'belt cuirass', 'head': 'skull crown', 'jaw': 'skull', 'calf': 'leg boot', 'foot': 'boot', 'thigh': 'leg', 'forearm': 'arm bracer', 'upperarm': 'arm', 'hand': 'hand', 'wing': 'wing'}
OCC = {'chest': lambda n: n.split('.')[0] in ('Cuirass', 'Bat', 'Rim', 'Gem', 'Inner', 'Neck', 'Sinew', 'Belt', 'Bone'), 'pelvis': lambda n: n in ('Belt', 'Disc', 'Buckle', 'Bone.pelvis', 'Cuirass'), 'head': lambda n: n.split('.')[0] in ('Skull', 'Crown', 'Tine', 'Gem') or n == 'Teeth.up', 'jaw': lambda n: n in ('Jaw', 'Sinew.jaw', 'Teeth.low'), 'calf': lambda n: n.split('.')[-2] in ('tibia', 'fibula', 'shin') or n in ('Boot.L', 'Cuff.L', 'Red.boot.L', 'Gem.boot.L', 'Lace.L', 'Sole.L'),
       'thigh': lambda n: any(k in n for k in ('femur', 'thigh', 'patella')), 'forearm': lambda n: any(k in n for k in ('ulna', 'radius', 'forearm', 'racer')), 'upperarm': lambda n: any(k in n for k in ('humerus', 'upperarm')), 'hand': lambda n: True, 'wing': lambda n: True}
KEEP = {'chest': lambda n: n.split('.')[0] not in ('Belt', 'Bone'), 'pelvis': lambda n: n != 'Cuirass'}
for grp in sys.argv[1:]:
    M = {}
    for s in SRC[grp].split():
        z = np.load(P / f'work/s_{s}.npz')
        for n in map(str, z['names']):
            if OCC[grp](n): M[n] = (z[n + '_v'], z[n + '_f'])
    names = list(M); V = np.concatenate([M[n][0] for n in names]); off = np.cumsum([0] + [len(M[n][0]) for n in names]); Q = np.concatenate([M[n][1] + o for n, o in zip(names, off)]); ce = V[Q].mean(1); mid = (V[Q] + np.roll(V[Q], -1, 1)) / 2; vn = np.zeros_like(V); fn = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]])
    for i in range(4): np.add.at(vn, Q[:, i], fn)
    vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-15; A = np.concatenate([V, ce]); seen = np.zeros(len(V), bool); g = np.arange(110) + .5; ph = np.arccos(1 - 2 * g / 110); th = math.pi * (1 + 5 ** .5) * g; px = .0024 if grp in ('chest', 'pelvis', 'wing', 'calf') else .0017 if grp != 'hand' else .0012
    for d in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]:
        r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d); x, y, w = A @ r, A @ u, A @ d; X = ((x - x.min()) / px).astype(int); Y = ((y - y.min()) / px).astype(int); nx = X.max() + 1; i = Y * nx + X; Z = np.full(nx * (Y.max() + 1), -9.); np.maximum.at(Z, i, w); j = i[:len(V)]; c = vn @ d; seen |= (w[:len(V)] > Z[j] - .0010 - .55 * px / np.maximum(c, .45)) & (c > .15)
    f = seen[Q].any(1); m = np.zeros(len(V), bool); m[Q[f]] = True; f = m[Q].any(1); m[:] = False; m[Q[f]] = True; f = m[Q].any(1); out = {}; k = np.cumsum([0] + [len(M[n][1]) for n in names]); nn = [n for n in names if KEEP.get(grp, lambda n: True)(n)]
    for n, a, b in zip(names, k[:-1], k[1:]):
        if n in nn: o = off[names.index(n)]; out[n + '_v'], out[n + '_f'], out[n + '_s'] = M[n][0], M[n][1], seen[o:o + len(M[n][0])]; print(f'{grp:9s} {n:18s} {b - a:7d} -> {f[a:b].sum():7d}')
    np.savez_compressed(P / f'work/v_{grp}.npz', names=np.array(nn), **out)
