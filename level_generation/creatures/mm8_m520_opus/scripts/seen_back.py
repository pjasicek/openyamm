"""seen_back.py: which back faces the party sees (they are not drawn, so one looks through): camera at eye height, 1.6 m and 3 m away, 16 sides, many moments of every clip. Pixels are counted as at 1 m in a 1600 pixel wide picture. work/panel/rig_cover.npz -> work/seen_back.npz (px: worst count per base face over all pictures)."""
from geo import *; import rast; from multiprocessing import Pool
g = dict(np.load(P / 'work/panel/rig_cover.npz')); c = dict(np.load(P / 'work/panel/clips.npz')); V, F, W = g['v'], g['f'], g['w']; nb = len(F) - len(g['cover']); K = 1.41347; pn = [str(x) for x in g['parts']]; fp = g['part'][F[:, 0]]
def skin(n, k): R, p = c[n + '|R'][k], c[n + '|p'][k]; return np.einsum('vj,jab,vb->va', W, R @ g['R'].transpose(0, 2, 1), V) + W @ (p - np.einsum('jab,jbc,jc->ja', R, g['R'].transpose(0, 2, 1), g['pos']))
JOB = [(n, k) for n in sorted({x.split('|')[0] for x in c if x.endswith('|R')}) for k in np.unique(np.linspace(0, len(c[n + '|R']) - 1, 2 if n == 'Dead' else 5).astype(int))]
def one(q):
    n, k = q; X = skin(n, k) * K; cen = (X.min(0) + X.max(0)) / 2; o = np.zeros(nb); worst = []; f3 = X[F]; fn = np.cross(f3[:, 1] - f3[:, 0], f3[:, 2] - f3[:, 0]); mid = f3.mean(1)
    for dist in (1.6, 3.):
        for az in np.arange(0, 360, 30):
            a = math.radians(az); eye = cen + np.array([math.sin(a), -math.cos(a), 0]) * dist; eye[2] = 1.65; d = eye - cen; L = np.linalg.norm(d); e = math.asin(d[2] / L); S = 2.6; res = 1300; d_ = d / L; r__ = np.cross([0, 0, 1.], d_); r__ /= np.linalg.norm(r__); u__ = np.cross(d_, r__); t = X - cen; zz = -(t @ d_); s_ = res / S * L / np.maximum(L + zz, 1e-3); pp = np.ascontiguousarray(np.stack([res / 2 + (t @ r__) * s_, res / 2 - (t @ u__) * s_, zz], 1).astype('f4')); fr = ((fn * (eye - mid)).sum(1) >= 0); Zs = []
            for sel in (np.arange(len(F)), np.flatnonzero(fr)): f = np.ascontiguousarray(F[sel].astype('i4')); zb = np.empty(res * res, 'f4'); idx = np.empty(res * res, 'i4'); bc = np.zeros((res * res, 3), 'f4'); rast._l.rast(rast.ptr(pp), rast.ptr(f), len(f), res, res, rast.ptr(zb), rast.ptr(idx), rast.ptr(bc)); Zs.append((np.where(idx >= 0, sel[np.maximum(idx, 0)], -1), zb))
            i0, i1 = Zs[0][0], Zs[1][0]; hole = (i0 >= 0) & ~fr[np.maximum(i0, 0)] & ((i1 < 0) | (np.abs(Zs[0][1] - Zs[1][1]) > .004)); cnt = np.bincount(i0[hole], minlength=len(F))
            pxm = S / res      # metres on the plane of the centre per pixel; a pixel at 1 m in the game is 0.96 mm
            m_ = cnt * (pxm / .00096) ** 2 / L ** 2; o = np.maximum(o, m_[:nb]); worst.append((round(float(m_[:nb].sum()), 1), n, int(k), float(az), dist))
    return o, max(worst)
if __name__ == '__main__':
    with Pool(8) as pool: R = pool.map(one, JOB, 1)
    o = np.max([r[0] for r in R], 0); np.savez(P / 'work/seen_back.npz', px=o); i = np.argsort(-o); i = i[(o[i] > 1) & (g['src'][i] >= 0)]; np.save(P / 'work/extra_copies.npy', g['src'][i]) if 'list' in __import__('sys').argv else None; par = {}
    for i in np.flatnonzero(o > 1): par[pn[fp[i]]] = par.get(pn[fp[i]], 0) + 1
    print('faces whose back shows more than 1 px at 1 m', int((o > 1).sum()), 'more than 6', int((o > 6).sum()), par); print('pictures with the most', sorted([r[1] for r in R])[-5:]); i = np.argsort(-o)[:10]; print([(int(k), pn[fp[k]], round(float(o[k]), 1), V[F[k]].mean(0).round(2).tolist()) for k in i])
