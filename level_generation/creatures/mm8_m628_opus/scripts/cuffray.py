"""Gate, panel 3 point 15: rays from all round and from below at the left cuff: how many meet a back face first, and how many slip between hem and lining (front of the hem behind the ray's first miss). cuffray.py <glb> ..  24 directions, 4 heights, Standing 0 and Attack 20-34"""
import sys
import numpy as np
from glbpose import Model
def first(o, d, T):                                        # nearest hit per ray: distance, face, det sign (front > 0)
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; iv = 1 / np.where(ok, det, 1); s = o[:, None] - T[None, :, 0]; u = (s * h).sum(2) * iv; q = np.cross(s, e1[None]); w = (q @ d) * iv; t = (q * e2).sum(2) * iv; t = np.where(ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0), t, 9); i = t.argmin(1); return t[np.arange(len(o)), i], i, det[i]
for path in sys.argv[1:]:
    m = Model(path); f = m.fs('Breeches.L', 'Lining.breeches'); r = m.rest; edge = r[f][:, :, 2].max(1) > .95; tot = {}; cap = m.fs('Lining.breeches')
    for c, F in (('Standing', [0]), ('Attack', [20, 23, 26, 30, 34]), ('Walk', [0, 9, 18, 27]), ('Run', [0, 7, 14, 21])):
        n = b = 0
        for fr in F:
            v = m.pose(c, fr)[0]; T = v[f]; rim = v[np.unique(f[r[f][:, :, 2].max(1) < .60])]; o0 = rim.mean(0)
            for az in np.arange(0, 360, 15):
                for el in (-35, -15, 0, 15):
                    a, e = np.radians(az), np.radians(el); d = -np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); x = np.cross(d, [0, 0, 1]); x /= np.linalg.norm(x); y = np.cross(x, d); g = np.arange(-.09, .0901, .004); G = np.array([(i, j) for i in g for j in g]); o = o0 + G @ np.array([x, y]) - d * .6; t, i, det = first(o, d, T); h = t < 9; back = h & (det < 0) & ~edge[i]; n += int(h.sum()); b += int(back.sum())
        tot[c] = (b, n)
    print(path[-44:], {k: f'{a} of {b} rays meet a back face' for k, (a, b) in tot.items()})
