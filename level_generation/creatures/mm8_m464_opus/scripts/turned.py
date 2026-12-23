"""Which triangles show their back to a camera: turned.py [part=Hair] [clip,..]. Close views round the part on several frames; prints pixels, part, triangle, its vertices' numbers inside the part, place in the rest pose, and what the game shows instead (first front face behind it)."""
import sys
import rt
from geo import *
want = sys.argv[1] if len(sys.argv) > 1 else 'Hair'; r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips.npz'); F = r.g['f']; pn = [str(x) for x in r.g['parts']]; pt = r.g['part'][F[:, 0]]; cnt = {}; shows = {}
first = {n: int(np.flatnonzero(r.g['part'] == i)[0]) for i, n in enumerate(pn)}; at_ = {'Hair': 'B_Head'}.get(want, 'B_Spine1')
for c in (sys.argv[2] if len(sys.argv) > 2 else 'Standing,Attack,Hit').split(','):
    R, p = d[c + '|R'], d[c + '|p']
    for f in np.unique(np.linspace(0, len(R) - 1, 5).round().astype(int)):
        X = r.skin(R[[f]], p[[f]])[0]; T = Tree(X, F)
        for az in range(0, 360, 30):
            for el in (-25, 0, 30):
                a, e = math.radians(az), math.radians(el); dr = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); _, idx, bc, _ = view(X, F, (1, 1, 1), az, el, p[f, r.ix[at_]] + [0, 0, .06 if want == 'Hair' else .12], .42 if want == 'Hair' else .6, 300, ss=1, buffers=True); idx = idx.ravel(); h = idx >= 0; t = idx[h]; fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; bk = ((fn[t] @ dr) < -.02) & (np.array([pn[k].startswith(want) for k in range(len(pn))])[pt[t]])
                if not bk.any(): continue
                q = (X[F[t[bk]]] * bc.reshape(-1, 3)[h][bk][..., None]).sum(1); see = np.full(len(q), 'NOTHING', object); o = q - dr * 2e-4; live = np.arange(len(q))
                for _ in range(6):
                    tt, i, _ = T.ray(o[live], -dr, 3.); ok = np.isfinite(tt); live, tt, i = live[ok], tt[ok], i[ok]
                    if not len(live): break
                    fr = (fn[i] @ dr) > 0; see[live[fr]] = [pn[k] for k in pt[i[fr]]]; o[live] = o[live] - dr * (tt[:, None] + 2e-4); live = live[~fr]
                for k, s in zip(t[bk], see): cnt[k] = cnt.get(k, 0) + 1; shows.setdefault(k, {}); shows[k][s] = shows[k].get(s, 0) + 1
print('turned pixels', sum(cnt.values()), 'triangles', len(cnt)); tot = {}
for m in shows.values():
    for s, n in m.items(): tot[s] = tot.get(s, 0) + n
print('the game shows instead', dict(sorted(tot.items(), key=lambda x: -x[1])))
for k in sorted(cnt, key=lambda k: -cnt[k])[:24]: print(cnt[k], pn[pt[k]], int(k), (F[k] - first[pn[pt[k]]]).tolist(), (r.V[F[k]].mean(0) * 1000).round().tolist(), shows[k])
