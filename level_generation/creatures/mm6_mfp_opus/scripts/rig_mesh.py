"""Step 1i: the game mesh on its skeleton -> work/rig.npz (v, f, part, w, joints). Skin and blouse take the MakeHuman weights; skirt and braid go with their chains, sash and jewellery with what they lie on."""
import skel, sari as SA, hair as HR, blouse as BL
from base import *
L = Mesh.load(P / 'work/low.npz'); _, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; B = Mesh.load(P / 'work/body.npz').p['Body']; rg = np.load(P / 'work/body_rig.npz'); T = Tree(B[0], tri(np.asarray(B[1]))); W0 = np.zeros((len(B[0]), len(names))); JP = {x[0]: x[2] for x in JT}; LU = np.load(P / 'work/low_u.npy')
def to(b):
    s = b[-1] if b[-2:] in ('.L', '.R') else ''; b = b[:-2] if s else b
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: f, k = int(b[6]), int(b[8]); return f'B_{s}_Hand' if f == 1 and k == 1 else f'B_{s}_Finger{f}{min(2, k - 1 if f == 1 else k)}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p) and s: return f'B_{s}_{t}'
    return 'B_Head'
for i, b in enumerate(rg['bn']): W0[:, ix[to(str(b))]] += rg['W'][:, i]
W0 = smooth(W0 / W0.sum(1)[:, None], edges(tri(np.asarray(B[1]))), 2, .4)
def carry(v): _, i, _, w, _ = T.near(v, 1.); assert (i >= 0).all(); return (W0[T.f[i]] * w[..., None]).sum(1)
def only(v, **k): o = np.zeros((len(v), len(names))); [o.__setitem__((slice(None), ix[n]), x) for n, x in k.items()]; return o
def mixw(a, b, t): t = np.asarray(t)[:, None]; return a * (1 - t) + b * t
def limbs(v, w):
    """arms: twist joints share the roll; the elbow bends over 7 cm outside and 17 cm in its crook, so that the skin there does not fold over"""
    for k, sg in (('L', 1), ('R', -1)):
        S = f'B_{k}_'; A = ARM[k]; x, a_, r_ = A.local(v); Le, Lw = A.Le, A.Lw; own = ss(.05, .13, x) * ss(.095, .070, r_) * (v[:, 0] * sg > 0) * ss(Lw + .012, Lw - .022, x); u, f_ = w[:, ix[S + 'UpperArm']].copy(), w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'UpperArm']] = 0; w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += np.where(x < Le, u + f_, 0); w[:, ix[S + 'ForearmTwist']] += np.where(x < Le, 0, u + f_)
        o = only(v); eh = .036 + .050 * ss(-.45, .5, un(v - A.at(x)) @ np.array([-.75 * sg, -.66, 0])); e = ss(-eh, eh, x - Le); tw = np.clip((x - .035) / (Le - .07), 0, 1); o[:, ix[S + 'UpperArmTwist']] = (1 - e) * (1 - tw); o[:, ix[S + 'UpperArm']] = (1 - e) * tw; ft = ss(Le + .06, Lw - .02, x); o[:, ix[S + 'Forearm']] = e * (1 - ft); o[:, ix[S + 'ForearmTwist']] = e * ft; w = mixw(w, o, own)
    return w
def armpit(v, w):
    """the short edges in the fold under the arm take a wide, even share: average over 3 cm, by distance"""
    d, i = cKDTree(v).query(v, k=60); g = np.exp(-(d / .030) ** 2); return (w[i] * g[..., None]).sum(1) / g.sum(1)[:, None]
def across(s, z, S, Z, nm):
    """share between the neighbouring chains and down each"""
    o = np.zeros((len(s), len(names))); i = np.clip(np.searchsorted(S, s) - 1, 0, len(S) - 2); t = np.clip((s - np.asarray(S)[i]) / (np.asarray(S)[i + 1] - np.asarray(S)[i]), 0, 1); t = t * t * (3 - 2 * t)
    for c in range(len(S)):
        sh = np.where(i == c, 1 - t, 0) + np.where(i + 1 == c, t, 0); Zc = Z(c); n = len(Zc) - 1; mid = (np.asarray(Zc[:-1]) + np.asarray(Zc[1:])) / 2; u = np.interp(-z, -mid, np.arange(n)); k = np.minimum(u.astype(int), n - 2); f_ = u - k; f_ = f_ * f_ * (3 - 2 * f_)
        for j in range(n): o[:, ix[f'{nm}{c_names[nm][c]}{j + 1}']] += sh * (np.where(k == j, 1 - f_, 0) + np.where(k + 1 == j, f_, 0))
    return o
c_names = {'B_Skirt': 'ABCDEFGHIJKL'}
def share(u, U):
    """linear shares between neighbouring stations"""
    u = np.clip(u, U[0], U[-1]); i = np.clip(np.searchsorted(U, u) - 1, 0, len(U) - 2); t = (u - np.asarray(U)[i]) / (np.asarray(U)[i + 1] - np.asarray(U)[i]); o = np.zeros((len(u), len(U))); o[np.arange(len(u)), i] = 1 - t; o[np.arange(len(u)), i + 1] += t; return o
def skirtw(u, z):
    z0 = np.r_[skel.ZJ, .30]; mid = -(z0[:-1] + z0[1:]) / 2; a = share(u, skel.UC); b = share(-z, mid); o = np.zeros((len(u), len(names)))
    for c in range(12):
        for j in range(4): o[:, ix[f'B_Skirt{"ABCDEFGHIJKL"[c]}{j + 1}']] = a[:, c] * b[:, j]
    return mixw(o, only(0 * np.c_[u, u, u], B_Pelvis=1.), ss(.845, .915, z))
def braidw(z):
    z = z.copy()
    for r in HR.RINGZ: z = np.where(np.abs(z - r) < .0062, r, z)                  # a gold ring stays a ring
    B_ = np.array(skel.BRZ); mid = np.r_[1.405, (B_[:-1] + B_[1:]) / 2][:]; mid[1] = 1.350; b = share(-z, -mid); o = np.zeros((len(z), len(names))); o[:, ix['B_Head']] = b[:, 0]
    for j in range(5): o[:, ix[f'B_Braid{j + 1}']] = b[:, j + 1]
    return o
def foot(v, w, k, z1=.095):
    S = f'B_{k}_'; f_ = JP[S + 'Foot']; t_ = JP[S + 'Toe0']; fw = un((t_ - f_) * [1, 1, 0]); fo = (v - f_) @ fw; d = np.linalg.norm((t_ - f_)[:2]); tt = ss(d - .018, d + .016, fo) * (v[:, 2] < z1); lo = ss(.112, .058, v[:, 2] + .25 * np.minimum(fo, 0)); o = only(v, **{S + 'Foot': 1 - tt, S + 'Toe0': tt}); return mixw(w, o, lo)
def nearest(v, Q, WQ, m=6, d0=.006): d_, i_ = cKDTree(Q).query(v, k=m); g_ = 1 / (d_ + d0) ** 2; return (WQ[i_] * g_[..., None]).sum(1) / g_.sum(1)[:, None]
def rigid(v, w, size):
    """pieces of `size` vertices each move whole"""
    q = w.reshape(-1, size, w.shape[1]).mean(1); return np.repeat(q, size, 0)
HZ = J['head'][2]; headw = lambda v, w: mixw(w, only(v, B_Head=1.), ss(HZ - .040, HZ - .015, v[:, 2] - .55 * np.maximum(v[:, 1] + .075, 0)))
def ribs(v, f):
    """share of the ribs over an arm's pull: the ring of the blouse between armpits and hem, told from the sleeves by its connections"""
    import scipy.sparse as sp
    for zc in np.arange(1.24, 1.10, -.003):
        g = f[(v[f][:, :, 2] < zc).all(1)]; e = edges(g); _, lb = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)), e.T), (len(v),) * 2)); mid = np.flatnonzero((np.abs(v[:, 0]) < .03) & (v[:, 2] < 1.12)); t = np.isin(lb, np.unique(lb[mid])) & np.isin(np.arange(len(v)), g)
        if np.abs(v[t, 0]).max() < .165: break
    print('blouse: armpits at', round(float(zc), 3)); return t * ss(zc + .006, zc - .060, v[:, 2])
Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0; TW = None
for n, (v, f, c) in L.p.items():
    v = np.asarray(v); f = tri(np.asarray(f)); k = n[-1] if n[-2:] in ('.L', '.R') else ''; S = f'B_{k}_'; b = n.split('.')[0]; ed = edges(f)
    if b in ('Eye', 'Chain', 'Drops', 'Parting', 'Pendant', 'PendantDrop', 'NoseRing'): w = only(v, B_Head=1.)
    elif b == 'Hair':                                          # its rim goes with the skin it sits on, so that the nape never opens when the neck bends
        he = {(int(a), int(b_)) for t_ in f for a, b_ in ((t_[0], t_[1]), (t_[1], t_[2]), (t_[2], t_[0]))}; rim = sorted({a for a, b_ in he if (b_, a) not in he}); dr = cKDTree(v[rim]).query(v)[0]; w = mixw(only(v, B_Head=1.), nearest(v, *HWL, 3, .002), ss(.045, .010, dr))
    elif b == 'Earrings': m_ = len(v) // 2; w = only(v); w[:m_, ix['B_EarL1']] = 1; w[m_:, ix['B_EarR1']] = 1
    elif b == 'Head': w = headw(v, smooth(carry(v), ed, 2, .4)); q = w[:, [ix['B_L_UpperArm'], ix['B_R_UpperArm']]].sum(1); w[:, [ix['B_L_UpperArm'], ix['B_R_UpperArm']]] = 0; w[:, ix['B_Spine1']] += q
    elif b == 'Arm':
        w = limbs(v, carry(v))
    elif b == 'Leg': w = foot(v, smooth(carry(v), ed, 2, .4), k)
    elif b == 'Belly': w = smooth(carry(v), ed, 3, .4); AW = [ix[x] for x in names if 'Arm' in x or 'arm' in x or 'Clav' in x]; q = w[:, AW].sum(1); w[:, AW] = 0; w[:, ix['B_Spine1']] += q
    elif b == 'Blouse':
        if n == 'Blouse': w = limbs(v, carry(v)); w = smooth(w, ed, 3, .4); w = mixw(w, armpit(v, w), np.exp(-((np.abs(v[:, 0]) - .128) ** 2 + (v[:, 1] / 2.4) ** 2 + (v[:, 2] - 1.205) ** 2) / .060 ** 2)); AW = [ix[x] for x in names if x[4:] in ('UpperArm', 'UpperArmTwist', 'Clavicle')]; tk = ribs(v, f); q = w[:, AW].sum(1) * tk; w[:, AW] *= (1 - tk)[:, None]; w[:, ix['B_Spine1']] += q; TW = (v, w)      # the hem and the coins stay on the ribs when an arm goes up
        else: w = TW[1][cKDTree(TW[0]).query(v)[1]]
    elif b == 'Skirt':
        if n == 'Skirt': u, z = np.repeat(LU, len(v) // len(LU)), v[:, 2]
        elif n == 'Skirt.lining': u, z = np.repeat(LU, len(v) // len(LU)), v[:, 2]
        else: u, z = np.where(np.arange(len(v)) < len(v) // 2, 0., LU[-1]), v[:, 2]
        w = skirtw(u, z)
    elif b == 'Waistband': q = ss(.925, .970, v[:, 2]) * .45; w = only(v, B_Pelvis=1 - q, B_Spine=q)
    elif b == 'Sash':
        w = nearest(v, *SQ, 10, .010); m_ = 10; w = w.reshape(-1, m_, w.shape[1]); w = np.repeat(w.mean(1, keepdims=True), m_, 1) * .65 + w * .35
        for _ in range(3): w = .5 * w + .25 * (np.roll(w, 1, 0) + np.roll(w, -1, 0))
        w = w.reshape(-1, w.shape[2])
        for q in 'LR':
            for y in ('UpperArm', 'UpperArmTwist'): i_ = ix[f'B_{q}_{y}']; w[:, ix[f'B_{q}_Clavicle']] += w[:, i_] * .8; w[:, ix['B_Spine1']] += w[:, i_] * .2; w[:, i_] = 0
    elif b in ('Braid', 'BraidRings'): w = braidw(v[:, 2])
    elif b == 'Necklace': w = nearest(v, *TW, 2, .002); w = rigid(v, w, 4)
    elif b == 'Coins': w = rigid(v, nearest(v, *TW, 3, .004), 14 if len(v) % 14 == 0 else len(v) // 18)
    elif b == 'Bangle0' or b.startswith('Bangle'): w = only(v, **{S + 'ForearmTwist': 1.})
    elif b.startswith('Anklet'): w = only(v, **{S + 'Calf': 1.})
    elif b == 'Sandal': w = foot(v, only(v, **{S + 'Foot': 1.}), k, 9.)
    if n == 'Head': HWL = (v, w)
    if n == 'Belly': BWL = (v, w)
    if n == 'Waistband': SQ = [np.vstack([TW[0], BWL[0], v]), np.vstack([TW[1], BWL[1], w])]
    q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); z[z < .01] = 0; w = z / z.sum(1)[:, None]; Vv.append(v); Ff.append(f + o); Pt.append(np.full(len(v), len(PN))); Ww.append(w); PN.append(n); o += len(v)
V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww)); 
_s = Q == PN.index('Sash'); _t = cKDTree(V[_s])                # the blouse under the sash goes with it, so that it never comes through when the shoulder rises
for n in PN:
    if n.startswith('Blouse') or n == 'Necklace':
        i = np.flatnonzero((Q == PN.index(n)) & (V[:, 2] > 1.11)); w = mixw(W[i], nearest(V[i], V[_s], W[_s], 6, .006), 1 - ss(.012, .050, _t.query(V[i])[0]))
        if n == 'Necklace': w = rigid(V[i], w, 4)
        q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); W[i] = z / z.sum(1)[:, None]
pos = np.array([x[2] for x in JT])
np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Q, parts=np.array(PN), w=W, col=np.array([L.p[n][2] for n in PN]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('RIG', len(names), 'joints', len(F), 'tris', len(V), 'verts')
