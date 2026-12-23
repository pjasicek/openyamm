"""Step 1h: the game mesh on its skeleton: weights carried over from the MakeHuman body, tubes and stiff parts weighted by rule -> work/rig.npz (v, f, part, w, joints)."""
import garments as G, boots as BO, skel
from limb import *
from scipy.spatial import cKDTree
import os; AMP, WID = float(os.environ.get('AMP', .50)), float(os.environ.get('WID', .050))      # share of the arm at the bottom of the armhole, width of the change
L = Mesh.load(P / 'work/low.npz'); _, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; B = Mesh.load(P / 'work/body.npz').p['Body']; rg = np.load(P / 'work/body_rig.npz'); T = Tree(B[0], tri(np.asarray(B[1]))); W0 = np.zeros((len(B[0]), len(names)))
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
W0 /= W0.sum(1)[:, None]
def carry(v): _, i, _, w, _ = T.near(v); return (W0[T.f[i]] * w[..., None]).sum(1)
def only(v, **k): o = np.zeros((len(v), len(names))); [o.__setitem__((slice(None), ix[n]), x) for n, x in k.items()]; return o
def side(k): return f'B_{k}_'
Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0; SLW = {}; LOOPS_ = [len(l) for l in border(L.p['Jacket'][1])]
for n, (v, f, c) in sorted(L.p.items(), key=lambda x: 1.5 * (x[0] in ('Top', 'Head')) + (x[0] == 'Jacket') + 2 * (x[0] == 'Jacket.lining')):
    f = tri(np.asarray(f)); k = n[-1] if n[-2:] in ('.L', '.R') else ''; S = side(k); b = n.split('.')[0]
    if b in ('Hair', 'Locks', 'Eye'):
        w = only(v, B_Head=1.); k_ = json.loads((P / 'work/hem.json').read_text())
        if n == 'Hair': w[:k_] = carry(v[:k_]); h_ = v[k_:2 * k_]; t_ = (ss(1.492, 1.462, h_[:, 2]) * .8)[:, None]; w[k_:2 * k_] = w[k_:2 * k_] * (1 - t_) + carry(h_) * t_      # the row under the hairline stays on the skin of the neck, the deepest points of the nape nearly so
    elif b == 'Collar': w = only(v, B_Spine1=.93, B_Neck=.07)
    elif b.startswith('Tab'): w = np.repeat(carry(v).mean(0)[None], len(v), 0)
    elif b == 'Sleeve':
        A = G.ARM[k]; x, _, _ = A.local(v); w = only(v); Le, Lw = A.Le, A.Lw; e = ss(Le - .036, Le + .036, x); up = 1 - e; near = ss(.105, .03, x); c_ = carry(v); arm_ = [ix[S + 'UpperArm'], ix[S + 'Forearm'], ix[S + 'Hand']]; c_[:, arm_[0]] += c_[:, arm_[1:]].sum(1); c_[:, arm_[1:]] = 0; c_[:, [ix[f'B_{q}_{y}'] for q in 'LR' for y in ('Thigh', 'Calf')]] = 0; c_ /= c_.sum(1)[:, None]
        tw = np.clip((x - .035) / (Le - .07), 0, 1); w[:, ix[S + 'UpperArmTwist']] = up * (1 - tw); w[:, ix[S + 'UpperArm']] = up * tw; ft = ss(Le + .06, Lw - .02, x); w[:, ix[S + 'Forearm']] = e * (1 - ft); w[:, ix[S + 'ForearmTwist']] = e * ft
        c_[:, ix[S + 'UpperArmTwist']] = c_[:, ix[S + 'UpperArm']]; c_[:, ix[S + 'UpperArm']] = 0; w = w * (1 - near)[:, None] + c_ * near[:, None]
        SLW[k] = w.copy()
    elif b == 'Hand':
        w = carry(v); q = w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'ForearmTwist']] += q
    elif b in ('Boot', 'Studs', 'Sole', 'Heel'):
        bt = BO.BT[k]; fo = (v - bt.org(v[:, 2])) @ bt.fw; w = only(v); ft = ss(.165, .105, v[:, 2]); to_ = ss(.105, .150, fo) * ss(.14, .10, v[:, 2]); w[:, ix[S + 'Calf']] = 1 - ft; w[:, ix[S + 'Foot']] = ft * (1 - to_); w[:, ix[S + 'Toe0']] = ft * to_
        if b in ('Heel',): w = only(v, **{S + 'Foot': 1.})
        if b == 'Studs':
            for i in range(0, len(v), 7): w[i:i + 7] = w[i:i + 7].mean(0)
    else:
        w = carry(v)
        for q in 'LR': S = side(q); m = w[:, ix[S + 'UpperArm']] + w[:, ix[S + 'Forearm']]; w[:, ix[S + 'UpperArm']] = w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += m; w[:, ix[S + 'Calf']] += w[:, ix[S + 'Foot']]; w[:, ix[S + 'Foot']] = 0
        if b == 'Trousers' or b in ('Sash', 'Top', 'Jacket'):              # calm the transferred weights
            ed = edges([list(x) for x in f]); w = smooth(w, ed, 3, .4)
            if n == 'Jacket':                                               # the armhole goes with the sleeve in it, fading out over 5 cm
                for l_ in border(f):
                    if len(l_) >= 40: continue
                    q = 'L' if v[l_].mean(0)[0] > 0 else 'R'; tl = Tree(L.p['Sleeve.' + q][0], tri(L.p['Sleeve.' + q][1])); dl, _ = cKDTree(v[l_]).query(v); zl_ = v[l_][:, 2]; sh_ = np.interp(v[:, 2], [zl_.min(), zl_.mean()], [AMP, .62]) * np.exp(-(dl / np.interp(v[:, 2], [zl_.mean(), zl_.max()], [WID, .030])) ** 2); _, i_, _, b_, _ = tl.near(v); w = w * (1 - sh_)[:, None] + (SLW[q][tl.f[i_]] * b_[..., None]).sum(1) * sh_[:, None]
            if n == 'Top':                                                   # under the jacket the top moves with it
                tj = Tree(L.p['Jacket'][0], tri(L.p['Jacket'][1])); d_, i_, _, b_, _ = tj.near(v); s_ = ss(.034, .014, d_)[:, None]; w = w * (1 - s_) + (SLW['J'][tj.f[i_]] * b_[..., None]).sum(1) * s_
            SLW['J' if n == 'Jacket' else n] = w.copy()
        if n == 'Head':                                                      # so does the skin under it, below the collar
            tj = Tree(L.p['Jacket'][0], tri(L.p['Jacket'][1])); d_, i_, _, b_, _ = tj.near(v); s_ = (ss(.034, .016, d_) * ss(1.405, 1.385, v[:, 2]))[:, None]; w = w * (1 - s_) + (SLW['J'][tj.f[i_]] * b_[..., None]).sum(1) * s_
            if b == 'Trousers':
                for q in 'LR': k_ = ss(.485, .450, v[:, 2]) * (v[:, 0] * (1 if q == 'L' else -1) > 0); w *= (1 - k_)[:, None]; w[:, ix[side(q) + 'Calf']] += k_
    if n == 'Jacket.lining':                                    # round the armholes the strip ends on the sleeve and goes with it
        ST = {q: Tree(L.p['Sleeve.' + q][0], tri(L.p['Sleeve.' + q][1])) for q in 'LR'}; k0 = len(v) // 3; lens = [57, 20, 20]; at_ = 0
        import collections
        for ln_ in LOOPS_:
            rr = np.arange(at_ + 2 * ln_, at_ + 3 * ln_); q = 'L' if v[rr].mean(0)[0] > 0 else 'R'
            jd, ji = cKDTree(L.p['Jacket'][0]).query(v[rr - 2 * ln_]); w[rr - 2 * ln_] = w[rr - ln_] = SLW['J'][ji]
            if ln_ >= 40: _, ji = cKDTree(L.p['Jacket'][0]).query(v[rr]); w[rr] = SLW['J'][ji]
            if ln_ < 40: d_, i_, _, b_, _ = ST[q].near(v[rr]); w[rr] = (SLW[q][ST[q].f[i_]] * b_[..., None]).sum(1)
            at_ += 3 * ln_
    # four strongest, normalised
    q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); z[z < .01] = 0; w = z / z.sum(1)[:, None]; Vv.append(v); Ff.append(f + o); Pt.append(np.full(len(v), len(PN))); Ww.append(w); PN.append(n); o += len(v)
V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww)); pos = np.array([x[2] for x in JT])
np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Q, parts=np.array(PN), w=W, col=np.array([L.p[n][2] for n in PN]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('RIG', len(names), 'joints', len(F), 'tris', len(V), 'verts')
