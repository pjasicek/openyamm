"""Step 1: the thin tall man under the bandages, numpy, from work/base.npz (dump_body.py). A-pose, joints at the lengths measured on the sprite, girths fitted to target tables
(tune.json 'body'). Head and neck above the collar are cut off: head.py sculpts them. Writes work/body.npz ('Body' quads) and work/body_rig.npz (weights, joints)."""
from geo import *
from scipy.interpolate import PchipInterpolator as PC
T = json.loads((P / 'scripts/tune.json').read_text())['body']
d = np.load(P / 'work/base.npz'); tn = [str(x) for x in d['tn']]; co = d['co'].astype(float).copy()
for k, w in T['targets'].items():
    for q in ([k] if k in tn else ['l-' + k, 'r-' + k]): co += d['T'][tn.index(q)].astype(float) * w
bn = [str(x) for x in d['bn']]; ix = {n: i for i, n in enumerate(bn)}; par = d['parent']; W = d['W'].astype(float); W /= np.maximum(W.sum(1), 1e-9)[:, None]; H, Tl = d['head'].astype(float).copy(), d['tail'].astype(float).copy()
kids = lambda b: [i for i in range(len(bn)) if par[i] == b]
def under(b):
    o, q = [], [ix[b]]
    while q: i = q.pop(); o.append(i); q += kids(i)
    return o
body = np.zeros(len(co), bool); body[d['g_body']] = 1; z0, z1 = co[body, 2].min(), co[body, 2].max(); S = T['human'] / (z1 - z0); sz = lambda p: (p - [0, 0, z0]) * S; co, H, Tl = sz(co), sz(H), sz(Tl)
R = np.tile(np.eye(3), (len(bn), 1, 1)); t = np.zeros((len(bn), 3)); X = lambda b, p: R[ix[b]] @ p + t[ix[b]]
def rot(axis, deg): a = np.asarray(axis, float) / np.linalg.norm(axis); r = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(r) * K + (1 - math.cos(r)) * K @ K
def turn(b, Q):
    p = X(b, H[ix[b]])
    for i in under(b): R[i] = Q @ R[i]; t[i] = Q @ (t[i] - p) + p
def between(a, b): a, b = un(a), un(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-9 else rot(x, math.degrees(math.atan2(s, a @ b)))
def aim(b, c, dirn): turn(b, between(X(c, H[ix[c]]) - X(b, H[ix[b]]), dirn))
rd = math.radians
for s, k in (('.L', 1), ('.R', -1)):
    u, l, g_ = T['upper'], T['lower'], T['leg']; aim('upperarm01' + s, 'lowerarm01' + s, (k * math.sin(rd(u)), .03, -math.cos(rd(u)))); aim('lowerarm01' + s, 'wrist' + s, (k * math.sin(rd(l)), -.12, -math.cos(rd(l))))
    aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(rd(g_)), -.03, -math.cos(rd(g_)))); aim('lowerleg01' + s, 'foot' + s, (k * math.sin(rd(g_ * .8)), .06, -math.cos(rd(g_ * .8)))); turn('foot' + s, between(X('toe3-1' + s, H[ix['toe3-1' + s]]) * [1, 1, 0] - X('foot' + s, H[ix['foot' + s]]) * [1, 1, 0], (k * math.sin(rd(T['toeout'])), -math.cos(rd(T['toeout'])), 0)))
    Kn = {f: X(f'finger{f}-1' + s, H[ix[f'finger{f}-1' + s]]) for f in range(2, 6)}; w = X('wrist' + s, H[ix['wrist' + s]]); al = un(np.mean(list(Kn.values()), 0) - w); turn('wrist' + s, between(al, X('wrist' + s, H[ix['wrist' + s]]) - X('lowerarm01' + s, H[ix['lowerarm01' + s]])))
    Kn = {f: X(f'finger{f}-1' + s, H[ix[f'finger{f}-1' + s]]) for f in range(2, 6)}; al = un(np.mean(list(Kn.values()), 0) - w); ax = Kn[2] - Kn[5]; ax = un(ax - al * (ax @ al)); pn = np.cross(al, ax); th = X('finger1-3' + s, Tl[ix['finger1-3' + s]]); pn = pn * (np.sign(pn @ (th - w)) or 1)
    for f, A in T['relax'].items():
        f = int(f); b = f'finger{f}-1' + s; q = X(f'finger{f}-3' + s, Tl[ix[f'finger{f}-3' + s]]) - X(b, H[ix[b]]); q = q - pn * (q @ pn); full = between(q, al); ang = math.degrees(math.acos(np.clip((np.trace(full) - 1) / 2, -1, 1)))
        if ang > .1: turn(b, rot(np.cross(q, al), ang * T['splay']))
        for j, a in enumerate(A): b = f'finger{f}-{j + 1}' + s; e = un(X(b, Tl[ix[b]]) - X(b, H[ix[b]])); turn(b, rot(np.cross(e, pn), a))
v = np.zeros_like(co)
for i in np.nonzero(W.any(0))[0]: v += W[:, i, None] * (co @ R[i].T + t[i])
J = np.array([X(b, H[ix[b]]) for b in bn]); JT = np.array([X(b, Tl[ix[b]]) for b in bn]); fl = np.percentile(v[body, 2], .05); v[:, 2] -= fl; J[:, 2] -= fl; JT[:, 2] -= fl
# ---- lengths. Legs and trunk by height, arms along their axis, hand and foot about their joint
sel = {s: {'arm': under('upperarm01' + s), 'hand': under('wrist' + s), 'leg': under('upperleg01' + s), 'foot': under('foot' + s)} for s in ('.L', '.R')}; G = lambda q: W[:, q].sum(1)
hipz, knz, anz, shz = J[ix['upperleg01.L']][2], J[ix['lowerleg01.L']][2], J[ix['foot.L']][2], J[ix['upperarm01.L']][2]
ZM = PC([-.2, 0, anz, knz, hipz, shz, shz + .5], [-.2, 0, T['z']['ankle'], T['z']['knee'], T['z']['hip'], T['z']['shoulder'], T['z']['shoulder'] + .5]); DX = T['half_shoulder'] - J[ix['upperarm01.L']][0]; HX = T['half_hip'] - J[ix['upperleg01.L']][0]
print('before', dict(hip=hipz, knee=knz, ankle=anz, shoulder=shz, hs=J[ix['upperarm01.L']], hipx=J[ix['upperleg01.L']][0]))
def rail(p, a, l):
    """a: share of the arm (rides with the shoulder), l: share of the leg"""
    q = p.copy(); z = p[:, 2]; q[:, 2] = z + (ZM(z) - z) * (1 - a) + (ZM(shz) - shz) * a; sg = np.where(p[:, 0] >= 0, 1, -1); up = ss(1.0 * hipz + .10, shz, z); q[:, 0] += sg * (DX * np.maximum(a, up * np.clip(np.abs(p[:, 0]) / .16, 0, 1)) + HX * l * 1.); return q
al_ = np.clip(sum(G(sel[s]['arm']) for s in sel), 0, 1); ll_ = np.clip(sum(G(sel[s]['leg']) for s in sel), 0, 1); oa = np.isin(np.arange(len(bn)), sum((sel[s]['arm'] for s in sel), [])) * 1.; ol = np.isin(np.arange(len(bn)), sum((sel[s]['leg'] for s in sel), [])) * 1.
v, J, JT = rail(v, al_, ll_), rail(J, oa, ol), rail(JT, oa, ol)
for s in sel:
    a, b, c = (J[ix[x + s]].copy() for x in ('upperarm01', 'lowerarm01', 'wrist')); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); u1, u2 = un(b - a), un(c - b); d1, d2, hs = T['upper_len'] - L1, T['fore_len'] - L2, T['hand']
    def arm(p, wa, wh):
        t1, t2 = (p - a) @ u1, (p - b) @ u2; mv = u1 * (np.clip(t1 / L1, 0, 1) * d1)[:, None] + u2 * (np.clip(t2 / L2, 0, 1) * d2)[:, None]; q = p + mv * wa[:, None]; c2 = c + u1 * d1 + u2 * d2; return q * (1 - wh)[:, None] + (c2 + (p - c) * hs) * wh[:, None]
    wa, wh = G(sel[s]['arm']), G(sel[s]['hand']); oj = np.isin(np.arange(len(bn)), sel[s]['arm']) * 1.; hj = np.isin(np.arange(len(bn)), sel[s]['hand']) * 1.; JT0 = JT.copy(); J_ = arm(J, oj, hj); JT = arm(JT, oj, hj); v = arm(v, wa, wh); J = J_
    f0 = J[ix['foot' + s]] * [1, 1, 0]; wf = G(sel[s]['foot']); fj = np.isin(np.arange(len(bn)), sel[s]['foot']) * 1.; k3 = np.array([T['foot'][1], T['foot'][0], 1.])
    v = v + ((v - f0) * (k3 - 1)) * wf[:, None]; J = J + ((J - f0) * (k3 - 1)) * fj[:, None]; JT = JT + ((JT - f0) * (k3 - 1)) * fj[:, None]
Fb = np.array([list(q) for q in d['faces'] if body[q].all()]); rg = np.random.default_rng(1); BQ = np.repeat(np.arange(len(Fb)), 24); bu = rg.random((len(BQ), 2)); BW = np.stack([(1 - bu[:, 0]) * (1 - bu[:, 1]), bu[:, 0] * (1 - bu[:, 1]), bu[:, 0] * bu[:, 1], (1 - bu[:, 0]) * bu[:, 1]], 1)      # dense samples of the surface
dense = lambda x: (x[Fb[BQ]] * (BW if x.ndim == 1 else BW[..., None])).sum(1)
from scipy.ndimage import gaussian_filter1d as gf1
# ---- girths: half widths across and in depth fitted to tables, the axis stays
def fit(v, w, a, b, tab, key, up, it=3):
    """tab rows: share along a..b, width across, depth (m). across: the limb's own side direction"""
    u = un(b - a); L = np.linalg.norm(b - a); f = np.array([0, -1., 0]); f = un(f - u * (f @ u)); r = np.cross(u, f); tab = np.array(tab); q0 = np.linspace(tab[0, 0], tab[-1, 0], 40)
    for _ in range(it):
        t_ = ((v - a) @ u) / L; x, y = (v - a) @ r, (v - a) @ f; Dv = dense(v); td, xd, yd, on = ((Dv - a) @ u) / L, (Dv - a) @ r, (Dv - a) @ f, dense(w) > .5; mx, my, cx, cy = [], [], [], []
        for q in q0:
            m = on & (np.abs(td - q) < .012)
            if m.sum() < 8: mx.append(np.nan); my.append(np.nan); cx.append(np.nan); cy.append(np.nan); continue
            mx.append(np.ptp(xd[m])); my.append(np.ptp(yd[m])); cx.append((xd[m].max() + xd[m].min()) / 2); cy.append((yd[m].max() + yd[m].min()) / 2)
        ok = np.isfinite(mx); mx, my, cx, cy = (gf1(np.interp(q0, q0[ok], np.array(z)[ok]), 1.5, mode='nearest') for z in (mx, my, cx, cy)); wx, wy = PC(tab[:, 0], tab[:, 1])(q0), PC(tab[:, 0], tab[:, 2])(q0); I = lambda z: np.interp(t_, q0, z); fade = ss(tab[0, 0] - .10, tab[0, 0] + .02, t_) * ss(tab[-1, 0] + .10, tab[-1, 0] - .02, t_) * w
        v = v + ((x - I(cx)) * (I(wx / mx) - 1) * fade)[:, None] * r + ((y - I(cy)) * (I(wy / my) - 1) * fade)[:, None] * f
    return v
for s in sel:
    j = lambda b: J[ix[b + s]]; wa = G(sel[s]['arm']) * (1 - G(sel[s]['hand'])); wl = G(sel[s]['leg']) * (1 - G(sel[s]['foot'])); up_ = lambda a, b, p: ss(-.02, .02, (p - b) @ un(b - a))
    for (a, b, key, w0) in (('upperarm01', 'lowerarm01', 'uarm', wa), ('lowerarm01', 'wrist', 'farm', wa), ('upperleg01', 'lowerleg01', 'thigh', wl), ('lowerleg01', 'foot', 'calf', wl)): v = fit(v, w0, j(a), j(b), T[key], key, 0)
# trunk by height
tw = np.clip(1 - al_ - ll_ * .85, 0, 1); q0 = np.array(T['trunk'])
for _ in range(3):
    zz = np.linspace(q0[0, 0], q0[-1, 0], 40); M = []; Dv, dw = dense(v), dense(tw)
    for z in zz: m = (dw > .5) & (np.abs(Dv[:, 2] - z) < .006); M.append((np.ptp(Dv[m, 0]), np.ptp(Dv[m, 1]), (Dv[m, 1].max() + Dv[m, 1].min()) / 2))
    M = gf1(np.array(M), 1.5, axis=0, mode='nearest'); I = lambda y: np.interp(v[:, 2], zz, y); fade = ss(q0[0, 0] - .08, q0[0, 0], v[:, 2]) * ss(q0[-1, 0] + .06, q0[-1, 0], v[:, 2]) * tw
    v[:, 0] *= 1 + (I(PC(q0[:, 0], q0[:, 1])(zz) / M[:, 0]) - 1) * fade; cy = I(M[:, 2]); v[:, 1] = v[:, 1] + ((v[:, 1] - cy) * (I(PC(q0[:, 0], q0[:, 2])(zz) / M[:, 1]) - 1)) * fade
F = [list(dict.fromkeys(q)) for q in d['faces'] if body[q].all()]; ed = edges(F); soft = np.clip(4 * al_ * (1 - al_) + 4 * ll_ * (1 - ll_), 0, 1) * body; v = smooth(v, ed, 14, .5, soft)
cut = T['neck_cut']; keep = v[:, 2] < cut + 0 * v[:, 0]; keep |= al_ > .3; F = [q for q in F if keep[q].all()]; bv, bF, bW, src = compact(v, F, W, np.arange(len(v))); bv[:, 2] = np.maximum(bv[:, 2], 0)
# keep the largest connected piece only
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as ccmp
e = edges(bF); n, lab = ccmp(sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(bv),) * 2), False); big = np.bincount(lab).argmax(); bF = [q for q in bF if lab[q[0]] == big]; bv, bF, bW, src = compact(bv, bF, bW, src)
m = Mesh(); m.add('Body', bv, bF, (.55, .57, .48)); m.save(P / 'work/body.npz'); np.savez(P / 'work/body_rig.npz', W=bW, bn=np.array(bn), J=J, JT=JT, src=src); print('top', bv[:, 2].max().round(3), len(bv), len(bF))
for b in ('head', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-1.L', 'finger3-3.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'spine01'): print(b, J[ix[b]].round(3), end='; ')
sheet([m.view(a, 0, at=(0, 0, .95), size=2.05, res=900, wh=.8) for a in (0, 35, 90, 180)], 4, P / 'work/tmp/body.png')
