"""Belt, skirt, boot cuffs, bracers and yoke of LOD2 and LOD3 built from their own rows and columns instead of collapsed (a collapse left the cuffs open, a notch in the yoke and no lining in the skirt). After the idea of
mm7_m174_opus/scripts/gridparts.py. Every corner is a vertex of LOD0, so weights and poses stay exact. build(level, F0, V, N, q, part) -> triangles (0, a, b, c, origin triangle); the origin says from which part the far texture is read:
the bands at both ends of a bracer read the brass rims, the inside of the skirt its lining.
Skirt: 24 columns, one at each edge of the 12 tabs; tabs with both faces; closed inside by a cone from the top of the tabs to one point under the pelvis, so that nobody looks up into an empty tunic."""
import numpy as np
FAM = ('Belt', 'Skirt', 'BootCuff', 'Bracer', 'Bracer_top', 'Bracer_low')
LEVEL = {'LOD2': dict(belt=[1, 2, 3], skirt=(0, 2), cuff=([0, 2, 6, 8], [0, 2, 4, 5, 7, 9, 11, 12]), bracer=([0, 1, 2, 4, 5, 6], [0, 2, 4, 6, 8, 10])),
         'LOD3': dict(belt=[1, 2], skirt=(0,), cuff=([2, 6, 8], [0, 2, 4, 5, 7, 9, 11, 12]), bracer=([0, 2, 4, 6], [0, 2, 5, 7, 10]), collar=([1, 3, 7, 9], np.arange(0, 24, 2)))}      # until 24 Dec: LOD2 656, LOD3 500 triangles (work/before_reduce/scripts)
def families(k): return FAM + (('Collar',) if 'collar' in LEVEL[k] else ())
def build(k, F0, V, N, q, part, PN):
    L = LEVEL[k]; ri = q['f']; at = {}; [at.setdefault(int(r), set()).add(int(v)) for r, v in zip(ri.ravel(), F0.ravel())]; at = {r: np.array(sorted(v)) for r, v in at.items()}; cen = V[F0].mean(1); T = []; X = lambda i: V[at[i][0]]; name = q['part']; fn0 = np.cross(V[F0[:, 1]] - V[F0[:, 0]], V[F0[:, 2]] - V[F0[:, 0]]); fn0 /= np.maximum(np.linalg.norm(fn0, axis=1), 1e-12)[:, None]
    def tri(t, out, origin):
        a, b, c = t; m = np.cross(X(b) - X(a), X(c) - X(a)); l = np.linalg.norm(m)
        if l < 1e-9: return
        if m @ out < 0: b, c, m = c, b, -m
        vs = [at[x][np.argmax(N[at[x]] @ m)] for x in (a, b, c)]; f = np.flatnonzero(name == origin); d = ((cen[f] - V[vs].mean(0)) ** 2).sum(1) + 1e-3 * (fn0[f] @ (m / l) < -.2); T.append([0, *vs, f[np.argmin(d)]])
    def quad(a, b, c, d, out, origin):
        for t in (((a, b, d), (b, c, d)) if np.linalg.norm(X(a) - X(c)) > np.linalg.norm(X(b) - X(d)) else ((a, b, c), (a, c, d))): tri(t, out, origin)
    def tube(n, C, rows, cols, origin=None):
        """rows of a lathe from inside over the edge outside and in again: outward is to the right of the way along the profile"""
        b = int(np.flatnonzero(part == PN.index(n))[0]); ring = lambda r: np.array([X(b + r * C + c) for c in range(C)]); mid = [ring(r).mean(0) for r in rows]; ax = mid[len(mid) // 2] - mid[0]; big = max(rows, key=lambda r: np.linalg.norm(ring(r) - ring(r).mean(0), axis=1).mean()); ctr = np.mean([ring(r).mean(0) for r in rows], 0); R = [np.linalg.norm(ring(r) - ring(r).mean(0), axis=1).mean() for r in rows]; e = np.linalg.svd(ring(big) - ring(big).mean(0))[2][2]
        H = [(m - ctr) @ e for m in mid]; al = [ring(r) for r in range(int((part == PN.index(n)).sum()) // C)]; ha = [(q.mean(0) - ctr) @ e for q in al]; ra = [np.linalg.norm(q - q.mean(0), axis=1).mean() for q in al]; area = sum(ha[i] * ra[(i + 1) % len(ra)] - ha[(i + 1) % len(ra)] * ra[i] for i in range(len(ra)))      # which way the profile runs: from all its rows, two of them enclose nothing
        for i, (r0, r1) in enumerate(zip(rows[:-1], rows[1:])):
            dh, dr = H[i + 1] - H[i], R[i + 1] - R[i]; nh, nr = (-dr, dh) if area < 0 else (dr, -dh)
            for c0, c1 in zip(cols, np.roll(cols, -1)):
                p = [b + r0 * C + c0, b + r0 * C + c1, b + r1 * C + c1, b + r1 * C + c0]; m = np.mean([X(x) for x in p], 0) - ctr; m = m - e * (m @ e); quad(*p, m / np.linalg.norm(m) * nr + e * nh, (origin or {}).get(i, n))
    for s in 'LR': tube('BootCuff.' + s, 14, *L['cuff']); n_ = len(L['bracer'][0]); tube('Bracer.' + s, 12, *L['bracer'], {0: 'Bracer_top.' + s, n_ - 2: 'Bracer_low.' + s} | ({1: 'Bracer_top.' + s, n_ - 3: 'Bracer_low.' + s} if n_ > 4 else {}))
    tube('Belt', 20, L['belt'], np.arange(20))      # with fewer sides skirt and tunic come through
    if 'collar' in L: tube('Collar', 24, *L['collar'])
    b = int(np.flatnonzero(part == PN.index('Skirt'))[0]); hem = np.arange(180, 249); z = np.array([X(b + i)[2] for i in hem]); jump = [i for i in range(69) if abs(z[i] - z[(i + 1) % 69]) > .012]; assert len(jump) == 24, len(jump)
    E_ = [((hem[i], hem[(i + 1) % 69]) if z[i] > z[(i + 1) % 69] else (hem[(i + 1) % 69], hem[i]), z[i] > z[(i + 1) % 69]) for i in jump]; an = lambda i: np.arctan2(X(b + i)[1] + .03, X(b + i)[0]); near = lambda r, i: r * 45 + int(np.argmin([abs(np.angle(np.exp(1j * (an(r * 45 + c) - an(i))))) for c in range(45)])); rows = [[near(r, u) for (u, _), _ in E_] for r in L['skirt']] + [[u for (u, _), _ in E_]]; out = lambda *p: (np.mean([X(b + x) for x in p], 0) - [0, -.03, 0]) * [1, 1, 0]
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for i in range(24): j = (i + 1) % 24; p = (r0[i], r0[j], r1[j], r1[i]); quad(*(b + x for x in p), out(*p), 'Skirt')
    top = b + 363 + int(np.argmin([np.hypot(X(b + 363 + c)[0], X(b + 363 + c)[1] + .038) for c in range(45)])); tabs = 0
    for i in range(24):
        j = (i + 1) % 24; tri((b + rows[-1][i], b + rows[-1][j], top), np.array([0, 0, -1.]), 'Skirt')
        if E_[i][1]: p = (E_[i][0][0], E_[j][0][0], E_[j][0][1], E_[i][0][1]); o = out(*p); quad(*(b + x for x in p), o, 'Skirt'); quad(*(b + x for x in p), -o, 'Skirt'); tabs += 1
    assert tabs == 12; return np.array(T)
