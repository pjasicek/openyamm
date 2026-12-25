"""Step 1: the man under the gear in numpy from work/base.npz (dump_body.py): build, height 1.70 m, A-pose, loosely curled hands, and the accepted face
(headfit.py targets) warped onto MakeHuman's topology. Writes work/body.npz ('Body' quads of the cage, 'Eye.L/R') and work/body_rig.npz (weights, joints)."""
from geo import *
from scipy.interpolate import PchipInterpolator as PC, RBFInterpolator
SKIN = (.42, .26, .17); T = json.loads((P / 'scripts/tune.json').read_text())['body']
d = np.load(P / 'work/base.npz'); tn = [str(x) for x in d['tn']]; co = d['co'].astype(float).copy()
for k, w in T['targets'].items():
    ks = [k] if k in tn else ['l-' + k, 'r-' + k]
    for q in ks: co += d['T'][tn.index(q)].astype(float) * w
bn = [str(x) for x in d['bn']]; ix = {n: i for i, n in enumerate(bn)}; par = d['parent']; W = d['W'].astype(float); W /= np.maximum(W.sum(1), 1e-9)[:, None]; H, Tl = d['head'].astype(float).copy(), d['tail'].astype(float).copy()
kids = lambda b: [i for i in range(len(bn)) if par[i] == b]
def under(b):
    o, q = [], [ix[b]]
    while q: i = q.pop(); o.append(i); q += kids(i)
    return o
body = np.zeros(len(co), bool); body[d['g_body']] = 1; z0, z1 = co[body, 2].min(), co[body, 2].max(); S = 1.70 / (z1 - z0); sz = lambda p: (p - [0, 0, z0]) * S; co, H, Tl = sz(co), sz(H), sz(Tl)
# lengths: heights moved by a smooth map; arms ride with the shoulder, the head with the neck
ZM = PC(*np.array(T['zmap']).T); na = under('shoulder01.L') + under('shoulder01.R'); nh = under('neck02'); arm, hd = W[:, na].sum(1), W[:, nh].sum(1); shz = H[ix['upperarm01.L']][2]; XM = PC(*np.array(T['xmap']).T); YM = PC(*np.array(T['ymap']).T)
def lat(p, a, h):
    z = p[:, 2]; f = 1 - np.clip(a + h, 0, 1); q = p.copy(); q[:, 2] = z + (ZM(z) - z) * f + (ZM(shz) - shz) * a + (ZM(1.45) - 1.45) * h; sx = np.where(p[:, 0] >= 0, 1, -1); q[:, 0] = p[:, 0] * (1 + (XM(z) - 1) * f) + sx * T['shoulder_out'] * a; yc = -.02; q[:, 1] = yc + (p[:, 1] - yc) * (1 + (YM(z) - 1) * f); return q
hv = np.zeros(len(bn)); hv[nh] = 1; av = np.zeros(len(bn)); av[na] = 1; co, H, Tl = lat(co, arm, hd), lat(H, av, hv), lat(Tl, av, hv)
R = np.tile(np.eye(3), (len(bn), 1, 1)); t = np.zeros((len(bn), 3)); X = lambda b, p: R[ix[b]] @ p + t[ix[b]]
def rot(axis, deg): a = np.asarray(axis, float) / np.linalg.norm(axis); r = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(r) * K + (1 - math.cos(r)) * K @ K
def turn(b, Q):
    p = X(b, H[ix[b]])
    for i in under(b): R[i] = Q @ R[i]; t[i] = Q @ (t[i] - p) + p
def between(a, b): a, b = un(a), un(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-9 else rot(x, math.degrees(math.atan2(s, a @ b)))
def aim(b, c, dirn): turn(b, between(X(c, H[ix[c]]) - X(b, H[ix[b]]), dirn))
for s, k in (('.L', 1), ('.R', -1)):
    r = math.radians; u, l, g_ = T['upper'], T['lower'], T['leg']; turn('clavicle' + s, rot((0, 1, 0), k * T['clav']))
    aim('upperarm01' + s, 'lowerarm01' + s, (k * math.sin(r(u)), .03, -math.cos(r(u)))); aim('lowerarm01' + s, 'wrist' + s, (k * math.sin(r(l)), -.12, -math.cos(r(l))))
    aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(r(g_)), -.03, -math.cos(r(g_)))); aim('lowerleg01' + s, 'foot' + s, (k * math.sin(r(g_ * .8)), .07, -math.cos(r(g_ * .8)))); turn('foot' + s, between(X('toe3-1' + s, H[ix['toe3-1' + s]]) * [1, 1, 0] - X('foot' + s, H[ix['foot' + s]]) * [1, 1, 0], (k * math.sin(r(T['toeout'])), -math.cos(r(T['toeout'])), 0)))
    Kn = {f: X(f'finger{f}-1' + s, H[ix[f'finger{f}-1' + s]]) for f in range(2, 6)}; w = X('wrist' + s, H[ix['wrist' + s]]); al = un(np.mean(list(Kn.values()), 0) - w); turn('wrist' + s, between(al, X('wrist' + s, H[ix['wrist' + s]]) - X('lowerarm01' + s, H[ix['lowerarm01' + s]])))
    Kn = {f: X(f'finger{f}-1' + s, H[ix[f'finger{f}-1' + s]]) for f in range(2, 6)}; al = un(np.mean(list(Kn.values()), 0) - w); ax = Kn[2] - Kn[5]; ax = un(ax - al * (ax @ al)); pn = np.cross(al, ax); th = X('finger1-3' + s, Tl[ix['finger1-3' + s]]); pn = pn * (np.sign(pn @ (th - w)) or 1)
    for f, A in T['relax'].items():
        f = int(f); b = f'finger{f}-1' + s; q = X(f'finger{f}-3' + s, Tl[ix[f'finger{f}-3' + s]]) - X(b, H[ix[b]]); q = q - pn * (q @ pn); full = between(q, al); ang = math.degrees(math.acos(np.clip((np.trace(full) - 1) / 2, -1, 1)))
        if ang > .1: turn(b, rot(np.cross(q, al), ang * T['splay']))
        for j, a in enumerate(A): b = f'finger{f}-{j + 1}' + s; e = un(X(b, Tl[ix[b]]) - X(b, H[ix[b]])); turn(b, rot(np.cross(e, pn), a))
v = np.zeros_like(co)
for i in np.nonzero(W.any(0))[0]: v += W[:, i, None] * (co @ R[i].T + t[i])
J = np.array([X(b, H[ix[b]]) for b in bn]); JT = np.array([X(b, Tl[ix[b]]) for b in bn])
# both soles flat on the floor
for s, k in (('.L', 1), ('.R', -1)):
    m = body & (np.sign(v[:, 0]) == k) & (W[:, under('foot' + s)].sum(1) > .5); lo = v[m]; a = np.c_[lo[:, :2], np.ones(len(lo))]; low = lo[:, 2] < lo[:, 2].min() + .02
dz = [0, 0, -np.percentile(v[body, 2], .05)]; v, J, JT = v + dz, J + dz, JT + dz; v[body, 2] = np.maximum(v[body, 2], 0)
def limbs(v):
    """thickness of arms and legs along their bones, and of the trunk by height; the joints stay"""
    q = v.copy(); z = v[:, 2]; aw = W[:, na].sum(1); lw = W[:, [i for s in ('.L', '.R') for i in under('upperleg01' + s)]].sum(1); tw = np.clip(1 - aw - W[:, nh].sum(1), 0, 1) * (1 - lw); I = lambda n: PC(*np.array(T[n]).T)(np.clip(z, 0, 1.7)); yc = -.02; q[:, 0] *= 1 + (I('tx') - 1) * tw; q[:, 1] = yc + (q[:, 1] - yc) * (1 + (I('ty') - 1) * tw)
    for s, k in (('.L', 1), ('.R', -1)):
        for a, b, c, key, un_ in (('upperarm01', 'lowerarm01', 'wrist', 'arm', 'wrist'), ('upperleg01', 'lowerleg01', 'foot', 'legw', 'foot')):
            p0, p1, p2 = (J[ix[x + s]] for x in (a, b, c)); m = (np.sign(v[:, 0]) == k) * W[:, under(a + s)].sum(1) * (1 - W[:, under(un_ + s)].sum(1)); L1, L2 = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1); u1, u2 = un(p1 - p0), un(p2 - p1); t1, t2 = (v - p0) @ u1, (v - p1) @ u2; lo_ = ss(L1 - .04, L1 + .04, t1); c_ = (p0 + np.outer(np.clip(t1, 0, L1), u1)) * (1 - lo_)[:, None] + (p1 + np.outer(np.clip(t2, 0, L2), u2)) * lo_[:, None]; tt = np.where(lo_ > .5, 1 + t2 / L2, t1 / L1); q += (v - c_) * ((PC(*np.array(T[key]).T)(np.clip(tt, 0, 2)) - 1) * m)[:, None]
    return q
v = limbs(v)
# the accepted head: thin-plate warp through landmarks, then onto its smoothed surface (headfit.py)
import headfit; v, J, JT, info = headfit.fit(v, J, JT, W, ix, under, body, d)
F = [list(dict.fromkeys(q)) for q in d['faces'] if body[q].all()]; bv, bF, bW, src = compact(v, F, W, np.arange(len(v)))
bv[:, 2] = np.maximum(bv[:, 2], 0); m = Mesh(); m.add('Body', bv, bF, SKIN)
for s, o in (('l', 'L'), ('r', 'R')): e = np.zeros(len(co), bool); e[d[f'g_helper-{s}-eye']] = 1; ev, ef = compact(v, [list(dict.fromkeys(q)) for q in d['faces'] if e[q].all()]); m.add('Eye.' + o, ev, ef, (.9, .88, .84))
m.save(P / 'work/body.npz'); np.savez(P / 'work/body_rig.npz', W=bW, bn=np.array(bn), J=J, JT=JT, src=src); print('crown', bv[:, 2].max().round(4), info)
for b in ('head', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-1.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'spine01'): print(b, J[ix[b]].round(3), end='; ')
