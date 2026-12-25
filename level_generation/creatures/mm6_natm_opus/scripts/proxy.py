"""Smooth closed envelopes round the clumped fur (leggings, hip fur): inside and outside are clear there, while the nearest point of a jagged clump gives false depths. Skinned like the fur itself."""
from anim import *
def hull(sel, levels, K, q=.75, lo=None, hi=None):
    v = r.V[sel]; w = r.W[sel]; z0, z1 = lo or np.percentile(v[:, 2], 2), hi or np.percentile(v[:, 2], 98); Z = np.linspace(z0, z1, levels); ax = [np.polyfit(v[:, 2], v[:, k], 1) for k in (0, 1)]; h = (z1 - z0) / levels; A = np.linspace(-np.pi, np.pi, K, endpoint=False); Rr = np.full((levels, K), np.nan)
    d_ = v[:, :2] - np.stack([np.polyval(a, v[:, 2]) for a in ax], 1); ro, an = np.linalg.norm(d_, axis=1), np.arctan2(d_[:, 1], d_[:, 0])
    for i, z in enumerate(Z):
        for k, a in enumerate(A):
            m = (np.abs(v[:, 2] - z) < h * 1.1) & (np.abs((an - a + np.pi) % (2 * np.pi) - np.pi) < np.pi / K * 1.6)
            if m.sum() > 2: Rr[i, k] = np.quantile(ro[m], q)
    m_ = np.nanmedian(Rr, 1); Rr = np.where(np.isfinite(Rr), Rr, np.where(np.isfinite(m_), m_, np.nanmedian(Rr))[:, None]); Rr = gaussian_filter1d(gaussian_filter1d(Rr, .7, axis=1, mode='wrap'), .6, axis=0, mode='nearest')
    c = np.stack([np.polyval(a, Z) for a in ax], 1); X = np.concatenate([np.stack([c[:, None, 0] + Rr * np.cos(A), c[:, None, 1] + Rr * np.sin(A), np.repeat(Z[:, None], K, 1)], -1).reshape(-1, 3), [[*c[0], Z[0]], [*c[-1], Z[-1]]]]); f = []; n = levels * K
    for i in range(levels - 1):
        for k in range(K): a, b = i * K + k, i * K + (k + 1) % K; f += [[a, b, b + K], [a, b + K, a + K]]
    for k in range(K): a, b = k, (k + 1) % K; f += [[n, b, a], [n + 1, (levels - 1) * K + a, (levels - 1) * K + b]]
    W_ = np.stack([w[np.argsort(np.linalg.norm(v - x, axis=1))[:10]].mean(0) for x in X]); return X, np.array(f), W_ / W_.sum(1)[:, None]
_leg = BASE == 'Legging'; _p = [hull(np.nonzero(_leg & (r.V[:, 0] * k > 0))[0], 10, 14) for k in (1, -1)] + [hull(np.nonzero(BASE == 'HipFur')[0], 5, 24, .7)]
PV = np.vstack([q[0] for q in _p]); PW = np.vstack([q[2] for q in _p]); _o = np.cumsum([0] + [len(q[0]) for q in _p]); PF = [q[1] + o for q, o in zip(_p, _o)]; PLEG, PHIP = np.vstack(PF[:2]), PF[2]
def pskin(R, p): T = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', T, Bp); return np.einsum('vj,njab,vb->nva', PW, T, PV) + np.einsum('vj,nja->nva', PW, t)
if __name__ == '__main__':
    for n, (x, f, w) in zip(('legging L', 'legging R', 'hip fur'), _p):
        T_ = Tree(x, f); v = r.V[(_leg & (r.V[:, 0] * (1 if n[-1] == 'L' else -1) > 0)) if 'leg' in n else BASE == 'HipFur']; s_ = T_.signed(v); vol = np.einsum('ij,ij->', x[f[:, 0]], np.cross(x[f[:, 1]], x[f[:, 2]])) / 6; print(n, 'volume', round(float(vol), 5), 'fur outside the envelope mm: median', round(1e3 * float(np.median(s_)), 1), 'most', round(1e3 * float(s_.max()), 1), 'box', x.min(0).round(3), x.max(0).round(3))
