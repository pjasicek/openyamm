"""Step 2b: one mesh with skin weights on our joints (axes as the 3ds Biped donors: x back along the bone, y the hinge). Body weights come from
the MakeHuman body, hanging cloth and the front locks get chains. Pure numpy: reads work/low.npz, body.npz, staff_rest.npy, writes work/rig.npz.
The staff is in his RIGHT hand as in the donors: nothing is mirrored."""
import json, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
import fast
P = Path(__file__).resolve().parents[1]; L = np.load(P / 'work/low.npz'); bd = np.load(P / 'work/body.npz'); J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}; GR = {k: np.array(v) for k, v in json.loads((P / 'work/grip.json').read_text()).items()}; SR = np.load(P / 'work/staff_rest.npy')
un = lambda v: np.asarray(v, float) / np.linalg.norm(v); X, Y, Z = np.eye(3); j = lambda n: J[n][0]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
JT = []
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up, 'Bip01 Pelvis'); add('B_Spine', 'B_Pelvis', (0, .015, 1.095), up, 'Bip01 Spine'); add('B_Spine1', 'B_Spine', (0, .022, 1.215), up, 'Bip01 Spine1'); add('B_Spine2', 'B_Spine1', (0, .030, 1.350), up, 'Bip01 Spine2')
add('B_Neck', 'B_Spine2', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head')
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
    add(q + 'Clavicle', 'B_Spine2', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle')
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    if s == 'R':
        F = un(GR['along']); T = un(GR['axis'] - F * (GR['axis'] @ F)); N = np.cross(T, F); assert N @ GR['palm'] > .85, N @ GR['palm']; add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, T, N], D + 'Hand'); add('Staff', q + 'Hand', SR[:3, 3], SR[:3, :3])      # y runs up the staff, towards the thumb
    else:
        kn = [j(f'finger{i}-1.L') for i in (2, 3, 4, 5)]; F = un(np.mean(kn, 0) - j('wrist.L')); T = un(kn[0] - kn[3]); T = un(T - F * (T @ F)); N = np.cross(F, T); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -T, N], D + 'Hand')      # z out of the palm
        for i in range(1, 6):
            p = [J[f'finger{i}-{x}.L'] for x in (1, 2, 3)]; pts = [p[0][0], p[1][0], p[2][0], p[2][1]]; hg = np.cross(pts[1] - pts[0], pts[3] - pts[2]); hg = un(hg) if np.linalg.norm(hg) > 1e-5 else -T
            if i > 1: hg = un(hg * np.sign(hg @ -T) * .4 - T * .6)
            for x in range(3): add(f'B_L_Finger{i}{x + 1}', q + 'Hand' if x == 0 else f'B_L_Finger{i}{x}', pts[x], limb(pts[x + 1] - pts[x], hg))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .022], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
TIP = {}
def chain(pre, parent, pts, back=Y):
    for i in range(len(pts) - 1): TIP[f'{pre}{i + 1}'] = pts[i + 1]; add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(pts[i + 1] - pts[i], back))
# hanging cloth: the skirt is a ring of ten chains, the front cloth three chains side by side over it, the front locks one chain each
C0 = np.array([0, -.012]); SK_ANG = np.array([-162, -125, -85, -45, -13, 13, 45, 85, 125, 162.]); SK_Z = np.array([1.055, .740, .400, .030]); sv = L['Skirt|v']; sa = np.degrees(np.arctan2(sv[:, 0] - C0[0], -(sv[:, 1] - C0[1]))); sr = np.hypot(sv[:, 0] - C0[0], sv[:, 1] - C0[1])
def sk_r(a, z): d = np.abs((sa - a + 180) % 360 - 180) / 14; w = np.exp(-d ** 2 - ((sv[:, 2] - z) / .10) ** 2) + 1e-12; sl = np.polyfit(sv[:, 2], sr, 1, w=np.sqrt(w)); return sl[0] * z + sl[1]
for i, a in enumerate(SK_ANG): d_ = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); chain(f'Skirt{i}_', 'B_Pelvis', [np.r_[C0 + d_ * (sk_r(a, z) - .006), z] for z in SK_Z], np.r_[d_, 0])
fv = np.concatenate([L[n + '|v'] for n in ('Band', 'LongCream.L', 'LongCream.R')]); FR_X = np.array([-.072, 0, .072]); FR_Z = np.array([1.055, .880, .670, .455])
def fr_y(x, z): w = np.exp(-((fv[:, 0] - x) / .03) ** 2 - ((fv[:, 2] - z) / .05) ** 2) + 1e-9; return (fv[:, 1] * w).sum() / w.sum()
for i, x in enumerate(FR_X): chain(f'Front{i}_', 'B_Pelvis', [np.array([x * (.75 + .25 * k / 3), fr_y(x, z), z]) for k, z in enumerate(FR_Z)], -Y)
HL = np.load(P / 'work/hair_lines.npz'); LK_Z = np.array([1.520, 1.415, 1.300])
for s in 'LR': h = HL[s]; o = np.argsort(h[:, 2]); chain(f'Lock{s}', 'B_Spine2', [np.array([np.interp(z, h[o, 2], h[o, c]) for c in (0, 1)] + [z]) for z in LK_Z], -Y)
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); pos = np.array([x[2] for x in JT]); print('joints', NJ)
# ---------------------------------------------------------------- weights
def to(b0):
    s = b0[-1] if b0[-2:] in ('.L', '.R') else ''; b = b0[:-2] if s else b0
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b == 'spine04': return 'B_Spine'
    if b in ('spine03', 'spine02'): return 'B_Spine1'
    if b in ('spine01', 'breast'): return 'B_Spine2'
    if b.startswith('neck'): return 'B_Neck'
    if s == 'L' and b.startswith('finger'): return f'B_L_Finger{b[6]}{b[8]}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('finger', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if b0 in J else None
bw = np.zeros((len(bd['v']), NJ))
for i, n in enumerate(bd['names']):
    t = to(str(n))
    if t: bw[:, ix[t]] += bd['w'][:, i]
bw /= np.maximum(bw.sum(1), 1e-9)[:, None]; BV_, BF = bd['v'], bd['f']; KT = cKDTree(BV_[BF].mean(1))
def sample(p):
    _, c = KT.query(p, k=12); out = np.zeros((len(p), NJ))
    for i, q in enumerate(p):
        best = (9, None)
        for f in c[i]:
            a, b, d = BV_[BF[f]]; A = np.c_[b - a, d - a]; uv, *_ = np.linalg.lstsq(A, q - a, rcond=None); u, v = np.clip(uv, 0, 1); k = max(1, u + v); u, v = u / k, v / k; h = a + A @ [u, v]; dd = np.linalg.norm(q - h)
            if dd < best[0]: best = (dd, (BF[f], (1 - u - v, u, v)))
        out[i] = np.array(best[1][1]) @ bw[best[1][0]]
    return out
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def along(w, u, ids, par):                                 # u: position along a chain in joints (0 = first joint)
    q = np.clip(u - .5, -.5, len(ids) - 1); lo = np.floor(q).astype(int); fr = q - lo; rows = np.arange(len(w))
    for b, a in ((lo, 1 - fr), (lo + 1, fr)): np.add.at(w, (rows, np.where(b < 0, par, np.array(ids)[np.clip(b, 0, len(ids) - 1)])), a)
def skirt_w(v):
    a = np.degrees(np.arctan2(v[:, 0] - C0[0], -(v[:, 1] - C0[1]))); A = np.r_[SK_ANG[-1] - 360, SK_ANG, SK_ANG[0] + 360]; k = np.clip(np.searchsorted(A, a) - 1, 0, 10); f = ss(0, 1, (a - A[k]) / (A[k + 1] - A[k])); u = np.interp(-v[:, 2], -SK_Z, np.arange(4)); w = np.zeros((len(v), NJ))
    for c, g in (((k - 1) % 10, 1 - f), (k % 10, f)):
        for i in range(10):
            m = c == i
            if m.any(): t = np.zeros((m.sum(), NJ)); along(t, u[m], [ix[f'Skirt{i}_{q}'] for q in (1, 2, 3)], ix['B_Pelvis']); w[m] += t * g[m][:, None]
    return w
def front_w(v):
    x = v[:, 0] / (.75 + .25 * np.clip((1.055 - v[:, 2]) / .6, 0, 1)); u = np.interp(-v[:, 2], -FR_Z, np.arange(4)); w = np.zeros((len(v), NJ)); c = [ss(-.022, -.060, x), None, ss(.022, .060, x)]; c[1] = 1 - c[0] - c[2]
    for i in range(3): t = np.zeros((len(v), NJ)); along(t, u, [ix[f'Front{i}_{q}'] for q in (1, 2, 3)], ix['B_Pelvis']); w += t * c[i][:, None]
    return w
def pieces(n, f): k = connected_components(coo_matrix((np.ones(3 * len(f)), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(n, n)))[1]; return k
JAW = lambda v: v[:, 2] - (1.545 + .33 * np.clip(v[:, 1] + .130, 0, .20))      # height over the line from under the chin to the nape
def skin_w(v, ed):
    w = smooth(sample(v), ed, 3); hd = ix['B_Head']; h = ss(-.034, .000, JAW(v)); hw = w[:, hd].copy(); w[:, ix['B_Neck']] += hw; w[:, hd] = 0; w = w * (1 - h[:, None]); w[:, hd] += h
    return low_(w, v)
def low_(w, v): h = ss(1.190, 1.105, v[:, 2]) * (np.abs(v[:, 0]) < .27); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h; return w
def hair_w(v):
    """The cap with the head; what goes down inside the collar passes to the neck and the chest; the front locks to their own chains."""
    z = v[:, 2]; hh = ss(1.500, 1.600, z); w = np.zeros((len(v), NJ)); sp = ss(1.520, 1.445, z); w[:, ix['B_Head']] = hh; w[:, ix['B_Neck']] = (1 - hh) * (1 - sp); w[:, ix['B_Spine2']] = (1 - hh) * sp
    for s, k in (('L', 1), ('R', -1)):
        d, _ = cKDTree(HL[s]).query(v); on = ss(.046, .030, d) * (z < 1.63) * (v[:, 0] * k > .02) * (v[:, 1] < .0); t = np.zeros_like(w); along(t, np.interp(-z, -LK_Z, np.arange(3)) + .45 * ss(1.56, 1.50, z), [ix[f'Lock{s}{q}'] for q in (1, 2)], ix[f'Lock{s}1']); h = ss(1.490, 1.600, z)[:, None]; t *= 1 - h; t[:, ix['B_Head']] += h[:, 0]; w = w * (1 - on[:, None]) + t * on[:, None]
    return w
Vv, Fc, part, W, mat_, col = [], [], [], [], [], []; pn = sorted({x[:-2] for x in L.files if x.endswith('|v')}); mats = sorted({str(x) for n in pn for x in L[n + '|m']}); nb = 0
for pi, n in enumerate(pn):
    v, f = L[n + '|v'].astype(float), L[n + '|f'].astype(int); ed = fast.edges(f); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Eye', 'Brow'): one('B_Head')
    elif base == 'Belt': one('B_Pelvis')
    elif base in ('Collar', 'CollarRim'): one('B_Spine2')
    elif base == 'Cuff':
        one(f'B_{s}_ForearmTwist'); assert len(v) == 144      # six rows of 24: both inner ends go into the arm, so nobody looks through
        for q in (slice(0, 24), slice(120, 144)): v[q] = v[q].mean(0) + (v[q] - v[q].mean(0)) * .70
    elif base == 'Hair': w = hair_w(v)
    elif base == 'Skirt': w = skirt_w(v)
    elif base == 'SkirtIn':
        d_ = v[:, :2] - [0, .03]; v[:, :2] -= d_ / np.linalg.norm(d_, axis=1).clip(1e-6)[:, None] * (.0018 * ss(.040, .080, v[:, 2]) * (v[:, 2] <= .25))[:, None]      # a hair inside the cloth, but for the edge itself: no two faces in one place
        hi_ = v[:, 2] > .25; v[hi_, :2] = [0, .03] + (v[hi_, :2] - [0, .03]) * .86
        w = skirt_w(v); r = np.hypot(v[:, 0], v[:, 1] - .03); top = v[:, 2] > .25; c_ = np.flatnonzero(top & (r < .4 * r[top].max())); rg = top.copy(); rg[c_] = False; fr_, bk_ = rg & (v[:, 1] < -.10) & (np.abs(v[:, 0]) < .12), rg & (v[:, 1] > .06) & (np.abs(v[:, 0]) < .12); assert 0 < len(c_) < 4 and fr_.any() and bk_.any(), (len(c_), fr_.sum(), bk_.sum()); w[c_] = .5 * w[fr_].mean(0) + .5 * w[bk_].mean(0)      # the middle of the dark ceiling hangs half on the front, half on the back: it always stays between them, also when he kneels
    elif base in ('Band', 'Tab', 'LongCream', 'ShortCream', 'ShortRed'): w = front_w(v)
    elif base == 'Stones': k = pieces(len(v), f); c = np.array([v[k == q].mean(0) for q in range(k.max() + 1)]); w = front_w(c)[k]
    elif base == 'Foot':
        a = j('foot.' + s)[2]; g = ss(a + .075, a + .010, v[:, 2]); t = ss(-.108, -.145, v[:, 1]) * g; w[:, ix[f'B_{s}_Calf']] = 1 - g; w[:, ix[f'B_{s}_Foot']] = g - t; w[:, ix[f'B_{s}_Toe0']] = t
    elif base == 'Skin': w = skin_w(v, ed)
    elif base in ('Top', 'TopIn'):
        w = sample(v); w[:, ix['B_Spine2']] += w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Neck']] = w[:, ix['B_Head']] = 0
        for t in 'LR': w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0; x = w[:, ix[f'B_{t}_UpperArm']].copy(); w[:, ix[f'B_{t}_UpperArm']] = .60 * x; w[:, ix[f'B_{t}_Clavicle']] += .40 * x
        w = low_(smooth(w, ed, 4 if base == 'Top' else 2), v)
    elif base == 'Hand': w = smooth(sample(v), ed, 1)
    else: raise SystemExit('no weights for ' + n)
    if base in ('Skin', 'Hand'):
        for t in 'LR':
            for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
                p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    Vv.append(v); W.append(w); part += [pi] * len(v); Fc.append(f + nb); nb += len(v); mat_ += [mats.index(str(x)) for x in L[n + '|m']]; col.append(L[n + '|c'])
V, W, Fc = np.concatenate(Vv), np.concatenate(W), np.concatenate(Fc)
pa = np.array(part)
a_, b_ = pa == pn.index('Top'), pa == pn.index('Skin'); arm_ = [ix[x] for x in names if 'Arm' in x or 'Forearm' in x]; dd, ii = cKDTree(V[b_]).query(V[a_], 4); q_ = 1 / (dd + 1e-3) ** 2; q_ /= q_.sum(1)[:, None]; near_ = (W[b_][ii] * q_[..., None]).sum(1); g_ = (ss(.110, .070, dd[:, 0]) * ss(.95, .55, near_[:, arm_].sum(1) + near_[:, ix['B_Neck']] * 3 + near_[:, ix['B_Head']] * 9))[:, None]; x_ = near_ * g_ + W[a_] * (1 - g_); np.put_along_axis(x_, np.argsort(x_, 1)[:, :-4], 0, 1); x_[x_ < .01] = 0; W[a_] = x_ / x_.sum(1)[:, None]      # the top moves with the trunk under it
tp_ = np.flatnonzero(a_); q_ = V[tp_]; m_ = ss(.02, -.05, q_[:, 1]) * ss(.09, .14, np.abs(q_[:, 0])) * ss(1.10, 1.20, q_[:, 2]) * np.where(q_[:, 0] > 0, ss(1.44, 1.36, q_[:, 2]), ss(1.50, 1.42, q_[:, 2])); up_ = [ix[x] for x in names if x.startswith(('B_L_', 'B_R_')) and any(k in x for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]; r_ = W[np.ix_(tp_, up_)] * m_[:, None]; W[np.ix_(tp_, up_)] -= r_; W[tp_, ix['B_Spine2']] += r_.sum(1); np.put_along_axis(W, np.argsort(W, 1)[:, :-4], 0, 1); W /= W.sum(1)[:, None]      # the front edge of the armhole stays on the chest: an arm that crosses it lies in front of the cloth, not through it
tf = Fc[pa[Fc[:, 0]] == pn.index('Top')]; sk_ = np.flatnonzero(pa == pn.index('Skin')); d_, h_ = fast.nearest(V[sk_], V, tf, .05); u_ = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); e_ = np.sort(np.concatenate([u_[tf][:, [0, 1]], u_[tf][:, [1, 2]], u_[tf][:, [2, 0]]]), 1); qe, ce = np.unique(e_, axis=0, return_counts=True); rim = np.unique(qe[ce == 1]); far = cKDTree(V[np.isin(u_, rim) & (pa == pn.index('Top'))]).query(V[sk_])[0]
cp_ = V[pa == pn.index('Collar')]; rp_ = V[np.isin(u_, rim) & (pa == pn.index('Top'))]; seam = rp_[cKDTree(cp_).query(rp_)[0] < .020]; ds = cKDTree(seam).query(V)[0]; foot_ = np.flatnonzero((pa == pn.index('Collar')) & (ds < .016)); V[foot_, 2] -= .011; k_ = ss(.065, .018, ds) * np.isin(pa, [pn.index('Top'), pn.index('Skin')]) * (1 - np.clip(3 * (W[:, ix['B_Neck']] + W[:, ix['B_Head']]), 0, 1)); W = W * (1 - k_[:, None]); W[:, ix['B_Spine2']] += k_; np.put_along_axis(W, np.argsort(W, 1)[:, :-4], 0, 1); W /= W.sum(1)[:, None]; print('points at the foot of the collar that move with it', len(seam), int((k_ > .5).sum()))      # the collar is stiff: cloth and skin at its foot go with it
sf = Fc[pa[Fc[:, 0]] == pn.index('Skin')]; vn = fast.vnormals(V, sf)[sk_]; g_ = (h_ >= 0) * (d_ < 0) * ss(.030, .070, far) * (V[sk_, 2] < 1.505); V[sk_] -= vn * np.maximum.reduce([.013 * g_, .040 * (h_ >= 0) * ss(-.012, -.034, d_) * ss(.052, .080, far) * ss(1.275, 1.200, V[sk_, 2]), .013 * (h_ >= 0) * (d_ < 0) * ss(.012, .030, far) * ss(1.24, 1.20, V[sk_, 2]), .008 * ss(.028, .010, ds[sk_])])[:, None]; print('skin under the top drawn in:', int((g_ > .1).sum()), 'points')      # covered skin gives the cloth room to move
A_, B_, C_ = (V[tf[np.maximum(h_, 0)][:, k]] for k in range(3)); e0, e1, e2 = B_ - A_, C_ - A_, V[sk_] - A_; d00, d01, d11, d20, d21 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1), (e2 * e0).sum(1), (e2 * e1).sum(1); dn_ = np.maximum(d00 * d11 - d01 ** 2, 1e-14); v_ = (d11 * d20 - d01 * d21) / dn_; w_ = (d00 * d21 - d01 * d20) / dn_; bc = np.clip(np.c_[1 - v_ - w_, v_, w_], 0, 1); bc /= bc.sum(1)[:, None]
g_ = ((h_ >= 0) * (d_ < 0) * ss(.004, .022, far) * ss(.75, .35, W[sk_][:, arm_].sum(1)))[:, None]; x_ = (W[tf[np.maximum(h_, 0)]] * bc[..., None]).sum(1) * g_ + W[sk_] * (1 - g_); np.put_along_axis(x_, np.argsort(x_, 1)[:, :-4], 0, 1); x_[x_ < .01] = 0; W[sk_] = x_ / x_.sum(1)[:, None]      # covered skin moves with the very piece of cloth over it
tw_ = W[:, [ix[x] for x in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2')]].sum(1); cv_ = np.zeros(len(V), bool); cv_[sk_] = (h_ >= 0) & (d_ < 0) & (far > .003); q_ = (np.abs(V[:, 0]) > .112) & (V[:, 2] > 1.10) & (V[:, 2] < 1.47); lid = (pa[Fc[:, 0]] == pn.index('Skin')) & cv_[Fc].all(1) & q_[Fc].all(1) & (tw_[Fc].min(1) > .55); lid |= (pa[Fc[:, 0]] == pn.index('Skin')) & (np.abs(V[Fc][:, :, 0]).mean(1) > .112) & (V[Fc][:, :, 2].min(1) > 1.08) & (V[Fc][:, :, 2].mean(1) < 1.43) & (tw_[Fc].mean(1) > .42); mat_ = np.array(mat_); mat_[lid] = mats.index('lining'); cc_ = np.concatenate(col); cc_[lid] = L['TopIn|c'][np.flatnonzero(np.array([str(x) for x in L['TopIn|m']]) == 'lining')[0]]; col = [cc_]; print('skin under the armhole turned into dark lining', int(lid.sum()), 'triangles')      # what an arm uncovers beside the armhole is the inside of the top, not a sliver of skin
# a lining bends exactly like the cloth in front of it
for inn, outer in (('TopIn', 'Top'), ('SkirtIn', 'Skirt')):
    a_, b_ = pa == pn.index(inn), pa == pn.index(outer); dd, ii = cKDTree(V[b_]).query(V[a_], 4); q_ = 1 / (dd + 1e-4) ** 2; q_ /= q_.sum(1)[:, None]; near_ = (W[b_][ii] * q_[..., None]).sum(1); g_ = ss(.050, .025, dd[:, 0])[:, None]; x_ = near_ * g_ + W[a_] * (1 - g_); np.put_along_axis(x_, np.argsort(x_, 1)[:, :-4], 0, 1); x_[x_ < .01] = 0; W[a_] = x_ / x_.sum(1)[:, None]
par = np.array([ix[x[1]] if x[1] else -1 for x in JT])
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=pa, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), col=np.concatenate(col), names=np.array(names), parent=par, ride=par, pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), tip=np.array([TIP.get(x[0], (9, 9, 9)) for x in JT]))
d = [np.linalg.det(x[3]) for x in JT]; print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist(), 'det', min(d), max(d))
