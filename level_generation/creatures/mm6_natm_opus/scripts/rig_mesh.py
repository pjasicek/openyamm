"""Step 5: the game mesh on its skeleton -> work/rig.npz (v, f, part, w, joints)."""
import skel
from limb import *
from scipy.spatial import cKDTree
L = Mesh.load(P / 'work/low.npz'); J, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; JP = {x[0]: x[2] for x in JT}; S0 = Mesh.load(P / 'work/skin.npz').p['Skin']; sw = np.load(P / 'work/skin_w.npz'); T = Tree(S0[0], tri(S0[1])); AT = np.load(P / 'work/gear_at.npz'); C = json.loads((P / 'work/chains.json').read_text()); W0 = np.zeros((len(S0[0]), len(names)))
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
for k in 'LR': s, e, w = (J[b + '.' + k][0] for b in ('upperarm01', 'lowerarm01', 'wrist')); A = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.08); A.Le, A.Lw = np.linalg.norm(e - s), np.linalg.norm(e - s) + np.linalg.norm(w - e); ARM[k] = A
def carry(v): _, i, _, w, _ = T.near(v, 1.); return (W0[T.f[i]] * w[..., None]).sum(1)
def only(v, **k): o = np.zeros((len(v), len(names))); [o.__setitem__((slice(None), ix[n]), x) for n, x in k.items()]; return o
def mixw(a, b, t): t = np.broadcast_to(np.asarray(t, float), len(a))[:, None]; return a * (1 - t) + b * t
def limbs(v, w):
    """arms: twist joints share the roll; the elbow bends wide in its crook"""
    for k, sg in (('L', 1), ('R', -1)):
        S = f'B_{k}_'; A = ARM[k]; x, a_, r_ = A.local(v); Le, Lw = A.Le, A.Lw; own = ss(.05, .13, x) * ss(.095, .070, r_) * (v[:, 0] * sg > 0) * ss(Lw + .012, Lw - .022, x); u, f_ = w[:, ix[S + 'UpperArm']].copy(), w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'UpperArm']] = 0; w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += np.where(x < Le, u + f_, 0); w[:, ix[S + 'ForearmTwist']] += np.where(x < Le, 0, u + f_)
        o = only(v); eh = .036 + .050 * ss(-.45, .5, un(v - A.at(x)) @ np.array([-.75 * sg, -.66, 0])); e = ss(-eh, eh, x - Le); tw = np.clip((x - .035) / (Le - .07), 0, 1); o[:, ix[S + 'UpperArmTwist']] = (1 - e) * (1 - tw); o[:, ix[S + 'UpperArm']] = (1 - e) * tw; ft = ss(Le + .06, Lw - .02, x); o[:, ix[S + 'Forearm']] = e * (1 - ft); o[:, ix[S + 'ForearmTwist']] = e * ft; w = mixw(w, o, own)
    return w
def share(u, U):
    u = np.clip(u, U[0], U[-1]); i = np.clip(np.searchsorted(U, u) - 1, 0, len(U) - 2); t = (u - np.asarray(U)[i]) / (np.asarray(U)[i + 1] - np.asarray(U)[i]); o = np.zeros((len(u), len(U))); o[np.arange(len(u)), i] = 1 - t; o[np.arange(len(u)), i + 1] += t; return o
def foot(v, w, k, z1=.095):
    S = f'B_{k}_'; f_ = JP[S + 'Foot']; t_ = JP[S + 'Toe0']; fw = un((t_ - f_) * [1, 1, 0]); fo = (v - f_) @ fw; d = np.linalg.norm((t_ - f_)[:2]); tt = ss(d - .018, d + .016, fo) * (v[:, 2] < z1); lo = ss(.125, .060, v[:, 2] + .25 * np.minimum(fo, 0)) * (v[:, 0] * (1 if k == 'L' else -1) > 0); return mixw(w, only(v, **{S + 'Foot': 1 - tt, S + 'Toe0': tt}), lo)
ARMS = [ix[x] for x in names if x[4:] in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist')]; CLAV = [ix['B_L_Clavicle'], ix['B_R_Clavicle']]
def noarms(w, clav=1.):
    w = w.copy(); q = w[:, ARMS].sum(1); w[:, ARMS] = 0; q += clav * w[:, CLAV].sum(1); w[:, CLAV] *= 1 - clav; w[:, ix['B_Spine1']] += q; return w
def chainw(uv, us, ts, nm, top, wtop):
    """across by the chains, down by their joints; above the first joint the body"""
    K = 'ABCDE'[:len(us)]; mid = np.r_[top, [(a + b) / 2 for a, b in zip(ts[:-1], ts[1:])]]; a, b = share(uv[:, 0], us), share(uv[:, 1], mid); o = wtop * b[:, :1]
    for i, c in enumerate(K):
        for j in range(len(ts) - 1): o[:, ix[f'{nm}{c}{j + 1}']] += a[:, i] * b[:, j + 1]
    return o
Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0
for n, (v, f, c) in L.p.items():
    v = np.asarray(v, float); f = tri(f); ed = edges(f); b = n.split('.')[0]; k = n[-1]; at = AT[n] if n in AT.files else None
    if b == 'Skin':
        w = limbs(v, smooth(carry(v), ed, 1, .3))
        for k in 'LR': w = foot(v, w, k)
        w = mixw(w, noarms(w, .5), ss(.165, .120, np.abs(v[:, 0])) * (v[:, 2] > 1.08) * .8); w = smooth(w, ed, 1, .3)
        near = lambda c, a, b: ss(a, b, np.linalg.norm((np.abs(v) * [1, 0, 1] + v * [0, 1, 0] - c) / [1, 1.15, 1.25], axis=1))
        w = mixw(w, smooth(w, ed, 14, .5), near([.190, .012, 1.200], .064, .032)); w = mixw(w, smooth(w, ed, 9, .5), near([.204, .028, 1.268], .046, .020)); w = mixw(w, smooth(w, ed, 12, .5), near([0, -.03, .832], .060, .030))      # the armpit: arm and chest share the skin below it and in the crease
    elif b == 'Eye': w = only(v, B_Head=1.)
    elif b in ('Cape', 'CapeUnder'): top = mixw(only(v, B_Spine1=1.), carry(at[:, :3]), .35); top = noarms(top, .3); w = chainw(at[:, 3:], C['CU'], C['CT'], 'B_Cape', .01, top); hd = np.array([JP[f'B_Cape{c}1'] for c in 'ABCDE']); w = mixw(top, w, ss(-.002, .060, np.interp(v[:, 0], hd[:, 0], hd[:, 2]) - v[:, 2]))      # what lies above the chains' heads stays on the shoulders, otherwise it swings forward into the neck when the cape swings back
    elif b == 'Collar': w = noarms(carry(at[:, :3]), .45); nk = ix['B_Neck']; h = w[:, nk] + w[:, ix['B_Head']]; w[:, [nk, ix['B_Head']]] = 0; w[:, ix['B_Spine1']] += h * .75; w[:, nk] += h * .25; w = mixw(w, only(v, B_Spine1=1.), .35)
    elif b in ('Necklace', 'NecklaceCord'): w = noarms(carry(at[:, :3]), .3); w = mixw(w, only(v, B_Spine1=1.), .3)
    elif b == 'HipFur': w = mixw(mixw(carry(at[:, :3]), only(v, B_Pelvis=1.), .6), carry(v), np.clip(at[:, 4], 0, 1) * (.85 - .25 * np.exp(-(v[:, 0] / .05) ** 2))); th = [ix[x] for x in ('B_L_Thigh', 'B_R_Thigh')]; cut = w[:, th] * (1 - .55 * ss(.015, .085, np.abs(v[:, 0])))[:, None]; w[:, th] -= cut; w[:, ix['B_Pelvis']] += cut.sum(1)      # the tuft in the middle belongs to neither leg
    elif b in ('HipCord', 'HipBead'): S = np.where(at[:, 0] > 0, 1, 0); B = share(at[:, 4], [.0, .3, .75]); w = np.zeros((len(v), len(names))); [w.__setitem__((S == q, ix[f'B_{s}_Thigh']), B[S == q, 0]) for q, s in ((1, 'L'), (0, 'R'))]; [w.__setitem__((S == q, ix[f'B_Cord{s}{j}']), B[S == q, j]) for q, s in ((1, 'L'), (0, 'R')) for j in (1, 2)]
    elif b == 'Loin':
        bk = at[:, 4] > 1.5; w = np.zeros((len(v), len(names)))
        for q, nm, o_ in ((~bk, 'B_LoinF', 0), (bk, 'B_LoinB', 2)): w[q] = chainw(at[q][:, 3:] - [0, o_], C['LU'], C['LV'], nm, .05, only(v[q], B_Pelvis=1.) if o_ else sum(share(at[q][:, 3] - o_ * 0, C['LU'])[:, i_:i_ + 1] * only(v[q], **{f'{nm}{c_}1': 1.}) for i_, c_ in enumerate('ABC')))      # behind it is sewn to the belt; in front the upper edge goes with the chains' heads, which sim.py keeps in front of the thighs
    elif b == 'ArmBand':
        w = limbs(v, carry(v)); 
        for s in (1, -1): m_ = v[:, 0] * s > 0; w[m_] = mixw(w[m_], np.repeat(w[m_].mean(0)[None], m_.sum(), 0), .7)
    elif b == 'Legging': w = np.where((v[:, 0] > 0)[:, None], only(v, B_L_Calf=1.), only(v, B_R_Calf=1.))
    elif b.startswith('Tassel'): sp = JP['Spear']; d = sp[2] - v[:, 2]; B = share(d, [.012, .045, .085, .17]); w = np.zeros((len(v), len(names))); w[:, ix['Spear']] = B[:, 0]; [w.__setitem__((slice(None), ix[f'B_{b}{j}']), B[:, j]) for j in (1, 2, 3)]
    assert np.isfinite(w).all(), n
    q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); z[z < .01] = 0; w = z / z.sum(1)[:, None]; Vv.append(v); Ff.append(f + o); Pt.append(np.full(len(v), len(PN))); Ww.append(w); PN.append(n); o += len(v)
V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww)); assert np.isfinite(V).all() and np.isfinite(W).all(), 'not finite'; np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Q, parts=np.array(PN), w=W, col=np.array([L.p[n][2] for n in PN]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('RIG', len(names), 'joints', len(F), 'tris', len(V), 'verts')
