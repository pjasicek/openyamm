"""Traces see-through places by part, without Blender: a pixel whose nearest surface is a BACK face with no front face within 25 mm behind it is a hole, because the game draws front faces only.
holes.py [out.png] [clip ...]: prints pixels (3 mm) by part, clip, frame and view and draws the largest spots in red. Views: eye level and a little below and above (-15, 10, 35 degrees), 12 directions."""
import sys, multiprocessing, collections; import numpy as np; import fast; from fast import C, pf, pi, view_axes; from pose import Fig; from PIL import Image, ImageDraw; from scipy.ndimage import label
G = Fig(); VA = np.vstack([G.V, G.sv + 99]); OUT = next((a for a in sys.argv[1:] if a.endswith('.png')), None); CLIPS = [a for a in sys.argv[1:] if not a.endswith('.png')] or [c for c in G.names if c != 'Dead']; PX = .003
def buf(X, F, r, u, d, at, R, cull):
    q = X - at; P = np.c_[R / 2 + q @ r / PX, R / 2 - q @ u / PX, -(q @ d)].astype('f4'); t = P[F[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C'); n = np.zeros_like(t); c = np.ones((len(F), 3), 'f4'); z = np.full(R * R, 1e9, 'f4'); im = np.zeros((R * R, 3), 'f4'); i = np.full(R * R, -1, 'i4'); L = np.ones(9, 'f4')
    C.raster(len(F), pf(t), pf(n), pf(c), R, R, pf(z), pf(im), pi(i), pf(L), int(cull)); return z.reshape(R, R), i.reshape(R, R)
def one(a):
    c, f = a; X = G.mesh(c, f); F = G.F; out = []; fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); lo, hi = X.min(0), X.max(0); at = (lo + hi) / 2; R = int(np.linalg.norm(hi - lo) / PX) + 8
    for el in (-15, 10, 35):
        for az in range(0, 360, 30):
            r, u, d = view_axes(az, el); z0, i0 = buf(X, F, r, u, d, at, R, False); z1, _ = buf(X, F, r, u, d, at, R, True); m = (i0 >= 0) & (z1 - z0 > .025); m &= (fn[np.maximum(i0, 0)] @ d) < 0; lb, n = label(m)
            for k in range(1, n + 1):
                q = lb == k; s = int(q.sum())
                if s >= 3: fc = np.bincount(i0[q]).argmax(); y, x = np.argwhere(q).mean(0); out.append((s, c, f, az, el, str(G.fp[fc]), VA[F[fc]].mean(0).round(2).tolist(), (at + r * (x - R / 2) * PX - u * (y - R / 2) * PX).tolist()))
    return out
if __name__ == '__main__':
    J = [(c, f) for c in CLIPS for f in sorted({int(x) for x in np.linspace(0, G.n(c) - 1, 5 if c in ('Standing', 'Fidget') else 9)})]
    with multiprocessing.get_context('fork').Pool(5) as pool: H = [h for o in pool.map(one, J, chunksize=1) for h in o]
    H.sort(key=lambda h: -h[0]); by = collections.defaultdict(lambda: [0, 0, collections.Counter()])
    for h in H: b = by[h[5]]; b[0] += h[0]; b[1] += 1; b[2][h[1]] += h[0]
    print('HOLES', sum(h[0] for h in H), 'pixels of 3 mm in', len(J) * 36, 'pictures,', len(H), 'spots')
    for p, b in sorted(by.items(), key=lambda x: -x[1][0]): print(f'   {p:10s} {b[0]:6d} px in {b[1]} spots', dict(b[2].most_common(5)))
    for h in H[:14]: print('  ', *h[:7])
    if OUT:
        cells = []; seen = collections.Counter()
        for s, c, f, az, el, p, rest, at in H:
            if seen[c, p] >= 2 or len(cells) >= 24: continue
            seen[c, p] += 1; X = G.mesh(c, f); im = Image.fromarray((fast.draw(X, G.F, 1 - (1 - G.col) ** 2.2, az, el, at, .30, 330, bg=np.array([.75, .02, .02], 'f4')) * 255).astype('u1')); D = ImageDraw.Draw(im); D.ellipse((145, 145, 185, 185), outline=(255, 255, 0)); D.text((4, 3), f'{c} f{f} az {az} el {el} {p} {s} px', fill=(255, 255, 255)); cells.append(np.asarray(im) / 255)
        if cells: fast.save([cells[i:i + 6] for i in range(0, len(cells), 6)], OUT)
