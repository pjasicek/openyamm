"""What every garment step shares: the finely divided body, its joints, the arm tubes and the skin colour."""
from scipy.spatial import cKDTree
from limb import *
PI = math.pi; SKN = (.66, .42, .30)
_r = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in _r['bn']]; J = {n: j for n, j in zip(bn, _r['J'])}; JT = {n: j for n, j in zip(bn, _r['JT'])}
_B = Mesh.load(P / 'work/body.npz').p['Body']; _W = _r['W']; _sel = lambda *k: _W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1)
bv, bf, ba = cc(_B[0], np.asarray(_B[1]), 1, np.c_[_sel('shoulder01', 'upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'), _sel('head', 'neck'), _sel('upperleg', 'lowerleg', 'foot', 'toe')]); bf = np.asarray(bf); BT = tri(bf)
BUST = (.070, -.098, .058, .058, .061, .125, .060)              # half distance, middle, inner and outer width, depth, height above and below
def _round_bust(v):
    """the bust as one full round curve: this body is always dressed"""
    v = smooth(v, edges(bf), 200, .5, ss(.034, .018, np.hypot(np.abs(v[:, 0]) - .100, v[:, 2] - 1.143)) * (v[:, 1] < -.06) * (ba[:, 0] < .4)); x, z = np.abs(v[:, 0]), v[:, 2]; cz = 1.154; u = ((x - BUST[0]) / np.where(x < BUST[0], BUST[2], BUST[3])) ** 2 + ((z - cz) / np.where(z > cz, BUST[5], BUST[6])) ** 2; fr = (v[:, 1] < -.03) & (ba[:, 0] < .5) & (u < 1); e_ = BUST[1] + .040 * ss(1.18, 1.27, z) - BUST[4] * np.clip(1 - u, 0, 1) ** np.where(z > cz, .62 + .20 * ss(cz, cz + .06, z), .62); k = .012; a, b = v[:, 1], e_; h = np.clip(.5 + .5 * (a - b) / k, 0, 1); y = a * (1 - h) + b * h - k * h * (1 - h); v[:, 1] = np.where(fr, v[:, 1] + (y - v[:, 1]) * ss(.130, .108, x), v[:, 1]); tip = np.exp(-(((x - .094) / .034) ** 2 + ((z - 1.142) / .030) ** 2) ** 2) * fr * ss(.120, .100, x) * ss(.124, .108, x); v[:, 1] = v[:, 1] * (1 - tip) + e_ * tip      # one egg-shaped curve each, fuller below, blended into the chest
    e = edges(bf); return smooth(v, e, 12, .5, np.exp(-((v[:, 2] - 1.155) / .05) ** 4) * (v[:, 1] < -.05) * (ba[:, 0] < .3) * (np.abs(v[:, 0]) > .02))
def _tread(v):
    """toes and ball of the foot rest on the sole of the sandal like the heel"""
    v = v.copy()
    for sg in (1, -1):
        i = np.flatnonzero((ba[:, 2] > .4) & (v[:, 0] * sg > 0) & (v[:, 2] < .10)); Y = np.arange(-.17, .05, .01); lo = np.array([v[i][np.abs(v[i][:, 1] - y) < .011][:, 2].min() if (np.abs(v[i][:, 1] - y) < .011).any() else np.nan for y in Y]); ok = np.isfinite(lo); g = np.interp(v[i][:, 1], Y[ok], np.maximum(lo[ok] - .0125, 0)) * ss(-.045, -.075, v[i][:, 1]); v[i, 2] -= g * ss(.060, .030, v[i][:, 2])
    return v
bv = _tread(_round_bust(bv)); BODY = Tree(bv, BT)
ARM = {}
for k in 'LR':
    s, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); A = Limb([s + (s - e) * .10, s, (s + e) / 2, e, (e + w) / 2, w, w + (w - e) * .15], (0, -1, 0), BODY, rmax=.06); A.L -= np.linalg.norm(s + (s - e) * .10 - s); A.Le = np.linalg.norm(e - s); A.Lw = A.Le + np.linalg.norm(w - e); ARM[k] = A
def wrap_(a): return (np.asarray(a) + PI) % (2 * PI) - PI
def armshare(p):
    """share of the arm at points near the skin"""
    _, i, _, w, _ = BODY.near(p, .1); return (ba[:, 0][BT[i]] * w).sum(1)
def seg_dist(p2, q, closed=True):
    """signed distance to a polygon in the plane, positive inside"""
    a, b = q, np.roll(q, -1, 0); best = np.full(len(p2), 9.)
    for x, y in zip(a, b): d = y - x; t = np.clip(((p2 - x) @ d) / max(d @ d, 1e-12), 0, 1); best = np.minimum(best, np.hypot(*(p2 - x - t[:, None] * d).T))
    return np.where(Poly(q).has(p2), best, -best)
