#!/usr/bin/env python3
"""seen0.py <glb> : pixels each LOD0 triangle gets from 36 directions in the rest pose, over the pixels it would get alone -> work/reduce/seen0.npz (share per triangle in the order of shell.F), and what that says of the cuffs."""
import io, sys; from contextlib import redirect_stdout; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; f0 = sys.argv[1]; src = (H / 'quick.py').read_text(); cut = src.index('CEN = {}'); sys.argv = ['quick.py', f0, '--level', '1', '--ss', '3']; exec(src[:cut].replace("Path(__file__)", "Path('" + str(H / 'quick.py') + "')"), globals())
import shell; from scipy.spatial import cKDTree
with redirect_stdout(io.StringIO()): hide = shell.inner()
d, B = load(f0); M = d['meshes'][0]; mats = {p['material']: tex(d, B, p['material']) for p in M['primitives']}; Q = posed(d, B, M, None); off = np.cumsum([0] + [len(q[0]) for q in Q]); X, N, U = (np.concatenate([q[i] for q in Q]) for i in (0, 1, 2)); F = np.concatenate([q[3] + o for q, o in zip(Q, off)]); C = (mats, np.concatenate([np.full(len(q[3]), q[4]) for q in Q])); size = 1700; cen = (X.min(0) + X.max(0)) / 2; seen = np.zeros(len(F)); col = np.zeros(len(F)); area = np.zeros(len(F)); T_ = X[F]; n = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]) / 2
for el in (-15, 10, 40):
    for az in range(0, 360, 30):
        im, mk, pt = draw(X, np.zeros_like(N), U, C, F, np.arange(len(F)), az, el, size, cen); k = pt[mk]; seen += np.bincount(k, minlength=len(F)); col += np.bincount(k, (im[mk] / .55) @ [.299, .587, .114], minlength=len(F)); z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); area += np.maximum(0, -(n @ D)) * S * S
i = cKDTree(shell.CEN).query(T_.mean(1))[1]; share = np.zeros(len(shell.F)); share[i] = seen / np.maximum(area, 1e-9); np.savez(H.parents[1] / 'work/reduce/seen0.npz', share=share)
pn = shell.PN[i]; hd = hide[i]; sh = share[i]
for x in ('Cuff', 'Boot', 'Sole', 'Sleeve', 'Bracer', 'Belt', 'Wing', 'Cloth'):
    m = np.char.startswith(pn.astype(str), x); print(x, 'faces', m.sum(), 'hidden by shell.py', (m & hd).sum(), '| not hidden: ', *[f'share {a_}-{b_}: {(k := m & ~hd & (sh >= a_) & (sh < b_)).sum()} faces, colour {col[k].sum() / max(seen[k].sum(), 1):.0f}' for a_, b_ in ((0, .05), (.05, .2), (.2, .5), (.5, 9))])
