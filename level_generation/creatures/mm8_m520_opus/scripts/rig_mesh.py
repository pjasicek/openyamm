"""Step 5: the game mesh on its skeleton -> work/rig.npz (v, f, part, w, joints)."""
import skel
from limb import *
from scipy.spatial import cKDTree
L = Mesh.load(P / 'work/low.npz'); J, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; JP = {x[0]: x[2] for x in JT}; S0 = Mesh.load(P / 'work/skin.npz').p['Skin']; sw = np.load(P / 'work/skin_w.npz'); T = Tree(S0[0], tri(S0[1])); AT = np.load(P / 'work/gear_at.npz'); C = json.loads((P / 'work/chains.json').read_text()); JCH = {n: np.array(p) for n, _, p in skel.chains()}; W0 = np.zeros((len(S0[0]), len(names)))
def to(b):
    s = b[-1] if b[-2:] in ('.L', '.R') else ''; b = b[:-2] if s else b
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: f, k = int(b[6]), int(b[8]); return f'B_{s}_Hand' if f == 1 and k == 1 else f'B_{s}_Finger{f}{k - 1 if f == 1 else min(3, k)}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p) and s: return f'B_{s}_{t}'
    return 'B_Head'
for i, b in enumerate(sw['bn']): W0[:, ix[to(str(b))]] += sw['W'][:, i]
W0 = smooth(W0 / W0.sum(1)[:, None], edges(tri(S0[1])), 6, .5)
PIT = 26; ARM = {}
for k in 'LR': s, e, w = (J[b + '.' + k][0] for b in ('upperarm01', 'lowerarm01', 'wrist')); A = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.11); A.Le, A.Lw = np.linalg.norm(e - s), np.linalg.norm(e - s) + np.linalg.norm(w - e); ARM[k] = A
def carry(v): _, i, _, w, _ = T.near(v, 1.); return (W0[T.f[i]] * w[..., None]).sum(1)
def only(v, **k): o = np.zeros((len(v), len(names))); [o.__setitem__((slice(None), ix[n]), x) for n, x in k.items()]; return o
def mixw(a, b, t): t = np.broadcast_to(np.asarray(t, float), len(a))[:, None]; return a * (1 - t) + b * t
def limbs(v, w):
    """arms: twist joints share the roll; the elbow bends wide in its crook"""
    for k, sg in (('L', 1), ('R', -1)):
        S = f'B_{k}_'; A = ARM[k]; x, a_, r_ = A.local(v); Le, Lw = A.Le, A.Lw; own = ss(.05, .15, x) * ss(.135, .105, r_) * (v[:, 0] * sg > 0) * ss(Lw + .012, Lw - .022, x); u, f_ = w[:, ix[S + 'UpperArm']].copy(), w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'UpperArm']] = 0; w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += np.where(x < Le, u + f_, 0); w[:, ix[S + 'ForearmTwist']] += np.where(x < Le, 0, u + f_)
        o = only(v); eh = .046 + .058 * ss(-.45, .5, un(v - A.at(x)) @ np.array([-.75 * sg, -.66, 0])); e = ss(-eh, eh, x - Le); tw = np.clip((x - .035) / (Le - .07), 0, 1); o[:, ix[S + 'UpperArmTwist']] = (1 - e) * (1 - tw); o[:, ix[S + 'UpperArm']] = (1 - e) * tw; ft = ss(Le + .06, Lw - .02, x); o[:, ix[S + 'Forearm']] = e * (1 - ft); o[:, ix[S + 'ForearmTwist']] = e * ft; w = mixw(w, o, own)
    return w
def share(u, U):
    u = np.clip(u, U[0], U[-1]); i = np.clip(np.searchsorted(U, u) - 1, 0, len(U) - 2); t = (u - np.asarray(U)[i]) / (np.asarray(U)[i + 1] - np.asarray(U)[i]); o = np.zeros((len(u), len(U))); o[np.arange(len(u)), i] = 1 - t; o[np.arange(len(u)), i + 1] += t; return o
def foot(v, w, k, z1=.110):
    S = f'B_{k}_'; f_ = JP[S + 'Foot']; t_ = JP[S + 'Toe0']; fw = un((t_ - f_) * [1, 1, 0]); fo = (v - f_) @ fw; d = np.linalg.norm((t_ - f_)[:2]); tt = ss(d - .022, d + .020, fo) * (v[:, 2] < z1); lo = ss(.150, .070, v[:, 2] + .25 * np.minimum(fo, 0)) * (v[:, 0] * (1 if k == 'L' else -1) > 0); return mixw(w, only(v, **{S + 'Foot': 1 - tt, S + 'Toe0': tt}), lo)
ARMS = [ix[x] for x in names if x[4:] in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist')]; CLAV = [ix['B_L_Clavicle'], ix['B_R_Clavicle']]; HEAD = [ix['B_Neck'], ix['B_Head']]
def noarms(w, clav=1.):
    w = w.copy(); q = w[:, ARMS].sum(1); w[:, ARMS] = 0; q += clav * w[:, CLAV].sum(1); w[:, CLAV] *= 1 - clav; w[:, ix['B_Spine1']] += q; return w
def ring(v, w, s, k=.75):
    """a cord round a limb keeps its shape: its points share most of their weights"""
    for m_ in ([v[:, 0] > 0, v[:, 0] <= 0] if s else [np.ones(len(v), bool)]):
        if m_.any(): w[m_] = mixw(w[m_], np.repeat(w[m_].mean(0)[None], m_.sum(), 0), k)
    return w
LO = sorted([(c[2], n) for n, c in C.items() if n.startswith('Loin')]); LD = np.array([x[0] for x in LO], float); LN = [x[1] for x in LO]
def loin(at):
    """across by the angle between the eight chains, down by their joints; the edge under the ropes belongs to the hips"""
    dg, dr = at[:, 3], at[:, 4]; w = np.zeros((len(at), len(names))); z = BZ - dr; X = np.r_[LD[-1] - 360, LD, LD[0] + 360]; i = np.clip(np.searchsorted(X, dg) - 1, 0, len(X) - 2); t = (dg - X[i]) / (X[i + 1] - X[i]); t = ss(0, 1, t); nn = [LN[-1]] + LN + [LN[0]]
    for a in range(len(at)):
        for c, k in ((nn[i[a]], 1 - t[a]), (nn[i[a] + 1], t[a])):
            p = np.array(C[c][1])[:, 2]; m0, m1 = (p[0] + p[1]) / 2, (p[1] + p[2]) / 2; top = 1 - ss(p[0] + .050, p[0] - .012, z[a]); lo = ss(m0 + .012, m1 - .004, z[a]); w[a, ix['B_Pelvis']] += k * top; w[a, ix[f'B_{c}1']] += k * (1 - top) * (1 - lo); w[a, ix[f'B_{c}2']] += k * (1 - top) * lo
    return w
BZ = 1.000; Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0
for n, (v, f, c) in L.p.items():
    v = np.asarray(v, float); f = tri(f); ed = edges(f); at = AT[n] if n in AT.files else None; b = n
    if b == 'Skin':
        w = limbs(v, smooth(carry(v), ed, 1, .3))
        for k in 'LR': w = foot(v, w, k)
        w = mixw(w, noarms(w, .5), ss(.205, .140, np.abs(v[:, 0])) * (v[:, 2] > 1.08) * .8); w = smooth(w, ed, 1, .3); kt = ss(.455, .395, v[:, 2]) * (np.abs(v[:, 0]) < .40); kc = np.zeros_like(w); kc[v[:, 0] > 0, ix['B_L_Calf']] = 1; kc[v[:, 0] <= 0, ix['B_R_Calf']] = 1; cf = w[:, [ix['B_L_Foot'], ix['B_R_Foot'], ix['B_L_Toe0'], ix['B_R_Toe0']]].sum(1); w = mixw(w, kc, kt * (cf < .02)); near = lambda c, a, b: ss(a, b, np.linalg.norm((np.abs(v) * [1, 0, 1] + v * [0, 1, 0] - c) / [1, 1.15, 1.25], axis=1)); PITC = J['upperarm01.L'][0]
        w = mixw(w, smooth(w, ed, 14, .5), near(PITC + [-.005, .015, -.115], .080, .040)); w = mixw(w, smooth(w, ed, 9, .5), near(PITC + [.015, .03, -.045], .058, .026)); w = mixw(w, smooth(w, ed, 12, .5), near([0, -.02, .880], .075, .038))
    elif b in ('Eye', 'Brow'): w = only(v, B_Head=1.)
    elif b == 'Hair':                                          # on the skull; the lower half on three chains round the back
        t = ss(1.625, 1.530, v[:, 2]); a, l2 = share(-at[:, 3], [-.090, 0., .090]), ss(1.575, 1.490, v[:, 2]); w = only(v, B_Head=1.); q = np.zeros_like(w)
        for i, k in enumerate('ABC'): q[:, ix[f'B_Hair{k}1']] += a[:, i] * (1 - l2); q[:, ix[f'B_Hair{k}2']] += a[:, i] * l2
        w = mixw(w, q, t)
    elif b == 'Whisker':
        t = np.clip(at[:, 4], 0, 1); w = np.zeros((len(v), len(names))); B = share(t, [0, .5, 1.]); s_ = np.where(at[:, 3] > 0, 0, 1)
        for i, k in enumerate('LR'): m_ = s_ == i; w[m_, ix['B_Head']] = B[m_, 0]; w[m_, ix[f'B_Lock{k}1']] = B[m_, 1]; w[m_, ix[f'B_Lock{k}2']] = B[m_, 2]
    elif b == 'NeckCord':
        w = noarms(carry(at[:, :3]), .35); h = w[:, HEAD].sum(1); w[:, HEAD] = 0; w[:, ix['B_Spine1']] += h; w = mixw(w, only(v, B_Spine1=1.), .3); m_ = at[:, 4] > .5      # the stumps hang from it
        for i, k in enumerate('ABC'): q = m_ & (np.abs(at[:, 3] - C['Disc'][i][0]) < 1e-3); d = np.linalg.norm(v[q] - JCH[f'B_Disc{k}'][0], axis=1); w[q] = mixw(only(v[q], B_Spine1=1.), only(v[q], **{f'B_Disc{k}1': 1.}), ss(0, .012, d))
    elif b == 'Disc': w = np.zeros((len(v), len(names))); [w.__setitem__((np.abs(at[:, 3] - C['Disc'][i][0]) < 1e-3, ix[f'B_Disc{k}1']), 1.) for i, k in enumerate('ABC')]
    elif b == 'ArmCord': w = ring(v, limbs(v, carry(v)), 0)
    elif b in ('Wrap', 'WrapCord'):
        w = limbs(v, carry(v)); hd = [ix[x] for x in names if '_Hand' in x or '_Finger' in x]; q = w[:, hd].sum(1); w[:, hd] = 0
        for k, m_ in (('L', v[:, 0] > 0), ('R', v[:, 0] <= 0)): w[m_, ix[f'B_{k}_ForearmTwist']] += q[m_]
    elif b == 'Rope': w = noarms(carry(v)); w = mixw(w, only(v, B_Pelvis=1.), .75)
    elif b in ('Hide', 'HideIn'):                             # lies on the thighs: it goes with the skin under it, most in front; the chains give the rest. The lining takes the weights of the outer side
        if b == 'Hide': bk = ss(95, 130, np.abs(at[:, 3])); g_ = smooth(noarms(carry(v)), ed, 2, .5); fm = .35 + .65 * ss(6, 24, np.abs(at[:, 3])); w = mixw(loin(at), g_, np.interp(at[:, 4], [.02, .06, .12, .26], [0., .97, 1., .97]) * (1 - bk) * fm + np.interp(at[:, 4], [.02, .06, .14, .30], [0., .45, .40, .10]) * bk); _, i0, iv = np.unique(at.round(5), axis=0, return_index=True, return_inverse=True); w = w[i0][np.ravel(iv)]; HW = (v.copy(), w.copy())      # the turned-in edge goes with the edge itself
        else: from scipy.spatial import cKDTree; dq, iq = cKDTree(HW[0]).query(v, 3); kq = 1 / (dq + 1e-7) ** 8; w = (HW[1][iq] * (kq / kq.sum(1)[:, None])[..., None]).sum(1)
    elif b in ('Boot', 'BootCuff', 'BootIn', 'Strap', 'Lace', 'Sole'):
        w = np.zeros((len(v), len(names)))
        for k, m_ in (('L', v[:, 0] > 0), ('R', v[:, 0] <= 0)):
            S = f'B_{k}_'; x = v[m_]; f_, t_ = JP[S + 'Foot'], JP[S + 'Toe0']; fw = un((t_ - f_) * [1, 1, 0]); fo = (x - f_) @ fw; d = np.linalg.norm((t_ - f_)[:2]); y = only(x, **{S + 'Calf': 1.}); an_ = ss(.185, .085, x[:, 2] + .35 * np.minimum(fo - .02, 0) - .25 * np.maximum(fo - .05, 0)); y = mixw(y, only(x, **{S + 'Foot': 1.}), an_ if b != 'Sole' else 1.); tt = ss(d - .022, d + .020, fo) * (x[:, 2] < .110); y = mixw(y, only(x, **{S + 'Toe0': 1.}), tt); w[m_] = y
    else: raise SystemExit('no weights for ' + n)
    assert np.isfinite(w).all() and (w.sum(1) > .5).all(), n
    q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); z = z / z.sum(1)[:, None]; z[z < .01] = 0; w = z / z.sum(1)[:, None]; Vv.append(v); Ff.append(f + o); Pt.append(np.full(len(v), len(PN))); Ww.append(w); PN.append(n); o += len(v)
V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww)); assert np.isfinite(V).all() and np.isfinite(W).all(), 'not finite'; np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Q, parts=np.array(PN), w=W, col=np.array([L.p[n][2] for n in PN]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('RIG', len(names), 'joints', len(F), 'tris', len(V), 'verts')
