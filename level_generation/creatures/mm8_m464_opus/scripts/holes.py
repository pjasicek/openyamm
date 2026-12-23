"""see_through.py's rays on work/rig.npz, but naming part, triangle and the first front face behind: holes.py <part prefix,..> [clip,..]. Groups by triangle."""
import sys
import rt
from geo import *
want = sys.argv[1].split(','); r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips.npz'); F = r.g['f']; pn = [str(x) for x in r.g['parts']]; pt = r.g['part'][F[:, 0]]; first = {n: int(np.flatnonzero(r.g['part'] == i)[0]) for i, n in enumerate(pn)}; sel = np.array([any(pn[k].startswith(w) for w in want) for k in r.g['part']]); cnt = {}
for c in (sys.argv[2] if len(sys.argv) > 2 else 'Standing,Attack,Hit,Fidget,Death,Dead,Running').split(','):
    R, p = d[c + '|R'], d[c + '|p']
    for f in np.unique(np.linspace(0, len(R) - 1, 6).round().astype(int)):
        X = r.skin(R[[f]], p[[f]])[0]; T = Tree(X, F); fn = un(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])); B = X[sel]
        for az, el in [(a, e) for e in (-25, 15) for a in range(0, 360, 60)] + [(0, 60), (0, -60)]:
            a, e = math.radians(az), math.radians(el); D = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]) * -1; u = un(np.cross(D, [0, 0, 1.])); w = np.cross(u, D); s = B @ D; U, V = np.meshgrid(np.arange((B @ u).min(), (B @ u).max(), .005), np.arange((B @ w).min(), (B @ w).max(), .005)); o = np.outer(U.ravel(), u) + np.outer(V.ravel(), w) + D * (X @ D).min() - D * .1
            t, i, _ = T.ray(o, D, 9.); ok = np.isfinite(t); o, t, i = o[ok], t[ok], i[ok]; m = (fn[i] @ D > 0) & np.isin(pt[i], [k for k, n in enumerate(pn) if any(n.startswith(w_) for w_ in want)]); o, t, i = o[m], t[m], i[m]
            for o_, t0, i0 in zip(o, t, i):
                q, see = t0, ('NOTHING', 9999)
                for _ in range(8):
                    tt, j, _ = T.ray((o_ + D * (q + 1e-4))[None], D, 9.)
                    if not np.isfinite(tt[0]): break
                    q += tt[0] + 1e-4
                    if fn[j[0]] @ D < 0: see = (pn[pt[j[0]]], round((q - t0) * 1e3)); break
                if see[1] >= 25: cnt.setdefault(int(i0), []).append((c, int(f), az, el, see))
print('holes', sum(map(len, cnt.values())), 'rays 5 mm apart,', len(cnt), 'triangles')
for k in sorted(cnt, key=lambda k: -len(cnt[k]))[:16]: print(len(cnt[k]), pn[pt[k]], k, (F[k] - first[pn[pt[k]]]).tolist(), (r.V[F[k]].mean(0) * 1e3).round().tolist(), cnt[k][:3])
