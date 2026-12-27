"""Step 1e: the bare skin below the head (belly and back, arms to the wrist, legs, feet with separate toes) finely divided, and the sandals. Writes work/skin.npz."""
from base import *
import blouse
LEATHER = (.045, .040, .042); SOLEZ = .013
def limbs():
    v, f, a = cc(bv, bf, 1, ba); f = np.asarray(f); t = tri(f); z = v[:, 2]; out = {}
    out['Belly'] = clip(v, t, np.minimum(np.where(a[:, 0] < .5, blouse.under(0 * z) + .020 - z, -1), z - .900))
    for k, sg in (('L', 1), ('R', -1)):
        s = v[:, 0] * sg > 0
        d = np.where(s & (a[:, 2] > .3), np.minimum(.560 - z, np.where(z < .2, 1, 1)), -1); c, g = clip(v, t, d); c, g, _ = cc_tri(c, g); out['Leg.' + k] = (c, g)
    return out
def cc_tri(v, f): return blouse.split(v, f, np.zeros(len(v)))
FT = {}
for k, sg in (('L', 1), ('R', -1)):
    q = bv[(ba[:, 2] > .5) & (bv[:, 0] * sg > 0) & (bv[:, 2] < .034)]; FT[k] = q
def outline(k, grow, n=40):
    """outline of the sole seen from above, grown and rounded: one curve for heel, ball and toes"""
    from scipy.spatial import ConvexHull
    q = FT[k][:, :2]; h = q[ConvexHull(q).vertices]; c = (h.min(0) + h.max(0)) / 2; a = np.linspace(0, TW_, 240, endpoint=False); d = np.stack([np.sin(a), -np.cos(a)], 1); r = np.full(240, 1.)
    for u, w in zip(h - c, np.roll(h, -1, 0) - c): nn = np.array([w[1] - u[1], u[0] - w[0]]); den = d @ nn; r = np.where(den > 1e-9, np.minimum(r, (nn @ u) / np.where(den > 1e-9, den, 1)), r)
    p = c + d * r[:, None]; sg = 1 if k == 'L' else -1; y0, y1 = p[:, 1].min(), p[:, 1].max(); t = (p[:, 1] - y0) / (y1 - y0); mid = np.exp(-((t - .52) / .17) ** 2); inner = p[:, 0] * sg < c[0] * sg; p[:, 0] += sg * .010 * mid * inner - sg * .003 * mid * ~inner; from scipy.ndimage import gaussian_filter1d
    p = gaussian_filter1d(p, 4, axis=0, mode='wrap'); e = un(np.roll(p, -1, 0) - np.roll(p, 1, 0)); p = p + np.c_[e[:, 1], -e[:, 0]] * -grow * np.sign(np.cross(np.r_[e[0], 0], np.r_[p[0] - c, 0])[2]) * 1.; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))]; s = np.linspace(0, L[-1], n, endpoint=False); P2 = np.vstack([p, p[:1]]); return np.stack([np.interp(s, L, P2[:, i]) for i in (0, 1)], 1)
TW_ = 2 * PI
def sole(k, n=40, fine=True):
    o, i = outline(k, .0050, n), outline(k, .0015, n); z = lambda p, h: np.c_[p, np.full(len(p), h)]; rows = [z(i, .0015), z(o, .0032), z(o, SOLEZ - .0018), z(i, SOLEZ)] if fine else [z(o, .0015), z(o, SOLEZ)]; return grid(np.array(rows), cap0=True, cap1=True)
# straps: y at the inner and outer side of the sole, height leaning; each lies on the foot
STRAPS = [(-.112, -.086, .015, 0.), (-.068, -.060, .015, 0.)]
def strap(k, q, n=48, m=9, th=.0026, wide=1.):
    """a band over the foot from one side of the sole to the other. grid (n along, m across) of points"""
    sg = 1 if k == 'L' else -1; yi, yo, w, _ = q; o = outline(k, .0010, 200); c = o.mean(0); H = np.array([J['foot.' + k][0], J['toe2-1.' + k][0]])
    side = lambda y, inner: o[(lambda s: s[np.abs(o[s, 1] - y).argmin()])(np.flatnonzero((o[:, 0] - np.interp(o[:, 1], [-.15, .03], [c[0], c[0]])) * sg * (-1 if inner else 1) > 0))]
    a, b = side(yi, True), side(yo, False); mid = (a + b) / 2; t = np.linspace(0, PI, n); e = un(b - a); R = np.linalg.norm(b - a) / 2; g = np.array([-e[1], e[0]]); g = g if g[1] > 0 else -g; out = np.zeros((n, m, 3))
    for j, s in enumerate(np.linspace(-1, 1, m)):
        off = g * s * w / 2 * wide; org = np.r_[mid + off, SOLEZ]; d = np.stack([-np.cos(t) * e[0], -np.cos(t) * e[1], np.sin(t)], 1); d = np.c_[d[:, :2], d[:, 2]]; lean = np.array([0, .04, 0]); d = un(d + lean * np.sin(t)[:, None]); r = .13 - BODY.ray(org + d * .13, -d, .13)[0]; far = R; r = np.where(np.isfinite(r), r, far * .97); lo_ = np.sin(t) < .22; r = np.where(lo_, np.maximum(r, far * .985), r); from scipy.ndimage import gaussian_filter1d
        r = gaussian_filter1d(np.maximum(r, .012), 1.6, mode='nearest'); out[:, j] = org + d * (r + th)[:, None]
    return out
def link(k, n=30, m=7, w=.013, th=.0034):
    """the short band on top of the foot from the instep strap to the one behind the toes"""
    a, b = strap(k, STRAPS[0], 49, 3), strap(k, STRAPS[1], 49, 3); p0, p1 = a[22, 1], b[26, 1]; e = un((p1 - p0) * [1, 1, 0]); g = np.array([-e[1], e[0], 0]); out = np.zeros((n, m, 3))
    for j, s in enumerate(np.linspace(-1, 1, m)):
        o = p0 + (p1 - p0) * np.linspace(0, 1, n)[:, None] + g * s * w / 2; o[:, 2] = .16; r = BODY.ray(o, [0, 0, -1.], .2)[0]; out[:, j] = o - np.c_[0 * r, 0 * r, r - th]
    return gaussian_filter(out, (1.5, 0, 0), mode='nearest')
def slab(G, th=.0024, ref=None):
    """a band with thickness from its outer grid; closed all round"""
    n, m = G.shape[:2]; t = np.gradient(G, axis=0); w = np.gradient(G, axis=1); N = un(np.cross(t, w)); c = G.mean((0, 1)) * [1, 1, 0] if ref is None else ref; N = N * np.sign((N * (G - c)).sum()); I = G - N * th; ring = np.concatenate([G, I[:, ::-1]], 1); v, f = grid(ring, close_u=True); f += [[*range(2 * m)][::-1], [*range((n - 1) * 2 * m, n * 2 * m)]]; return v, outward(v, f)
if __name__ == '__main__':
    m = Mesh(); [m.add(k, *q[:2], SKN) for k, q in limbs().items()]
    for k in 'LR':
        m.add('Sole.' + k, *sole(k, 80), LEATHER); [m.add(f'Strap{i}.{k}', *slab(strap(k, q)), LEATHER) for i, q in enumerate(STRAPS)]; m.add('Strap2.' + k, *slab(link(k), ref=np.array([J['foot.' + k][0], -.08, -.5])), LEATHER)
    m.save(P / 'work/skin.npz'); print({k: len(q[1]) for k, q in m.p.items()})
