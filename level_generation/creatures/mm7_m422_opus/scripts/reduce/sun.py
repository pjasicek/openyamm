"""sun.py <shadow folder> [level ...] [pic]: every clip seen from the sun (8 directions, heights 20, 45 and 70 degrees; faces turned to the sun only, 6 mm pixels): shadow mesh against LOD0, new and installed (`inst`).
out: share of the body where the shadow surface lies more than 10 mm nearer to the sun than the body's own (it would draw a spot), and the depth reached by 1 of 1000 pixels; hole: body pixels, 3 px inside the outline, that the shadow
mesh leaves open; IoU: outline of the cast shadow."""
import os, sys; from pathlib import Path; P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts')); import numpy as np, fast; from pose import Fig; from scipy import ndimage; from multiprocessing import get_context
G = Fig(); G.c = {k: G.c[k] for k in G.c}; a = sys.argv[1:]; D = Path(a[0]); lv = [int(x) for x in a[1:] if x.isdigit()] or [0, 1, 2, 3]; PX = .006; RR = 460
r_ = os.environ.get('SUN_REF'); REF = {k: v for k, v in np.load(r_).items() if k in ('X', 'W', 'f')} if r_ else None      # SUN_REF=<lod npz>: measure against that body level instead of LOD0
if REF: REF['f'] = REF['f'].astype(G.F.dtype).copy(order='C')
def mesh(z, c, f): A = G.c[c + '|R'][f] @ G.B.transpose(0, 2, 1); t = G.c[c + '|p'][f] - np.einsum('jab,jb->ja', A, G.p0); return np.einsum('vj,jab,vb->va', z['W'], A, z['X'], optimize=True) + z['W'] @ t
def depth(X, F, az, el, at):
    r, u, d = fast.view_axes(az, el); q = X - at; s = 1 / PX; Q = np.c_[RR / 2 + q @ r * s, RR / 2 - q @ u * s, -(q @ d)].astype('f4'); t = Q[F[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C'); one = np.ones_like(t); c = np.ones((len(F), 3), 'f4'); zb = np.full(RR * RR, 1e9, 'f4'); im = np.zeros((RR * RR, 3), 'f4'); idb = np.full(RR * RR, -1, 'i4'); L = np.ones(9, 'f4')
    fast.C.raster(len(F), fast.pf(t), fast.pf(one), fast.pf(c), RR, RR, fast.pf(zb), fast.pf(im), fast.pi(idb), fast.pf(L), 1); return zb.reshape(RR, RR), idb.reshape(RR, RR)
def one(j):
    c, l, new = j
    if new: z = np.load(D / f's{l}.npz')
    elif l: z = np.load(P / f'work/reduce/before/lod/lod{l}.npz')
    else: return j, None
    z = {k: z[k] for k in ('X', 'W', 'f', 'part')}; F = z['f'].astype(G.F.dtype).copy(order='C'); n = G.n(c); px = out = hole = i_ = u_ = 0; dd = []; w = (0,); pt = {}
    for f in sorted({0, n // 6, n // 3, n // 2, 2 * n // 3, 5 * n // 6, n - 1} | ({20, 22} if c == 'Attack' else set())):
        X0, X1 = (mesh(REF, c, f) if REF else G.mesh(c, f)), mesh(z, c, f); at = (X0.min(0) + X0.max(0)) / 2
        for az, el in [(r, e) for r in range(0, 360, 45) for e in (20, 45, 70)]:
            (z0, i0), (z1, i1) = depth(X0, REF['f'] if REF else G.F, az, el, at), depth(X1, F, az, el, at); a0, a1 = i0 >= 0, i1 >= 0; both = a0 & a1; g = np.where(both, z0 - z1, 0); b = g > .010; h = ndimage.binary_erosion(a0, iterations=3) & ~a1; px += a0.sum(); out += b.sum(); hole += h.sum(); i_ += both.sum(); u_ += (a0 | a1).sum(); dd.append(np.percentile(g[both], 99.9)); w = max(w, (int(b.sum()), f, az, el, round(float(g.max()) * 1000)))
            for p, k in zip(*np.unique(z['part'][i1[b]], return_counts=True)): pt[str(G.PT[p])] = pt.get(str(G.PT[p]), 0) + int(k)
    return j, (100 * out / px, 1000 * np.mean(dd), 100 * hole / px, 100 * i_ / u_, w, sorted(pt.items(), key=lambda x: -x[1])[:4])
if __name__ == '__main__':
    J = [(c, l, new) for l in lv for new in (0, 1) for c in G.names if c != 'Dead']
    with get_context('fork').Pool(6) as pool: R = dict(pool.map(one, J, chunksize=1))
    for l in lv:
        for new in (0, 1):
            r = [(c, R[c, l, new]) for c in G.names if c != 'Dead' and R[c, l, new]]
            if r: print(f'S{l}', 'new ' if new else 'inst', 'out %.2f %%, 1/1000 at %.0f mm, holes %.2f %%, IoU %.1f' % tuple(np.mean([x[1][:4] for x in r], 0)), '| ' + '  '.join(f'{c} {x[0]:.2f}/{x[3]:.0f}' for c, x in r)); m = max(r, key=lambda x: x[1][0]); print('     worst', m[0], m[1][4], m[1][5])
