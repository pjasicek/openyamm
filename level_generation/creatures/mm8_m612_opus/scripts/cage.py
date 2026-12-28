"""Step 2: the cage: large leaf-shaped ears out of the human ones, a tail grown from the seat (quads all the way), the jaw opened a little, smooth seat and crotch. work/cage.npz"""
from geo import *
import scipy.sparse as sp
T = json.loads((P / 'scripts/tune.json').read_text()); C = json.loads((P / 'scripts/head.json').read_text()); m = Mesh.load(P / 'work/body.npz'); v, f, col = m.p['Body']; f = np.asarray(f); r = np.load(P / 'work/body_rig.npz'); d = np.load(P / 'work/base.npz'); tn = [str(x) for x in d['tn']]; DT = d['T']; bn = [str(x) for x in r['bn']]; W = r['W']; J = dict(zip(bn, r['J'])); E = edges(f); nv = len(v)
delta = lambda n: np.linalg.norm(DT[tn.index(n)][r['src']], axis=1)
A_ = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(nv, nv)).tocsr()
def rings(core, n):
    """graph distance from a set, up to n"""
    o = np.full(nv, n + 1); o[core] = 0; cur = core.copy()
    for k in range(1, n + 1): cur = (A_ @ cur.astype(float) > 0) | cur; o[cur & (o > k)] = k
    return o
# --- ears
q = C['ear']; lip = lambda x: x
for s, sx in (('l', 1), ('r', -1)):
    e = (delta(s + '-ear-wing-incr') > 1e-5) & (v[:, 2] > q['z'][0] - .004) & (v[:, 2] < q['z'][1] + .012); dep = rings(~e, 6); w = ss(0, q['ramp'], dep.astype(float)) * e; p = v * [sx, 1, 1]; u = np.clip((p[:, 2] - q['z'][0]) / (q['z'][1] - q['z'][0]), -.1, 1.12); core = e & (dep > 1); us = np.linspace(0, 1, 9); yf = np.array([p[core & (np.abs(u - x) < .1), 1].min() for x in us]); yb = np.array([p[core & (np.abs(u - x) < .1), 1].max() for x in us]); y0, y1 = np.interp(u, us, yf), np.interp(u, us, yb); a = np.clip((p[:, 1] - y0) / (y1 - y0), -.05, 1.05); B = lambda k: np.c_[np.ones(k.sum()), a[k], u[k], a[k] * u[k]]; c = np.linalg.lstsq(B(core), p[core, 0], rcond=None)[0]; al = np.ones(nv, bool); h = p[:, 0] - B(al) @ c
    base, edge = spline(q['base'], 200), spline(q['edge'], 200); uu = np.linspace(0, 1, 200); I = lambda k: np.stack([np.interp(u, uu, k[:, i]) for i in range(3)], 1); b0, e0 = I(base), I(edge); L = e0 - b0; N = un(np.cross(L, base[-1] - base[0])); N *= np.where((N @ [.5, -1, 0]) > 0, 1, -1)[:, None]; n0 = vnorm(v * [sx, 1, 1], tri(f)[:, ::sx]); pn = np.c_[np.ones(nv), -c[1] / (y1 - y0), np.full(nv, -c[2] / (q['z'][1] - q['z'][0]))]; front = (n0 * pn).sum(1) > 0; a_ = np.clip(a, 0, 1); sheet_ = np.where(front, np.clip(h * q['relief'] * (1 - .55 * a_ * u), -.0022, .02), -.0085 * (1 - .55 * a_)); bow = q['bow'] * 4 * np.clip(a, 0, 1) * (1 - np.clip(a, 0, 1)); new = b0 + L * a[:, None] + N * (sheet_ - bow * (.3 + .7 * u))[:, None]; p2 = p + (new - p) * w[:, None]; v = p2 * [sx, 1, 1]; near = rings(e, 5); mk = np.where(e, (dep <= 2) * .8, (near <= 4) * (1 - near / 5)); v = smooth(v, E, 14, .5, mk)
# --- the jaw opens by the skin's own weights
if C['jaw']:
    jw = [i for i, n in enumerate(bn) if n in ('jaw', 'special04', 'oris01', 'oris02', 'oris06.L', 'oris07.L', 'oris06.R', 'oris07.R') or n.startswith('tongue')]; w = W[:, jw].sum(1); c = J['jaw']; g = math.radians(C['jaw']); y, z = v[:, 1] - c[1], v[:, 2] - c[2]; v = v + np.c_[0 * y, y * math.cos(g) - z * math.sin(g) - y, y * math.sin(g) + z * math.cos(g) - z] * w[:, None]; g0 = w
# --- seat and crotch: no cleft, no sex
hz = J['upperleg01.L'][2]; mk = ss(1., .5, np.linalg.norm((v - [0, .045, hz - .075]) / [.075, .10, .10], axis=1)); v = smooth(v, E, 60, .5, mk); mk = ss(1., .5, np.linalg.norm((v - [0, -.08, hz - .06]) / [.06, .10, .075], axis=1)); v = smooth(v, E, 60, .5, mk)
# --- tail: rings on the hole of a patch at the tail bone
c_ = v[f].mean(1); t_ = T['tail']; mid = np.flatnonzero((np.abs(v[:, 0]) < .001) & (v[:, 1] > .02) & (v[:, 2] > t_['patch'][0]) & (v[:, 2] < t_['patch'][1])); cols = rings(np.isin(np.arange(nv), mid), 4); mz = v[:, 2]; patch = (np.abs(c_[:, 0]) < t_['patch'][2]) & (c_[:, 2] > t_['patch'][0]) & (c_[:, 2] < t_['patch'][1]) & (c_[:, 1] > .03); pf = f[patch]; de = {}
for p_ in pf.tolist():
    for a, b in zip(p_, p_[1:] + p_[:1]): de[(a, b)] = 1
nx = {a: b for a, b in de if (b, a) not in de}; loop = [min(nx)]; 
while nx[loop[-1]] != loop[0]: loop.append(nx[loop[-1]])
assert len(loop) == len(nx), (len(loop), len(nx)); S = len(loop); f2 = f[~patch]; ax = spline(t_['path'], 400); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ax, axis=0), axis=1))]; Lt = s_[-1]; n = t_['rings']; st = np.r_[np.linspace(.012, .10, 5), np.linspace(.10, Lt, n)[1:]]; g0_ = v[loop].mean(0); rel = v[loop] - g0_; an = np.arctan2(rel[:, 0], rel[:, 2]); tail = [v[loop]]; V = [v]; F = f2.tolist(); prev = np.array(loop); o = nv; W2 = [W]; ts = [np.full(nv, -1.)]
k0 = np.argsort(np.abs(an))[0]; ord_ = (np.arange(S) - k0) % S; sgn = np.sign(((an[(k0 + 2) % S] - an[k0] + math.pi) % (2 * math.pi)) - math.pi); ang = sgn * ord_ / S * 2 * math.pi
for x in st:
    c = np.array([np.interp(x, s_, ax[:, k]) for k in range(3)]); c2 = np.array([np.interp(min(x + .02, Lt), s_, ax[:, k]) for k in range(3)]); c1 = np.array([np.interp(max(x - .02, 0), s_, ax[:, k]) for k in range(3)]); t = un(c2 - c1); X = np.array([1., 0, 0]); U = un(np.cross(t, X)); U = U * (1 if U[2] > 0 or t[2] < -.99 else -1); wx, wu = np.interp(x, *np.array(t_['half']).T[[0, 1]]), np.interp(x, *np.array(t_['half']).T[[0, 2]]); ring = c + np.sin(ang)[:, None] * wx * X + np.cos(ang)[:, None] * wu * U; k = ss(0, .10, x); ring = ring * k + (rel + g0_ + (c - ax[0])) * (1 - k); V.append(ring); cur = o + np.arange(S); o += S
    for i in range(S): j = (i + 1) % S; F.append([int(prev[i]), int(prev[j]), int(cur[j]), int(cur[i])])
    prev = cur; ts.append(np.full(S, x)); W2.append(np.zeros((S, W.shape[1])))
V.append((V[-1].mean(0) + un(ax[-1] - ax[-6]) * .004)[None]); ts.append([Lt]); W2.append(np.zeros((1, W.shape[1])))
for i in range(0, S, 2): F.append([int(prev[i]), int(prev[(i + 1) % S]), int(prev[(i + 2) % S]), o])
V = np.vstack(V); ts = np.concatenate(ts); W2 = np.vstack(W2); E2 = edges(F); mk = np.r_[ss(5, 0, rings(np.isin(np.arange(nv), loop), 5).astype(float)), ss(.11, 0, ts[nv:])] * 1.; V = smooth(V, E2, 25, .5, mk)
used = np.zeros(len(V), bool); used[np.unique(np.concatenate([np.array(p_) for p_ in F]))] = 1; V, F, W2, ts = compact(V, F, W2, ts); m.p['Body'] = (V, F, col); m.save(P / 'work/cage.npz'); np.savez(P / 'work/cage_w.npz', W=W2, ts=ts, bn=r['bn'], J=r['J'], JT=r['JT']); print('tail ring', S, 'length', round(Lt, 3), 'cage', len(V), len(F))
if __name__ == '__main__':
    sheet([m.view(a, 0, (0, .2, .85), 1.95, 900, wh=.7) for a in (0, 35, 90, 145)], 4, P / 'work/tmp/body.png'); z = J['head'][2] + .05; sheet([m.view(a, e, (0, -.07, z), .44, 700) for a, e in ((0, 0), (35, 0), (90, 0), (150, 0))], 4, P / 'work/tmp/head0.png')
