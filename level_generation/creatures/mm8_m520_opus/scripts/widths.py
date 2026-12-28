"""widths.py [glb]: widths of Standing 0 from the front in sprite pixels (203 = his height), rows counted from the crown; arms, trunk and head apart (by joint). Next to them the sprite sa0."""
import sys
from glbfilm import *; from glbfilm import _l, ptr
def runs(m): d = np.diff(np.r_[0, m.astype(int), 0]); return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))
def model(path, q=8):
    g = G(path); X, N, w = g.pose('Standing', 0); z1 = X[:, 2].max(); z0 = X[:, 2].min(); px = (z1 - z0) / 203; nm = [g.name[i] for i in g.jn]; top = np.take_along_axis(g.J, g.W.argmax(1)[:, None], 1)[:, 0]; arm = np.array([('UpperArm' in nm[i] or 'Forearm' in nm[i] or 'Hand' in nm[i] or 'Finger' in nm[i]) * (1 if '_L_' in nm[i] else 2) for i in top]); H, Wd = 203 * q, 200 * q; o = {}
    for k in (0, 1, 2):
        f = g.F[(arm[g.F] == k).sum(1) >= 2]; p = np.ascontiguousarray(np.stack([Wd / 2 + X[:, 0] / px * q, (z1 - X[:, 2]) / px * q, X[:, 1]], 1).astype('f4')); f = np.ascontiguousarray(f.astype('i4')); zb = np.empty(H * Wd, 'f4'); idx = np.empty(H * Wd, 'i4'); bc = np.zeros((H * Wd, 3), 'f4'); _l.rast(ptr(p), ptr(f), len(f), Wd, H, ptr(zb), ptr(idx), ptr(bc)); o[k] = idx.reshape(H, Wd) >= 0
    return o, q, px
def at(m, q, row): r = runs(m[int((row + .5) * q)]); return round((r[-1][1] - r[0][0]) / q, 1) if r else 0
if __name__ == '__main__':
    for p in sys.argv[1:] or [P / 'export/mm8_m520.glb']:
        o, q, px = model(p); print(p, 'px mm (game)', round(px * 1000, 2)); al = o[0] | o[1] | o[2]
        print(' head', {r: at(o[0], q, r) for r in (10, 13, 17, 20, 24, 28, 32)}); print(' trunk', {r: at(o[0], q, r) for r in (52, 58, 62, 66, 70, 72, 74, 76, 78, 80, 84, 88, 92, 96, 105, 110)})
        for k, s in ((2, 'R'), (1, 'L')): print(' arm', s, {r: at(o[k], q, r) for r in (60, 64, 68, 70, 72, 76, 78, 80, 82, 86, 90, 94, 96, 98, 100, 101, 102, 104, 106, 109)})
