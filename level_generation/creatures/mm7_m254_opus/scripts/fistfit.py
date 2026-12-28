"""Step 2c: the closed fist, solved on the detailed hand: the four fingers are rolled up tight (CURL), the thumb lies across the first two fingers. -> scripts/fist.json (hinge degrees 5x3, swing at the base 5x3), scripts/ease.json (half-open hand of the stand)"""
import json
from motion import *
from nb import Tree, normals, load as part_, tris
s = 'L'; q = f'B_{s}_'; k = isp('Hand.L'); vi = np.flatnonzero(k); F = np.searchsorted(vi, FC[k[FC].all(1)]); V0, W0 = V[vi], W[vi]; H = ix[q + 'Hand']; fw = [np.array([W0[:, ix[f'{q}Finger{f}{i if i else ""}']] for i in range(3)]).T for f in range(5)]
palm_ = (W0[:, H] > .55)[F].all(1); T = F[palm_]; tr = Tree(V0, T); N0 = tr.N
def hand(h, b): R = BR[None].copy(); fingers(R, s, np.array(h, float), np.array(b, float)); p = fk(R, Bp[:1]); A = R[0] @ BR.transpose(0, 2, 1); t = p[0] - np.einsum('jab,jb->ja', A, Bp); return np.einsum('vj,jab,vb->va', W0, A, V0) + W0 @ t
def depth(x, t):                                           # signed distance to a surface, + outside
    c, i, d = t.near(x, 1.); return np.where(((x - c) * t.N[i]).sum(1) >= 0, d, -d)
hinge, base = np.zeros((5, 3)), np.zeros((5, 3)); pad_ = [np.flatnonzero(fw[f][:, 1:].sum(1) > .6) for f in range(5)]; rng = np.random.default_rng(2)
CURL = (69, 89, 42)                                        # a tight fist: the finger tips sink a little into the palm, where nobody sees them
for f in (1, 2, 3, 4): hinge[f] = CURL; print('finger', f, hinge[f], round(float(depth(hand(hinge, base)[pad_[f]], tr).min()), 4))
x0 = hand(hinge, base); fk_ = (sum(fw[f].sum(1) for f in (1, 2, 3, 4)) > .4)[F].any(1); body = Tree(x0, np.vstack([F[palm_], F[fk_]])); ftop = Tree(x0, F[(sum(fw[f][:, 1:].sum(1) for f in (1, 2)) > .6)[F].all(1)]); th = np.flatnonzero(fw[0][:, 1:].sum(1) > .6); tipv = np.flatnonzero(fw[0][:, 2] > .8); y = Bp[ix[q + 'Finger21']]; best = (9e9,); cur = np.array([-.8, -.45, -.65, 45, 50.]); step = np.array([.5, .5, .4, 25, 25])
mid = x0[(fw[2][:, 1] > .5) | (fw[1][:, 1] > .7)].mean(0)
def cost(z):
    h, b = hinge.copy(), base.copy(); b[0] = z[:3]; h[0] = (0, z[3], z[4]); x = hand(h, b); d = depth(x[th], body); t = depth(x[tipv], ftop); return np.maximum(-.0045 - d, 0).max() * 40 + np.maximum(-.0015 - d, 0).mean() * 120 + abs(np.percentile(t, 25) + .0010) * 30 + np.percentile(np.abs(d), 60) * 30 + np.linalg.norm(x[tipv].mean(0) - mid) * 7 + .06 * (z[:3] ** 2).sum() + .3 * max(0, -z[3] / 60) + .3 * max(0, z[3] / 60 - 1.1) + .3 * max(0, z[4] / 60 - 1.3) + .3 * max(0, -z[4] / 60), d.min()
bc = cost(cur)
for r in range(9):
    for _ in range(260):
        z = cur + rng.normal(size=5) * step; c = cost(z)
        if c[0] < bc[0]: cur, bc = z, c
    step *= .62
print('thumb', cur.round(2), bc); hinge[0] = (0, cur[3], cur[4]); base[0] = cur[:3]
(P / 'scripts/fist.json').write_text(json.dumps(dict(hinge=hinge.round(2).tolist(), base=base.round(3).tolist())))
