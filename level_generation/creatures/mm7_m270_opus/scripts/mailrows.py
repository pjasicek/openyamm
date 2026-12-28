"""The mail as rows of single scales, laid on by calculation: every mail part is a grid of the game mesh (columns round the body, points from top to hem), so each texel gets a place V down the cloth (metres,
the same for a whole ring of points: rows run level round the body) and a share u of the way round. Rows are PV high (measured on the bitmap: 4.2 to 4.5 px = 36 to 38 mm), each row holds as many scales as fit its own
length, every second row is shifted by half. rows(which atlas raster) -> shade, height slopes and one random number per scale; the paint gives colour, wear and folds (compose.py)."""
from pathlib import Path
import numpy as np
import raster, skel
P = Path(__file__).resolve().parents[1]
GRID = {'Skirt': (60, True, 'skirt'), 'SkirtIn': (30, True, 'skirt'), 'Coif': (21, False, 'fine'), 'CoifIn': (11, False, 'fine'), 'Sleeve.L': (12, True, 'fine'), 'Sleeve.R': (12, True, 'fine'), 'SleeveIn.L': (12, True, 'fine'), 'SleeveIn.R': (12, True, 'fine'), 'Dome': (12, True, 'fine')}
def grids(q, V0):
    """per part: grid shape, V per point (metres from the top), u per point (0..1), length of each ring"""
    out = {}
    for n, (c, shut, kind) in GRID.items():
        j = [str(x) for x in q['parts']].index(n); vid = np.unique(q['f'][q['part'] == j]); full = np.load(P / 'work/frozen/rig.npz')['part']; vid = np.nonzero(full == j)[0]; k = len(vid) // c; X = V0[vid[:c * k]].reshape(c, k, 3)
        d = np.linalg.norm(np.diff(X, axis=1), axis=2).mean(0); V = np.r_[0, np.cumsum(d)]; r = np.linalg.norm((np.roll(X, -1, 0) - X) if shut else np.diff(X, axis=0), axis=2); s = np.concatenate([np.zeros((1, k)), np.cumsum(r, 0)]); L = s[-1]; u = s / np.maximum(L, 1e-6)
        Vp = np.broadcast_to(V, (c, k)).copy()
        if n.startswith('Sleeve'):          # level rows round the arm, not along the wavy edges
            m = np.array([-1 if n.endswith('.R') else 1, 1, 1]); ax = np.asarray(skel.J['elbow']) - skel.J['shoulder']; ax = ax / np.linalg.norm(ax); Vp = (X * m - skel.J['shoulder']) @ ax + .03; V = Vp.mean(0)
        out[n] = dict(Vp=Vp, vid=vid, c=c, k=k, shut=shut, V=V, u=u[:c], L=L, kind=kind, part=j)
    return out
def pattern(u, V, Vk, Lk, shut, pv, pu):
    """Overlapping scales. returns shade parts (gap, rim, body dish), height (0..1), id"""
    nmax = int(np.ceil(Vk[-1] / pv)) + 3; cnt = np.maximum(3, np.round(np.interp((np.arange(-1, nmax) + .5) * pv, Vk, Lk) / pu)).astype(int)
    def cell(j):                                                        # x -1..1 inside the scale of row j, its number
        n = cnt[np.clip(j + 1, 0, len(cnt) - 1)]; a = u * n + np.where(j % 2, .5, 0) if shut else (u - .5) * n + np.where(j % 2, .5, 0); i = np.floor(a); return 2 * (a - i) - 1, np.where(shut, i % n, i)
    q = V / pv; low = lambda j: (lambda x: j + 1.04 - .30 * np.abs(x) ** 3.2)(cell(j)[0]); j = np.floor(q).astype(int); j = np.where(q < low(j - 1), j - 1, np.where(q < low(j), j, j + 1)); x, i = cell(j); dn = low(j) - q; up = q - low(j - 1)
    gap = np.exp(-(np.maximum(up, 0) / .15) ** 2) + .8 * np.exp(-((1 - np.abs(x)) / .10) ** 2) * (dn > .05); rim = np.exp(-((dn - .13) / .10) ** 2); dish = np.exp(-(x / .55) ** 2 - ((dn - .62) / .26) ** 2)
    ht = np.clip(1 - dn / 1.5, 0, 1) * .75 + .35 * rim - .22 * dish - .5 * np.exp(-(dn / .045) ** 2) - .35 * np.clip(gap, 0, 1); h = np.sin(j * 127.1 + i * 311.7 + 17.3) * 43758.5453; return np.clip(gap, 0, 1), rim, dish, ht, h - np.floor(h)
def rows(which, N, size, amp):
    """size: {kind: (row height, scale width)} metres; amp: height of a scale / its row"""
    q = np.load(P / f'work/frozen/geo_{which}.npz'); G = grids(q, q['v']); uv = (q['uv'] * [1, -1] + [0, 1]) * N; Z = lambda: np.zeros((N, N), 'f4'); A = dict(gap=Z(), rim=Z(), dish=Z(), rnd=Z(), sx=Z(), sy=Z(), on=np.zeros((N, N), bool)); lod = {}
    for n, g in G.items():
        F = np.nonzero(q['part'] == g['part'])[0]; pos = {int(v): t for t, v in enumerate(g['vid'])}; T = uv[F]; ij = np.array([[pos[int(v)] for v in q['f'][f]] for f in F]); tip = ij >= g['c'] * g['k']; col, lev = np.minimum(ij, g['c'] * g['k'] - 1) // g['k'], np.minimum(ij, g['c'] * g['k'] - 1) % g['k']
        U = g['u'][col, lev].copy(); Vv = g['Vp'][col, lev].copy()
        if g['shut']: far = (col.max(1) - col.min(1)) > g['c'] // 2; m = far[:, None] & (col < g['c'] // 2); U[m] += 1
        if tip.any():
            top = np.linalg.norm(q['v'][g['vid'][g['c'] * g['k']:]].mean(0) - q['v'][g['vid'][:g['c'] * g['k']]].reshape(g['c'], g['k'], 3)[:, 0], axis=1).mean(); g['V'] = np.r_[0, g['V'] + top] if np.argmax(g['L']) else g['V']; Vv = np.where(tip, 0, Vv + top); g['L'] = np.r_[1e-3, g['L']]
            U = np.where(tip, ((U * ~tip).sum(1) / np.maximum((~tip).sum(1), 1))[:, None], U)
        pv, pu = size[g['kind']]; d = lambda W: (lambda e1, e2, D: np.stack([(W[:, 1] - W[:, 0]) * e2[:, 1] - (W[:, 2] - W[:, 0]) * e1[:, 1], (W[:, 2] - W[:, 0]) * e1[:, 0] - (W[:, 1] - W[:, 0]) * e2[:, 0]], 1) / D[:, None])(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 1] - T[:, 0, 1]))
        gu, gv = d(U), d(Vv); r_, c_, u_, v_, fi = [], [], [], [], []
        for i, r, c, b in raster.tri_raster(T, N, N): r_.append(r); c_.append(c); u_.append(b @ U[i]); v_.append(b @ Vv[i]); fi.append(np.full(len(r), i))
        r, c, u, V, fi = map(np.concatenate, (r_, c_, u_, v_, fi)); f = lambda a, b: pattern(a, b, g['V'], g['L'], g['shut'], pv, pu); acc = 0
        for ox, oy in ((-.25, -.25), (.25, -.25), (-.25, .25), (.25, .25)): s = f(u + gu[fi, 0] * ox + gu[fi, 1] * oy, V + gv[fi, 0] * ox + gv[fi, 1] * oy); acc = acc + np.stack(s[:3]) / 4
        hx = [f(u + gu[fi, 0] * o, V + gv[fi, 0] * o)[3] for o in (-.7, .7)]; hy = [f(u + gu[fi, 1] * o, V + gv[fi, 1] * o)[3] for o in (-.7, .7)]; t = q['v'][q['f'][F]]; area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / np.maximum(np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 1] - T[:, 0, 1])), 1e-9)
        mm = np.sqrt(area)[fi]          # metres per texel
        A['gap'][r, c], A['rim'][r, c], A['dish'][r, c] = acc; A['rnd'][r, c] = f(u, V)[4]; A['sx'][r, c] = (hx[1] - hx[0]) / 1.4 / mm * pv * amp; A['sy'][r, c] = (hy[1] - hy[0]) / 1.4 / mm * pv * amp; A['on'][r, c] = True; lod[n] = f'{g["V"][-1] / pv:.1f} rows, {int(round(g["L"].max() / pu))} scales round'
    print('mail', lod); return A
if __name__ == '__main__':
    from PIL import Image
    A = rows('Body', 2048, dict(skirt=(.036, .034), fine=(.024, .023)), .16); s = np.clip(.62 + .45 * A['rim'] - .10 * A['dish'] + .25 * (A['rnd'] - .5), 0, 1.2) * (1 - .82 * A['gap']); Image.fromarray((np.clip(s * A['on'], 0, 1) * 255).astype('u1')).save(P / 'work/tmp/rows.png'); print('slope p99', np.percentile(np.hypot(A['sx'], A['sy'])[A['on']], [50, 90, 99]).round(2))
