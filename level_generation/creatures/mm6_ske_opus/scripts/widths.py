"""Widths of the thin parts in the stand, in sprite pixels (5.66 mm), front and side, beside the sprite's (mean of the panel's three measurements) -> work/widths.txt. A limb is measured across its own direction in the picture, middle third, median."""
import numpy as np, export, moves as M, retarget as T, idle
from bones import Bones
from rig import *
q = idle.standing(); R, p = export.full('Standing', q); B = Bones(); B.pose(R[0], p[0]); PX = .00566; out = []
SP = {'forearm right': (6.6, 6.9), 'forearm left': (4.8, 4.4), 'shin right': (6.0, 8.2), 'shin left': (7.0, 8.2), 'thigh right': (4.2, 5.7), 'thigh left': (5.0, 5.7), 'upper arm right': (3.1, 3.5), 'upper arm left': (3.0, 3.5), 'neck': (8.0, 9.7), 'waist': (11.7, 11.0)}
def limb(g, a, b, c):
    e, w = p[0, JI[a]][[c, 2]], p[0, JI[b]][[c, 2]]; L = np.linalg.norm(w - e); ax = (w - e) / L; pe = np.array([-ax[1], ax[0]]); x = np.vstack([B.x[k] for k in g])[:, [c, 2]] - e; t = x @ ax / L; y = x @ pe; return np.median([np.ptp(y[abs(t - m) < .02]) for m in np.linspace(.36, .64, 9)]) / PX
def column(g, c, lo, hi): x = np.vstack([B.x[k] for k in g]); s = [np.ptp(x[abs(x[:, 2] - z) < .003][:, c]) for z in np.linspace(lo, hi, 25)]; return np.median(s) / PX, min(s) / PX, max(s) / PX
for S in ('Right', 'Left'):
    for n, g, a, b in (('forearm', (S + 'ForeArm', S + 'Radius'), 'ForeArm', 'Hand'), ('upper arm', (S + 'Arm',), 'Arm', 'ForeArm'), ('thigh', (S + 'UpLeg',), 'UpLeg', 'Leg'), ('shin', (S + 'Leg',), 'Leg', 'Foot')):
        k = f'{n} {S.lower()}'; f, s = (limb(g, S + a, S + b, c) for c in (0, 1)); out.append(f'{k:16s} front {f:4.1f} (sprite {SP[k][0]})   side {s:4.1f} ({SP[k][1]})')
for k, g, lo, hi in (('neck', [x for x in B.g if x.startswith('Neck.')][1:6], 1.300, 1.385), ('waist', [x for x in B.g if x.startswith('Lumbar')], .955, 1.018)):
    f, s = (column(g, c, lo, hi) for c in (0, 1)); out.append(f'{k:16s} front {f[0]:4.1f} ({f[1]:.1f} to {f[2]:.1f}; sprite {SP[k][0]})   side {s[0]:4.1f} ({s[1]:.1f} to {s[2]:.1f}; {SP[k][1]})')
E_ = []
for (v, f, m, j_, a), n in zip(*body()):      # true sections through the triangles
    if n.startswith('Neck.'): w = j_[0]; x = sum(w[k] * ((v - JX[k]) @ R[0, k].T + p[0, k]) for k in np.flatnonzero(w)); f = np.asarray(f); E_.append(np.concatenate([x[f[:, [0, 1]]], x[f[:, [1, 2]]], x[f[:, [2, 0]]]]))
E_ = np.concatenate(E_)
def cut(z, c): a, b = E_[:, 0], E_[:, 1]; k = (a[:, 2] - z) * (b[:, 2] - z) < 0; t = (z - a[k, 2]) / (b[k, 2] - a[k, 2]); y = a[k, c] + t * (b[k, c] - a[k, c]); return np.ptp(y) / PX if len(y) else np.nan
w_ = np.array([cut(z, 0) for z in np.linspace(1.300, 1.385, 120)]); out.append(f'neck, true cuts  front median {np.nanmedian(w_):.1f}, narrow quarter {np.nanpercentile(w_, 25):.1f}, narrowest {np.nanmin(w_):.1f}, widest {np.nanmax(w_):.1f} (sprite 8.0)')
(P / 'work/widths.txt').write_text('\n'.join(out)); print('\n'.join(out))
