"""Step 1a: the woman under the clothes, in numpy from work/base.npz (dump_body.py): face targets, smaller head, A-pose of the masters, both hands
loosely curled, standing in high heels. Writes work/body.npz: 'Body' (quads of the MPFB cage), 'Eye.L/R', and work/body_rig.npz (weights, joints)."""
from geo import *
SKIN = (.66, .42, .30); T = json.loads((P / 'scripts/tune.json').read_text())['body']
d = np.load(P / 'work/base.npz'); tn = [str(x) for x in d['tn']]; co = d['co'].astype(float).copy(); TT = d['T']
for fn in ('face_targets.json', 'body_targets.json'):
    if (P / 'scripts' / fn).exists():
        for k, w in json.loads((P / 'scripts' / fn).read_text()).items(): co += TT[tn.index(k)].astype(float) * w
bn = [str(x) for x in d['bn']]; ix = {n: i for i, n in enumerate(bn)}; par = d['parent']; W = d['W'].astype(float); W /= np.maximum(W.sum(1), 1e-9)[:, None]; H, Tl = d['head'].astype(float).copy(), d['tail'].astype(float).copy()
kids = lambda b: [i for i in range(len(bn)) if par[i] == b]
def under(b):
    o, q = [], [ix[b]]
    while q: i = q.pop(); o.append(i); q += kids(i)
    return o
# smaller head: everything carried by the neck and head shrinks toward the neck's root
hw = W[:, under('neck01')].sum(1); n2 = W[:, under('head')].sum(1); g = .35 * hw + .65 * n2; c0 = H[ix['neck01']] * [0, 1, 1]; k = T['head']
co = c0 + (co - c0) * (1 - (1 - k) * g)[:, None]
for i in under('neck01'): m = (.35 if not i in under('head') else 1.); H[i] = c0 + (H[i] - c0) * (1 - (1 - k) * m); Tl[i] = c0 + (Tl[i] - c0) * (1 - (1 - k) * m)
# final size, then the master's proportions: long legs, short trunk (heights moved by a smooth map; the arms ride with the shoulder, the head with the neck)
body = np.zeros(len(co), bool); body[d['g_body']] = 1; z0, z1 = co[body, 2].min(), co[body, 2].max(); S = (T['crown'] - T['heel']) / (z1 - z0); sz = lambda p: (p - [0, 0, z0]) * S + [0, 0, T['heel']]; co, H, Tl = sz(co), sz(H), sz(Tl)
from scipy.interpolate import PchipInterpolator as PC
ZM = PC(*np.array(T['zmap']).T); arm = W[:, under('shoulder01.L') + under('shoulder01.R')].sum(1); hd = W[:, under('neck02')].sum(1); XM, YM = PC(*np.array(T['xmap']).T), PC(*np.array(T['ymap']).T)
sh = H[ix['upperarm01.L']]; na = [i for i in range(len(bn)) if i in set(under('shoulder01.L') + under('shoulder01.R'))]; nh = under('neck02')
def lat(p, a, h):
    z = p[:, 2]; f = 1 - np.clip(a + h, 0, 1); dz = (ZM(z) - z) * f + (ZM(sh[2]) - sh[2]) * a + (ZM(1.40) - 1.40) * h; sx = np.where(p[:, 0] >= 0, 1, -1); q = p.copy(); q[:, 0] = p[:, 0] * (1 + (XM(z) - 1) * f) + sx * sh[0] * (XM(sh[2]) - 1) * a; q[:, 1] = p[:, 1] * (1 + (YM(z) - 1) * f); q[:, 2] = z + dz; return q
hv = np.zeros(len(bn)); hv[nh] = 1; av = np.zeros(len(bn)); av[na] = 1; co, H, Tl = lat(co, arm, hd), lat(H, av, hv), lat(Tl, av, hv)
R = np.tile(np.eye(3), (len(bn), 1, 1)); t = np.zeros((len(bn), 3))                      # world map of each bone: x -> R x + t
X = lambda b, p: R[ix[b]] @ p + t[ix[b]]
def rot(axis, deg): a = np.asarray(axis, float) / np.linalg.norm(axis); r = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(r) * K + (1 - math.cos(r)) * K @ K
def turn(b, Q):
    p = X(b, H[ix[b]])
    for i in under(b): R[i] = Q @ R[i]; t[i] = Q @ (t[i] - p) + p
def between(a, b): a, b = un(a), un(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-9 else rot(x, math.degrees(math.atan2(s, a @ b)))
def aim(b, c, dirn): turn(b, between(X(c, H[ix[c]]) - X(b, H[ix[b]]), dirn))
for s, k in (('.L', 1), ('.R', -1)):
    turn('clavicle' + s, rot((0, 1, 0), k * T['clav']))
    r = math.radians; u, l, g_ = T['upper'], T['lower'], T['leg']
    aim('upperarm01' + s, 'lowerarm01' + s, (k * math.sin(r(u)), .03, -math.cos(r(u)))); aim('lowerarm01' + s, 'wrist' + s, (k * math.sin(r(l)), -.10, -math.cos(r(l))))
    aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(r(g_)), -.02, -math.cos(r(g_)))); aim('lowerleg01' + s, 'foot' + s, (k * math.sin(r(g_ * .9)), .05, -math.cos(r(g_ * .9))))
    turn('foot' + s, rot((1, 0, 0), T['point'])); [turn(f'toe{i}-1' + s, rot((1, 0, 0), -T['toe'])) for i in range(1, 6)]      # high heels: the foot points down, the toes stay flat
    Kn = {f: X(f'finger{f}-1' + s, H[ix[f'finger{f}-1' + s]]) for f in range(2, 6)}; w = X('wrist' + s, H[ix['wrist' + s]]); al = un(np.mean(list(Kn.values()), 0) - w); ax = Kn[2] - Kn[5]; ax = un(ax - al * (ax @ al)); pn = np.cross(al, ax); th = X('finger1-3' + s, Tl[ix['finger1-3' + s]]); pn = pn * (np.sign(pn @ (th - w)) or 1)
    for f, A in T['relax'].items():
        f = int(f)
        if f == 1: continue
        b = f'finger{f}-1' + s; q = X(f'finger{f}-3' + s, Tl[ix[f'finger{f}-3' + s]]) - X(b, H[ix[b]]); q = q - pn * (q @ pn); full = between(q, al); ang = math.degrees(math.acos(np.clip((np.trace(full) - 1) / 2, -1, 1)))
        if ang > .1: turn(b, rot(np.cross(q, al), ang * T['splay']))
        for j, a in enumerate(A):
            b = f'finger{f}-{j + 1}' + s; e = un(X(b, Tl[ix[b]]) - X(b, H[ix[b]])); x = np.cross(e, pn); turn(b, rot(x, a))
v = np.einsum('ni,nij->nj', 0 * co, np.zeros((len(co), 3, 3)))
v = np.zeros_like(co)
for i in np.nonzero(W.any(0))[0]: v += W[:, i, None] * (co @ R[i].T + t[i])
J = np.array([X(b, H[ix[b]]) for b in bn]); JT = np.array([X(b, Tl[ix[b]]) for b in bn])
dz = [0, 0, T['heel'] - v[body, 2].min()]; v, J, JT = v + dz, J + dz, JT + dz
def slim(v):
    """the master's build: narrower waist and shoulders, thinner arms, thighs and knees. Only flesh moves; every joint stays (the clips depend on them)."""
    q = v.copy(); aw = W[:, na].sum(1); lw = W[:, [i for s in ('.L', '.R') for i in under('upperleg01' + s)]].sum(1); fw_ = W[:, [i for s in ('.L', '.R') for i in under('foot' + s)]].sum(1); tw = np.clip(1 - aw - W[:, nh].sum(1), 0, 1); z = v[:, 2]; I = lambda t: np.interp(z, *np.array(sorted(t)).T)
    yc = I(T['slim']['yc']); q[:, 0] *= 1 + (I(T['slim']['tx']) - 1) * tw * (1 - lw * ss(.90, .84, z)); q[:, 1] = yc + (q[:, 1] - yc) * (1 + (I(T['slim']['ty']) - 1) * tw * (1 - lw))
    for s, k in (('.L', 1), ('.R', -1)):
        h, kn, an = (J[ix[b + s]] for b in ('upperleg01', 'lowerleg01', 'foot')); m = (np.sign(v[:, 0]) == k) * lw * (1 - fw_); cx, cy = np.interp(z, [an[2], kn[2], h[2]], [an[0], kn[0], h[0]]), np.interp(z, [an[2], kn[2], h[2]], [an[1], kn[1], h[1]]); q[:, 0] += (v[:, 0] - cx) * (I(T['slim']['lx']) - 1) * m; q[:, 1] += (v[:, 1] - cy) * (I(T['slim']['ly']) - 1) * m
        sh_, el, wr = (J[ix[b + s]] for b in ('upperarm01', 'lowerarm01', 'wrist')); m = (np.sign(v[:, 0]) == k) * W[:, under('upperarm01' + s)].sum(1) * (1 - W[:, under('wrist' + s)].sum(1)); L1, L2 = np.linalg.norm(el - sh_), np.linalg.norm(wr - el); u1, u2 = un(el - sh_), un(wr - el); t1, t2 = (v - sh_) @ u1, (v - el) @ u2; lo_ = ss(L1 - .03, L1 + .03, t1); c = (sh_ + np.outer(np.clip(t1, 0, L1), u1)) * (1 - lo_)[:, None] + (el + np.outer(np.clip(t2, 0, L2), u2)) * lo_[:, None]; t = np.where(lo_ > .5, 1 + t2 / L2, t1 / L1); q += (v - c) * ((np.interp(t, *np.array(T['slim']['arm']).T) - 1) * m)[:, None]
    return q
v = slim(v); print('scale', round(S, 4), 'crown', v[body, 2].max().round(3))
F = [list(dict.fromkeys(q)) for q in d['faces'] if body[q].all()]; bv, bF, bW, src = compact(v, F, W, np.arange(len(v)))
m = Mesh(); m.add('Body', bv, bF, SKIN)
for s, o in (('l', 'L'), ('r', 'R')): e = np.zeros(len(co), bool); e[d[f'g_helper-{s}-eye']] = 1; ev, ef = compact(v, [list(dict.fromkeys(q)) for q in d['faces'] if e[q].all()]); m.add('Eye.' + o, ev, ef, (.9, .88, .84))
m.save(P / 'work/body.npz'); np.savez(P / 'work/body_rig.npz', W=bW, bn=np.array(bn), J=J, JT=JT, src=src)
for b in ('head', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-1.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'spine01'): print(b, J[ix[b]].round(3))
