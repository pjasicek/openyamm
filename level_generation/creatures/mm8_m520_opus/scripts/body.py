"""Step 1: the giant without gear, from work/base.npz (dump_body.py, MakeHuman CC0): heavy old build, own proportions (big head on a short neck set forward, long heavy
arms, short strong legs), A-pose, half closed hands. Crown 1.80 m at rest (about 1.70 m when he stands with bent knees). Writes work/body.npz and work/body_rig.npz."""
from geo import *
from scipy.interpolate import PchipInterpolator as PC
SKIN = (.62, .50, .36); T = json.loads((P / 'scripts/tune.json').read_text())
d = np.load(P / 'work/base.npz'); tn = [str(x) for x in d['tn']]; co = d['co'].astype(float).copy()
for k, w in T['targets'].items():
    for q in ([k] if k in tn else ['l-' + k, 'r-' + k]): co += d['T'][tn.index(q)].astype(float) * w
bn = [str(x) for x in d['bn']]; ix = {n: i for i, n in enumerate(bn)}; par = d['parent']; W = d['W'].astype(float); W /= np.maximum(W.sum(1), 1e-9)[:, None]
H, Tl = d['head'].astype(float).copy(), d['tail'].astype(float).copy()
known = np.zeros(len(co), bool)
for k in d.files:
    if k.startswith('g_'): known[d[k]] = 1
cu = np.flatnonzero(~known); cu = cu[:len(cu) // 8 * 8].reshape(-1, 8); c0 = d['co'][cu].mean(1); c1 = co[cu].mean(1); ok = np.ptp(d['co'][cu], axis=1).max(1) < .03; print('joint cubes', ok.sum(), 'of', len(cu)); c0, c1 = c0[ok], c1[ok]
for A in (H, Tl):                                       # the joints go along with the shape targets, as their cubes do
    D_ = np.linalg.norm(A[:, None] - c0[None], axis=2); i = D_.argsort(1)[:, :2]; w = 1 / np.maximum(np.take_along_axis(D_, i, 1), 1e-4) ** 2; w /= w.sum(1)[:, None]; A += ((c1 - c0)[i] * w[..., None]).sum(1)
def under(b):
    o, q = [], [ix[b]]
    while q: i = q.pop(); o.append(i); q += [j for j in range(len(bn)) if par[j] == i]
    return o
body = np.zeros(len(co), bool); body[d['g_body']] = 1; S = T['scale']; co, H, Tl = co * S, H * S, Tl * S
na = under('shoulder01.L') + under('shoulder01.R'); nh = under('neck02'); arm, hd = W[:, na].sum(1), W[:, nh].sum(1); shz = H[ix['upperarm01.L']][2]; nz = H[ix['neck02']][2]
I = lambda k: PC(*np.array(T[k], float).T)
ZM, XM, YM = I('zmap'), I('xmap'), I('ymap'); YC = -.03
def lat(p, a, h):
    z = p[:, 2]; f = 1 - np.clip(a + h, 0, 1); q = p.copy(); zc = np.clip(z, -1, 1.6); q[:, 2] = z + (ZM(zc) - zc) * f + (ZM(shz) - shz) * a + (ZM(nz) - nz) * h
    q[:, 0] = p[:, 0] * (1 + (XM(zc) - 1) * f) + np.sign(p[:, 0]) * T['shoulder_out'] * a; q[:, 1] = YC + (p[:, 1] - YC) * (1 + (YM(zc) - 1) * f) + T['shoulder_y'] * a; return q
hv, av = np.zeros(len(bn)), np.zeros(len(bn)); hv[nh] = 1; av[na] = 1; co, H, Tl = lat(co, arm, hd), lat(H, av, hv), lat(Tl, av, hv)
R = np.tile(np.eye(3), (len(bn), 1, 1)); t = np.zeros((len(bn), 3)); X = lambda b, p: R[ix[b]] @ p + t[ix[b]]
def rot(axis, deg): a = np.asarray(axis, float) / np.linalg.norm(axis); r = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(r) * K + (1 - math.cos(r)) * K @ K
def turn(b, Q):
    p = X(b, H[ix[b]])
    for i in under(b): R[i] = Q @ R[i]; t[i] = Q @ (t[i] - p) + p
def between(a, b): a, b = un(a), un(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-9 else rot(x, math.degrees(math.atan2(s, a @ b)))
def aim(b, c, dirn): turn(b, between(X(c, H[ix[c]]) - X(b, H[ix[b]]), dirn))
for s, k in (('.L', 1), ('.R', -1)):
    r = math.radians; u, l, g_ = T['upper'], T['lower'], T['leg']; turn('clavicle' + s, rot((0, 1, 0), k * T['clav']))
    aim('upperarm01' + s, 'lowerarm01' + s, (k * math.sin(r(u)), .02, -math.cos(r(u)))); aim('lowerarm01' + s, 'wrist' + s, (k * math.sin(r(l)), -.16, -math.cos(r(l))))
    aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(r(g_)), -.05, -math.cos(r(g_)))); aim('lowerleg01' + s, 'foot' + s, (k * math.sin(r(g_ * .7)), .07, -math.cos(r(g_ * .7)))); turn('foot' + s, between(X('toe3-1' + s, H[ix['toe3-1' + s]]) * [1, 1, 0] - X('foot' + s, H[ix['foot' + s]]) * [1, 1, 0], (k * math.sin(r(T['toeout'])), -math.cos(r(T['toeout'])), 0)))
    kn = lambda: {f: X(f'finger{f}-1' + s, H[ix[f'finger{f}-1' + s]]) for f in range(2, 6)}; Kn = kn(); w = X('wrist' + s, H[ix['wrist' + s]]); al = un(np.mean(list(Kn.values()), 0) - w); turn('wrist' + s, between(al, w - X('lowerarm01' + s, H[ix['lowerarm01' + s]])))
    Kn = kn(); al = un(np.mean(list(Kn.values()), 0) - w); ax = Kn[2] - Kn[5]; ax = un(ax - al * (ax @ al)); pn = np.cross(al, ax); th = X('finger1-3' + s, Tl[ix['finger1-3' + s]]); pn = pn * (np.sign(pn @ (th - w)) or 1)
    for f, A in T['relax'].items():
        f = int(f); b = f'finger{f}-1' + s; q = X(f'finger{f}-3' + s, Tl[ix[f'finger{f}-3' + s]]) - X(b, H[ix[b]]); q = q - pn * (q @ pn); full = between(q, al); ang = math.degrees(math.acos(np.clip((np.trace(full) - 1) / 2, -1, 1)))
        if ang > .1: turn(b, rot(np.cross(q, al), ang * T['splay']))
        for j, a in enumerate(A): b = f'finger{f}-{j + 1}' + s; e = un(X(b, Tl[ix[b]]) - X(b, H[ix[b]])); turn(b, rot(np.cross(e, pn), a))
v = np.zeros_like(co)
for i in np.nonzero(W.any(0))[0]: v += W[:, i, None] * (co @ R[i].T + t[i])
J = np.array([X(b, H[ix[b]]) for b in bn]); JT = np.array([X(b, Tl[ix[b]]) for b in bn])
aw = W[:, na].sum(1); lw = W[:, [i for s in ('.L', '.R') for i in under('upperleg01' + s)]].sum(1); tw = np.clip(1 - aw - hd, 0, 1) * (1 - lw)
z = np.clip(v[:, 2], 0, 1.6); q = v.copy(); q[:, 0] *= 1 + (I('tx')(z) - 1) * tw; f_ = v[:, 1] < YC; q[:, 1] = YC + (q[:, 1] - YC) * (1 + (np.where(f_, I('tf')(z), I('tb')(z)) - 1) * tw)
def swell(q, a, b, c, key, stop, k, s):
    """thickness along a limb: a share of the way from joint a (0) over b (1) to c (2)"""
    p0, p1, p2 = (J[ix[x + s]] for x in (a, b, c)); m = (np.sign(v[:, 0]) == k) * W[:, under(a + s)].sum(1) * (1 - W[:, under(stop + s)].sum(1)); L1, L2 = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1); u1, u2 = un(p1 - p0), un(p2 - p1); t1, t2 = (v - p0) @ u1, (v - p1) @ u2; lo = ss(L1 - .04, L1 + .04, t1); c_ = (p0 + np.outer(np.clip(t1, 0, L1), u1)) * (1 - lo)[:, None] + (p1 + np.outer(np.clip(t2, 0, L2), u2)) * lo[:, None]; tt = np.where(lo > .5, 1 + t2 / L2, t1 / L1); return q + (v - c_) * ((I(key)(np.clip(tt, 0, 2)) - 1) * m)[:, None]
for s, k in (('.L', 1), ('.R', -1)):
    q = swell(q, 'upperarm01', 'lowerarm01', 'wrist', 'arm', 'wrist', k, s); q = swell(q, 'upperleg01', 'lowerleg01', 'foot', 'legw', 'foot', k, s)
    for b, g in (('wrist', T['hand']), ('foot', T['foot'])):              # larger hands and feet round their joint
        i = under(b + s); m = (np.sign(v[:, 0]) == k) * W[:, i].sum(1); c = J[ix[b + s]]; q = q + (v - c) * ((g - 1) * m)[:, None]; J[i] = c + (J[i] - c) * g; JT[i] = c + (JT[i] - c) * g
v = q
# head: larger, lower, forward; the neck follows between
hw = W[:, under('head')].sum(1); nk = W[:, under('neck01')].sum(1); m = np.clip(.65 * nk + .35 * hw, 0, 1) ** 1.3; m = np.where(hw > .98, 1, m); c = J[ix['head']]; g = T['head']; mv = np.array(T['head_move'])
face = lambda p: (p - c) * g + c + mv
v = v + (face(v) - v) * m[:, None]; J0 = J.copy()
for b in under('head'): J[b], JT[b] = face(J[b]), face(JT[b])
for b, k in (('neck02', .35), ('neck03', .7)): J[ix[b]] += (face(J0[ix[b]]) - J0[ix[b]]) * k
F = [list(dict.fromkeys(q)) for q in d['faces'] if body[q].all()]; bv, bF, bW, src = compact(v, F, W, np.arange(len(v))); lo = np.percentile(bv[:, 2], .05); bv[:, 2] -= lo; J[:, 2] -= lo; JT[:, 2] -= lo; bv[:, 2] = np.maximum(bv[:, 2], 0)
print('crown', bv[:, 2].max().round(4)); m = Mesh(); m.add('Body', bv, bF, SKIN); m.save(P / 'work/body.npz'); np.savez(P / 'work/body_rig.npz', W=bW, bn=np.array(bn), J=J, JT=JT, src=src)
for b in ('head', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-1.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'spine01'): print(b, J[ix[b]].round(3), end='; ')
vv, ff, cc_ = m.tris(); sheet([view(vv, ff, cc_, az=a, at=(0, -.02, .92), size=1.95, res=900) for a in (0, 90, 180)], 3, P / 'work/film/body.png')
