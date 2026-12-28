"""The cutlass from the native side view skesta2, LOD0, grey. cutlass.py -> export/mm6_ske_sword_opus.glb (gltf y up) and work/cutlass.npz.
Frame of the installed attachment: +y along the blade, -z the cutting edge, x the thickness; the pommel ends at y -0.076, the point lies at 0.604."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import glbw
K = .68 / 118; Y = lambda x: (np.asarray(x, float) - 119.2) * K; Z = lambda y: (156 - np.asarray(y, float)) * K       # sprite pixels -> metres
parts = []; I3 = np.eye(3)
def grid(R, name, col, cap0=None, cap1=None, ang=40):
    """R (rows, around, 3), closed around -> triangles facing outward."""
    n, m = R.shape[:2]; V = R.reshape(-1, 3); F = []
    for i in range(n - 1):
        for j in range(m): a, b = i * m + j, i * m + (j + 1) % m; F += [(a, b, a + m), (b, b + m, a + m)]
    V = list(V)
    for c, r in ((cap0, 0), (cap1, n - 1)):
        if c is None: continue
        V.append(c); k = len(V) - 1; F += [(r * m + j, k, r * m + (j + 1) % m)[::1 if r == 0 else -1] for j in range(m)]
    V, F = np.array(V, float), np.array(F); c = V.mean(0); vol = np.einsum('ij,ij->i', V[F[:, 0]] - c, np.cross(V[F[:, 1]] - c, V[F[:, 2]] - c)).sum(); F = F if vol > 0 else F[:, ::-1]; a = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); F = F[a > 1e-12]; parts.append((V, F, col, None, ang)); __name__ == '__main__' and print(f'{name:10s}{len(F):5d} triangles')
# blade: back and edge outline read off the grid, then smooth curves through them
from scipy.interpolate import PchipInterpolator as PC
bk = PC([131, 140, 150, 165, 180, 190, 200, 212, 219, 224], [152.2, 151.4, 150.6, 149.5, 148., 147., 146.1, 145.4, 145.1, 145.]); eg = PC([131, 150, 160, 170, 180, 190, 200, 207, 213, 218, 224], [158.5, 158.6, 158.6, 158.4, 157.8, 156.7, 154.9, 152.9, 150.6, 148.4, 145.])
xs = np.r_[131, 134, np.linspace(142, 190, 7), 196, 201, 206, 210.5, 214.5, 218, 221]; tb = PC([131, 150, 180, 205, 221], [.0105, .0098, .0080, .0056, .0030]); fu = PC([131, 136, 145, 190, 203, 221], [0, 0, 1, 1, 0, 0]); fe = PC([131, 192, 207, 221], [0, 0, .75, .9])
rows = []
for x in xs:
    t, b, e, f, q = tb(x) / 2, Z(bk(x)), Z(eg(x)), fu(x), fe(x); prof = [(0, .80 * (1 - q)), (.07, 1 - .35 * q), (.17, 1), (.27, 1 - .42 * f), (.38, 1 - .10 * f), (.62, .92), (.86, .34)]           # (part of the width, part of the half thickness): flat back, groove, bevel to the edge
    left = [(k * t, Y(x), b + (e - b) * w) for w, k in prof]; rows.append(left + [(0, Y(x), e)] + [(-a, y, z) for a, y, z in left[::-1]])
grid(np.array(rows), 'blade', 0, cap1=np.array([0, Y(224), Z(145)]), ang=6.5)
def sweep(px, rad, flat, name, col, m=8, ang=60):
    c = np.array([(0, Y(x), Z(y)) for x, y in px]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; u = s; c = PC(s, c)(u); r = PC(s, np.array(rad) * K)(u); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.cross(t, [1, 0, 0]); a = (np.arange(m) + .5) / m * 2 * np.pi
    grid(np.array([c[i] + r[i] * (np.cos(a)[:, None] * n[i] + flat * np.sin(a)[:, None] * [1, 0, 0]) for i in range(len(u))]), name, col, c[0] - t[0] * r[0] * .55, c[-1] + t[-1] * r[-1] * .55, ang)
# guard: both ends curl towards the point (sprite), a thick middle block round the blade root
sweep([(137.5, 141.1), (136.3, 141.7), (135.1, 142.5), (134.0, 143.6), (133.1, 145.1), (132.45, 147.1), (132.1, 150), (131.8, 156), (131.55, 160.2), (131.6, 162.6), (132.0, 164.3), (132.8, 165.6), (133.9, 166.5), (135.2, 167.0)],
      [.42, .74, 1.0, 1.22, 1.42, 1.56, 1.66, 2.05, 1.62, 1.5, 1.34, 1.1, .78, .42], 1.15, 'guard', 1)
def lathe(px, name, col, m=10, oval=(1, 1), ang=50):
    a = (np.arange(m) + .5) / m * 2 * np.pi; R = np.array([[(r * K * oval[0] * np.cos(q), Y(x), Z(156) + r * K * oval[1] * np.sin(q)) for q in a] for x, r in px]); grid(R, name, col, np.array([0, Y(px[0][0]), Z(156)]), np.array([0, Y(px[-1][0]), Z(156)]), ang)
lathe([(128.6, 2.3), (129.3, 2.9), (133.6, 2.9), (134.3, 2.4)], 'block', 1, 10, (.9, 1.3), 40)
g = np.linspace(112.8, 128.6, 15); lathe([(x, 2.35 + .35 * np.sin(np.pi * (x - 112.8) / 15.8) + (.22 if i % 2 else 0)) for i, x in enumerate(g)], 'grip', 2, 8, (.86, 1.1), 75)
lathe([(105.9, .3), (106.6, .8), (107.8, 1.35), (108.8, 2.2), (110.0, 3.2), (111.1, 3.6), (112.2, 3.0), (112.8, 2.3), (113.2, 2.3)], 'pommel', 1, 10)
if __name__ == '__main__':
    G = glbw.Glb('OpenYAMM mm6_ske_opus cutlass'); G.mat('blade', (.60, .62, .64), .9, .38); G.mat('fittings', (.46, .47, .49), .9, .45); G.mat('grip', (.25, .25, .26), 0, .8); G.mesh('Sword', parts, axes=I3); (P / 'export').mkdir(exist_ok=True); G.save(P / 'export/mm6_ske_sword_opus.glb')
    V = np.vstack([p[0] for p in parts]); print('triangles', sum(len(p[1]) for p in parts), 'from', V.min(0).round(4), 'to', V.max(0).round(4))
    for p, n in zip(parts, ('blade', 'guard', 'block', 'grip', 'pommel')):
        e = np.sort(np.r_[p[1][:, :2], p[1][:, 1:], p[1][:, ::2]], 1); _, k = np.unique(e, axis=0, return_counts=True); print(f'  {n:8s} open edges {(k == 1).sum()}  shared by more than two {(k > 2).sum()}')
