"""Step 1d: hands, feet and face of the base body (work/body.npz), brought to the size of the sprite and set on our joints; subdivided and sharpened for the detailed mesh. Also the joints of fingers and toes -> work/ends.json, and the finger weights -> work/ends_w.npz."""
from shapes import *
from bones import *
B = np.load(W / 'body.npz'); JB = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; V, F, WG, NM = B['v'].astype(float), B['f'], B['w'].astype(float), B['names'].tolist()
col = lambda *k: WG[:, [i for i, n in enumerate(NM) if n.startswith(k) and not n.endswith('.R')]].sum(1)
KH, KF = 1.40, 1.36; KD = np.array([1.195, 1.15, 1.300]); EYE_Z, NOSE_Y = 1.5450, -.1945; OZ = lambda z: EYE_Z + (z - 1.5215) * KD[2] / 1.115; OY = lambda y: NOSE_Y + (y - NOSE_Y) * KD[1] / 1.115; OX = lambda x: x * KD[0] / 1.115                             # hand, foot, head: size against the base body
def pick(keep):
    q = F[:, 3] >= 0; k = keep[F[:, :3]].all(1) & (~q | keep[F[:, 3]]); f = F[k]; u = np.unique(f[f >= 0]); m = np.full(len(V), -1); m[u] = np.arange(len(u)); return u, np.where(f >= 0, m[np.maximum(f, 0)], -1)
def biggest(u, f):                                         # only the largest connected piece
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    E = edges(f); n, l = cc(sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(u),) * 2), False); k = l == np.bincount(l).argmax(); m = np.full(len(u), -1); m[k] = np.arange(k.sum()); ok = k[f[:, 0]]; f = f[ok]; return u[k], np.where(f >= 0, m[np.maximum(f, 0)], -1)
def close(v, f, m, name, deep):                            # border loop closed by a dome, deep metres along `deep`
    E = defaultdict(int); D_ = {}
    for q in f:
        q = [i for i in q if i >= 0]
        for a, b in zip(q, q[1:] + q[:1]): E[min(a, b), max(a, b)] += 1; D_[min(a, b), max(a, b)] = (a, b)
    nx = {b: a for k, (a, b) in D_.items() if E[k] == 1}; loops = []
    while nx:
        s = next(iter(nx)); l = [s]
        while nx.get(l[-1]) is not None and nx[l[-1]] != s: l.append(nx.pop(l[-1]))
        nx.pop(l[-1], None); loops.append(l)
    l = max(loops, key=len); c = v[l].mean(0); v = np.vstack([v, c + deep]); n = len(v) - 1; f = np.vstack([f, pad([(l[i], l[(i + 1) % len(l)], n) for i in range(len(l))])]); return v, f, np.r_[m, np.full(len(l), name)], len(loops)
def sharpen(v, f, it, k, mask=1.):                         # deepens what is there: the surface minus its own soft copy
    E = edges(f); s = lap(v, E, it, .5); return v + (v - s) * (k * np.reshape(mask, (-1, 1)) if np.ndim(mask) else k)
def make(name, v, f, m, lv2=2, sharp=None):
    dv_, df, dm = subdiv(v, f, m, levels=lv2)
    if sharp: dv_ = sharp(dv_, df)
    lv = dv_[:len(v)]; return dv_, df, dm, lv, f, m
J_ = {}
# hands
w0, a0 = JB['wrist.L'][0], JB['finger3-1.L'][0]; ax = un(a0 - w0); s = (V - w0) @ ax; u, f = biggest(*pick((s > -.030) & (V[:, 0] > .2) & (col('wrist', 'metacarpal', 'finger', 'lowerarm') > .5))); hv = S['wrist'] + (V[u] - w0) * KH; hw = WG[u]; hm = np.full(len(f), 'gold')
q = (hv - S['wrist']) @ ax; t = ss(.022, -.012, q)[:, None]; c = S['wrist'] + q[:, None] * ax; r = hv - c; hv = c + r * (1 - t + t * .0340 / np.maximum(np.linalg.norm(r, axis=1), 1e-6)[:, None])                     # the wrist goes round into the bracer
hv, f, hm, nl = close(hv, f, hm, 'gold', -ax * .03); hw = np.vstack([hw, hw[0] * 0]); print('hand loops', nl, 'length', round(((hv - S['wrist']) @ ax).max(), 3))
D = make('Hand', hv, f, hm, 2, lambda v, f_: sharpen(v, f_, 10, .9)); H = D
for i in range(1, 6): J_[f'F{i - 1}'] = [(S['wrist'] + (JB[f'finger{i}-{j}.L'][0] - w0) * KH).tolist() for j in (1, 2, 3)] + [(S['wrist'] + (JB[f'finger{i}-3.L'][1] - w0) * KH).tolist()]
# feet
a1 = JB['foot.L'][0]; keep = (V[:, 2] < a1[2] + .055) & (V[:, 0] > 0); u2, f2 = biggest(*pick(keep)); fv = V[u2] - a1; K2 = KF; 
# the sole flat on the ground: turned about the ankle until heel and ball stand at one height, pointing where S['toe'] says
def sole(x):
    y = x @ [math.sin(math.radians(FOOTYAW)), -math.cos(math.radians(FOOTYAW)), 0]; b = (y > .55 * y.max()) & (y < .85 * y.max()); return x[y < y.min() * .35, 2].min(), x[b, 2].min()
G_ = np.eye(3)
for _ in range(12):
    q_ = fv @ G_.T; h_, b_ = sole(q_); g_ = math.atan2(b_ - h_, .17); sd = np.array([math.cos(math.radians(FOOTYAW)), math.sin(math.radians(FOOTYAW)), 0]); K_ = np.array([[0, -sd[2], sd[1]], [sd[2], 0, -sd[0]], [-sd[1], sd[0], 0]]); G_ = (np.eye(3) + math.sin(g_) * K_ + (1 - math.cos(g_)) * K_ @ K_) @ G_
print('foot turned', np.degrees(math.acos((np.trace(G_) - 1) / 2)).round(1), 'heel, ball', sole(fv @ G_.T)); fv = S['ankle'] + fv @ G_.T * K2; lo = np.percentile(fv[:, 2], .3); fv[:, 2] = S['ankle'][2] + (fv[:, 2] - S['ankle'][2]) * (S['ankle'][2] / (S['ankle'][2] - lo)); fw = WG[u2]; fm = np.full(len(f2), 'gold')
xh = un(S['knee'] - S['ankle']); q = (fv - S['ankle']) @ xh; t = ss(.004, .036, q)[:, None]; c = S['ankle'] + q[:, None] * xh; r = fv - c; fv = c + r * (1 - t + t * .036 / np.maximum(np.linalg.norm(r, axis=1), 1e-6)[:, None]); fv, f2, fm, nl = close(fv, f2, fm, 'gold', xh * .02); fw = np.vstack([fw, fw[0] * 0]); print('foot loops', nl, 'length', round(np.ptp(fv[:, 1]), 3), 'low', fv[:, 2].min())
FO = make('Foot', fv, f2, fm, 2, lambda v, f_: (lambda x: np.c_[x[:, :2], np.maximum(x[:, 2], 0)])(sharpen(v, f_, 12, .8)))
J_['toe'] = [(S['ankle'] + G_ @ (JB[f'toe{i}-1.L'][0] - a1) * K2).tolist() for i in range(1, 6)]
# head: face and skull without ears, down to the neck
eye = JB['eye.L'][0]; hd = col('head', 'jaw', 'neck', 'special', 'oris', 'levator', 'eye', 'orbic', 'temporalis', 'oculi', 'risorius') + WG[:, [i for i, n in enumerate(NM) if n.endswith('.R') and n[:4] in ('spec', 'oris', 'leva', 'eye.', 'orbi', 'temp', 'ocul', 'riso')]].sum(1)
nose = V[(np.abs(V[:, 0]) < .003) & (V[:, 2] > eye[2] - .06) & (V[:, 2] < eye[2])][:, 1].min(); keep = (V[:, 2] > eye[2] - .175) & (np.abs(V[:, 0]) < .115) & (hd > .3); u3, f3 = biggest(*pick(keep)); X = V[u3]; org = np.array([0, nose, eye[2]]); T_ = np.array([0, NOSE_Y, EYE_Z]); X = T_ + (X - org) * KD
ear = np.zeros(len(V), bool); z = np.load(W / 'base.npz'); ti = [str(n) for n in z['tn']]; ear = np.linalg.norm(z['T'][ti.index('l-ear-trans-up')] + z['T'][ti.index('r-ear-trans-up')], axis=1)[:len(V)] > 1e-4; e3 = ear[u3]; ce = {}
for sx in (1, -1):                                         # the ears lie flat under the head cloth
    k = e3 & (X[:, 0] * sx > 0); X[k, 0] = sx * (OX(.0770) + (np.abs(X[k, 0]) - OX(.0770)) * .08)
sd_ = np.maximum(ss(OX(.057), OX(.067), np.abs(X[:, 0])) * ss(OY(-.128), OY(-.108), X[:, 1]), ss(-.108, -.090, X[:, 1]) * ss(.050, .062, np.abs(X[:, 0]))); E_ = edges(f3); X = lap(X, E_, 60, .5, sd_)[:len(X)]      # calm temples and cheeks where the ears went
low_ = (ss(1.408, 1.384, X[:, 2]) * ss(-.150, -.100, X[:, 1]) + ss(1.392, 1.376, X[:, 2])).clip(0, 1)[:, None]; q_ = X - [0, -.012, 0]; q_[:, 2] = 0; r_ = np.linalg.norm(q_, axis=1)[:, None]; X = X - q_ * (1 - np.minimum(1, .066 / r_)) * low_       # the neck goes straight down into the chest
# lips meet: skin near the slit goes to one line
hm3 = np.full(len(f3), 'gold'); np.savez(W / 'tmp/head_raw.npz', v=X, f=f3); nb_ = len(X); X, f3, hm3, nl = close(X, f3, hm3, 'gold', np.array([0, .02, -.02])); print('head loops', nl)
T3 = Tree(X, f3); zz = np.arange(OZ(1.425), OZ(1.480), .0003); xs = np.linspace(OX(-.030), OX(.030), 25); zc, gp = [], []
for x_ in xs:
    y_ = T3.rays(np.c_[np.full(len(zz), x_ + 1e-4), np.full(len(zz), -.4), zz], (0, 1, 0), 1.)[0] - .4; y2 = gaussian = np.convolve(np.r_[[y_[0]] * 20, y_, [y_[-1]] * 20], np.ones(41) / 41, 'valid'); g_ = np.flatnonzero((zz > OZ(1.440)) & (zz < OZ(1.468)) & (y_ > y2 + .0022)); zc.append(zz[g_].mean() if len(g_) else np.nan); gp.append(np.ptp(zz[g_]) if len(g_) else 0)
print('slit', np.round(np.array(gp) * 1e3, 1).tolist(), np.round(zc, 4).tolist()); ok = np.isfinite(zc)
zc = np.interp(xs, xs[ok], np.array(zc)[ok]); gp = np.array(gp); x_ = X[:, 0]; g_ = np.interp(x_, xs, gp, 0, 0); d_ = X[:, 2] - np.interp(x_, xs, zc); lp = (X[:, 1] < OY(-.150)) & (np.abs(d_) < .016); X[lp, 2] -= (np.sign(d_) * np.minimum(np.abs(d_) * .97, .50 * g_) * np.exp(-(np.maximum(np.abs(d_) - g_ / 2, 0) / .005) ** 2))[lp]
HE = make('Head', X, f3, hm3, 2, lambda v, f_: sharpen(v, f_, 14, .55, ss(OX(.066), OX(.056), np.abs(v[:, 0])) * ss(-.09, -.11, v[:, 1]))); hw3 = np.vstack([WG[u3], WG[0] * 0])
(W / 'ends.json').write_text(json.dumps(J_)); np.savez_compressed(W / 'ends_w.npz', hand=hw, foot=fw, head=hw3, names=np.array(NM))
for n, D, two in (('Hand', H, 1), ('Foot', FO, 1), ('Head', HE, 0)):
    a, b, m, c, d, e = D
    if volume(a, b) < 0: b, d = flip(b), flip(d)
    for s_ in ((1, -1) if two else (1,)):
        x, y = (a, b) if s_ > 0 else mirror(a, b); p, q = (c, d) if s_ > 0 else mirror(c, d); Part(n + (('.L' if s_ > 0 else '.R') if two else ''), x, y, m, p, q, e).save()
    print(n, 'detail', len(tris(b)[0]), 'cage', len(tris(d)[0]))
