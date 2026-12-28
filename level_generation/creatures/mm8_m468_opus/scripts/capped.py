"""After slim.py: a dark lid of cloth inside each trouser leg where the lining ends, so that a look up the open leg meets cloth and not the sky. Appends the part 'Cap' (seen from below) to work/rig.npz and work/frozen/rig.npz; its UVs lie on the lining (tuftuv.py)."""
from geo import *
g = dict(np.load(P / 'work/rig.npz')); PN = [str(x) for x in g['parts']]; assert 'Cap' not in PN, 'run slim.py first'; V, F = g['v'].astype(float), g['f']; pt = g['part'][F[:, 0]]; N = 18; nv, nw, nf = [], [], []
fo, fi = F[pt == PN.index('Trousers')], F[pt == PN.index('TrousersIn')]; T = Tree(V, fo); vo = np.unique(fo); vi = np.unique(fi); from scipy.spatial import cKDTree; KT = cKDTree(V[vo])
for sg in (1, -1):
    q = V[vi]; q = q[(q[:, 0] * sg > .02) & (q[:, 2] < .92)]; low = V[vo]; low = low[(low[:, 0] * sg > .02) & (low[:, 2] > .55) & (low[:, 2] < .70)]; c = (low.min(0) + low.max(0)) / 2; ang = np.arange(N) * 2 * math.pi / N; qa = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]); z = np.empty(N)
    for k, a in enumerate(ang): m = np.abs(np.angle(np.exp(1j * (qa - a)))) < .30; z[k] = np.clip(q[m][:, 2].max() - .012 if m.any() else .6, .52, .80)
    z = np.minimum(z, np.minimum(np.roll(z, 1), np.roll(z, -1)) + .03); o = np.c_[np.full(N, c[0]), np.full(N, c[1]), z]; d = np.c_[np.cos(ang), np.sin(ang), np.zeros(N)]
    t, i, _ = T.ray(o, d, .3); t = np.where(np.isfinite(t), t, np.nanmedian(t)); t = t - .006
    for _ in range(12):      # no chord of the lid's rim may cut through a hollow of the cloth
        r = o + d * t[:, None]
        for u in (.25, .5, .75): h = r * (1 - u) + np.roll(r, -1, 0) * u; e = h - np.c_[c[0] * np.ones(N), c[1] * np.ones(N), h[:, 2]]; l_ = np.linalg.norm(e, axis=1); s_ = T.ray(h - e, e / l_[:, None], .3)[0]; bad = np.isfinite(s_) & (l_ > s_ - .005); t[bad] -= .003; t[np.roll(bad, 1)] -= .003
    r = o + d * t[:, None]; b = len(V) + sum(len(x) for x in nv); ce = r.mean(0); nv.append(np.vstack([r, ce])); w = []
    for x in np.vstack([r, ce]): e, i = KT.query(x, k=6); u = 1 / (e + .003); w.append((g['w'][vo][i] * (u / u.sum())[:, None]).sum(0))
    w = np.array(w); w[-1] = w[:-1].mean(0); nw.append(w); nf += [[b + N, b + (k + 1) % N, b + k] for k in range(N)]; print('leg', sg, 'height', z.round(2).tolist(), 'reach mm', (t * 1e3).round().astype(int).tolist())
nv, nw, nf = np.vstack(nv), np.vstack(nw), np.array(nf); s = np.argsort(-nw, 1)[:, :4]; z = np.zeros_like(nw); np.put_along_axis(z, s, np.take_along_axis(nw, s, 1), 1); nw = z / z.sum(1)[:, None]; X = np.vstack([V, nv]); n = np.cross(X[nf[:, 1]] - X[nf[:, 0]], X[nf[:, 2]] - X[nf[:, 0]]); print('facing down', float((n[:, 2] < 0).mean())); assert (n[:, 2] < 0).all()
g['v'] = X.astype(g['v'].dtype); g['w'] = np.vstack([g['w'], nw]).astype(g['w'].dtype); g['f'] = np.vstack([F, nf]).astype(F.dtype); g['part'] = np.r_[g['part'], np.full(len(nv), len(PN))].astype(g['part'].dtype); g['parts'] = np.array(PN + ['Cap']); g['col'] = np.vstack([g['col'], g['col'][PN.index('TrousersIn')]]) ; [np.savez_compressed(P / f'work/{d}rig.npz', **g) for d in ('', 'frozen/')]; print('RIG', len(g['f']), 'triangles')
