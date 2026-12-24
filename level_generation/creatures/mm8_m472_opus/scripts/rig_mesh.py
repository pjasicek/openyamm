"""Step 2b: one mesh with skin weights on our joints (axes as the 3ds Biped donors: x back along the bone, y the hinge). The whole cuirass with its rims, funnels, cord ring
and knot is rigid on ONE joint, B_Spine, whose pivot sits in the waist: metal never bends with the cloth and the cord's roots cannot slide on it. Skin takes the MakeHuman body's
weights, sleeves go by their own rows, hanging cloth, cord ends and hair tips get chains. Pure numpy: reads work/low.npz, body.npz, writes work/rig.npz."""
import json, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import fast
P = Path(__file__).resolve().parents[1]; L = np.load(P / 'work/low.npz'); bd = np.load(P / 'work/body.npz'); RL = np.load(P / 'work/robe_lines.npz'); J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}
un = lambda v: np.asarray(v, float) / np.linalg.norm(v); X, Y, Z = np.eye(3); j = lambda n: J[n][0]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
JT, TIP = [], {}
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
def chain(pre, parent, pts, back=Y):
    for i in range(len(pts) - 1): TIP[f'{pre}{i + 1}'] = pts[i + 1]; add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(np.asarray(pts[i + 1]) - pts[i], back))
up = np.c_[-Z, X, -Y]; WAIST = np.array([0, -.020, 1.000]); C0 = np.array([0, -.037])
add('B_Pelvis', None, j('spine05'), up, 'Bip01 Pelvis'); add('B_Spine', 'B_Pelvis', WAIST, up, 'Bip01 Spine2')
add('B_Neck', 'B_Spine', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head')
ez = j('eye.L')[2]
for s, k in (('Left', 1), ('Right', -1)): add(f'Socket_Eye_{s}', 'B_Head', (k * .0296, -.142, ez), np.eye(3))
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
    add(q + 'Clavicle', 'B_Spine', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle')
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    kn = [j(f'finger{i}-1' + m) for i in (2, 3, 4, 5)]; F = un(np.mean(kn, 0) - j('wrist' + m)); T = un(kn[0] - kn[3]); T = un(T - F * (T @ F)); N = np.cross(F, T) if k > 0 else np.cross(T, F); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -k * T, N], D + 'Hand')      # z out of the palm
    add(f'Socket_Palm_{"Left" if k > 0 else "Right"}', q + 'Hand', j('wrist' + m) + F * .085 + N * .030, np.eye(3))
    for i in range(1, 6):
        p = [J[f'finger{i}-{x}{m}'] for x in (1, 2, 3)]; pts = [p[0][0], p[1][0], p[2][0], p[2][1]]; hg = np.cross(pts[1] - pts[0], pts[3] - pts[2]); hg = un(hg) if np.linalg.norm(hg) > 1e-5 else T
        if i > 1: hg = un(hg * np.sign(hg @ T) * .4 + T * .6) * -k      # a positive turn about y closes the finger on both hands
        elif np.cross(hg, pts[1] - pts[0]) @ N * -1 > 0: hg = -hg
        for x in range(3): add(f'{q}Finger{i}{x + 1}', q + 'Hand' if x == 0 else f'{q}Finger{i}{x}', pts[x], limb(pts[x + 1] - pts[x], hg))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .030], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
# ---- the robe's skirt is a ring of ten chains
SK_ANG = np.array([-162, -125, -85, -45, -12, 12, 45, 85, 125, 162.]); SK_Z = np.array([.930, .640, .340, .020]); sv = L['Skirt|v'].astype(float); sa = np.degrees(np.arctan2(sv[:, 0] - C0[0], -(sv[:, 1] - C0[1]))); sr = np.hypot(sv[:, 0] - C0[0], sv[:, 1] - C0[1])
def sk_r(a, z): d = np.abs((sa - a + 180) % 360 - 180) / 14; w = np.exp(-d ** 2 - ((sv[:, 2] - z) / .10) ** 2) + 1e-12; sl = np.polyfit(sv[:, 2], sr, 1, w=np.sqrt(w)); return sl[0] * z + sl[1]
for i, a in enumerate(SK_ANG): d_ = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); chain(f'Skirt{i}_', 'B_Pelvis', [np.r_[C0 + d_ * (sk_r(a, z) - .006), z] for z in SK_Z], np.r_[d_, 0])
# ---- bells: two plumb chains under each forearm, near the wrist (a) and at the middle (b)
BELL = {}
for s, k in (('L', 1), ('R', -1)):
    e, w = j('lowerarm01.' + s), j('wrist.' + s); v = L[f'Sleeve.{s}|v'].astype(float); hd = un((w - e) * [1, 1, 0]); hl = np.linalg.norm((w - e)[:2]); BELL[s] = (e, w, hd, hl)
    for c, t in (('a', .93), ('b', .50)):
        at = e + (w - e) * t; near = np.abs((v - e) @ hd / hl - t) < .16; low = v[near][:, 2].min(); chain(f'Sleeve{s}{c}', f'B_{s}_Forearm', [at - [0, 0, .045], [at[0], at[1], at[2] * .52 + low * .48], [at[0], at[1], low]], np.r_[-hd[:2], 0])
# ---- cord ends with the skulls rigid on the last joint; hair tips
for s, n in (('R', 3), ('L', 3)): q = RL[s]; c = RL['skull' + s]; chain(f'Cord{s}', 'B_Spine', [q[round(x)] for x in np.linspace(8, 199, n)] + [c + [0, 0, -.02]], Y)
hv = L['Hair|v'].astype(float); hy = lambda z, w=.05: hv[(np.abs(hv[:, 2] - z) < .02) & (np.abs(hv[:, 0]) < w)][:, 1].mean(); HZ = [1.485, 1.410, 1.335, 1.268]
chain('HairB', 'B_Head', [np.r_[0, hy(max(z, 1.285)), z] for z in HZ])
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); pos = np.array([x[2] for x in JT]); print('joints', NJ)
# ---------------------------------------------------------------- weights
def to(b0):
    s = b0[-1] if b0[-2:] in ('.L', '.R') else ''; b = b0[:-2] if s else b0
    if b.startswith(('spine', 'breast', 'root', 'pelvis', 'clavicle', 'shoulder')): return 'B_Spine'
    if b.startswith('neck'): return 'B_Neck'
    if s and b.startswith('finger'): return f'B_{s}_Finger{b[6]}{b[8]}'
    for p, t in (('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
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
    h = ss(.905, .985, v[:, 2])[:, None]; w *= 1 - h; w[:, ix['B_Spine']] += h[:, 0]; return w      # what the cuirass and the cord cover moves with them
def sleeve_w(v, s):
    e, w_, hd, hl = BELL[s]; Sr = np.r_[0, .09, .18, .30, .45, .62, .80, .92, 1.02, 1.16, 1.34, 1.54, 1.74, 1.905, 2.0, 2.0, 1.74, 1.34, 1.12]; n = (len(v) - 1) // len(Sr); assert n * len(Sr) + 1 == len(v); S_ = np.r_[np.repeat(Sr, n), 1.12]; w = np.zeros((len(v), NJ)); b = lambda x: ix[f'B_{s}_{x}']
    g_ = v[:14 * n].reshape(14, n, 3); d_ = np.r_[np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(g_, axis=0), axis=2), 0)].ravel(); ua = np.ones(len(v)); ua[:14 * n] = ss(-.020, .200, d_)      # metres of cloth from the arm hole: its first rows stay seated in the metal, the armpit gets as long a blend as the top
    fa = ss(.72, 1.28, S_); tw = 1 - ss(.05, .75, S_); t = np.clip((v - e) @ hd / hl, 0, 1); dep = (e + (w_ - e) * t[:, None])[:, 2] - v[:, 2]; on = ss(1.02, 1.30, S_); b1 = ss(.045, .125, dep) * on; g = ss(.42, .95, (v - e) @ hd / hl)
    w[:, b('UpperArm')] = ua * (1 - fa) * (1 - tw); w[:, b('UpperArmTwist')] = ua * (1 - fa) * tw; w[:, ix['B_Spine']] = 1 - ua; w[:, b('Forearm')] = fa * (1 - b1)
    for c, gg in (('a', g), ('b', 1 - g)): mid = TIP[f'Sleeve{s}{c}1'][2]; hi = pos[ix[f'Sleeve{s}{c}1']][2]; b2 = ss(.55, 1.45, (hi - v[:, 2]) / (hi - mid)); w[:, ix[f'Sleeve{s}{c}1']] = fa * b1 * gg * (1 - b2); w[:, ix[f'Sleeve{s}{c}2']] = fa * b1 * gg * b2
    return w
def hair_w(v):
    """Round the face with the head, at the collar with the neck, on the shoulders and the chest with the plate it rests on; the back hair passes from the neck to its own chain."""
    z = v[:, 2]; bk = ss(.030, .070, v[:, 1]); h = ss(1.475, 1.570, z) * (1 - bk) + ss(1.485, 1.625, z) * bk; w = np.zeros((len(v), NJ)); sp = ss(1.505, 1.445, z); t = np.zeros_like(w); along(t, np.interp(-z, -np.array(HZ), np.arange(4)), [ix[f'HairB{q}'] for q in (1, 2, 3)], ix['B_Neck'])
    on = np.maximum(ss(.040, .080, np.abs(v[:, 0])) * ss(1.490, 1.440, z), .75 * np.exp(-((z - 1.415) / .030) ** 2)); w += t * ((1 - h) * bk * (1 - on))[:, None]; w[:, ix['B_Spine']] += (1 - h) * bk * on      # what lies on the shoulder stays on it
    w[:, ix['B_Spine']] += (1 - h) * (1 - bk) * sp; w[:, ix['B_Neck']] += (1 - h) * (1 - bk) * (1 - sp); w[:, ix['B_Head']] += h; return w
def skin_w(v):
    w = np.zeros((len(v), NJ))
    x = v[:, 2] - .75 * np.clip(v[:, 1] + .03, -.05, .04); c_ = ss(1.425, 1.470, x); h = np.maximum(ss(1.480, 1.535, x), (v[:, 1] < -.075) * ss(1.446, 1.466, v[:, 2])); w[:, ix['B_Spine']] = 1 - c_; w[:, ix['B_Neck']] = c_ * (1 - h); w[:, ix['B_Head']] = c_ * h; return w
def cord_w(v, s, n): q = RL[s]; i = cKDTree(q).query(v)[1]; w = np.zeros((len(v), NJ)); P_ = np.linspace(8, 199, n); along(w, np.interp(i, P_, np.arange(n)) + .25 + .25 * i / 199, [ix[f'Cord{s}{x + 1}'] for x in range(n - 1)] + [ix[f'Cord{s}{n}']], ix['B_Spine']); h = ss(10, 0, i)[:, None]; w *= 1 - h; w[:, ix['B_Spine']] += h[:, 0]; return w
RIGID = ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2', 'PlugArm', 'PlugWaist', 'CordRing', 'Knot0', 'Knot1')
# what the joints hang on in the GLB. When the game turns the head (half in the neck, half in the head), the hair's upper part takes the neck's half and what lies on the back stays with the trunk.
RIDE = {'HairB1': 'B_Neck', 'HairB2': 'B_Spine', 'HairB3': 'B_Spine'}
Vv, Fc, part, W, mat_, col = [], [], [], [], [], []; pn = sorted({x[:-2] for x in L.files if x.endswith('|v')}); mats = sorted({str(x) for n in pn for x in L[n + '|m']}); nb = 0
for pi, n in enumerate(pn):
    v, f = L[n + '|v'].astype(float), L[n + '|f'].astype(int); ed = fast.edges(f); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Eye', 'Brow'): one('B_Head')
    elif base in RIGID: one('B_Spine')
    elif base == 'Hair': w = hair_w(v)
    elif base in ('Skirt', 'SkirtIn'):
        w = skirt_w(v)
        if base == 'SkirtIn': w[-1] = 0; w[-1, [ix[f'Skirt{q}_2'] for q in (1, 3, 6, 8)]] = .25      # the middle of the ceiling hangs between four chains
    elif base == 'Sleeve': w = sleeve_w(v, s); w = smooth(w, ed, 1)
    elif base in ('CordR', 'CordL'): w = cord_w(v, base[-1], 3)
    elif base in ('SkullR', 'SkullL'): one(f'Cord{base[-1]}3')
    elif base == 'Shoe':
        a = j('foot.' + s)[2]; g = ss(a + .075, a + .015, v[:, 2]); t = ss(-.105, -.140, v[:, 1]) * g; w[:, ix[f'B_{s}_Calf']] = 1 - g; w[:, ix[f'B_{s}_Foot']] = g - t; w[:, ix[f'B_{s}_Toe0']] = t
    elif base == 'Collar': w = skin_w(v); t = np.repeat([0., .55, 1.], len(v) // 3)[:, None]; w *= t; w[:, ix['B_Spine']] += 1 - t[:, 0]      # its foot sits in the metal, its edge on the neck
    elif base == 'Skin':
        w = skin_w(v)
        w = smooth(w, ed, 2); q = (v[:, 1] < -.080) & (v[:, 2] > 1.470); w[q] = 0; w[q, ix['B_Head']] = 1
    elif base == 'Hand':
        w = smooth(sample(v), ed, 1); p0, p1 = j(f'lowerarm01.{s}'), j(f'wrist.{s}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); w[:, ix[f'B_{s}_Forearm']] += w[:, ix[f'B_{s}_UpperArm']]; w[:, ix[f'B_{s}_UpperArm']] = 0; k = ss(.15, .85, u); x = w[:, ix[f'B_{s}_Forearm']].copy(); w[:, ix[f'B_{s}_Forearm']] = x * (1 - k); w[:, ix[f'B_{s}_ForearmTwist']] += x * k
    else: raise SystemExit('no weights for ' + n)
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    Vv.append(v); W.append(w); part += [pi] * len(v); Fc.append(f + nb); nb += len(v); mat_ += [mats.index(str(x)) for x in L[n + '|m']]; col.append(L[n + '|c'])
V, W, Fc = np.concatenate(Vv), np.concatenate(W), np.concatenate(Fc)
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=np.array(part), parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), col=np.concatenate(col), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), ride=np.array([ix[RIDE.get(x[0], x[1])] if x[1] else -1 for x in JT]), pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), tip=np.array([TIP.get(x[0], (9, 9, 9)) for x in JT]))
d = [np.linalg.det(x[3]) for x in JT]; print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist(), 'det', min(d), max(d))
