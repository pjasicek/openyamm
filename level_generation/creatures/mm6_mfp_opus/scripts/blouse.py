"""Step 1c: the short blouse as a shell on the body surface: scooped neck, sleeves to just above the elbow, lower edge under the breast. shell(): plain skin; relief(): folds, seams, hems. Writes work/blouse.npz."""
from base import *
GREEN = (.47, .62, .47); SLV = .74                                     # sleeve length as share of the upper arm
def under(a): return 1.100 - .004 * np.cos(a * 2)                     # lower edge
_t = np.linspace(-1, 1, 41); NW = .080
def scoop(zc): return np.vstack([np.c_[_t * NW, zc + (1.322 - zc) * np.abs(_t) ** 2.3], [[NW, 1.6], [-NW, 1.6]]])
NECK = {'f': scoop(1.262), 'b': scoop(1.278)}
def edge(p, arm):
    """signed distance to the openings along the surface, positive on the cloth"""
    q = p[:, [0, 2]]; f = -seg_dist(q, NECK['f']); b = -seg_dist(q, NECK['b']); w = ss(-.045, -.015, p[:, 1]); nk = f * (1 - w) + b * w; a = np.arctan2(p[:, 0], -(p[:, 1] + .04)); lo = np.where(arm > .5, 9., p[:, 2] - under(a)); d = np.minimum(np.where(arm > .8, 9., nk), lo)
    for k, sg in (('L', 1), ('R', -1)): A = ARM[k]; i = np.flatnonzero((arm > .45) & (p[:, 0] * sg > 0)); x, _, _ = A.local(p[i]); d[i] = np.minimum(d[i], A.Le * SLV - x)
    return d
def shell():
    """plain surface of the cloth, clipped at its edges: v, triangles, arm share"""
    n = vnorm(bv, BT); arm = ba[:, 0]; v = bv.copy(); z = v[:, 2]
    v = v + n * .0032; ed = edges(bf); m = ss(1.06, 1.10, z) * ss(1.33, 1.29, z) * (1 - .6 * ss(.4, .8, arm)); T = Tree(v - n * .0004, BT)
    for _ in range(10):                                               # taut over the hollows, never into the body
        v = smooth(v, ed, 6, .5, m); d, _, q, _, nn = T.near(v, .05); so = ((v - q) * nn).sum(1); v = np.where((so < 0)[:, None], q, v)
    c = np.exp(-(v[:, 0] / .030) ** 2) * ss(1.09, 1.12, z) * ss(1.25, 1.20, z) * (v[:, 1] < -.06); v[:, 1] -= .010 * c           # the cloth spans the cleft between the breasts
    s = smooth(v, ed, 8, .5, m * (v[:, 1] < -.03)); d, _, q, _, nn = T.near(s, .05); so = ((s - q) * nn).sum(1); v = np.where((so < 0)[:, None], q, s); f = np.flatnonzero((arm < .95) | True)
    v2, f2, a2 = clip(v, BT, np.where((v[:, 2] > 1.36) | ((arm > .97) & (np.abs(v[:, 0]) > .33)), -1, edge(v, arm)), arm); return v2, f2, a2[:, 0]
def relief(p, arm):
    """height of the cloth's relief at points of the plain shell"""
    h = np.zeros(len(p)); d = edge(p, arm); h += .0011 * ss(.0085, .0075, d) + .0006 * np.exp(-((d - .0092) / .0009) ** 2) * -1      # turned hems with their seam
    for k, sg in (('L', 1), ('R', -1)):
        A = ARM[k]; i = np.flatnonzero((arm > .3) & (p[:, 0] * sg > 0)); x, a, _ = A.local(p[i]); a = a * sg; Le = A.Le; w = ss(.3, .7, arm[i])
        h[i] += w * folds(x, a, .042, [(.030, 95, .085, 10, .012, 7, 2.4), (.045, 130, .105, 40, .012, 7, 2.0), (.070, 150, .12, 80, .010, 6, 1.7), (.03, -60, .10, 10, -.012, 7, 1.8), (.055, -95, .12, -30, -.010, 6, 1.5), (Le * SLV - .045, 60, Le * SLV - .020, -60, .008, 6, 1.7), (Le * SLV - .030, 150, Le * SLV - .022, 80, .006, 5, 1.3)]); h[i] *= ss(.006, .030, x)
    x, z = np.abs(p[:, 0]), p[:, 2]; t = arm < .5; fr = p[:, 1] < -.04
    def ridge(x0, z0, x1, z1, wd, H, sg=0):
        e = np.array([x1 - x0, z1 - z0]); X = p[:, 0] * sg if sg else x; s_ = np.clip(((X - x0) * e[0] + (z - z0) * e[1]) / (e @ e), 0, 1); u = ((X - x0 - s_ * e[0]) * -e[1] + (z - z0 - s_ * e[1]) * e[0]) / math.hypot(*e); g = np.hypot(X - x0 - s_ * e[0], z - z0 - s_ * e[1]); return H * (np.exp(-(g / wd) ** 2) - .55 * np.exp(-((u - 1.7 * wd) / wd) ** 2) * (np.abs(g - np.abs(u)) < 1e-6)) * np.sin(PI * np.clip(s_ * .94 + .03, 0, 1)) ** .7
    for q in ((.128, 1.235, .080, 1.205, .0065, .0022), (.130, 1.215, .092, 1.178, .0060, .0024), (.126, 1.19, .098, 1.150, .0055, .0020), (.118, 1.140, .078, 1.118, .0055, .0018)):
        for sg, k_ in ((1, .85), (-1, 1.)): h += np.where(t & fr, ridge(*q[:4], q[4] * 1.4, q[5] * k_ * .65, sg), 0)
    h += np.where(t & fr, ridge(-.006, 1.205, .004, 1.13, .006, .0016, 1) + ridge(.050, 1.118, .020, 1.108, .0045, .0014, 1) + ridge(.040, 1.121, .075, 1.109, .0045, .0014, -1), 0); bk = t & (p[:, 1] > .0)
    for sg in (1, -1): h += np.where(bk, ridge(.118, 1.21, .040, 1.170, .008, .0020 * (1 if sg > 0 else .8), sg) + ridge(.115, 1.17, .050, 1.125, .008, .0018, sg), 0)
    side = np.abs(np.abs(np.arctan2(p[:, 0], -(p[:, 1] + .02))) - 1.62); h -= np.where(t & (z < 1.20), .0008 * np.exp(-(side * .12 / .0014) ** 2), 0); return h
def build():
    v, f, a = shell(); d = edge(v, a)
    for _ in range(2): v, f, a = split(v, f, a)
    n = vnorm(v, f); arm = a; w = v + n * np.maximum(relief(v, arm), -.0007)[:, None]; d_, _, q, _, m = BODY.near(w, .05); so = ((w - q) * m).sum(1); return np.where((so < .0022)[:, None], q + m * .0022, w), f, arm
def split(v, f, a):
    """one plain subdivision with a little smoothing, borders kept"""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); m = len(f); i = len(v) + inv.ravel().reshape(3, m).T; V = np.vstack([v, v[u].mean(1)]); A = np.r_[a, a[u].mean(1)]; F = np.vstack([np.c_[f[:, 0], i[:, 0], i[:, 2]], np.c_[f[:, 1], i[:, 1], i[:, 0]], np.c_[f[:, 2], i[:, 2], i[:, 1]], i]); cnt = np.bincount(inv.ravel()); bd = np.zeros(len(V), bool); bd[u[cnt == 1].ravel()] = 1; bd[len(v) + np.flatnonzero(cnt == 1)] = 1; ed = edges([list(q) for q in F]) if 0 else np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); return smooth(V, ed, 3, .4, (~bd).astype(float)), F.astype('i4'), A
if __name__ == '__main__':
    v, f, a = build(); m = Mesh(); m.add('Blouse', v, f, GREEN); m.save(P / 'work/blouse.npz'); print('blouse', len(f), v.min(0).round(3), v.max(0).round(3))
