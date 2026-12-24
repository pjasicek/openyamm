"""Step 1h: the game mesh on its skeleton: weights carried over from the MakeHuman body, tubes, cloth ends and stiff parts weighted by rule; the carried things as parts of their own -> work/rig.npz (v, f, part, w, joints)."""
import os
import garments as G, boots as BO, headgear as HG, skel, attach
from limb import *
from glb import UP
from scipy.spatial import cKDTree
L = Mesh.load(P / 'work/low.npz'); QV = Mesh.load(P / 'work/quiver.npz'); _, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; B = Mesh.load(P / 'work/body.npz').p['Body']; rg = np.load(P / 'work/body_rig.npz'); import warp; aw_ = rg['W'][:, [i for i, n in enumerate(rg['bn']) if any(k in str(n) for k in ('clavicle', 'shoulder', 'upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))]].sum(1); BW = B[0] + (warp.warp(B[0]) - B[0]) * (aw_ < .3)[:, None]; T = Tree(BW, tri(np.asarray(B[1]))); W0 = np.zeros((len(B[0]), len(names))); pos = np.array([x[2] for x in JT]); RB = np.array([x[3] for x in JT])
def to(b):
    s = b[-1] if b[-2:] in ('.L', '.R') else ''; b = b[:-2] if s else b
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: f, k = int(b[6]), int(b[8]); return f'B_{s}_Hand' if f == 1 and k == 1 else f'B_{s}_Finger{f}{min(2, k - 1) if f == 1 else k}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p) and s: return f'B_{s}_{t}'
    return 'B_Head'
for i, b in enumerate(rg['bn']): W0[:, ix[to(str(b))]] += rg['W'][:, i]
W0 /= W0.sum(1)[:, None]
def carry(v): _, i, _, w, _ = T.near(v); return (W0[T.f[i]] * w[..., None]).sum(1)
def only(v, **k): o = np.zeros((len(v), len(names))); [o.__setitem__((slice(None), ix[n]), x) for n, x in k.items()]; return o
def side(k): return f'B_{k}_'
ARML = {'L': HG.GA, 'R': HG.arm_limb('R')}
def arm_skin(v, k):
    """skin of the arm: the roll of the upper arm and of the forearm is spread over the twist joints"""
    w = carry(v); S = side(k); A = ARML[k]; x, _, _ = A.local(v); Le, Lw = A.Le, A.Lw; u, ut, f, ft = (ix[S + n] for n in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist')); m = w[:, u].copy(); t = np.clip((x - .035) / (Le - .07), 0, 1); w[:, ut] = m * (1 - t); w[:, u] = m * t; m = w[:, f].copy(); t = ss(Le + .06, Lw - .02, x); w[:, ft] = m * t; w[:, f] = m * (1 - t); return w
def trunk(v):
    """vest, belt, sash: the trunk's weights; the shoulder's share fades out below the armhole"""
    w = carry(v)
    for q in 'LR': S = side(q); m = w[:, ix[S + 'UpperArm']] + w[:, ix[S + 'Forearm']]; w[:, ix[S + 'UpperArm']] = w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += m; w[:, ix[S + 'Calf']] += w[:, ix[S + 'Foot']]; w[:, ix[S + 'Foot']] = 0
    return w
def belted(v):
    """what sits on the belt goes with the hips"""
    t = ss(1.055, 1.150, v[:, 2]) * .45; return only(v, B_Pelvis=1 - t, B_Spine=t)
def chain(v, bones, w):
    """share along a chain of bones, by the place between their heads"""
    p = np.array([pos[ix[b]] for b in bones]); d = un(p[-1] - p[-2]) if len(p) > 1 else -RB[ix[bones[0]]][:, 0]; o = np.zeros(len(v)); L_ = 0
    s = np.array([np.linalg.norm(q) for q in np.diff(p, axis=0)]) if len(p) > 1 else np.array([]); cum = np.r_[0, np.cumsum(s)]; best = np.full(len(v), 9.); at = np.zeros(len(v)); ends = np.vstack([p, p[-1] + d * .12])
    for i in range(len(p)): a, b = ends[i], ends[i + 1]; l = np.linalg.norm(b - a); t = np.clip((v - a) @ (b - a) / l ** 2, 0, 1); e = np.linalg.norm(v - a - t[:, None] * (b - a), axis=1); k = e < best; best[k] = e[k]; at[k] = (i + t[k])
    out = w.copy()
    for i, b in enumerate(bones): m = ss(i - .30, i + .30, at) if i else ss(-.02, .25, at); out = out * (1 - m)[:, None]; out[:, ix[b]] += m
    return out
Vv, Ff, Pt, Ww, PN, CO = [], [], [], [], [], []; o = 0
def put(n, v, f, w, col):
    global o
    q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); z[z < .01] = 0; w = z / z.sum(1)[:, None]; Vv.append(v); Ff.append(tri(np.asarray(f) if isinstance(f, np.ndarray) else f) + o); Pt.append(np.full(len(v), len(PN))); Ww.append(w); PN.append(n); CO.append(col); o += len(v)
VT = Tree(L.p['Vest'][0], L.p['Vest'][1]); w = trunk(L.p['Vest'][0]); ed = edges([list(x) for x in L.p['Vest'][1]]); w = smooth(w, ed, 4, .4); v = L.p['Vest'][0]; t = ss(1.185, 1.120, v[:, 2])[:, None]; WV = w * (1 - t) + belted(v) * t
def vest(v): _, i, _, b, _ = VT.near(v); return (WV[VT.f[i]] * b[..., None]).sum(1)
TT = Tree(L.p['Trousers'][0], L.p['Trousers'][1])
for n, (v, f, c) in L.p.items():
    k = n[-1] if n[-2:] in ('.L', '.R') else ''; S = side(k); b = n.split('.')[0]
    if b in ('Eye', 'Bandanna', 'ScarfKnot', 'Temple', 'Strand'): w = only(v, B_Head=1.)
    elif b == 'ScarfTail': w = chain(v, ['B_Scarf_' + k], only(v, B_Head=1.))
    elif b == 'Hair':
        w = only(v, B_Head=1.); d = ss(1.545, 1.440, v[:, 2]); a = np.arctan2(v[:, 0], v[:, 1] + .02); l, r_, m = ss(.45, 1.15, a), ss(-.45, -1.15, a), 0; w[:, ix['B_Hair_L']] = d * l; w[:, ix['B_Hair_R']] = d * r_; w[:, ix['B_Hair_M']] = d * (1 - l - r_); w[:, ix['B_Head']] = 1 - d
    elif n in ('Vest', 'Vest.lining') or b in ('Placket', 'Lapel'): w = vest(v)
    elif b.startswith('Button'): w = np.repeat(vest(v).mean(0)[None], len(v), 0)
    elif b == 'Collar': w = .12 * only(v, B_Spine1=.6, B_Neck=.4) + .88 * vest(v)
    elif b in ('Belt', 'Buckle', 'Knot'): w = belted(v)
    elif b == 'Midriff': w = belted(v)
    elif b == 'Sash': w = carry(v); w = belted(v) if False else w * .35 + belted(v) * .65
    elif b == 'Tail': w = chain(v, [f'B_Sash_{k}{i}' for i in ((1, 2, 3) if k == 'R' else (1, 2))], belted(v))
    elif n == 'Arm.R' or n == 'Arm.L':                     # under the vest the skin goes with the vest, so that its edge never comes out; the elbow is softer than the donor's
        w = arm_skin(v, k); x, _, _ = ARML[k].local(v); el = np.exp(-((x - ARML[k].Le) / .05) ** 2)[:, None]; ws = smooth(w, edges([list(q) for q in np.asarray(f)]), 7, .5); w = w * (1 - el) + ws * el
        sh = (ss(.21, .15, np.abs(v[:, 0])) * ss(1.24, 1.27, v[:, 2]))[:, None]; w = w * (1 - sh) + smooth(w, edges([list(q) for q in np.asarray(f)]), 5, .5) * sh; t = np.where((np.abs(v[:, 0]) < .19) & (v[:, 2] > 1.2), np.where(v[:, 2] < 1.36, ss(-.006, .004, G.armhole(v, 0 * v[:, 0])), ss(.003, .015, G.armhole(v, 0 * v[:, 0]))), 0)[:, None]; w = w * (1 - t) + vest(v) * t
        VT_ = Tree(L.p['Vest'][0], tri(np.asarray(L.p['Vest'][1]))); d_, i_, p_, _, n_ = VT_.near(v, .05); so = np.where(i_ < 0, 1, ((v - p_) * n_).sum(1)); t = (ss(.020, .009, so) * ss(1.345, 1.325, v[:, 2]) * (np.abs(v[:, 0]) < .19) * (v[:, 2] > 1.262) * (.42 if k == 'L' else .35))[:, None]; w = w * (1 - t) + vest(v) * t     # the fold of the armpit too: when the arm swings, the skin stretches from there
    elif b == 'Glove': w = carry(v); q = w[:, ix['B_L_Forearm']].copy(); w[:, ix['B_L_Forearm']] = 0; w[:, ix['B_L_ForearmTwist']] += q
    elif b in ('GloveCuff', 'GloveStrap'): x, _, _ = HG.GA.local(v); t = ss(HG.GA.Le + .05, HG.GA.Lw - .03, x); w = only(v, B_L_Forearm=1 - t, B_L_ForearmTwist=t)
    elif b == 'Cuff': w = only(v, **{S + 'Calf': 1.})
    elif b in ('Shoe', 'Strap', 'Sole', 'Heel', 'ShoeBuckle'):
        bt = BO.BT[k]; F_, S_, z_ = BO.local(k, v); w = only(v); ft = ss(.190, .120, v[:, 2]); to_ = ss(.110, .155, F_) * ss(.14, .10, v[:, 2]); w[:, ix[S + 'Calf']] = 1 - ft; w[:, ix[S + 'Foot']] = ft * (1 - to_); w[:, ix[S + 'Toe0']] = ft * to_
        if b == 'Heel': w = only(v, **{S + 'Foot': 1.})
        if b == 'ShoeBuckle': w = np.repeat(w.mean(0)[None], len(v), 0)
    elif b == 'Trousers':
        w = smooth(trunk(v), edges([list(x) for x in f]), 3, .4)
        for q in 'LR': k_ = ss(.44, .38, v[:, 2]) * (v[:, 0] * (1 if q == 'L' else -1) > 0); w *= (1 - k_)[:, None]; w[:, ix[side(q) + 'Calf']] += k_
        t = ss(1.0, 1.05, v[:, 2])[:, None]; w = w * (1 - t) + belted(v) * t
    elif b == 'Head':                                      # under the vest the skin goes with it
        w = carry(v); d_, i_, _, b_, _ = VT.near(v); s_ = (ss(.024, .010, d_) * ss(1.47, 1.44, v[:, 2]))[:, None]; w = w * (1 - s_) + vest(v) * s_
    else: raise SystemExit('no rule for ' + n)
    put(n, v, f, w, c)
BODY_N = o
for n, (v, f, c) in QV.p.items(): put('Quiver.' + n, v, f, only(v, Quiver=1.), c)
if 'Crossbow' in ix:
    R, p = RB[ix['Crossbow']], pos[ix['Crossbow']]
    for n, (v, f, u, g) in (('Crossbow', attach.crossbow()), ('Bolt', attach.simple('bolt'))): v, i = np.unique(np.round(v, 6), axis=0, return_inverse=True); put('X.' + n, v @ R.T + p, i.ravel()[f], only(v, Crossbow=1.), (.30, .19, .12) if n == 'Crossbow' else (.62, .55, .42))
    for k in 'LR': v, f, u, g = attach.simple('string_' + k.lower()); M, a = attach.strand(k); put('X.String' + k, (v @ UP @ M.T + a) @ R.T + p, f, only(v, Crossbow=1.), (.75, .72, .62))
V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww))
np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Q, parts=np.array(PN), w=W, col=np.array(CO), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos, R=RB, donor=np.array([x[4] for x in JT]), body=BODY_N); print('RIG', len(names), 'joints', int((F[:, 0] < BODY_N).sum()), 'body tris', len(F), 'with the carried things', len(V), 'verts')
