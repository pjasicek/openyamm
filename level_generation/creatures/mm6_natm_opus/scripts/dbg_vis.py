"""Leg skin that shows through the cloth, and cloth or cords inside the legs, as the eye sees them: from 12 directions the first surface hit by a ray; counted is skin of the thighs that lies in front of a cloth point it should be behind. dbg_vis.py"""
import sys
from anim import *
from geo import Mesh
from proxy import PV, PLEG, pskin
d = np.load(P / 'work/clips.npz'); ln = np.nonzero(BASE == 'Loin')[0]; cd = np.nonzero(np.isin(BASE, ('HipCord', 'HipBead')))[0]; am = np.maximum(ARM['L'], ARM['R']); SK = F[(BASE[F[:, 0]] == 'Skin') & (am[F].max(1) < .3)]; LEG = np.vstack([SK, PLEG + len(r.V)]); zr = r.V[:, 2]
for c in ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Fidget', 'Death'):
    R, p = d[c + '|R'], d[c + '|p']; rows = {}
    for f in range(0, len(R), 6 if c in ('Standing', 'Fidget') else 1):
        X = np.vstack([r.skin(R[f:f + 1], p[f:f + 1])[0], pskin(R[f:f + 1], p[f:f + 1])[0]]); T = Tree(X, LEG); fur = Tree(X, F[BASE[F[:, 0]] == 'HipFur'])
        for n, idx in (('cloth', ln), ('cord', cd)):
            dd, i, q, _, nn = T.near(X[idx], .06); so = ((X[idx] - q) * nn).sum(1); m = (so < 0) & (-so > .6 * dd) & (dd > .004); z = zr[idx]
            for lab, lo, hi in (('above .78 (under the fur)', .78, 2), ('.60-.78', .60, .78), ('below .60', 0, .60)): k = m & (z >= lo) & (z < hi); a = rows.setdefault((n, lab), [0, 0, 0, -1]); a[0] += int(k.any()); a[1] = max(a[1], int(k.sum())); (a.__setitem__(2, round(1e3 * float(dd[k].max()))), a.__setitem__(3, f)) if k.any() and 1e3 * dd[k].max() > a[2] else 0
    print(c, len(R), 'frames |', '; '.join(f'{n} {l}: frames {a[0]}, points {a[1]}, deepest mm {a[2]} @ {a[3]}' for (n, l), a in rows.items() if a[0]))
