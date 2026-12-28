"""hidden.py: which faces never own a pixel. ALL=1 mouth.py writes the whole mesh (nothing taken out) to work/full_cover.npz; here it is drawn as the game does (back faces left out) in many moments of every clip, with the head turned too, from 62 sides in a fine and close raster; a face that is nowhere the nearest one may go. -> work/hidden.npz (never, per frozen base face). Run: ALL=1 ./pl mouth.py; ./pl hidden.py; ./pl mouth.py"""
from geo import *; import rast; from multiprocessing import Pool
g = dict(np.load(P / 'work/full_cover.npz')); c = dict(np.load(P / 'work/panel/clips.npz')); V, F, W = g['v'], g['f'].astype('i4'), g['w']; ng = len(F) - len(g['cover']); nm = [str(x) for x in g['names']]; HD, NK = nm.index('B_Head'), nm.index('B_Neck'); pn = [str(x) for x in g['parts']]
def kin(b): o = {b}; [o.add(i) for _ in range(6) for i, q in enumerate(g['parent']) if q in o]; return sorted(o)
KH, KN = kin(HD), kin(NK); a_ = np.arange(62) + .5; z_ = 1 - 2 * a_ / 62; DIR = np.stack([np.sqrt(1 - z_ ** 2) * np.cos(a_ * 2.39996), np.sqrt(1 - z_ ** 2) * np.sin(a_ * 2.39996), z_], 1)
JOB = [(n, int(k), y) for n in sorted({x.split('|')[0] for x in c if x.endswith('|R')}) for k in np.unique(np.linspace(0, len(c[n + '|R']) - 1, 2 if n == 'Dead' else 9 if n in ('Attack', 'Death') else 5).astype(int)) for y in ((0,) if n in ('Dead', 'Death') else (0, 18) if k % 2 else (0, -18))]
def one(q):
    n, k, yaw = q; R, p = c[n + '|R'][k].copy(), c[n + '|p'][k].copy()
    if yaw:
        a = math.radians(yaw) / 2; Q = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        for b, K in ((NK, KN), (HD, KH)):
            o0 = p[b].copy()
            for j in K: R[j] = Q @ R[j]; p[j] = o0 + Q @ (p[j] - o0)
    X = np.einsum('vj,jab,vb->va', W, R @ g['R'].transpose(0, 2, 1), V) + W @ (p - np.einsum('jab,jbc,jc->ja', R, g['R'].transpose(0, 2, 1), g['pos'])); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); seen = np.zeros(len(F), 'i8'); N = 1500; hp = p[HD]
    for d in DIR:
        r = np.cross([0, 0, 1.], d); r /= np.linalg.norm(r); u = np.cross(d, r); fk = np.flatnonzero(fn @ d > 0); f = np.ascontiguousarray(F[fk])
        for at, S in (((X.min(0) + X.max(0)) / 2, float(np.linalg.norm(np.ptp(X, axis=0))) * .8), (hp, .55)):
            t = X - at; s = N / S; pp = np.ascontiguousarray(np.stack([N / 2 + (t @ r) * s, N / 2 - (t @ u) * s, -(t @ d)], 1).astype('f4')); zb = np.empty(N * N, 'f4'); idx = np.empty(N * N, 'i4'); bc = np.zeros((N * N, 3), 'f4'); rast._l.rast(rast.ptr(pp), rast.ptr(f), len(f), N, N, rast.ptr(zb), rast.ptr(idx), rast.ptr(bc)); h = idx[idx >= 0]; seen += np.bincount(fk[h], minlength=len(F))
    return seen
if __name__ == '__main__':
    with Pool(8) as pool: O = np.sum(pool.map(one, JOB, 1), 0)
    seen = O[:ng].copy(); np.add.at(seen, g['cover'], O[ng:]); src = g['src']; nb = len(np.load(P / 'work/frozen/rig.npz')['f']); never = np.zeros(nb, bool); k = (src >= 0) & (seen == 0); never[src[k]] = 1; sb = np.zeros(nb, 'i8'); np.add.at(sb, src[src >= 0], seen[src >= 0]); never |= (sb > 0) & (sb <= 60); np.savez(P / 'work/hidden.npz', never=never, seen=sb); fp = g['part'][F[:ng, 0]]; print(len(JOB), 'moments; never the nearest', int(never.sum()), {p_: int((k & (fp == i)).sum()) for i, p_ in enumerate(pn) if (k & (fp == i)).any()}, 'copies never seen', int((O[ng:] == 0).sum())); np.save(P / 'work/copies_unseen.npy', src[g['cover'][O[ng:] == 0]])
