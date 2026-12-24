"""Step 1h: the game mesh on its skeleton -> work/rig.npz (v, f, part, w, joints). Skin and tight cloth take the MakeHuman weights; boots, cape, hair and skirt are weighted by rule."""
import suit as G, boots as BO, cape as CP, hair as HR, skel
from limb import *
from scipy.spatial import cKDTree
TW = None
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
    """arms: twist joints share the roll; the elbow bends over 7 cm"""
    for k, sg in (('L', 1), ('R', -1)):
        S = f'B_{k}_'; A = G.ARM[k]; x, _, r_ = A.local(v); Le, Lw = A.Le, A.Lw; own = ss(.05, .13, x) * ss(.10, .075, r_) * (v[:, 0] * sg > 0); u, f_ = w[:, ix[S + 'UpperArm']].copy(), w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'UpperArm']] = 0; w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += u + f_
        o = only(v); e = ss(Le - .036, Le + .036, x); tw = np.clip((x - .035) / (Le - .07), 0, 1); o[:, ix[S + 'UpperArmTwist']] = (1 - e) * (1 - tw); o[:, ix[S + 'UpperArm']] = (1 - e) * tw; ft = ss(Le + .06, Lw - .02, x); o[:, ix[S + 'Forearm']] = e * (1 - ft); o[:, ix[S + 'ForearmTwist']] = e * ft; w = mixw(w, o, own)
    return w
def skirt(v, w):
    """below the hips the skirt goes with the thighs, the long point in front has its own joints"""
    z, x = v[:, 2], v[:, 0]; a = np.abs(G.SK.ang(v)); s = ss(.975, .845, z) * .94; l = ss(-.090, .090, x); o = only(v, B_Pelvis=1 - s, B_L_Thigh=s * l, B_R_Thigh=s * (1 - l)); fl = ss(.930, .800, z) * ss(.105, .010, np.abs(x)) * ss(1.5, 1.0, a); o2 = only(v, B_Flap1=ss(.72, .80, z), B_Flap2=1 - ss(.72, .80, z)); o = mixw(o, o2, fl * .85); return mixw(w, o, ss(.990, .945, z))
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
c_names = {'B_Cape': 'ABCDE', 'B_Hair': 'RCL'}
def cape_s(v): x = v[:, 0] * math.sin(1.02) / CP.half(v[:, 2]); return np.arcsin(np.clip(x, -1, 1)) / 1.02
def cape_tip(v):
    """below its gaps a torn strip hangs on one place across, so its two sides turn together and cannot pass through each other"""
    s = cape_s(v); z = v[:, 2]; q_ = np.load(P / 'work/cape_strip.npz'); i = q_['i'][cKDTree(q_['v']).query(v)[1]]; C_ = np.stack([cape_s(CP.strip(k, 0. * z, np.maximum(z, CP.ENDZ[k]))) for k in range(CP.N)])
    g = np.array([min(CP.GAP[k - 1] if k else 1, CP.GAP[k] if k < CP.N - 1 else 1) for k in range(CP.N)])[i]; q = ss(g, g - .10, z); return s * (1 - q) + C_[i, np.arange(len(z))] * q
HZ = {0: [1.44, 1.31, 1.20, 1.10, 1.00], 1: skel.HAIR_Z, 2: [1.44, 1.31, 1.20, 1.10, 1.00]}
def hairw(v):
    z = v[:, 2]; q = v[:, 0] / np.interp(z, HR.WZ, HR.WW); o = across(np.clip(q / .72, -1, 1) * .6, z, [-.52, 0, .52], lambda c: HZ[c], 'B_Hair'); h = only(v, B_Head=1.); w = mixw(h, o, ss(1.525, 1.385, z) * ss(-.05, .035, v[:, 1] + .02 * (z < 1.40))); return mixw(w, only(v, B_Spine1=1.), np.clip((1.600 - z) / .215, 0, 1) * ss(-.01, -.055, v[:, 1]))      # the locks in front of the shoulders rest on the chest
Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0
for n, (v, f, c) in L.p.items():
    f = tri(np.asarray(f)); k = n[-1] if n[-2:] in ('.L', '.R') else ''; S = f'B_{k}_'; b = n.split('.')[0]; ed = edges(f)
    if b in ('Eye', 'Strap', 'Jewel'): w = only(v, B_Head=1.)
    elif b in ('Hair', 'Locks'):
        w = hairw(v)
        if b == 'Locks': i_ = slice(*np.load(P / 'work/strand_ids.npy')); q = np.clip((1.605 - v[i_, 2]) / .155, 0, 1); q = q * .5 + .5 * q * q * (3 - 2 * q); w[i_] = only(v[i_], B_Spine1=q, B_Head=1 - q)      # the front strands lie on the shoulder piece from the collar down: there they belong to the chest alone
    elif b == 'Head': w = carry(v); w = mixw(w, only(v, B_Head=1.), ss(1.485, 1.505, v[:, 2] - .25 * np.maximum(v[:, 1] + .07, 0)))
    elif b in ('Hand', 'Nails'):
        w = carry(v); q = w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'ForearmTwist']] += q
        if b == 'Nails':
            for i in range(5): j = slice(i * 11, i * 11 + 11); w[j] = 0; w[j, ix[S + f'Finger{i + 1}2']] = 1
    elif b == 'Tunic': w = limbs(v, skirt(v, carry(v))); w = smooth(w, ed, 3, .4) if n == 'Tunic' else w; w = mixw(w, armpit(v, w), np.exp(-((np.abs(v[:, 0]) - .132) ** 2 + (v[:, 1] / 2.4) ** 2 + (v[:, 2] - 1.270) ** 2) / .066 ** 2)) if n == 'Tunic' else w; TW = (np.asarray(v), w) if n == 'Tunic' else TW; w = w if n == 'Tunic' else TW[1][cKDTree(TW[0]).query(v)[1]]; w = mixw(w, only(v, B_Pelvis=1.), .5 * ss(.815, .870, v[:, 2]) * ss(.01, -.03, v[:, 1])) if n == 'Tunic.skirtlining' else w      # its upper edge stays inside when a thigh rises
    elif b == 'Leggings': w = carry(v); w = smooth(w, ed, 2, .4)
    elif b in ('Boot', 'Band', 'Heel'):
        bt = BO.BTS[k]; fo = (v - bt.org(v[:, 2])) @ bt.fw; ft = ss(.185, .120, v[:, 2]); tt = ss(.095, .125, fo) * (v[:, 2] < .1); th = ss(.500, .568, v[:, 2] + .10 * (fo - .02)); w = only(v); w[:, ix[S + 'Thigh']] = th; w[:, ix[S + 'Calf']] = (1 - ft) * (1 - th); w[:, ix[S + 'Foot']] = ft * (1 - tt); w[:, ix[S + 'Toe0']] = ft * tt
        if b == 'Heel': w = only(v, **{S + 'Foot': 1.})
        if b == 'Band': q = .97 + 0 * fo; w = only(v); w[:, ix[S + 'Thigh']] = q; w[:, ix[S + 'Calf']] = 1 - q      # a whole ring on the thigh; the leather bends below it
    elif b == 'Capelet':
        d_, i_ = cKDTree(TW[0]).query(v, k=6); g_ = 1 / (d_ + .004) ** 2; w = (TW[1][i_] * g_[..., None]).sum(1) / g_.sum(1)[:, None]; keep_ = only(v, B_Spine1=1.)      # the sleeve below leads the cloth
        for q in 'LR':
            for y in ('Thigh', 'Calf'): w[:, ix[f'B_{q}_{y}']] = 0
        for y in ('B_Pelvis', 'B_Spine', 'B_Neck'): w[:, ix['B_Spine1']] += w[:, ix[y]]; w[:, ix[y]] = 0
        w = mixw(w, keep_, ss(.040, .075, v[:, 1]) * ss(1.42, 1.34, v[:, 2]) * ss(.215, .150, np.abs(v[:, 0]))); m_ = CP.RW * CP.CW; w[m_:2 * m_] = w[:m_]; w = smooth(w, ed, 2, .5)
        tt_ = Tree(np.asarray(TW[0]), tri(np.asarray(L.p['Tunic'][1]))); _, ti_, _, tb_, _ = tt_.near(np.asarray(v)[:m_]); tw_ = (TW[1][tt_.f[ti_]] * tb_[..., None]).sum(1); q_ = np.repeat([1., 1., .9, .85, .8], CP.CW) * np.where(np.arange(m_) < 2 * CP.CW, 1., ss(.055, .015, np.asarray(v)[:m_, 1])); w[:m_] = mixw(w[:m_], tw_, q_); hm_ = np.arange(4 * CP.CW, m_); tn_ = np.arange(2 * m_, len(v)); w[tn_] = w[hm_[cKDTree(np.asarray(v)[hm_]).query(np.asarray(v)[tn_], k=2)[1]]].mean(1)      # its upper edge moves exactly as the cloth it is sewn to, neck and all
        w[m_:2 * m_] = w[:m_]; KW = (np.asarray(v), w)      # behind it hangs from the back, over the cape
    elif b == 'Cape': w = across(cape_tip(v), v[:, 2], skel.CAPE_S, lambda c: skel.CAPE_Z, 'B_Cape'); w = mixw(w, only(v, B_Spine1=1.), 0 * v[:, 2]); dk_, ik_ = cKDTree(KW[0]).query(v, k=6); gk_ = 1 / (dk_ + .015) ** 2; kw_ = mixw((KW[1][ik_] * gk_[..., None]).sum(1) / gk_.sum(1)[:, None], only(v, B_Spine1=1.), .45 + 0 * v[:, 2]); w = mixw(w, kw_, ss(1.08, 1.30, v[:, 2]))
    q = np.argsort(-w, 1)[:, :4]; z = np.zeros_like(w); np.put_along_axis(z, q, np.take_along_axis(w, q, 1), 1); z[z < .01] = 0; w = z / z.sum(1)[:, None]; Vv.append(v); Ff.append(f + o); Pt.append(np.full(len(v), len(PN))); Ww.append(w); PN.append(n); o += len(v)
V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww)); pos = np.array([x[2] for x in JT])
np.savez_compressed(P / 'work/rig.npz', v=V, f=F, part=Q, parts=np.array(PN), w=W, col=np.array([L.p[n][2] for n in PN]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('RIG', len(names), 'joints', len(F), 'tris', len(V), 'verts')
