"""Step 7: the game mesh on its skeleton -> work/rig.npz (v, f, part, w, joints)."""
import skel
from limb import *
L = Mesh.load(P / 'work/low.npz'); J, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; JP = {x[0]: x[2] for x in JT}; d = np.load(P / 'work/skin.npz'); T = Tree(d['v'], d['f']); W0 = np.zeros((len(d['v']), len(names))); anchor = json.loads((P / 'work/parts.json').read_text())
def to(b):
    s = b[-1] if b[-2:] in ('.L', '.R') else ''; b = b[:-2] if s else b
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04',): return 'B_Spine'
    if b in ('spine03',): return 'B_Spine1'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine2'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: return f'B_{s}_Finger{b[6]}{b[8]}'
    if b in ('jaw', 'special04', 'oris01', 'oris02', 'oris06', 'oris07') and (s or b != 'oris06') or b.startswith('tongue'): return 'B_Jaw'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p) and s: return f'B_{s}_{t}'
    return 'B_Head'
for i, b in enumerate(d['bn']): W0[:, ix[to(str(b))]] += d['W'][:, i]
none = W0.sum(1) < .2; W0[none, ix['B_Pelvis']] = 1.; W0 /= W0.sum(1)[:, None]; TS, PART = d['ts'], d['part']; tl = skel.tail_axis()[1][-1]; tj = skel.tail_s(tl)
def hat(x, P_):
    """share of the joints at places P_ for a point at x: full in the middle of its own bone"""
    m = (np.array(P_[1:]) + np.array(P_[:-1])) / 2; x = np.clip(x, m[0], m[-1]); i = np.clip(np.searchsorted(m, x) - 1, 0, len(m) - 2); t = (x - m[i]) / (m[i + 1] - m[i]); t = t * t * (3 - 2 * t) * .5 + t * .5; o = np.zeros((len(x), len(m))); o[np.arange(len(x)), i] = 1 - t; o[np.arange(len(x)), i + 1] += t; return o
W0 = smooth(W0, edges(d['f']), 10, .5)
PIT = 26; ARM = {}
for k in 'LR': s, e, w = (J[b + '.' + k][0] for b in ('upperarm01', 'lowerarm01', 'wrist')); A = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.10); A.Le, A.Lw = np.linalg.norm(e - s), np.linalg.norm(e - s) + np.linalg.norm(w - e); ARM[k] = A
def carry(v, A=None): _, i, _, w, _ = T.near(v, 1.); A = W0 if A is None else A; return (A[T.f[i]] * (w[..., None] if A.ndim > 1 else w)).sum(1)
def only(v, **k): o = np.zeros((len(v), len(names))); [o.__setitem__((slice(None), ix[n]), x) for n, x in k.items()]; return o
def mixw(a, b, t): t = np.broadcast_to(np.asarray(t, float), len(a))[:, None]; return a * (1 - t) + b * t
def limbs(v, w):
    """arms: twist joints share the roll; the elbow bends wide in its crook"""
    for k, sg in (('L', 1), ('R', -1)):
        S = f'B_{k}_'; A = ARM[k]; x, a_, r_ = A.local(v); Le, Lw = A.Le, A.Lw; own = ss(.05, .13, x) * ss(.115, .090, r_) * (v[:, 0] * sg > 0) * ss(Lw + .012, Lw - .022, x); u, f_ = w[:, ix[S + 'UpperArm']].copy(), w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'UpperArm']] = 0; w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += np.where(x < Le, u + f_, 0); w[:, ix[S + 'ForearmTwist']] += np.where(x < Le, 0, u + f_)
        o = only(v); eh = .042 + .050 * ss(-.45, .5, un(v - A.at(x)) @ np.array([-.75 * sg, -.66, 0])); e = ss(-eh, eh, x - Le); tw = np.clip((x - .035) / (Le - .07), 0, 1); o[:, ix[S + 'UpperArmTwist']] = (1 - e) * (1 - tw); o[:, ix[S + 'UpperArm']] = (1 - e) * tw; ft = ss(Le + .06, Lw - .02, x); o[:, ix[S + 'Forearm']] = e * (1 - ft); o[:, ix[S + 'ForearmTwist']] = e * ft; w = mixw(w, o, own)
    return w
def foot(v, w, k):
    S = f'B_{k}_'; f_, t_ = JP[S + 'Foot'], JP[S + 'Toe0']; fw = un((t_ - f_) * [1, 1, 0]); on = (v[:, 0] * (1 if k == 'L' else -1) > .03); fo = (v - f_) @ fw; tt = ss(np.linalg.norm((t_ - f_)[:2]) - .050, np.linalg.norm((t_ - f_)[:2]) + .024, fo) * (v[:, 2] < .115); lo = ss(.205, .065, v[:, 2] + .10 * np.minimum(fo, 0) - .30 * np.maximum(fo, 0)) * on; hi = ss(.36, .27, v[:, 2]) * on; w = mixw(w, only(v, **{S + 'Calf': 1.}), hi); return mixw(w, only(v, **{S + 'Foot': 1 - tt, S + 'Toe0': tt}), lo)
ARMS = [ix[x] for x in names if x[4:] in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist')]; CLAV = [ix['B_L_Clavicle'], ix['B_R_Clavicle']]
def noarms(w, clav=1.): w = w.copy(); q = w[:, ARMS].sum(1); w[:, ARMS] = 0; q += clav * w[:, CLAV].sum(1); w[:, CLAV] *= 1 - clav; w[:, ix['B_Spine2']] += q; return w
def tail(v, w):
    ts = carry(v, np.maximum(TS, -.02)); H = hat(ts, np.r_[-tj[1] * .4, tj, tl + .1]); o = np.zeros((len(v), len(names))); o[:, ix['B_Pelvis']] = H[:, 0]; [o.__setitem__((slice(None), ix[f'B_Tail{i + 1}']), H[:, i + 1]) for i in range(skel.NT + 1)]; return mixw(w, o, ss(-.005, .05, ts))
def rigid(v, b): return only(v, **{b: 1.})
if __name__ == '__main__':
    Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0
    for n, (v, f, c) in L.p.items():
        v = np.asarray(v, float); f = tri(f); ed = edges(f); a = anchor.get(n, '')
        if n == 'Skin':
            w = limbs(v, smooth(carry(v), ed, 1, .3))
            for k in 'LR': w = foot(v, w, k)
            w = mixw(w, noarms(w, .5), ss(.165, .120, np.abs(v[:, 0])) * (v[:, 2] > 1.08) * .8); w = tail(v, w); w = smooth(w, ed, 1, .3); near = lambda c, a, b: ss(a, b, np.linalg.norm((np.abs(v) * [1, 0, 1] + v * [0, 1, 0] - c) / [1, 1.15, 1.25], axis=1)); sh = JP['B_L_UpperArm']
            w = mixw(w, smooth(w, ed, 14, .5), near([.205, .012, sh[2] - .075], .080, .040)); w = mixw(w, smooth(w, ed, 9, .5), near([sh[0] - .01, .028, sh[2]], .060, .028)); w = mixw(w, smooth(w, ed, 12, .5), near([0, -.03, JP['B_L_Thigh'][2] - .06], .080, .040))
        elif n == 'TailArrow': w = rigid(v, f'B_Tail{skel.NT + 1}')
        elif n == 'Goatee': c_ = np.array([JP[f'B_Goatee{i}'] for i in (1, 2, 3)]); z = v[:, 2]; m = [c_[0, 2] + .004, (c_[0, 2] + c_[1, 2]) / 2, (c_[1, 2] + c_[2, 2]) / 2, c_[2, 2] - .02]; t = np.interp(-z, -np.array(m), [0, 1, 2, 3]); w = np.zeros((len(v), len(names))); K = ['B_Jaw', 'B_Goatee1', 'B_Goatee2', 'B_Goatee3']; [w.__setitem__((slice(None), ix[k]), np.clip(1 - np.abs(t - i), 0, 1)) for i, k in enumerate(K)]
        elif n.startswith('Claw'): w = rigid(v, f'B_{n[-1]}_Finger{n[4]}3')
        elif n.startswith('ToeClaw'): w = rigid(v, f'B_{n[-1]}_Toe0')
        elif n.startswith('HeelSpur'): w = rigid(v, f'B_{n[-1]}_Foot')
        elif a in ('head', 'jaw'): w = rigid(v, 'B_Head' if a == 'head' else 'B_Jaw')
        else:                      # spikes go with the skin at their root, as one piece
            q = v[:max(3, len(v) // 6)].mean(0)[None]; b = carry(q); b = limbs(q, b); b[b < .08] = 0; w = np.repeat(b, len(v), 0)
        assert np.isfinite(w).all() and w.sum(1).min() > .01, n
        q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); z[z < .01] = 0; w = z / z.sum(1)[:, None]; Vv.append(v); Ff.append(f + o); Pt.append(np.full(len(v), len(PN))); Ww.append(w); PN.append(n); o += len(v)
    V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww)); np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Q, parts=np.array(PN), w=W, col=np.array([L.p[n][2] for n in PN]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('RIG', len(names), 'joints', len(F), 'tris', len(V), 'verts')
