"""Step 1i: the game mesh on its skeleton -> work/rig.npz (v, f, part, w, joints). Skin takes the body's own weights; armour and belt stay rigid or follow the skin below, scale pieces, hair and sheaths go with their chains."""
import skel, suit as SU, hair as HR
from suit import *
from scipy.spatial import cKDTree
L = Mesh.load(P / 'work/low.npz'); _, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; B = Mesh.load(P / 'work/body.npz').p['Body']; rg = np.load(P / 'work/body_rig.npz'); T = Tree(B[0], tri(np.asarray(B[1]))); W0 = np.zeros((len(B[0]), len(names))); JP = {x[0]: x[2] for x in JT}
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
        o = only(v); eh = .036 + .050 * ss(-.45, .5, un(v - A.at(x)) @ np.array([-.75 * sg, -.66, 0])); e = ss(-eh, eh, x - Le); tw = np.clip((x - .035) / (Le - .07), 0, 1); ea, ef = np.maximum(1 - 2 * e, 0), np.maximum(2 * e - 1, 0); o[:, ix[S + 'Elbow']] = 1 - ea - ef; o[:, ix[S + 'UpperArmTwist']] = ea * (1 - tw); o[:, ix[S + 'UpperArm']] = ea * tw; ft = ss(Le + .06, Lw - .02, x); o[:, ix[S + 'Forearm']] = ef * (1 - ft); o[:, ix[S + 'ForearmTwist']] = ef * ft; w = mixw(w, o, own)
    return w
def armpit(v, w):
    """the short edges in the fold under the arm take a wide, even share: average over 3 cm, by distance"""
    d, i = cKDTree(v).query(v, k=110); g = np.exp(-(d / .040) ** 2); return (w[i] * g[..., None]).sum(1) / g.sum(1)[:, None]
def share(u, U):
    """linear shares between neighbouring stations"""
    u = np.clip(u, U[0], U[-1]); i = np.clip(np.searchsorted(U, u) - 1, 0, len(U) - 2); t = (u - np.asarray(U)[i]) / (np.asarray(U)[i + 1] - np.asarray(U)[i]); o = np.zeros((len(u), len(U))); o[np.arange(len(u)), i] = 1 - t; o[np.arange(len(u)), i + 1] += t; return o
def foot(v, w, k, z1=.095):
    S = f'B_{k}_'; f_ = JP[S + 'Foot']; t_ = JP[S + 'Toe0']; fw = un((t_ - f_) * [1, 1, 0]); fo = (v - f_) @ fw; d = np.linalg.norm((t_ - f_)[:2]); tt = ss(d - .018, d + .016, fo) * (v[:, 2] < z1); lo = ss(.112, .058, v[:, 2] + .25 * np.minimum(fo, 0)); o = only(v, **{S + 'Foot': 1 - tt, S + 'Toe0': tt}); return mixw(w, o, lo)
def nearest(v, Q, WQ, m=6, d0=.006): d_, i_ = cKDTree(Q).query(v, k=m); g_ = 1 / (d_ + d0) ** 2; return (WQ[i_] * g_[..., None]).sum(1) / g_.sum(1)[:, None]
def rigid(v, w, size):
    """pieces of `size` vertices each move whole"""
    q = w.reshape(-1, size, w.shape[1]).mean(1); return np.repeat(q, size, 0)
HZ = J['head'][2]; headw = lambda v, w: mixw(w, only(v, B_Head=1.), ss(HZ - .040, HZ - .015, v[:, 2] - .55 * np.maximum(v[:, 1] + .075, 0)))

ARMS = [ix[x] for x in names if x[4:] in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Elbow')]; CLAV = [ix['B_L_Clavicle'], ix['B_R_Clavicle']]
def noarms(w, clav=1.):
    """the pull of the arms goes to the ribs"""
    w = w.copy(); q = w[:, ARMS].sum(1); w[:, ARMS] = 0; q += clav * w[:, CLAV].sum(1); w[:, CLAV] *= 1 - clav; w[:, ix['B_Spine1']] += q; return w
def flapw(v, front, two=False):
    """across by the chains, down by their joints; the top edge belongs to the hips"""
    h_ = len(v) // 2 if two else 0; US, TS, nm = (skel.FU, skel.FT, 'B_FlapF') if front else (skel.BU, skel.BT_, 'B_FlapB'); W_ = SU.FW if front else SU.BWD; u = np.clip(v[:, 0] / np.maximum(W_(v[:, 2]), .02), -1, 1); zs = np.array([[JP[f'{nm}{c}{j}'][2] for j in (1, 2, 3)] for c in 'ABC'[:len(US)]]).mean(0); z3 = SU.FZ[1] if front else SU.BZ[1]; Z = np.r_[zs, z3]; mid = -(Z[:-1] + Z[1:]) / 2; a = share(u, US); b = share(-v[:, 2], np.r_[-zs[0] + .004, mid]); o = np.zeros((len(v), len(names))); o[:, ix['B_Pelvis']] = b[:, 0] * .7; o[:, ix['B_Spine']] = b[:, 0] * .3      # the top edge goes with the belt over it
    for i, c in enumerate('ABC'[:len(US)]):
        for j in range(3): o[:, ix[f'{nm}{c}{j + 1}']] += a[:, i] * b[:, j + 1]
    if two: C_ = 5 if front else 7; o[:C_] = 0; o[:C_, ix['B_Pelvis']] = .7; o[:C_, ix['B_Spine']] = .3      # the top row lies just under the belt's lower edge and goes with it
    if two: o[h_:] = o[:h_]                                    # the inner face moves exactly like the outer one
    return o
def noneck(v, w):
    """the turn of the neck stays in the neck: the skin under the shoulder plates belongs to the ribs"""
    r_ = np.hypot(v[:, 0], v[:, 1] + .015); k_ = ss(.062, .098, r_) * (v[:, 2] < 1.46); w = w.copy(); j_ = [ix['B_Neck'], ix['B_Head']]; q = w[:, j_].sum(1) * k_; w[:, j_] *= (1 - k_)[:, None]; w[:, ix['B_Spine1']] += q; return w
HB_ = np.array([[*JP['B_Hair' + k + '1'][:2]] for k in skel.HA]); HK = list(skel.HA)
def hairw(v):
    """down to the ears with the head; the curtain on its nearest chains; the ends rest on the shoulders and go with them in part, so that a turned head does not drag them through the plates"""
    d = np.linalg.norm(v[:, None, :2] - HB_[None], axis=2); g = 1 / (d + .018) ** 3; g /= g.sum(1)[:, None]; z = v[:, 2]; o = np.zeros((len(v), len(names))); a = ss(1.525, 1.455, z); b = ss(1.455, 1.385, z); o[:, ix['B_Head']] = 1 - a; s_ = HOLD * ss(1.485, 1.395, z)
    for i, k in enumerate(HK): o[:, ix[f'B_Hair{k}1']] = g[:, i] * a * (1 - b); o[:, ix[f'B_Hair{k}2']] = g[:, i] * a * b
    return mixw(o, only(v, B_Spine1=1.), s_)
HOLD = .55
Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0; BW = None; NK = SU.NC
ORDER = ['Body'] + [n for n in L.p if n != 'Body']
for n in ORDER:
    v, f, c = L.p[n]; v = np.asarray(v); f = tri(np.asarray(f)); k = n[-1] if n[-2:] in ('.L', '.R') else ''; S = f'B_{k}_'; b = n.split('.')[0]; ed = edges(f)
    if b == 'Body':
        w = limbs(v, smooth(carry(v), ed, 1, .3)); an = np.arctan2(v[:, 0], -(v[:, 1] - np.interp(v[:, 2], TR.z, TR.yc))); near = np.where(np.abs(v[:, 0]) < .172, np.maximum(ss(C_BOT(an) - .035, C_BOT(an), v[:, 2]) * ss(C_TOP(an) + .030, C_TOP(an) + .002, v[:, 2]), 0), 0) * (v[:, 2] > 1.0) * np.prod([1 - ss(.045, .078, q_[0]) * ss(.080, .062, q_[2]) for q_ in (ARM[k_].local(v) for k_ in 'LR')], 0); w = mixw(w, noarms(w), near)
        bl = ss(B_Z(an) + B_H(an) + .03, B_Z(an) + B_H(an), v[:, 2]) * ss(B_Z(an) - B_H(an) - .03, B_Z(an) - B_H(an), v[:, 2]); w = mixw(w, only(v, B_Pelvis=.7, B_Spine=.3), bl * .8 * (w[:, ARMS].sum(1) < .05)); w = smooth(w, ed, 1, .3); pit = np.maximum(*[np.exp(-(np.linalg.norm(v - [s_ * .155, .005, 1.275], axis=1) / .070) ** 2) for s_ in (1, -1)]); w = mixw(w, armpit(v, w), .95 * pit); w = noneck(v, w); BW = (v, w)
    elif b in ('Eye', 'Circlet', 'CircletStones'): w = only(v, B_Head=1.)
    elif b == 'Head': w = headw(v, noarms(smooth(carry(v), ed, 2, .4))); rim = ss(NK[2] + .026, NK[2] + .004, v[:, 2] - (v[:, 1] - NK[1]) * math.tan(SU._nt)); w = mixw(w, nearest(v, *BW, 4, .003), rim)
    elif b == 'Glove' and '.lining' in n: w = None
    elif b == 'Glove': w = limbs(v, carry(v)); w = mixw(w, nearest(v, *BW, 4, .003), np.maximum(ss(.030, .004, ARM[k].local(v)[0] - GL[k]), .9 * np.exp(-(np.linalg.norm(v - [.155, .005, 1.265], axis=1) / .065) ** 2)) if k == 'L' else 0 * v[:, 0])
    elif b == 'Cuirass': w = noarms(smooth(carry(v), ed, 4, .5)); w = mixw(w, only(v, B_Spine1=1.), .35 + 0 * v[:, 0])
    elif b in ('Stud',): w = only(v, B_Spine1=1.)
    elif b in ('StrapF', 'StrapB'): w = only(v, **{'B_Spine1': .70, f'B_{k}_Clavicle': .30})
    elif b == 'Pad': w = only(v, **{f'B_Pad_{k}': 1.})
    elif b in ('Choker', 'ChokerStone'): w = nearest(v, *BW, 6, .006); w = noarms(w); w = mixw(w, np.repeat(w.mean(0)[None], len(v), 0), .5 + 0 * v[:, 0])
    elif b in ('Belt', 'Buckle'): w = only(v, B_Pelvis=.7, B_Spine=.3)
    elif b == 'HipStrap': w = only(v, B_Pelvis=1.)
    elif b in ('FlapF', 'FlapB') and '.rim' in n: i = PN.index(b); _, s_, t_ = SU.flap_edge(Vv[i], b == 'FlapF', v); w = Ww[i][s_[:, 0]] * (1 - t_)[:, None] + Ww[i][s_[:, 1]] * t_[:, None]      # an edge scale moves with its edge
    elif b in ('FlapF', 'FlapB'): w = flapw(v, b == 'FlapF', True)
    elif b in ('ArmRing',): w = nearest(v, *BW, 6, .006); w = np.repeat(w.mean(0)[None], len(v), 0)
    elif b == 'Cord': GW_ = Ww[PN.index('Glove.L')]; gv_ = Vv[PN.index('Glove.L')]; w = nearest(v, gv_, GW_, 5, .003)
    elif b in ('Boot',): w = foot(v, only(v, **{S + 'Calf': 1.}), k)
    elif b == 'Claws': w = only(v, **{S + 'Calf': 1.})
    elif b == 'Fur': w = only(v, **{S + 'Calf': 1.}); sk = nearest(v, *BW, 4, .003); w = mixw(w, sk, .40 * ss(.448, .484, v[:, 2])); w[40:50] = sk[40:50]      # the upper rim (fifth ring) lies on the skin and goes with it
    elif b in ('FootBand', 'Buckles'): w = foot(v, only(v, **{S + 'Foot': 1.}), k, 9.)
    elif b.startswith('Scabbard'): w = only(v, B_Scabbard1=1.)
    elif b.startswith('Sheath'): w = only(v, B_Sheath1=1.)
    elif b in ('Hair', 'Locks'): w = hairw(v)
    if '.lining' in n and b == 'Glove': i = PN.index('Glove.' + k); w = nearest(v, Vv[i], Ww[i], 2, .001)
    assert w is not None and np.isfinite(w).all(), n
    q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); z[z < .01] = 0; w = z / z.sum(1)[:, None]; Vv.append(v); Ff.append(f + o); Pt.append(np.full(len(v), len(PN))); Ww.append(w); PN.append(n); o += len(v)
V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww))
def pits(W):
    """the fold under each arm: the shares run evenly from the ribs to the arm along the mesh (skin and gloves as one), so that no single short edge takes the whole stretch when the arm goes up"""
    import scipy.sparse as sp
    b_ = np.array([n.split('.')[0] if '.lining' not in n else '' for n in PN])[Q]; sm = np.nonzero(np.isin(b_, ('Body', 'Glove')))[0]; bk = -np.ones(len(V), int); bk[sm] = np.arange(len(sm)); v = V[sm]; f = F[np.isin(b_[F[:, 0]], ('Body', 'Glove'))]; e = np.unique(np.sort(bk[np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])], 1), axis=0)
    ib = np.nonzero(b_[sm] == 'Body')[0]; ig = np.nonzero(b_[sm] == 'Glove')[0]; dd, ii = cKDTree(v[ib]).query(v[ig], k=2); e = np.vstack([e] + [np.c_[ig, ib[ii[:, j]]][dd[:, j] < .012] for j in (0, 1)]); l = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) + .002; g = sp.coo_matrix((np.r_[1 / l, 1 / l], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(v),) * 2).tocsr(); g = sp.diags(1 / np.maximum(np.asarray(g.sum(1)).ravel(), 1e-9)) @ g
    m = np.maximum(*[ss(.090, .063, np.linalg.norm(v - [s_ * .155, -.02, 1.265], axis=1)) for s_ in (1, -1)]) * ss(1.193, 1.217, v[:, 2] + np.maximum(np.abs(v[:, 0]) - .17, 0) * 2); w = W[sm].copy()
    for _ in range(600): w = w + (g @ w - w) * m[:, None]
    dd, ii = cKDTree(v[ig]).query(v[ib], k=4); g_ = dd[:, 0] < .013; q = 1 / (dd + .002) ** 2; w[ib[g_]] = ((w[ig[ii]] * q[..., None]).sum(1) / q.sum(1)[:, None])[g_]      # the skin just under a glove's edge moves with the glove
    W = W.copy(); W[sm] = w; c = np.nonzero((b_ == 'Cord') | np.array([n.startswith('Glove.lining') for n in PN])[Q])[0]; dd, ii = cKDTree(v[ig]).query(V[c], k=4); q = 1 / (dd + .002) ** 2; W[c] = (w[ig[ii]] * q[..., None]).sum(1) / q.sum(1)[:, None]; q = np.argsort(-W, 1)[:, :4]; z = np.zeros_like(W); np.put_along_axis(z, q, np.take_along_axis(W, q, 1), 1); z[z < .01] = 0; return z / z.sum(1)[:, None]
W = pits(W); pos = np.array([x[2] for x in JT])
np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Q, parts=np.array(PN), w=W, col=np.array([L.p[n][2] for n in PN]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('RIG', len(names), 'joints', len(F), 'tris', len(V), 'verts')
