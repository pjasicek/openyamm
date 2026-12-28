"""Step 5: the game mesh on its skeleton -> work/rig.npz (v, f, part, w, joints). Weights: MakeHuman's, carried over from the detailed skin, with own rules for trunk, jaw, twist joints, vest and webbing."""
import skel, parts
from limb import *
from scipy.spatial import cKDTree
L = Mesh.load(P / 'work/low.npz'); J, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; JP = {x[0]: x[2] for x in JT}; S0 = Mesh.load(P / 'work/skin.npz').p['Skin']; SV, SF = S0[0], tri(S0[1]); sw = np.load(P / 'work/skin_w.npz'); T = Tree(SV, SF); bn = [str(b) for b in sw['bn']]; NJ = len(names); O = np.array([0, -.052, .028])
def only(n_, **k): o = np.zeros((n_, NJ)); [o.__setitem__((slice(None), ix[n]), x) for n, x in k.items()]; return o
def mixw(a, b, t): t = np.broadcast_to(np.asarray(t, float), len(a))[:, None]; return a * (1 - t) + b * t
def share(u, U):
    """linear shares between the knots U"""
    U = np.asarray(U, float); u = np.clip(u, U[0], U[-1]); i = np.clip(np.searchsorted(U, u) - 1, 0, len(U) - 2); t = (u - U[i]) / (U[i + 1] - U[i]); o = np.zeros((len(u), len(U))); o[np.arange(len(u)), i] = 1 - t; o[np.arange(len(u)), i + 1] += t; return o
def to(b):
    s = b[-1] if b[-2:] in ('.L', '.R') else ''; b = b[:-2] if s else b
    if b in ('root', 'pelvis') or b.startswith(('spine', 'breast')): return 'trunk'
    if b.startswith('neck'): return 'neck'
    if b.startswith('finger') and s: f, k = int(b[6]), int(b[8]); return f'B_{s}_Hand' if f == 1 and k == 1 else f'B_{s}_Finger{f}{k - 1 if f == 1 else min(3, k)}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p) and s: return f'B_{s}_{t}'
    return 'head'
W0 = np.zeros((len(SV), NJ)); trunk, neck, head = (np.zeros(len(SV)) for _ in range(3)); X = {'trunk': trunk, 'neck': neck, 'head': head}
for i, b in enumerate(bn):
    t = to(b)
    if t in X: X[t] += sw['W'][:, i]
    else: W0[:, ix[t]] += sw['W'][:, i]
def climb(x, at, half):
    """shares of a chain of joints at the places `at`, each boundary `half` wide"""
    s = [np.ones(len(x))] + [ss(a - h, a + h, x) for a, h in zip(at, half)] + [np.zeros(len(x))]; return [s[i] - s[i + 1] for i in range(len(at) + 1)]
z = SV[:, 2] + .10 * SV[:, 1]
for n, w in zip(('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2'), climb(z, (1.088, 1.245, 1.395), (.055, .075, .075))): W0[:, ix[n]] += trunk * w
a, b = JP['B_Neck'], JP['B_Head']; u = (SV - a) @ un(b - a) / np.linalg.norm(b - a)
for n, w in zip(('B_Neck', 'B_Neck1'), climb(u, (.50,), (.34,))): W0[:, ix[n]] += neck * w
h = (SV - O) * 1e3; lo, up_ = np.array([-66., 1690.]), np.array([-157., 1646.]); t = np.clip((h[:, 1] - lo[0]) / (up_[0] - lo[0]), -.3, 1.3); line = lo[1] + (up_[1] - lo[1]) * t; wd = np.interp(t, [0, .75, 1], [16, 11, 5]); jaw = ss(wd, -wd, h[:, 2] - line) * ss(-.22, .12, t); W0[:, ix['B_Head']] += head * (1 - jaw); W0[:, ix['B_Jaw']] += head * jaw
W0 = smooth(W0 / W0.sum(1)[:, None], edges(SF), 10, .5)
ARM = {}
for k in 'LR': s, e, w = (J[b + '.' + k][0] for b in ('upperarm01', 'lowerarm01', 'wrist')); A = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.08); A.Le, A.Lw = np.linalg.norm(e - s), np.linalg.norm(e - s) + np.linalg.norm(w - e); ARM[k] = A
def carry(v): _, i, _, w, _ = T.near(v, 1.); return (W0[SF[i]] * w[..., None]).sum(1)
def limbs(v, w, rmax=.095):
    """arms: twist joints share the roll; the elbow bends wide in its crook"""
    for k, sg in (('L', 1), ('R', -1)):
        S = f'B_{k}_'; A = ARM[k]; x, a_, r_ = A.local(v); Le, Lw = A.Le, A.Lw; own = ss(.05, .13, x) * ss(rmax, rmax - .025, r_) * (v[:, 0] * sg > 0) * ss(Lw + .012, Lw - .022, x); u, f_ = w[:, ix[S + 'UpperArm']].copy(), w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'UpperArm']] = 0; w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += np.where(x < Le, u + f_, 0); w[:, ix[S + 'ForearmTwist']] += np.where(x < Le, 0, u + f_)
        o = np.zeros_like(w); eh = .048 + .040 * ss(-.45, .5, un(v - A.at(x)) @ np.array([-.55 * sg, -.80, 0])); e = ss(-eh, eh, x - Le); tw = np.clip((x - .035) / (Le - .07), 0, 1); o[:, ix[S + 'UpperArmTwist']] = (1 - e) * (1 - tw); o[:, ix[S + 'UpperArm']] = (1 - e) * tw; ft = ss(Le + .06, Lw - .02, x); o[:, ix[S + 'Forearm']] = e * (1 - ft); o[:, ix[S + 'ForearmTwist']] = e * ft; w = mixw(w, o, own)
    return w
def foot(v, w, k, z1=.095):
    S = f'B_{k}_'; f_ = JP[S + 'Foot']; t_ = JP[S + 'Toe0']; fw = un((t_ - f_) * [1, 1, 0]); fo = (v - f_) @ fw; d = np.linalg.norm((t_ - f_)[:2]); tt = ss(d - .018, d + .018, fo) * (v[:, 2] < z1); lo = ss(.125, .060, v[:, 2] + .25 * np.minimum(fo, 0)) * (v[:, 0] * (1 if k == 'L' else -1) > 0); return mixw(w, only(len(v), **{S + 'Foot': 1 - tt, S + 'Toe0': tt}), lo)
ARMS = [ix[x] for x in names if x[4:] in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand')]; CLAV = [ix['B_L_Clavicle'], ix['B_R_Clavicle']]
def calm(w, arm, clav):
    """keeps only a share of arm and collar bone weights, the rest goes to the chest"""
    w = w.copy(); q = w[:, ARMS].sum(1) * (1 - arm) + w[:, CLAV].sum(1) * (1 - clav); w[:, ARMS] *= np.reshape(arm, (-1, 1)) if np.ndim(arm) else arm; w[:, CLAV] *= np.reshape(clav, (-1, 1)) if np.ndim(clav) else clav; w[:, ix['B_Spine2']] += q; return w
def vest(v, ed):
    w = smooth(limbs(v, carry(v), .11), ed, 1, .3); cap = ss(1.30, 1.40, v[:, 2]); w = calm(w, .2 + .8 * cap, .3 + .7 * cap);      # chest and shoulders move exactly as the skin under them
    n_ = w[:, [ix['B_Neck'], ix['B_Neck1'], ix['B_Head'], ix['B_Jaw']]].sum(1); w[:, [ix['B_Neck'], ix['B_Neck1'], ix['B_Head'], ix['B_Jaw']]] = 0; w[:, ix['B_Neck']] += .2 * n_; w[:, ix['B_Spine2']] += .8 * n_
    for q in ('B_Pelvis', 'B_Spine'): c = w[:, ix[q]] * .5; w[:, ix[q]] -= c; w[:, ix['B_Spine1']] += c
    bk = v[:, 1] > .0; x = np.clip(v[:, 0], -.115, .115); a = share(x, [-.115, 0., .115]); zz = skel.VEST_Z; b = share(-v[:, 2], [-zz[0] - .03, -(zz[0] + zz[1]) / 2, -(zz[1] + zz[2]) / 2 - .02]); o = np.zeros_like(w)
    for i, c in enumerate('CBA'): o[:, ix[f'B_Vest{c}1']] += a[:, i] * b[:, 1]; o[:, ix[f'B_Vest{c}2']] += a[:, i] * b[:, 2]
    top = b[:, 0]; loose = ss(-.01, .03, v[:, 1]) * (1 - ss(.205, .25, np.abs(v[:, 0]) - .3 * np.maximum(1.40 - v[:, 2], 0))); w = w * (1 - loose * (1 - top))[:, None] + o * loose[:, None]
    fl = (v[:, 1] < -.0) * ss(skel.FLAP_Z[0] + .03, skel.FLAP_Z[0] - .10, v[:, 2]); s_ = v[:, 0] > 0; o = np.zeros_like(w); o[s_, ix['B_FlapL1']] = 1; o[~s_, ix['B_FlapR1']] = 1; return smooth(mixw(w, o, fl), ed, 2, .5)
WEB = {s: parts.Web(k) for s, k in (('L', 1), ('R', -1))}; WD = np.load(P / 'work/web.npz'); Q = Mesh.load(P / 'work/parts.npz')
def webbing(v, s):
    qv = Q.p['Web.' + s][0]; i = cKDTree(qv).query(v)[1]; t, m = WD['uv.' + s][i, 0], WD['mm.' + s][i]; base = WEB[s].base(np.clip(t, .0, 1.88), .0); w = limbs(base, carry(base)); K = sorted(parts.SP); kt = [parts.SP[k][0] for k in K]; tt = np.clip(t, 0, 1.9); a = share(tt, [-.10] + kt + [1.95]); a[:, 1] += a[:, 0] * .8; a[:, 3] += a[:, 4] * .8; o = np.zeros_like(w)
    for j, k in enumerate(K): b = share(m / parts.SP[k][3], [.20, .62]); o[:, ix[f'B_{s}_Web{k}1']] += a[:, j + 1] * b[:, 0]; o[:, ix[f'B_{s}_Web{k}2']] += a[:, j + 1] * b[:, 1]
    r = 1 - o.sum(1); o = o + w * r[:, None]; return mixw(w, o, ss(.004, .060, m))
def spine(v, s, k):
    c = WEB[s]; t0, ang, lean, ln = parts.SP[k][:4]; q = np.linspace(-.05, 1, 60); p = c.curve(np.full(60, t0), q * ln); u = q[cKDTree(p).query(v)[1]]; b = share(u, [.20, .62]); return only(len(v), **{f'B_{s}_Web{k}1': b[:, 0], f'B_{s}_Web{k}2': b[:, 1]})
Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0
for n, (v, f, c) in L.p.items():
    v = np.asarray(v, float); f = tri(f); ed = edges(f); b = n.split('.')[0]; s = n[-1]; m = len(v)
    if b == 'Skin':
        w = limbs(v, smooth(carry(v), ed, 1, .3))
        for k in 'LR': w = foot(v, w, k)
        near = lambda c, a, b_: ss(a, b_, np.linalg.norm((np.abs(v) * [1, 0, 1] + v * [0, 1, 0] - c) / [1, 1.15, 1.25], axis=1)); w = mixw(w, smooth(w, ed, 12, .5), near([.190, -.01, 1.420], .070, .035)); w = mixw(w, smooth(w, ed, 10, .5), near([0, -.03, .90], .07, .03))
    elif b == 'Mouth': w = smooth(carry(v), ed, 1, .3)
    elif b in ('Eye', 'Lid', 'TeethUp', 'GumUp'): w = only(m, B_Head=1.)
    elif b in ('TeethLow', 'GumLow', 'Tongue'): w = only(m, B_Jaw=1.)
    elif b in ('VestIn', 'Tufts'): w = None                                  # copies the outer sheet, so the two never part
    elif b == 'Vest': w = vest(v, ed); VS = (v, w)
    elif b in ('Trousers', 'TrousersIn'):
        w = smooth(carry(v), ed, 5 if b == 'Trousers' else 0, .5); w[:, ARMS] = 0; w = w / w.sum(1)[:, None]; w = mixw(w, only(m, B_Pelvis=1.), .85 * ss(.985, 1.045, v[:, 2]))
        for k in 'LR':                                          # in front the loose cloth hangs down from the knee instead of going with the shin
            t_, c_ = ix[f'B_{k}_Thigh'], ix[f'B_{k}_Calf']; kn = JP[f'B_{k}_Calf']; s_ = .40 * ss(.03, -.05, v[:, 1] - kn[1]) * ss(-.015, -.09, v[:, 2] - kn[2]) * w[:, c_]; w[:, c_] -= s_; w[:, t_] += s_
        if b == 'Trousers': TS = (v, w)
        else: w = TS[1][cKDTree(TS[0]).query(v)[1]]
    elif b in ('Belt', 'Clasp', 'Thong0', 'Thong1'): w = only(m, B_Pelvis=1.)
    elif b == 'Web': w = webbing(v, s)
    elif b.startswith('Spine'): w = spine(v, s, int(b[5]))
    if b == 'VestIn': w = VS[1][cKDTree(VS[0]).query(v)[1]]
    if b == 'Tufts': d_, i_ = cKDTree(VS[0]).query(np.load(P / 'work/tufts.npz')['root'], k=2); q_ = 1 / (d_ + 1e-4); w = (VS[1][i_] * (q_ / q_.sum(1, keepdims=True))[..., None]).sum(1)
    assert np.isfinite(w).all(), n
    q = np.argsort(-w, 1)[:, :4]; z_ = np.zeros_like(w); np.put_along_axis(z_, q, np.take_along_axis(w, q, 1), 1); z_[z_ < .01] = 0; w = z_ / z_.sum(1)[:, None]; Vv.append(v); Ff.append(f + o); Pt.append(np.full(m, len(PN))); Ww.append(w); PN.append(n); o += m
V, F, Pq, W = map(np.concatenate, (Vv, Ff, Pt, Ww)); assert np.isfinite(V).all() and np.isfinite(W).all(), 'not finite'
np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Pq, parts=np.array(PN), w=W, col=np.array([L.p[n][2] for n in PN]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('RIG', NJ, 'joints', len(F), 'tris', len(V), 'verts')
