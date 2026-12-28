"""After the freeze: on the corpse the collar sinks on to chest and shoulders. collar_rest.py: reads work/before_panel/{rig,clips}.npz, writes work/frozen/ and work/.
The front lobe of the collar gets the joint B_Collar_B (free until now: in every other clip it is one with the chest, so nothing else changes); in the last frames of the fall lobe and flaps drop
to the pose in which they lie closest on the body without going into it."""
import hashlib, shutil, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; B = P / 'work/before_panel'; F = P / 'work/frozen'
r = dict(np.load(B / 'rig.npz')); names = [str(x) for x in r['names']]; j = {n: i for i, n in enumerate(names)}; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
pt = [str(x) for x in r['parts']]; m = np.isin(r['part'], [i for i, n in enumerate(pt) if n in ('Collar', 'Studs')]); v, w = r['v'], r['w']; c2, lo = j['B_Spine2'], j['B_Collar_B']; assert w[:, lo].max() == 0
k = w[:, c2] * ss(1.395, 1.315, v[:, 2]) * ss(-.03, -.09, v[:, 1]) * m; w[:, c2] -= k; w[:, lo] += k; print('lobe points', int((k > .5).sum()), 'most influences', int((w > .004).sum(1).max())); 
# two more joints for the outer corners, one with their flap in every other clip
for t_, o_ in (('L', 1), ('R', -1)):
    fl = names.index(f'B_{t_}_Flap'); names.append(f'B_{t_}_Corner'); k = w[:, fl] * ss(.165, .235, v[:, 0] * o_) * m; w = np.c_[w, k]; w[:, fl] -= k; r['parent'] = np.r_[r['parent'], fl]; r['pos'] = np.vstack([r['pos'], [.200 * o_, -.01, 1.385]]); r['R'] = np.concatenate([r['R'], r['R'][fl][None]]); print('corner points', t_, int((k > .5).sum()))
r['names'] = np.array(names); r['w'] = w; print('joints', len(names), 'most influences', int((w > .004).sum(1).max()))
for d in (P / 'work', F): np.savez(d / 'rig.npz', **r)
from hang import *
import hang
from scipy.optimize import minimize
c = dict(np.load(B / 'clips.npz'))
for n in {q.split('|')[0] for q in c}:
    for t_ in 'LR': i, k = ix[f'B_{t_}_Flap'], ix[f'B_{t_}_Corner']; R_, p_ = c[n + '|R'], c[n + '|p']; A_ = R_[:, i] @ BR[i].T; c[n + '|R'] = np.concatenate([R_, (A_ @ BR[k])[:, None]], 1); c[n + '|p'] = np.concatenate([p_, (p_[:, i] + A_ @ (Bp[k] - Bp[i]))[:, None]], 1)
R, p = c['Dead|R'][:1].copy(), c['Dead|p'][:1].copy(); C = fr(R, ix['B_Spine2'])[0]; o = p[0, ix['B_Spine2']]; A, t = world(R, p, 0)
body = [i for i, n in enumerate(PARTS) if n == 'Trunk' or n.startswith(('ShoulderCap', 'UpperArm', 'Arm'))]; f_ = FC[np.isin(part[FC[:, 0]], body)]; u_, i_ = np.unique(f_, return_inverse=True); BT = Tree(pskin(u_, A, t), i_.reshape(-1, 3))
cf = FC[np.isin(FC, COL).all(1)]; cu, ci = np.unique(cf, return_inverse=True); ci = ci.reshape(-1, 3); bx = pskin(u_, A, t); HJ = {'B_Collar_B': np.array([0, -.105, 1.395]), 'B_L_Flap': np.array([.135, -.02, 1.392]), 'B_R_Flap': np.array([-.135, -.02, 1.392]), 'B_L_Corner': np.array([.200, -.02, 1.375]), 'B_R_Corner': np.array([-.200, -.02, 1.375])}
def pose_(js, x, A, t):
    A, t = A.copy(), t.copy()
    for n, q in zip(js, np.reshape(x, (-1, 6))): Q = rv(q[:3]); h = HJ[n]; s = q[3:] / 10; M = C @ Q; A[ix[n]] = M; t[ix[n]] = (C @ (h + s - Bp[ix['B_Spine2']]) + o) - M @ h
    return A, t
def pts(A, t): y = pskin(cu, A, t); return np.vstack([y, y[ci].mean(1), (y[ci[:, 0]] + y[ci[:, 1]]) / 2, (y[ci[:, 1]] + y[ci[:, 2]]) / 2]), y
rest = np.vstack([V[cu], V[cu][ci].mean(1), (V[cu][ci[:, 0]] + V[cu][ci[:, 1]]) / 2, (V[cu][ci[:, 1]] + V[cu][ci[:, 2]]) / 2]); front = rest[:, 1] < .06; rim = 1 + 5 * ss(.14, .24, np.hypot(rest[:, 0], rest[:, 1] + .02))[front]
JS = ['B_Collar_B', 'B_L_Flap', 'B_R_Flap', 'B_L_Corner', 'B_R_Corner']; BC = np.array([[a, b, 6 - a - b] for a in range(7) for b in range(7 - a)]) / 6; dense = lambda y: np.einsum('kc,fcd->fkd', BC, y[i_.reshape(-1, 3)]).reshape(-1, 3); bm, br_ = dense(bx), dense(V[u_]); bm = bm[(br_[:, 2] > 1.12) & (br_[:, 1] < .06)]; y0 = pts(A, t)[1]; e0 = np.linalg.norm(y0[ci] - y0[ci[:, [1, 2, 0]]], axis=2)
def cost(x, tell=False):
    a, b = pose_(JS, x, A, t); y, y_ = pts(a, b); q, i, d = BT.near(y, 1.); s = ((y - q) * BT.N[i]).sum(1); d = np.where((s < -.6 * d) & (d < .06), -d, d)[front]
    fl = np.maximum(.002 - y[:, 2], 0); e = np.linalg.norm(y_[ci] - y_[ci[:, [1, 2, 0]]], axis=2); up_ = hang.signed(Tree(pskin(CU, a, b), OT), bm, .6); up_ = up_[(np.abs(up_) < .05) & ok_]; pk = np.maximum(up_ + .013, 0).sum() / 200; st = np.maximum(np.abs(e / e0 - 1) - .22, 0).mean()
    if tell: print('through the leather: %d points, worst %.0f mm |' % ((up_ > 0).sum(), up_.max() * 1000), end=' '); print('gap mm mean %.0f p90 %.0f | in the body worst %.0f mm, points under -3 mm %d | floor %.0f | stretch max %.2f' % (d.mean() * 1000, np.percentile(d, 90) * 1000, d.min() * 1000, (d < -.003).sum(), y[:, 2].min() * 1000, np.abs(e / e0 - 1).max()))
    return (np.maximum(d - .010, 0) * rim).mean() + 14 * np.maximum(.005 - d, 0).mean() + 12 * fl.mean() + pk + 1. * st + 5e-5 * float(np.square(x).sum())
ok_ = np.ones(len(bm), bool); q_ = hang.signed(Tree(pskin(CU, A, t), OT), bm, .6); ok_ = ~(np.nan_to_num(q_, nan=-1) > -.002) & np.isfinite(q_); print('body points under the collar', ok_.sum())
def table(x):
    y = pts(*pose_(JS, x, A, t))[0][front]; d = BT.near(y, 1.)[2] * 1000; an = np.degrees(np.arctan2(rest[front][:, 0], -rest[front][:, 1])); o_ = np.hypot(*rest[front][:, :2].T); print('gap mm at the outer rim by angle', {a: int(d[(np.abs(an - a) < 15) & (o_ > np.percentile(o_[np.abs(an - a) < 15], 60))].mean()) for a in range(-90, 91, 30)})
x = np.zeros(30); cost(x, True); table(x)
if len(sys.argv) > 1 and sys.argv[1] == 'keep': x = np.load(P / 'work/collar_rest.npy')
else:
    best = None; bd = ([(-1.2, 1.2)] * 3 + [(-.4, .4)] * 3) * 5
    for a0, a1, a2 in ((0, 0, 0), (.2, 0, .3), (.2, .2, 0)):
        x = np.zeros(30); x[0] = -.1; x[6:9] = a0, a1, a2; x[12:15] = a0, -a1, -a2; x[18:21] = a0, a1 + .3, a2; x[24:27] = a0, -a1 - .3, -a2
        for rnd in range(3): q = minimize(cost, x, method='Powell', bounds=bd, options=dict(maxiter=4, xtol=1e-3, ftol=1e-5)); x = q.x
        print(round(q.fun, 5), end=' '); cost(x, True); best = q if best is None or q.fun < best.fun else best
    x = best.x; cost(x, True); table(x)
    np.save(P / 'work/collar_rest.npy', x)
print(np.round(np.degrees(x.reshape(-1, 6)[:, :3])), np.round(x.reshape(-1, 6)[:, 3:] * 100, 0), 'mm')
D = c['Death|p'][:, ix['B_Spine2'], 2]; hit = int(np.argmax(D < D[-1] + .03)); n = len(D); fr_ = np.arange(n); s = (fr_ - hit + 1) / 10.; g_ = np.clip(s, 0, 1) ** 2 * (3 - 2 * np.clip(s, 0, 1)); g_ = g_ - .10 * np.sin(np.clip((s - 1) / .6, 0, 1) * np.pi); print('sinks over frames', hit - 1, hit + 9, 'of', n)
def apply(name, g_):
    R, p = c[name + '|R'].copy(), c[name + '|p'].copy(); CC = fr(R, ix['B_Spine2'])
    for n_, q in zip(JS, x.reshape(-1, 6)):
        i = ix[n_]; h = HJ[n_]; A0 = np.einsum('nij,nkj->nik', R[:, i], np.repeat(BR[i][None], len(R), 0)); Q0 = np.einsum('nji,njk->nik', CC, A0); v0 = Ro.from_matrix(Q0).as_rotvec(); h0 = np.einsum('nji,nj->ni', CC, np.einsum('nij,j->ni', A0, h - Bp[i]) + p[:, i] - p[:, ix['B_Spine2']]) + Bp[ix['B_Spine2']]
        v1 = v0 + g_[:, None] * (q[:3] - v0); h1 = h0 + g_[:, None] * (h + q[3:] / 10 - h0); M = CC @ rv(v1); w_ = g_ != 0; R[w_, i] = (M @ BR[i])[w_]; p[w_, i] = (np.einsum('nij,nj->ni', CC, h1 - Bp[ix['B_Spine2']]) + p[:, ix['B_Spine2']] + np.einsum('nij,j->ni', M, Bp[i] - h))[w_]
    c[name + '|R'], c[name + '|p'] = R, p
apply('Death', g_); apply('Dead', np.ones(len(c['Dead|R'])))
for d in (P / 'work', F): np.savez(d / 'clips.npz', **c)
(F / 'sums.txt').write_text(''.join(f'{hashlib.sha256((F / n).read_bytes()).hexdigest()}  {n}\n' for n in ('rig.npz', 'clips.npz')))
