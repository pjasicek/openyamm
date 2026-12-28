"""Step 1: the gog's man-like body in numpy from work/base.npz (dump_body.py): proportions of the native bitmaps, A-pose, loosely bent fingers. The human feet and ears are
replaced later. Writes work/body.npz ('Body' quads, 'Eye.L/R', 'Teeth') and work/body_rig.npz (weights, joints, source vertex)."""
from geo import *
from scipy.interpolate import PchipInterpolator as PC
T = json.loads((P / 'scripts/tune.json').read_text()); d = np.load(P / 'work/base.npz'); tn = [str(x) for x in d['tn']]; DT = d['T']; co = d['co'].astype(float).copy(); co0 = co.copy()
for k, w in T['targets'].items():
    for q in ([k] if k in tn else ['l-' + k, 'r-' + k]): co += DT[tn.index(q)].astype(float) * w
bn = [str(x) for x in d['bn']]; ix = {n: i for i, n in enumerate(bn)}; par = d['parent']; W = d['W'].astype(float); W /= np.maximum(W.sum(1), 1e-9)[:, None]; H, Tl = d['head'].astype(float).copy(), d['tail'].astype(float).copy()
# the joints follow the targets: by their own joint cubes, else by the skin round them
jg = [k for k in d.files if k.startswith('g_joint')]; jc0, jc1 = (np.array([c[d[k]].mean(0) for k in jg]) for c in (co0, co)); bi = d['g_body']
def follow(p):
    o = p.copy()
    for i, q in enumerate(p):
        a = np.linalg.norm(jc0 - q, axis=1) if len(jg) else np.array([9.]); k = a.argmin()
        if a[k] < .004: o[i] += jc1[k] - jc0[k]
        else: w = np.exp(-(np.linalg.norm(co0[bi] - q, axis=1) / .02) ** 2) + 1e-12; o[i] += (w[:, None] * (co[bi] - co0[bi])).sum(0) / w.sum()
    return o
print('joint cubes', len(jg), 'moved mm', (np.linalg.norm(follow(H) - H, axis=1) * 1000).max().round(1)); H, Tl = follow(H), follow(Tl)
def under(b):
    o, q = [], [ix[b]]
    while q: i = q.pop(); o.append(i); q += [j for j in range(len(bn)) if par[j] == i]
    return o
body = np.zeros(len(co), bool); body[d['g_body']] = 1; z0, z1 = co[body, 2].min(), co[body, 2].max(); S = T['height'] / (z1 - z0); sz = lambda p: (p - [0, 0, z0]) * S; co, H, Tl = sz(co), sz(H), sz(Tl)
ZM, XM, YM = (PC(*np.array(T[k]).T) for k in ('zmap', 'xmap', 'ymap')); na = under('shoulder01.L') + under('shoulder01.R'); nh = under('neck02'); arm, hd = W[:, na].sum(1), W[:, nh].sum(1); shz = H[ix['upperarm01.L']][2]
def lat(p, a, h):
    z = p[:, 2]; f = 1 - np.clip(a + h, 0, 1); q = p.copy(); n_ = H[ix['neck02']][2]; q[:, 2] = z + (ZM(z) - z) * f + (ZM(shz) - shz) * a + (ZM(n_) - n_) * h; q[:, 0] = p[:, 0] * (1 + (XM(z) - 1) * f) + np.where(p[:, 0] >= 0, 1, -1) * T['shoulder_out'] * a; q[:, 1] = -.02 + (p[:, 1] + .02) * (1 + (YM(z) - 1) * f); return q
hv = np.zeros(len(bn)); hv[nh] = 1; av = np.zeros(len(bn)); av[na] = 1; co, H, Tl = lat(co, arm, hd), lat(H, av, hv), lat(Tl, av, hv)
# larger hands (about the wrist) and head (about the head joint)
for b, k in (('wrist.L', T['hand']), ('wrist.R', T['hand']), ('head', T['head'])):
    u = under(b); w = W[:, u].sum(1)[:, None]; c = H[ix[b]].copy(); co = co + (co - c) * (k - 1) * w; H[u] = c + (H[u] - c) * k; Tl[u] = c + (Tl[u] - c) * k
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
    aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(r(g_)), -.04, -math.cos(r(g_)))); aim('lowerleg01' + s, 'foot' + s, (k * math.sin(r(g_ * .8)), .09, -math.cos(r(g_ * .8)))); turn('foot' + s, between(X('toe3-1' + s, H[ix['toe3-1' + s]]) * [1, 1, 0] - X('foot' + s, H[ix['foot' + s]]) * [1, 1, 0], (k * math.sin(r(T['toeout'])), -math.cos(r(T['toeout'])), 0)))
    Kn = {f: X(f'finger{f}-1' + s, H[ix[f'finger{f}-1' + s]]) for f in range(2, 6)}; w = X('wrist' + s, H[ix['wrist' + s]]); al = un(np.mean(list(Kn.values()), 0) - w); turn('wrist' + s, between(al, X('wrist' + s, H[ix['wrist' + s]]) - X('lowerarm01' + s, H[ix['lowerarm01' + s]])))
    Kn = {f: X(f'finger{f}-1' + s, H[ix[f'finger{f}-1' + s]]) for f in range(2, 6)}; al = un(np.mean(list(Kn.values()), 0) - w); ax = Kn[2] - Kn[5]; ax = un(ax - al * (ax @ al)); pn = np.cross(al, ax); th = X('finger1-3' + s, Tl[ix['finger1-3' + s]]); pn = pn * (np.sign(pn @ (th - w)) or 1)
    for f, A in T['relax'].items():
        f = int(f); b = f'finger{f}-1' + s; q = X(f'finger{f}-3' + s, Tl[ix[f'finger{f}-3' + s]]) - X(b, H[ix[b]]); q = q - pn * (q @ pn); full = between(q, al); ang = math.degrees(math.acos(np.clip((np.trace(full) - 1) / 2, -1, 1)))
        if ang > .1: turn(b, rot(np.cross(q, al), ang * T['splay']))
        for j, a in enumerate(A): b = f'finger{f}-{j + 1}' + s; e = un(X(b, Tl[ix[b]]) - X(b, H[ix[b]])); turn(b, rot(np.cross(e, pn), a))
v = np.zeros_like(co)
for i in np.nonzero(W.any(0))[0]: v += W[:, i, None] * (co @ R[i].T + t[i])
J = np.array([X(b, H[ix[b]]) for b in bn]); JT = np.array([X(b, Tl[ix[b]]) for b in bn]); dz = np.array([0, 0, T['ankle'] - J[ix['foot.L']][2]]) if 'ankle' in T else np.zeros(3); v, J, JT = v + dz, J + dz, JT + dz
def limbs(v):
    """thickness of arms and legs along their bones, and of the trunk by height; the joints stay"""
    q = v.copy(); z = v[:, 2]; aw = W[:, na].sum(1); lw = W[:, under('upperleg01.L') + under('upperleg01.R')].sum(1); tw = np.clip(1 - aw - W[:, nh].sum(1), 0, 1) * (1 - lw); I = lambda n: PC(*np.array(T[n]).T)(np.clip(z, 0, 1.8)); q[:, 0] *= 1 + (I('tx') - 1) * tw; q[:, 1] = -.02 + (q[:, 1] + .02) * (1 + (I('ty') - 1) * tw)
    for s, k in (('.L', 1), ('.R', -1)):
        for a, b, c, key, un_ in (('upperarm01', 'lowerarm01', 'wrist', 'arm', 'wrist'), ('upperleg01', 'lowerleg01', 'foot', 'legw', 'foot')):
            p0, p1, p2 = (J[ix[x + s]] for x in (a, b, c)); m = (np.sign(v[:, 0]) == k) * W[:, under(a + s)].sum(1) * (1 - W[:, under(un_ + s)].sum(1)); L1, L2 = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1); u1, u2 = un(p1 - p0), un(p2 - p1); t1, t2 = (v - p0) @ u1, (v - p1) @ u2; lo_ = ss(L1 - .04, L1 + .04, t1); c_ = (p0 + np.outer(np.clip(t1, 0, L1), u1)) * (1 - lo_)[:, None] + (p1 + np.outer(np.clip(t2, 0, L2), u2)) * lo_[:, None]; tt = np.where(lo_ > .5, 1 + t2 / L2, t1 / L1); o_ = v - c_; o_[:, 0] *= PC(*np.array(T[key + 'x']).T)(np.clip(tt, 0, 2)); q += (c_ + o_ * PC(*np.array(T[key]).T)(np.clip(tt, 0, 2))[:, None] - v) * m[:, None]
    nk = np.exp(-((z - T['neck'][0]) / T['neck'][1]) ** 2) * (1 - aw) * np.exp(-(np.abs(v[:, 0]) / .12) ** 4) * ss(-.13, -.10, v[:, 1]); q[:, 0] *= 1 + (T['neck'][2] - 1) * nk; q[:, 1] = .0 + q[:, 1] * (1 + (T['neck'][3] - 1) * nk)
    k_ = T['skull']; q[:, 1] += k_[0] * ss(k_[1], k_[2], v[:, 1]) * ss(k_[3], k_[4], z) * (1 - aw)      # the long back of the head
    return q
v = limbs(v); F = [list(dict.fromkeys(q)) for q in d['faces'] if body[q].all()]; bv, bF, bW, src = compact(v, F, W, np.arange(len(v))); m = Mesh(); m.add('Body', bv, bF, (.5, .56, .46))
for g, o in (('helper-l-eye', 'Eye.L'), ('helper-r-eye', 'Eye.R'), ('helper-upper-teeth', 'TeethU'), ('helper-lower-teeth', 'TeethL')): e = np.zeros(len(co), bool); e[d['g_' + g]] = 1; ev, ef = compact(v, [list(dict.fromkeys(q)) for q in d['faces'] if e[q].all()]); m.add(o, ev, ef, (.9, .8, .2) if 'Eye' in o else (.9, .88, .8))
m.save(P / 'work/body.npz'); np.savez(P / 'work/body_rig.npz', W=bW, bn=np.array(bn), J=J, JT=JT, src=src); print('crown', bv[:, 2].max().round(4))
for b in ('head', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-1.L', 'finger3-3.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'spine01'): print(b, J[ix[b]].round(3), end='; ')
if __name__ == '__main__':
    c = (.5, .56, .46); sheet([m.view(a, 0, (0, -.02, .9), 1.9, 900, wh=.62) for a in (0, 35, 90, 180)], 4, P / 'work/tmp/body.png'); z = J[ix['head']][2] + .05
    sheet([m.view(a, 0, (0, -.08, z), .42, 700) for a in (0, 35, 90)], 3, P / 'work/tmp/head0.png')
