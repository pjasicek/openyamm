"""Closes the sleeves inside their turned-back cuffs (user, 2026-12-22: "see-through cuff?"). The game draws front faces only, so an open tube shows
the world behind it. A ring of gathered cloth runs from the rim of the cuff's lining to inside the wrist or hook cup. add(): geometry, called by
export.py after the UV freeze; paint(): its own free spot of the body maps (python3 -B plug.py, after compose.py)."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; ROW, COL, RAD, N = 385, 554, 74, 2048      # free square of the atlas, half size 89
SHAPE = dict(R=[(.045, -.050), (.017, -.038)], L=[(.052, -.040), (.034, -.022)])    # rings (radius, place along the forearm from the wrist)
def add(g, q):
    g, q = dict(g), dict(q); PT = [str(x) for x in g['parts']]; J = [str(x) for x in g['names']]
    for s in 'RL':
        e, w = (g['pos'][J.index(f'B_{s}_{n}')] for n in ('Forearm', 'Hand')); d = (w - e) / np.linalg.norm(w - e); x = np.cross(d, (0, -1, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); k = PT.index('Cuff.' + s)
        f = g['f'][g['part'][g['f'][:, 0]] == k]; E = {tuple(i) for i in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])}; nx = {a: b for a, b in E if (b, a) not in E}; best = None; left = set(nx)
        while left:
            L = [left.pop()]
            while nx[L[-1]] in left: L.append(nx[L[-1]]); left.discard(L[-1])
            r = np.linalg.norm(np.cross(g['v'][L] - w, d), axis=1).mean()
            if best is None or r < best[0]: best = (r, L)
        L = best[1]; p = g['v'][L]; a = np.arctan2((p - w) @ y, (p - w) @ x); rings = [p] + [w + d * t + r * (np.outer(np.cos(a), x) + np.outer(np.sin(a), y)) for r, t in SHAPE[s]]; V = np.concatenate(rings); n = len(L); F = []
        for r in range(len(rings) - 1):
            for i in range(n): j = (i + 1) % n; F += [(r * n + i, (r + 1) * n + i, r * n + j), (r * n + j, (r + 1) * n + i, (r + 1) * n + j)]
        F = np.array(F); c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) @ d
        if c.sum() < 0: F = F[:, ::-1]; c = -c
        assert (c > 0).all(), 'plug face turned away'
        z = np.c_[(V - w) @ x, (V - w) @ y]; uv = np.c_[(COL + z[:, 0] / .072 * RAD) / N, 1 - (ROW + z[:, 1] / .072 * RAD) / N]; nr = d - .35 * (np.outer(z[:, 0], x) + np.outer(z[:, 1], y)) / .07; nr /= np.linalg.norm(nr, axis=1)[:, None]
        W = np.tile(g['w'][L].mean(0), (len(V), 1)); W[:n] = g['w'][L]
        for m in (g, q): F_ = F + len(m['v']); m['v'] = np.concatenate([m['v'], V.astype(m['v'].dtype)]); m['f'] = np.concatenate([m['f'], F_.astype(m['f'].dtype)]); m['part'] = np.concatenate([m['part'], np.full(len(V), k, m['part'].dtype)])
        g['w'] = np.concatenate([g['w'], W.astype(g['w'].dtype)]); q['uv'] = np.concatenate([q['uv'], uv[F].astype(q['uv'].dtype)]); q['n'] = np.concatenate([q['n'], nr[F].astype(q['n'].dtype)]); print('plug', s, len(F), 'tris')
    return g, q
def paint():
    from PIL import Image
    from scipy import ndimage
    M = P / 'work/maps'; z = np.load(M / 'm412_part.npz'); PT = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; cuff = np.isin(z['part'], [PT.index('Cuff.R'), PT.index('Cuff.L')]) & z['cov']; shirt = (z['part'] == PT.index('Shirt')) & z['cov']
    Y, X = np.mgrid[:N, :N]; dy, dx = Y - ROW, X - COL; r = np.hypot(dx, dy); m = r < RAD + 7; th = np.arctan2(dy, dx); assert not z['cov'][m].any(), 'plug spot is taken'
    depth = np.clip(1 - r / RAD, 0, 1); shade = (.62 - .42 * depth) * (1 + .16 * np.cos(13 * th + 1.5 * np.sin(3 * th)) * np.clip(r / RAD, .3, 1))      # darker towards the arm, with the pleats of gathered cloth
    im = Image.open(M / 'm412_basecolor.png'); c = np.asarray(im.convert('RGB'), 'f4') / 255; lum = c.mean(2); hp = lum - ndimage.gaussian_filter(lum, 4); inner = ndimage.distance_transform_cdt(shirt, metric='chessboard'); i = np.unravel_index(inner.argmax(), inner.shape); h = min(int(inner[i]), RAD + 7) - 1; w = hp[i[0] - h:i[0] + h, i[1] - h:i[1] + h]
    c[m] = np.clip(np.median(c[cuff], 0) * (shade * (1 + 1.2 * w[dy % (2 * h), dx % (2 * h)] / np.median(lum[cuff])))[m][:, None], 0, 1); Image.fromarray((c * 255 + .5).astype('u1')).save(M / 'm412_basecolor.png')
    for f, v in (('m412_orm', None), ('m412_normal', (128, 128, 255)), ('m412_region_mask', (0, 0, 0, 0))):
        a = np.asarray(Image.open(M / f'{f}.png')).copy(); s = N // a.shape[0]; k = m[::s, ::s]; a[k] = np.median(a[cuff[::s, ::s]], 0) if v is None else v[:a.shape[2]]; Image.fromarray(a).save(M / f'{f}.png')
    print('plug painted, weave tile', 2 * h)
if __name__ == '__main__': paint()
