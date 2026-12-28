"""After STOP B, points 5 and 6: the detailed skin (work/frozen/high.npz 'Skin', from work/stopB_state) with the gaps between the bandages narrowed or closed and the round holes of the leather made into a few uneven tears. Only the bake reads it. repair_skin.py [pic]"""
import sys
from geo import *
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra, connected_components
S = np.load(P / 'work/stopB_state/high.npz'); H = dict(np.load(P / 'work/frozen/high.npz')); MN = [str(x) for x in S['names']]; I = {n: i for i, n in enumerate(MN)}; v, f, m = S['Skin|v'].astype(float), S['Skin|f'], S['Skin|m'].astype(int).copy(); h, idn = S['Skin|h'].astype(float) / 1e3, S['Skin|i'].copy(); e = edges(f); n = len(v); vn = vnorm(v, f); L = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
A = sp.coo_matrix((np.r_[L, L], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()
def noise(p, sc, seed, k=9): r = np.random.default_rng(seed); return sum(np.sin(p @ (r.normal(size=3) * sc) + r.uniform(0, 6.28)) for _ in range(k)) / math.sqrt(k)
def dist(src, lim): d, _, s = dijkstra(A, indices=np.flatnonzero(src), min_only=True, return_predecessors=True, limit=lim); return d, s
gap = m == I['gap']; ln = m == I['leather']; band = m == I['band']; sub = np.flatnonzero(gap); k = gap[e].all(1); lut = np.full(n, -1); lut[sub] = np.arange(len(sub)); nc, lab = connected_components(sp.coo_matrix((np.ones(k.sum()), (lut[e[k, 0]], lut[e[k, 1]])), (len(sub),) * 2), False); bd = gap[e[:, 0]] != gap[e[:, 1]]; g_, o_ = np.where(gap[e[bd, 0]], e[bd, 0], e[bd, 1]), np.where(gap[e[bd, 0]], e[bd, 1], e[bd, 0]); nl, na = np.bincount(lab[lut[g_]], ln[o_], nc), np.bincount(lab[lut[g_]], None, nc); size = np.bincount(lab); inl = np.zeros(n, bool); inl[sub] = (nl > .7 * na)[lab] & (v[sub, 2] > 1.29); print('gaps', gap.sum(), 'pieces', nc, 'in the leather', int(inl.sum()), 'pieces', len(np.unique(lab[inl[sub]])))
gb = gap & ~inl; nh = h.copy(); nm = m.copy(); ni = idn.copy()
# ---- bandages: every edge along a gap reaches further in
d, s = dist(band, .05); d = np.where(np.isfinite(d), d, .05); hw = np.where(gb, d, 0)
for _ in range(10): w = hw.copy(); np.maximum.at(w, e[:, 0], hw[e[:, 1]]); np.maximum.at(w, e[:, 1], hw[e[:, 0]]); hw = np.where(gb, w, 0)
share = np.clip(.66 + .30 * noise(v, 26, 5), .12, 1.25); rag = .0011 * noise(v, 330, 6) + .0008 * noise(v, 800, 7); fill = gb & (s >= 0) & (d + rag < np.maximum(hw * share, .0012)) & (d < .022); left = gb & ~fill
src = np.where(fill, s, 0); nh[fill] = h[src[fill]] * (1 - .35 * d[fill] / np.maximum(hw[fill], .002)); nm[fill] = I['band']; ni[fill] = idn[src[fill]]; nh[left] = np.maximum(h[left], -.0022); print('bandage gap', int(gb.sum()), 'filled', int(fill.sum()), 'left', int(left.sum()), 'half width before mm p50/p90', (np.percentile(d[gb], [50, 90]) * 1e3).round(1))
# ---- leather: some holes heal, the others become tears
r = np.random.default_rng(604); dl, sl = dist(ln, .05); heal = inl.copy(); tear = np.zeros(n, bool); pl = [q for q in np.unique(lab[inl[sub]])]; cen = np.array([v[sub[lab == q]].mean(0) for q in pl]); pick = r.permutation(len(pl)); on = []
for q in pick:
    if len(on) < 26 and all(np.linalg.norm(cen[q] - cen[z]) > .040 for z in on): on.append(q)
from scipy.spatial import cKDTree
KT = cKDTree(v)
for z, q in enumerate(on):
    c = cen[q]; j = np.array(KT.query_ball_point(c, .06)); j = j[(ln | inl)[j]]; i0 = KT.query(c)[1]; t1 = un(np.cross([0, 0, 1.], vn[i0])); t2 = np.cross(vn[i0], t1); p = v[j] - c; ln_ = [.006, .009, .013, .021, .030][r.choice(5, p=[.18, .25, .27, .18, .12])]; th = r.uniform(-1.2, 1.2) if r.random() < .6 else r.uniform(-.4, .4); x, y = p @ t1, p @ t2; x, y = x * math.cos(th) + y * math.sin(th), -x * math.sin(th) + y * math.cos(th); y = y - .20 * ln_ * np.sin(x / ln_ * 2 + z); wd = ln_ * r.uniform(.22, .45) + .0012; rr = np.sqrt((x / ln_) ** 2 + (y / wd) ** 2) + .32 * noise(v[j], 190, 700 + z) + .16 * noise(v[j], 520, 900 + z); tear[j[rr < 1]] = True
base = np.where(np.isfinite(dl) & (sl >= 0), h[np.maximum(sl, 0)], h); near_old, _ = dist(inl, .011); rim = ln & np.isfinite(near_old)
nh[inl] = base[inl]; lev = nh.copy(); rimv = rim | inl      # rims and healed holes: the level of the leather round about
far = ln & ~rim; df, sf = dist(far, .05); nh[rimv & (sf >= 0)] = h[sf[rimv & (sf >= 0)]]; nm[inl] = I['leather']; nm[tear] = I['hole']; nh[tear] = nh[tear] - .0055; print('tears', len(on), 'points', int(tear.sum()), 'healed', int((inl & ~tear).sum()))
ch = np.abs(nh - h) > 1e-6; zone = ch.copy()
for _ in range(2): zone[e[:, 0]] |= zone[e[:, 1]]; zone[e[:, 1]] |= zone[e[:, 0]]
dh = nh - h
for _ in range(3): a = np.bincount(e[:, 0], dh[e[:, 1]], n) + np.bincount(e[:, 1], dh[e[:, 0]], n); c_ = np.bincount(e.ravel(), minlength=n); dh = np.where(zone, .5 * dh + .5 * a / c_, dh)
hs = h + dh; hq = hs.copy(); sc_ = rimv & (nm != I['hole'])      # the scars of the healed holes go: only the broad ribs stay
for _ in range(26): a = np.bincount(e[:, 0], hq[e[:, 1]], n) + np.bincount(e[:, 1], hq[e[:, 0]], n); hq = np.where(sc_ & (np.bincount(e[:, 0], (nm == I['hole'])[e[:, 1]], n) + np.bincount(e[:, 1], (nm == I['hole'])[e[:, 0]], n) == 0), .4 * hq + .6 * a / c_, hq)
dh = hq - h + np.where(sc_, .00022 * noise(v, 420, 88) + .0002 * noise(v, 130, 89), 0); v2 = v + vn * dh[:, None]; v2 = np.where(zone[:, None], .6 * v2 + .4 * smooth(v2, e, 2, .4), v2); vn2 = vnorm(v2, f); c = np.stack([((v2 - smooth(v2, e, i, .6)) * vn2).sum(1) * 1e3 for i in (12, 90)], 1)
H.update({'Skin|v': v2.astype('f4'), 'Skin|m': nm.astype('u1'), 'Skin|h': ((h + dh) * 1e3).astype('f4'), 'Skin|c': np.where(zone[:, None], c, S['Skin|c']).astype('f4'), 'Skin|i': ni.astype('f4')}); np.savez_compressed(P / 'work/frozen/high.npz', **H); print('SKIN REPAIRED')
if 'pic' in sys.argv:
    C = dict(skin=(.47, .49, .46), band=(.62, .63, .52), leather=(.22, .15, .11), gap=(.17, .17, .11), hole=(.07, .05, .04)); f_ = lambda q: np.array([C.get(x, (1, 0, 1)) for x in MN])[q[f[:, 0]]]; sheet([view(x, f, f_(q), a, 0, at=(0, 0, z), size=1.0, res=800, wh=.8) for z in (1.45, .75) for x, q, a in ((v, m, 0), (v2, nm, 0), (v, m, 180), (v2, nm, 180))], 4, P / 'work/tmp/skinrep.png')
