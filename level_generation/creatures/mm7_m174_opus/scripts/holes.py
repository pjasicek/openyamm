"""Which part looks open? Pictures with and without back faces from many sides: a pixel that shows a back face in the one and background (or something far behind) in the other is a hole. holes.py [res]: pixels per part, with the worst views."""
import sys; from collections import Counter; import numpy as np, fast; from pose import Fig
G = Fig(); R = int(sys.argv[1]) if len(sys.argv) > 1 else 420; NP = len(G.F); ids = np.arange(1, NP + 1); C = np.stack([ids & 63, (ids >> 6) & 63, (ids >> 12) & 63], 1) / 64.; T, W = Counter(), {}
def code(X, az, el, at, s, cull):
    im = fast.draw(X, G.F, C, az, el, at, s, R, ss=1, cull=cull, N=np.zeros_like(X), bg=(0, 0, 0)); return im
probe = code(G.mesh('Standing', 0), 0, 0, [0, 0, 1], 2.2, True); print('colours', probe.max())
for c, fr in (('Standing', (0,)), ('Walking', (7, 21)), ('Attack', (8, 14, 18, 24)), ('Cast', (12, 24)), ('Fidget', (50,)), ('Hit', (4, 9)), ('Death', (10, 20, 30, 52))):
    for f in fr:
        X = G.mesh(c, f); at = X.mean(0); m = X[G.F]; n = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; k = np.zeros(len(X))
        for az in range(0, 360, 45):
            for el in (-20, 10, 50):
                a = fast.draw(X, G.F, np.ones((NP, 3)), az, el, at, 2.2, R, ss=1, cull=True, bg=(0, 0, 0)).max(2) > 0; b = fast.draw(X, G.F, np.ones((NP, 3)), az, el, at, 2.2, R, ss=1, cull=False, bg=(0, 0, 0)).max(2) > 0; h = b & ~a
                if not h.any(): continue
                r, u, d = fast.view_axes(az, el); q = m.mean(1) - at; x = (q @ r / 2.2 + .5) * R; y = (.5 - q @ u / 2.2) * R; back = (n @ d) > 0
                for yy, xx in np.argwhere(h):
                    dd = np.hypot(x - xx, y - yy) + 1e3 * ~back; i = dd.argmin(); p = G.fp[i]; T[p] += 1; W.setdefault(p, Counter())[(c, f, az, el)] += 1
for p, k in T.most_common(): print(f'{p:10s} {k:5d}', W[p].most_common(4))
