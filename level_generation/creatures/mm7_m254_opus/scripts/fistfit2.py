"""After panel 1, P4: the fist on the frozen hand. Fingers close until their pads touch the palm (no deeper than 1 mm), the thumb lies outside across the middle bones of the first two fingers. -> scripts/fist.json"""
import json, sys
from motion import *
from nb import Tree
from scipy.optimize import minimize
s = 'L'; q = f'B_{s}_'; k = isp('Hand.L'); vi = np.flatnonzero(k); F = np.searchsorted(vi, FC[k[FC].all(1)]); V0, W0 = V[vi], W[vi]; H = ix[q + 'Hand']; ID = lambda f, i: ix[f'{q}Finger{f}{i if i else ""}']; fw = np.array([[W0[:, ID(f, i)] for i in range(3)] for f in range(5)])
B = lambda x: Bp[ix[q + x]]; w_ = unit(B('Finger2') - B('Hand')); nn = np.cross(B('Finger1') - B('Finger4'), w_); nn = unit(nn - w_ * (nn @ w_)); PALM_ = -nn      # out of the palm
def hand(h, b): R = BR[None].copy(); fingers(R, s, np.array(h, float)[None], np.array(b, float)); p = fk(R, Bp[:1]); A = R[0] @ BR.transpose(0, 2, 1); t = p[0] - np.einsum('jab,jb->ja', A, Bp); return np.einsum('vj,jab,vb->va', W0, A, V0) + W0 @ t, p[0], R[0]
BC = np.array([[a, b, 3 - a - b] for a in range(4) for b in range(4 - a)]) / 3
dense = lambda x, T: np.einsum('kc,fcd->fkd', BC, x[T]).reshape(-1, 3)
def sd(x, t): c, i, d = t.near(x, 1.); return np.where(((x - c) * t.N[i]).sum(1) >= 0, d, -d)
own = fw.sum(1).argmax(0); own[fw.sum((0, 1)) < .5] = 9; seg = lambda f, i, m=.5: (fw[f, i:].sum(0) > m)[F].all(1); fn = unit(np.cross(V0[F[:, 1]] - V0[F[:, 0]], V0[F[:, 2]] - V0[F[:, 0]])); palmF = F[(np.isin(own[F], (9, 0)).all(1)) & (fn @ PALM_ > .15) & ~seg(0, 1, .3) & (fw[1:].sum((0, 1))[F].max(1) < .12)]; print('palm faces', len(palmF))
print('palm looks', PALM_.round(2)); hinge, base = np.zeros((5, 3)), np.zeros((5, 3))
from posed import np as _n
import importlib; H1, H3 = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '80,80,82,84').split(',')], float(sys.argv[3]) if len(sys.argv) > 3 else 56.
# fingers: first joint 74, last 48; the middle one closes until the pad touches
for f in (1, 2, 3, 4):
    lo, hi = 50., 116.; T = F[seg(f, 2, .6)]
    for _ in range(14):
        m = (lo + hi) / 2; hinge[f] = (H1[f - 1], m, H3); x, *_ = hand(hinge, base); y = dense(x, T); e = (y - x[palmF].mean((0, 1))); d = sd(y, Tree(x, palmF)); d = np.where(np.abs(d) < .03, d, .03).min(); lo, hi = (m, hi) if d > -.0015 else (lo, m)
    hinge[f, 1] = lo; print('finger', f, hinge[f].round(), 'pad to palm mm', round(d * 1000, 1))
x0, p0, R0_ = hand(hinge, base); oth = F[(own[F] != 0).all(1)]; body = Tree(x0, oth); top = Tree(x0, F[seg(1, 1) | seg(2, 1)]); TF = F[seg(0, 1, .5)]; TT = F[seg(0, 2, .6)]
mid = lambda f: x0[(fw[f, 1] > .6)].mean(0); a1, a2 = mid(1), mid(2); th_dir = unit(a2 - a1); print('index to middle mm', np.round((a2 - a1) * 1000)); fd = dense(x0, F[seg(1, 0) | seg(2, 0)])
def cost(z, tell=False):
    h, b = hinge.copy(), base.copy(); b[0] = z[:3]; h[0] = z[3:6]; x, p, R = hand(h, b); y, yt = dense(x, TF), dense(x, TT); d, dt = sd(y, body), sd(yt, top); t = Tree(x, F[(own[F] == 0).all(1)]); r = sd(fd, t); r = np.r_[r[np.abs(r) < .02], .02]
    tip, ip, mp = yt.mean(0), p[ID(0, 2)], p[ID(0, 1)]; want = a2 + PALM_ * .013 - w_ * .010; wip = a1 + PALM_ * .014 - w_ * .014 - th_dir * .008; dirc = unit(p[ID(0, 2)] - tip) @ -th_dir
    pen = np.maximum(-.0006 - d, 0); rp = np.maximum(-.0006 - r, 0); near = np.sort(dt)[:max(4, len(dt) // 6)]
    c = 900 * pen.mean() + 8 * pen.max() + 900 * rp.mean() + 8 * rp.max() + 25 * np.abs(near).mean() + 9 * np.linalg.norm(tip - want) + 3 * np.linalg.norm(ip - wip) + .25 * (1 - dirc) + .02 * (z[:3] ** 2).sum() + sum(.004 * max(0, l - a) + .004 * max(0, a - u) for a, l, u in zip(z[3:6], (-10, -8, -8), (35, 70, 85)))
    if tell: print('  deepest mm thumb in hand %.1f, fingers in thumb %.1f; pad gap %.1f; tip off %.0f' % (d.min() * 1000, r.min() * 1000, near.mean() * 1000, 1000 * np.linalg.norm(tip - want)))
    return c
rng = np.random.default_rng(4); best = None
for r in range(16):
    cur = np.r_[rng.normal(size=3) * .5 + [-.4, -.5, 0], rng.uniform(0, 45, 3)]; bc = cost(cur); st = np.array([.5, .5, .5, 14, 22, 22.])
    for lv in range(9):
        for _ in range(70):
            z = cur + rng.normal(size=6) * st * (rng.random(6) < .6); c = cost(z)
            if c < bc: cur, bc = z, c
        st *= .62
    print(r, cur.round(2), round(bc, 4), end=''); cost(cur, True); best = (bc, cur) if best is None or bc < best[0] else best
z = best[1]; hinge[0] = z[3:6]; base[0] = z[:3]; out = sys.argv[1] if len(sys.argv) > 1 else P / 'scripts/fist.json'
Path(out).write_text(json.dumps(dict(hinge=hinge.round(2).tolist(), base=base.round(3).tolist()))); print(best)
