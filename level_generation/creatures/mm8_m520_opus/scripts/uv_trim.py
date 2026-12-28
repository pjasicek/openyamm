"""UVs of the Trim set (Disc, Rope, WrapCord, NeckCord, ArmCord, Lace, Strap): all of them are swept tubes, bands and plates with a known grid, so they become straight strips in rows. The tier parts (Disc, Rope, WrapCord) lie in their own rows above the brown ones. uv_trim.py [try] -> work/frozen/geo_Trim.npz as uv.py writes it."""
import sys
from geo import *
import sets
TRY = 'try' in sys.argv; SRC = P / ('work' if TRY else 'work/frozen'); OUT = P / ('work/tmp' if TRY else 'work/frozen') / 'geo_Trim.npz'; assert TRY or not OUT.exists(), 'frozen'; S = 1024; M = 2.5
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
g = np.load(SRC / 'rig.npz', allow_pickle=True); V, F = g['v'].astype(float), g['f']; PN = [str(x) for x in g['parts']]; pn = np.array(PN)[g['part'][F[:, 0]]]; ch = []      # charts: dict(fid, xy (n,3,2) in metres, k scale, tier)
def chart(n, fid, xy, k=1.): xy = np.asarray(xy, float); a = xy.reshape(-1, 2); xy = xy - a.min(0); ch.append(dict(n=n, fid=np.asarray(fid), xy=xy * k, tier=n in sets.TIER))
def charts(L):
    ch.clear()
    SIDES = dict(Rope=4, WrapCord=3, NeckCord=4, ArmCord=4, Lace=3)
    for n in ('Disc', 'Rope', 'WrapCord', 'NeckCord', 'ArmCord', 'Lace', 'Strap'):
        fi = np.flatnonzero(pn == n); u, inv = np.unique(F[fi], return_inverse=True); inv = inv.reshape(-1, 3); e = np.r_[inv[:, :2], inv[:, 1:]]; K, lb = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u),) * 2), directed=False)
        for c in range(K):
            vi = u[lb == c]; ff = fi[lb[inv[:, 0]] == c]; lo = np.searchsorted(vi, F[ff]); v = V[vi]
            if n == 'Disc':                                        # front and rim in one round chart, by the way along the surface from the middle; the back a second, smaller one
                cen = v.mean(0); ax = np.linalg.svd(v - cen)[2][2]; ax = ax if ax[1] < 0 else -ax; a1 = np.cross(ax, [0, 0, 1.]); a1 /= np.linalg.norm(a1); a2 = np.cross(a1, ax) * -1; fn = np.cross(v[lo[:, 1]] - v[lo[:, 0]], v[lo[:, 2]] - v[lo[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None]; back = fn @ ax < -.6; h = (v - cen) @ ax; pl = np.c_[(v - cen) @ a1, (v - cen) @ a2]; r = np.linalg.norm(pl, axis=1); rr = r + np.maximum(h.max() - h, 0) * (r > .6 * r.max()); q = pl * (rr / np.maximum(r, 1e-6))[:, None]; chart(n, ff[~back], q[lo[~back]], 1.15); chart(n, ff[back], pl[lo[back]] * [-1, 1], .6); continue
            if n == 'Strap': R, Q = 11, 4; ring = np.arange(len(v)) % 11; side = np.arange(len(v)) // 11; closed_s = False; caps = 0; grid_ = v.reshape(4, 11, 3).transpose(1, 0, 2)
            else: Q = SIDES[n]; R = len(v) // Q; caps = len(v) - R * Q; ring = np.arange(len(v)) // Q; side = np.arange(len(v)) % Q; closed_s = True; grid_ = v[:R * Q].reshape(R, Q, 3)
            mid = grid_.mean(1); closed = caps == 0; al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([mid, mid[:1]]), axis=0), axis=1))]; gi = np.linalg.norm(np.roll(grid_, -1, 1) - grid_, axis=2).mean(0); ac = np.r_[0, np.cumsum(gi)]
            if n == 'Strap': al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([grid_, grid_[:1]]), axis=0), axis=2).max(1))]
            iscap = (lo >= R * Q).any(1); body = np.flatnonzero(~iscap); X = np.zeros((len(body), 3, 2)); cell = np.zeros(len(body), int)
            for j, i in enumerate(body):
                r, s = ring[lo[i]].copy(), side[lo[i]].copy()
                if r.max() - r.min() > 1: r[r == 0] = R
                if closed_s and s.max() - s.min() > 1: s[s == 0] = Q
                X[j] = np.c_[al[r], ac[s]]; cell[j] = r.min()
            tot = al[R if closed else R - 1]; parts = max(1, math.ceil(tot / L)); cut = np.searchsorted(np.linspace(0, tot, parts + 1)[1:-1], al[cell] + 1e-6)
            for j in range(parts): k = cut == j; chart(n, ff[body[k]], X[k])
            for x in np.unique(lo[iscap].max(1)) if caps else []: k = iscap & (lo == x).any(1); d = v[lo[k]].reshape(-1, 3); a, _, w = np.linalg.svd(d - d.mean(0)); nn = np.cross(d[1] - d[0], d[2] - d[0]); w = w[:2]; q = (v - v[x]) @ w.T; q = q if np.cross(w[0], w[1]) @ nn > 0 else q * [-1, 1]; chart(n, ff[k], q[lo[k]], .7)
def pack(D):
    """rows from the top, tier parts first; every chart lies along the row; None when it does not fit"""
    y = M; at = [None] * len(ch)
    for t in (True, False):
        i = [k for k in range(len(ch)) if ch[k]['tier'] == t]; i.sort(key=lambda k: (-round(sz[k][1] * D), -sz[k][0])); rows = []
        for k in i:
            w, h = sz[k] * D + 2 * M
            if w > S - 2: return None
            for r in rows:
                if r[1] + w <= S - 1 and h <= r[2] + .01: at[k] = (r[1] + M, r[0] + M); r[1] += w; break
            else: rows.append([y, 1 + w, h]); at[k] = (1 + M, y + M); y += h
            if y > S - M: return None
        y += 10
    return at
best = (0, 0); sizes = lambda: np.array([np.ptp(c['xy'].reshape(-1, 2), axis=0) for c in ch])
for L in np.arange(.24, 1.02, .02):                            # the length of the pieces that fills the rows best
    charts(L); sz = sizes(); lo_, hi_ = 100., 4000.
    for _ in range(24): m_ = (lo_ + hi_) / 2; lo_, hi_ = (m_, hi_) if pack(m_) else (lo_, m_)
    best = max(best, (lo_, L))
lo_, L = best; charts(L); sz = sizes(); at = pack(lo_); fid = np.concatenate([c['fid'] for c in ch]); uv = np.concatenate([(c['xy'] * lo_ + a) / S for c, a in zip(ch, at)]); uv = uv * [1, -1] + [0, 1]      # v up as in uv.py
t = uv; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; sg = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; cid = np.concatenate([np.full(len(c['fid']), j) for j, c in enumerate(ch)])
for j in range(len(ch)):                                       # nothing mirrored
    k = cid == j
    if np.median(np.sign(sg[k])) < 0: x = uv[k][..., 0]; uv[k, :, 0] = x.min() + x.max() - x
e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; sg = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; T = V[F[fid]]; fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]; n = np.empty((len(fid), 3, 3)); at_ = {}
for i in fid: [at_.setdefault(int(x), []).append(i) for x in F[i]]
for r, i in enumerate(fid):
    lim = {'Disc': .3, 'Strap': -.2}.get(pn[i], -.95)
    for k in range(3): q = np.array(at_[int(F[i, k])]); q = q[fu[q] @ fu[i] > lim]; s = fnn[q].sum(0); n[r, k] = s / max(np.linalg.norm(s), 1e-14)
s_ = np.where(T.mean(1)[:, 0] > 0, '.L', '.R'); lab = np.array([p + (s if p in sets.PAIRS else '') for p, s in zip(pn[fid], s_)]).astype('U24'); np.savez(OUT, v=V, f=F[fid], uv=uv, n=n, lab=lab, inn=np.zeros(len(fid), bool), fid=fid)
print('GEO Trim', len(fid), 'charts', len(ch), 'px/m', round(lo_), 'filled %', round(50 * np.abs(sg).sum(), 1), 'flipped', int((sg < 0).sum()), {str(p): round(float(np.sqrt(np.abs(sg[pn[fid] == p]).sum() / ar[fid][pn[fid] == p].sum()) * S)) for p in np.unique(pn[fid])})
