"""head_fix.py: after the UV freeze, lead's STOP B: the hair opens the face. Only positions and normals of the Hair corners change; their triangles, UVs and weights stay; the wisps are new triangles
at the end of the lists that read hair paint already there.
Fringe up (both brows free) with thin points of uneven length and WISPS, thin single locks between them, crown and sides in, a few hem locks stand off. Reads work/stateB1/ (state at STOP B), writes work/rig_split.npz, work/geo_{Head,Body}.npz;
so it can run again and again. The normals are the old detailed ones, turned with the surface. The 'inner' mark of forehead triangles that come free goes too."""
import numpy as np
from pathlib import Path
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; S = P / 'work/stateB1'; g = dict(np.load(S / 'rig_split.npz')); V0 = g['v']; v = V0.copy(); F = g['f']; fam = g['fam'].astype(str); hf = F[fam == 'Hair']; hair = np.unique(hf); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def vn(X, f): e = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); n = np.zeros_like(X); [np.add.at(n, f[:, k], e) for k in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
fn = np.cross(V0[hf[:, 1]] - V0[hf[:, 0]], V0[hf[:, 2]] - V0[hf[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None]; front = fn[:, 1] < -.03; ed = {}
for j, t in enumerate(hf):
    for k in range(3): ed.setdefault(tuple(sorted((t[k], t[(k + 1) % 3]))), []).append(j)
# --- fringe: target of every corner of its rim: number, x, z in mm (z over 1.6 m), row o = outer side, u = just above the rim, i = lining behind it. Seven uneven points; eyes at -2, brows 6 to 18, skin up to 68
RIM = """o 3145 -56 39.5|o 3086 -52 35.5|o 3085 -50 33|o 3160 -43 38.5|o 3161 -38.5 45|o 3171 -34.5 50.5|o 3184 -33.5 50|o 3095 -12 20|o 3193 -8.5 33|o 3205 -6 44|o 3207 -2 54.5|o 3515 3.5 54.5|o 3518 8 46|o 3526 11.4 32
o 3528 16 40.5|o 3530 20.5 50.5|o 3551 27.5 44|o 3553 32.5 36|o 3357 36.5 28.5|o 3566 41 39|o 3567 45 47|o 3568 50.5 51.5|o 3588 57.5 42|o 3589 61.5 29|o 3364 63.5 25|o 3590 65.5 28|o 3121 -60.2 44
u 3144 -54.5 45.5|u 3159 -45.5 45|u 3183 -19 38.5|u 3194 -10 44|u 3529 16.5 47|u 3541 26.5 50|u 3556 41.5 45|u 3532 12.5 43
i 3148 -49 36|i 3092 -46.5 37|i 3173 -36.5 46|i 3185 -31 49.5|i 3186 -23.5 37.5|i 3187 -25 44|i 3197 -17 33|i 3096 -11 23.5|i 3198 -12 36|i 3195 -8.5 31|i 3206 -5 50|i 3517 6 52|i 3527 10 35|i 3534 12.2 34.5|i 3531 20 52|i 3542 23 50
i 3554 33.5 38|i 3552 36 39|i 3356 36.8 32|i 3560 41 48|i 3569 53 50|i 3570 53 51|i 3576 58.5 39|i 3592 62.5 29|i 3579 60 40|i 3122 -59 45|i 3147 -54.5 45|i 3149 -52 43|i 3073 -61 40|i 3164 -40.5 46|i 3176 -30 50"""
d = np.zeros_like(v); done = np.zeros(len(v), bool); hem = []
for q in RIM.replace('\n', '|').split('|'):
    r_, i, x, z = q.split(); i, x, z = int(i), float(x) / 1000, 1.6 + float(z) / 1000; assert fam[np.nonzero((F == i).any(1))[0][0]] == 'Hair' and abs(V0[i, 0] - x) < .009, i; low_ = np.clip((1.652 - z) / .022, 0, 1); y = -.1530 + 5 * x * x + .10 * max(0, z - 1.625) + {'o': .003 + .0045 * low_, 'u': .0005, 'i': .0105 - .0005 * low_}[r_]; d[i] = np.array([x, y, z]) - V0[i]; done[i] = True; hem.append(i)
# the rest of the front follows evenly over the surface
reg = hair[(V0[hair, 1] < -.055) & (V0[hair, 2] > 1.585) & (V0[hair, 2] < 1.712) & (np.abs(V0[hair, 0]) < .095)]; free = np.array([i for i in reg if not done[i] and not (abs(V0[i, 0]) > .068 and V0[i, 2] < 1.625)]); ix = np.full(len(v), -1); ix[free] = np.arange(len(free)); r, c, w, rhs, dia = [], [], [], np.zeros((len(free), 3)), np.zeros(len(free))
for (i, j) in ed:
    wt = 1 / np.linalg.norm(V0[i] - V0[j])
    for a, b in ((i, j), (j, i)):
        if ix[a] < 0: continue
        dia[ix[a]] += wt
        if ix[b] >= 0: r.append(ix[a]); c.append(ix[b]); w.append(-wt)
        else: rhs[ix[a]] += wt * d[b]
A = coo_matrix((w, (r, c)), shape=(len(free),) * 2).tocsr() + diags(dia); d[free] = np.stack([spsolve(A, rhs[:, k]) for k in range(3)], -1); v = V0 + d
# --- outline: crown 10 mm down, sides at eye height 13 mm in, the hem keeps its width
h = v[hair]; x, y, z = h.T; r_ = np.abs(x); z2 = z - .010 * ss(1.665, 1.735, z) * (1 - .55 * ss(.075, .02, np.hypot(r_, (y + .035) * .8))) - .004 * ss(1.67, 1.70, z) * ss(.05, .085, np.hypot(r_, (y + .035) * .8)); side = .013 * ss(1.500, 1.575, z) * ss(.070, .104, r_) + .007 * ss(1.655, 1.700, z) * ss(.045, .085, r_); x2 = np.sign(x) * (r_ - side); back = .006 * ss(1.52, 1.60, z) * (1 - ss(1.66, 1.72, z)) * ss(.04, .08, y); fr = .008 * ss(1.655, 1.695, z) * ss(-.085, -.125, y); v[hair] = np.c_[x2, y - back + fr, z2]
# --- locks that stand off at the hem (nearest corner to the place, move in mm) and at the cheeks
for at, mv in [((-.1103, -.0584, 1.4757), (-7, -5, -9)), ((-.0834, -.0718, 1.4804), (5, -7, -7)), ((-.1067, -.0246, 1.4793), (-9, 2, -6)), ((.1061, -.0713, 1.4789), (6, -8, -9)), ((.1065, -.0162, 1.4734), (8, 3, -8)), ((.0790, -.0729, 1.4828), (-4, -7, -8)), ((.0212, .0535, 1.4745), (3, 6, -7)), ((-.0799, .0262, 1.4738), (-3, 5, -7))]:
    k = hair[np.linalg.norm(V0[hair] - at, axis=1).argmin()]; assert np.linalg.norm(V0[k] - at) < 2e-4; v[k] += np.array(mv) / 1000
# never into the head: 3 mm over the skin
skin = np.unique(F[np.isin(fam, ('Face', 'Skin'))]); sn = vn(V0, F[np.isin(fam, ('Face', 'Skin'))]); t = cKDTree(V0[skin]); dd, k = t.query(v[hair], k=4); w = 1 / (dd + 1e-4) ** 2; w /= w.sum(1)[:, None]; b = (V0[skin][k] * w[..., None]).sum(1); n = (sn[skin][k] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None]; hgt = ((v[hair] - b) * n).sum(1); was = np.linalg.norm(v[hair] - V0[hair], axis=1) > 5e-4; push = np.where(was & (dd[:, 0] < .02), np.clip(.003 - hgt, 0, .02), 0); v[hair] += n * push[:, None]; print('pushed out of the head', int((push > 0).sum()), 'most mm', round(float(push.max() * 1000), 1))
# normals: the old detailed normal turned like the surface
a, b = vn(V0, hf)[hair], vn(v, hf)[hair]; n = g['n'][hair]; c = (a * b).sum(1); ax = np.cross(a, b); s = np.linalg.norm(ax, axis=1); ax /= np.maximum(s, 1e-9)[:, None]; n2 = n * c[:, None] + np.cross(ax, n) * s[:, None] + ax * ((ax * n).sum(1) * (1 - c))[:, None]; g['n'] = g['n'].copy(); g['n'][hair] = n2 / np.linalg.norm(n2, axis=1)[:, None]; g['v'] = v
flip = (np.cross(v[hf[:, 1]] - v[hf[:, 0]], v[hf[:, 2]] - v[hf[:, 0]]) * fn).sum(1); print('hem corners', len(hem), 'free', len(free), 'moved', int(was.sum()), 'most mm', (np.linalg.norm(v - V0, axis=1).max() * 1000).round(1), 'triangles turned over', int((flip < 0).sum()), 'size', v[hair].min(0).round(3), v[hair].max(0).round(3))
c = v[F].mean(1); new = (fam == 'Face') & g['inner'].astype(bool) & (c[:, 1] < -.05) & (c[:, 2] > 1.59); g['inner'] = g['inner'].astype(bool) & ~new; print('forehead triangles that count as open now', int(new.sum()))
# --- wisps: one triangle each, root hidden behind the rim, tip hair-thin: x root, x tip, z tip (mm over 1.6 m), width at the root
WISP = [(-42, -34, 34, 13), (-27, -19, 27, 13), (-1, -7, 29, 13), (7, 3.5, 42, 10), (17, 23, 36, 12), (46, 41, 33, 12), (54, 59.5, 31, 12)]
hq = np.load(S / 'geo_Head.npz'); sk = np.unique(F[fam == 'Face']); sk = sk[V0[sk, 1] < -.06]; kt = cKDTree(V0[sk][:, [0, 2]]); hu = np.nonzero((hq['fam'].astype(str) == 'Hair') & (V0[hq['f']][..., 1].max(1) < -.115))[0]; tq = V0[hq['f'][hu]]
def skin_y(x, z): d_, k_ = kt.query([x, z], k=4); w_ = 1 / (d_ + 1e-5); return (V0[sk][k_, 1] * w_).sum() / w_.sum()
def paint_at(x, z):
    """atlas place of the front hair surface of the old fringe at x, z"""
    A_, B_, C_ = tq[:, 0][:, [0, 2]], tq[:, 1][:, [0, 2]], tq[:, 2][:, [0, 2]]; D = (B_ - A_)[:, 0] * (C_ - A_)[:, 1] - (B_ - A_)[:, 1] * (C_ - A_)[:, 0]; Q = np.array([x, z]) - A_; b1 = (Q[:, 0] * (C_ - A_)[:, 1] - Q[:, 1] * (C_ - A_)[:, 0]) / D; b2 = ((B_ - A_)[:, 0] * Q[:, 1] - (B_ - A_)[:, 1] * Q[:, 0]) / D; ok = (b1 >= -1e-6) & (b2 >= -1e-6) & (b1 + b2 <= 1 + 1e-6); y = tq[:, 0, 1] + b1 * (tq[:, 1, 1] - tq[:, 0, 1]) + b2 * (tq[:, 2, 1] - tq[:, 0, 1]); j = np.where(ok, y, 9).argmin(); assert ok[j], (x, z); q_ = hq['uv'][hu[j]]; return q_[0] * (1 - b1[j] - b2[j]) + q_[1] * b1[j] + q_[2] * b2[j]
nv, nn, nu = [], [], []
for xr, xt, zt, wd in WISP:
    zr = 1.6605 - .0009 * abs(xr) ** .6; pts = [(xr / 1000 - wd / 2000, zr), (xr / 1000 + wd / 2000, zr), (xt / 1000, 1.6 + zt / 1000)]; Y = [min(-.1530 + 5 * x * x + .10 * max(0, z - 1.625) + a_, skin_y(x, z) - .0015) for (x, z), a_ in zip(pts, (.0062, .0062, .0085))]; tri_ = np.array([(x, y, z) for (x, z), y in zip(pts, Y)]); m_ = np.cross(tri_[1] - tri_[0], tri_[2] - tri_[0])
    if m_[1] > 0: tri_ = tri_[[1, 0, 2]]; pts = [pts[1], pts[0], pts[2]]
    nv.append(tri_); m_ = np.array([6 * xr / 1000, -1, -.45]); nn.append(np.repeat((m_ / np.linalg.norm(m_))[None], 3, 0)); nu.append([paint_at(pts[k][0], 1.668 if k < 2 else 1.650) for k in range(3)]); e_ = np.array(nu[-1]); assert np.linalg.norm(e_[2] - e_[0]) < .09, ('wisp crosses a chart border', xr, e_)
nw = len(nv); b0 = len(v); nt = b0 + np.arange(3 * nw).reshape(-1, 3); hp_ = list(g['parts'].astype(str)).index('Hair'); wv = np.zeros((3 * nw, g['w'].shape[1])); wv[:, [str(x) for x in g['names']].index('B_Head')] = 1; hm = g['mat'][np.nonzero(fam == 'Hair')[0][0]]; v = np.concatenate([v, *nv])
g.update(v=v, n=np.concatenate([g['n'], *nn]), w=np.concatenate([g['w'], wv]), part=np.concatenate([g['part'], np.full(3 * nw, hp_)]), f=np.concatenate([F, nt]), fam=np.concatenate([fam, ['Hair'] * nw]), mat=np.concatenate([g['mat'], np.full(nw, hm)]), open=np.concatenate([g['open'], np.full(nw, .5)]), inner=np.concatenate([g['inner'], np.zeros(nw, bool)]), wisps=nw); print('wisps', nw, 'triangles now', len(g['f'])); np.savez_compressed(P / 'work/rig_split.npz', **g)
for w in ('Body', 'Head'):
    q = dict(np.load(S / f'geo_{w}.npz')); q['inner'] = g['inner'][q['tri']]
    if w == 'Head': q.update(f=np.concatenate([q['f'], nt]), uv=np.concatenate([q['uv'], np.array(nu)]), part=np.concatenate([q['part'], np.full(nw, hp_)]), fam=np.concatenate([q['fam'].astype(str), ['Hair'] * nw]), inner=np.concatenate([q['inner'], np.zeros(nw, bool)]), tri=np.concatenate([q['tri'], len(F) + np.arange(nw)]))
    q['v'] = v; q['n'] = g['n'][q['f']]; np.savez(P / f'work/geo_{w}.npz', **q)
