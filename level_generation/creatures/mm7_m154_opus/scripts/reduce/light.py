"""light.py <folder or 'old'> ...: what the light sees. Over poses of all clips and 10 light directions, 2.5 mm a pixel: overlap (IoU) of the outline of each shadow mesh with LOD0's, and the share of the body's lit surface over which the shadow mesh lies nearer to the light by more than 6 and 15 mm (it would draw a spot there)."""
import ctypes, sys, numpy as np
from pathlib import Path
from multiprocessing import Pool
P = Path(__file__).resolve().parents[2]; sys.argv, A = sys.argv[:1], sys.argv[1:]; sys.path.insert(0, str(P / 'scripts'))
import lods as L
R = ctypes.CDLL(str(P / 'work/reduce/build/ras.so')); pt = lambda a: a.ctypes.data_as(ctypes.c_void_p); N = 1000; S = 400.
F0 = np.concatenate([L.G[n]['ri'] for n in L.G])
def draw(q, z, F):
    D = np.full((N, N), -9, 'f4'); I = np.full((N, N), -1, 'i4'); t = np.ascontiguousarray(q[F].reshape(-1, 6), float); y = np.ascontiguousarray(z[F], float); R.ras(len(F), pt(t), pt(y), N, N, pt(D), pt(I)); return D, I
def one(a):
    o, l = a; z = np.load(P / f'work/lod/lod{l}.npz' if o == 'old' else Path(o) / f'shadow{l}.npz'); P0 = L.poses(L.V, L.W.astype(float)); P1 = L.poses(z['X'], z['W']); r = []; by = {}
    for i in range(0, len(P0), 2):
        for el in (25, 50):
            for az in range(0, 360, 72):
                e, w = np.radians(el), np.radians(az + 20); d = np.array([np.sin(w) * np.cos(e), -np.cos(w) * np.cos(e), np.sin(e)]); u = np.array([np.cos(w), np.sin(w), 0]); v = np.cross(d, u); m = P0[i][np.unique(F0)].mean(0); pr = lambda X: (np.stack([(X - m) @ u, (X - m) @ v], 1) * S + N / 2, X @ d); D0, _ = draw(*pr(P0[i]), F0); D1, I1 = draw(*pr(P1[i]), z['f']); h0, h1 = D0 > -9, D1 > -9; g = np.where(h0 & h1, D1 - D0, 0); r.append(((h0 & h1).sum() / (h0 | h1).sum(), (g > .006).sum() / h0.sum(), (g > .015).sum() / h0.sum()))
                for p, k in zip(*np.unique(z['part'][I1[g > .015]], return_counts=True)): by[L.NM[p]] = by.get(L.NM[p], 0) + int(k)
    r = np.array(r) * 100; return f"{Path(o).name} S{l} {len(z['f'])}: outline IoU mean {r[:, 0].mean():.2f} worst {r[:, 0].min():.2f} % | in front of the body: > 6 mm {r[:, 1].mean():.2f} % (worst {r[:, 1].max():.2f}), > 15 mm {r[:, 2].mean():.2f} % (worst {r[:, 2].max():.2f}) | {sorted(by.items(), key=lambda y: -y[1])[:6]}"
if __name__ == '__main__':
    with Pool(6) as q: [print(x, flush=True) for x in q.imap(one, [(o, l) for l in range(4) for o in A if (o, l) != ('old', 0)])]
