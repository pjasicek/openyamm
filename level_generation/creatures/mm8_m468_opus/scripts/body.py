"""Step 1: the vampire's bare body in numpy from work/base.npz (dump_body.py): build, segment lengths measured on the native frames (1 px = 8.735 mm),
A-pose, loosely curled long fingers that run into claws, and his head (headfit.py). Writes work/body.npz ('Body' cage quads, eyes, teeth, tongue) and work/body_rig.npz."""
from geo import *
from scipy.interpolate import PchipInterpolator as PC
import headfit
SKIN = (.62, .66, .72)
T = json.loads((P / 'scripts/tune.json').read_text())
d = np.load(P / 'work/base.npz'); tn = [str(x) for x in d['tn']]; co = d['co'].astype(float).copy()
def target(name, w):
    for q in ([name] if name in tn else ['l-' + name, 'r-' + name]): co[:] += d['T'][tn.index(q)].astype(float) * w
for k, w in T['targets'].items(): target(k, w)
raw = d['co'].astype(float) + d['T'][tn.index('mouth-open')].astype(float) * headfit.OPEN      # the head is warped from this open-mouthed one
bn = [str(x) for x in d['bn']]; ix = {n: i for i, n in enumerate(bn)}; par = d['parent']
W = d['W'].astype(float); W /= np.maximum(W.sum(1), 1e-9)[:, None]; H, Tl = d['head'].astype(float).copy(), d['tail'].astype(float).copy()
def under(b):
    o, q = [], [ix[b]]
    while q: i = q.pop(); o.append(i); q += [k for k in range(len(bn)) if par[k] == i]
    return o
body = np.zeros(len(co), bool); body[d['g_body']] = 1
# ---- heights of trunk and legs by a smooth map; arms ride with the shoulder, the head with the neck
ZM, XM, YM = (PC(*np.array(T[k]).T) for k in ('zmap', 'xmap', 'ymap'))
ua, uh = under('shoulder01.L') + under('shoulder01.R'), under('neck02'); aw, hw = W[:, ua].sum(1), W[:, uh].sum(1); shz = H[ix['upperarm01.L']][2]; so = np.array(T['shoulder'])
def lat(p, a, h):
    z = p[:, 2]; f = 1 - np.clip(a + h, 0, 1); q = p.copy(); sx = np.where(p[:, 0] >= 0, 1, -1)
    q[:, 0] = p[:, 0] * (1 + (XM(z) - 1) * f) + sx * so[0] * a; q[:, 1] = -.02 + (p[:, 1] + .02) * (1 + (YM(z) - 1) * f) + so[1] * a
    q[:, 2] = z + (ZM(z) - z) * f + (ZM(shz) - shz + so[2]) * a + (ZM(1.6) - 1.6) * h; return q
av, hv = np.zeros(len(bn)), np.zeros(len(bn)); av[ua] = 1; hv[uh] = 1; co, H, Tl = lat(co, aw, hw), lat(H, av, hv), lat(Tl, av, hv)
# ---- pose by rigid turns down the chains
R = np.tile(np.eye(3), (len(bn), 1, 1)); t = np.zeros((len(bn), 3)); X = lambda b, p: R[ix[b]] @ p + t[ix[b]]; HD = lambda b: X(b, H[ix[b]]); TD = lambda b: X(b, Tl[ix[b]])
def rot(axis, deg):
    a = un(axis); r = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(r) * K + (1 - math.cos(r)) * K @ K
def between(a, b):
    a, b = un(a), un(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-9 else rot(x, math.degrees(math.atan2(s, a @ b)))
def turn(b, Q):
    p = HD(b)
    for i in under(b): R[i] = Q @ R[i]; t[i] = Q @ (t[i] - p) + p
def aim(b, c, dirn): turn(b, between(HD(c) - HD(b), dirn))
r_ = math.radians
for s, k in (('.L', 1), ('.R', -1)):
    u, l, g = r_(T['upper']), r_(T['lower']), r_(T['leg'])
    aim('upperarm01' + s, 'lowerarm01' + s, (k * math.sin(u), .02, -math.cos(u))); aim('lowerarm01' + s, 'wrist' + s, (k * math.sin(l), -.16, -math.cos(l)))
    aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(g), -.05, -math.cos(g))); aim('lowerleg01' + s, 'foot' + s, (k * math.sin(g * .5), .07, -math.cos(g * .5)))
    toe, ft = HD('toe3-1' + s), HD('foot' + s); turn('foot' + s, between((toe - ft) * [1, 1, 0], (k * math.sin(r_(T['toeout'])), -math.cos(r_(T['toeout'])), 0)))
    knuck = lambda: {f: HD(f'finger{f}-1' + s) for f in range(2, 6)}; w = HD('wrist' + s); turn('wrist' + s, between(np.mean(list(knuck().values()), 0) - w, w - HD('lowerarm01' + s)))
    K = knuck(); al = un(np.mean(list(K.values()), 0) - w); ax = K[2] - K[5]; ax = un(ax - al * (ax @ al)); pn = np.cross(al, ax); pn *= np.sign(pn @ (TD('finger1-3' + s) - w)) or 1
    for f, A in T['relax'].items():
        b = f'finger{f}-1' + s; q = TD(f'finger{f}-3' + s) - HD(b); q = q - pn * (q @ pn); ang = math.degrees(math.acos(np.clip(un(q) @ al, -1, 1)))
        if ang > .1: turn(b, rot(np.cross(q, al), ang * T['splay']))
        for j, a in enumerate(A): b = f'finger{f}-{j + 1}' + s; e = un(TD(b) - HD(b)); turn(b, rot(np.cross(e, pn), a))
v = np.zeros_like(co)
for i in np.flatnonzero(W.any(0)): v += W[:, i, None] * (co @ R[i].T + t[i])
J, JT = np.array([HD(b) for b in bn]), np.array([TD(b) for b in bn])
# ---- soles on the floor
dz = [0, 0, -np.percentile(v[body, 2], .05)]; v, J, JT = v + dz, J + dz, JT + dz; v[body, 2] = np.maximum(v[body, 2], 0)
# ---- fingers and toes run out into claws: the last phalanx is drawn out and tapers to a point that bends to the palm
for s in ('.L', '.R'):
    for f in range(1, 6):
        for kind, last in (('finger', 3), ('toe', 2 if f == 1 else 3)):
            b = f'{kind}{f}-{last}' + s; i = ix[b]; m = W[:, i] > .5; a, u = J[i], un(JT[i] - J[i]); x = (v[m] - a) @ u; L = x.max(); add = T['claw'].get(f'finger{f}', 0) if kind == 'finger' else T['claw']['toe']
            up = ix[f'{kind}{f}-1' + s]; w0 = un(J[i] - J[up]); side = un(np.cross(w0, u)) if np.linalg.norm(np.cross(w0, u)) > .02 else np.array([0, 0, 0.]); bend = np.cross(side, u)      # towards the palm
            k = np.clip((x / L - .35) / .65, 0, 1); ax_ = a + np.outer(x, u); rad = v[m] - ax_; tip = 1 - (.86 if kind == 'finger' else .45) * k ** 1.5
            v[m] = ax_ + rad * tip[:, None] + np.outer(add * k ** 1.3, u) + np.outer(add * .30 * k ** 2.2, bend); JT[i] = a + u * (L + add)
# ---- thickness of arms and legs along the bones
def limbs(v):
    q = v.copy()
    for s, k in (('.L', 1), ('.R', -1)):
        for a, b, c, key in (('upperarm01', 'lowerarm01', 'wrist', 'arm'), ('upperleg01', 'lowerleg01', 'foot', 'legw')):
            p0, p1, p2 = (J[ix[x + s]] for x in (a, b, c)); m = (np.sign(v[:, 0]) == k) * W[:, under(a + s)].sum(1) * (1 - W[:, under(c + s)].sum(1)); L1, L2 = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1); u1, u2 = un(p1 - p0), un(p2 - p1)
            t1, t2 = (v - p0) @ u1, (v - p1) @ u2; lo = ss(L1 - .04, L1 + .04, t1); ctr = (p0 + np.outer(np.clip(t1, 0, L1), u1)) * (1 - lo)[:, None] + (p1 + np.outer(np.clip(t2, 0, L2), u2)) * lo[:, None]; tt = np.where(lo > .5, 1 + t2 / L2, t1 / L1)
            q += (v - ctr) * ((PC(*np.array(T[key]).T)(np.clip(tt, 0, 2)) - 1) * m)[:, None]
    return q
v = limbs(v); v, J, JT, info = headfit.fit(v, J, JT, W, ix, under, body, d, raw)
F = [list(dict.fromkeys(q)) for q in d['faces'] if body[q].all()]; bv, bF, bW, src = compact(v, F, W, np.arange(len(v))); bv[:, 2] = np.maximum(bv[:, 2], 0)
m = Mesh(); m.add('Body', bv, bF, SKIN)
for g, name, c in (('helper-l-eye', 'Eye.L', (.75, .10, .06)), ('helper-r-eye', 'Eye.R', (.75, .10, .06)), ('helper-upper-teeth', 'TeethU', (.9, .87, .75)), ('helper-lower-teeth', 'TeethL', (.9, .87, .75)), ('helper-tongue', 'Tongue', (.45, .16, .15))):
    e = np.zeros(len(co), bool); e[d['g_' + g]] = 1; m.add(name, *compact(v, [list(dict.fromkeys(q)) for q in d['faces'] if e[q].all()]), c)
m.save(P / 'work/body.npz'); np.savez(P / 'work/body_rig.npz', W=bW, bn=np.array(bn), J=J, JT=JT, src=src); print('crown', bv[:, 2].max().round(4), info)
for b in ('head', 'jaw', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-1.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'spine01'): print(b, J[ix[b]].round(3), end='; ')
