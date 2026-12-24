"""Step 2b: one mesh with skin weights on 109 joints (axes as the 3ds Biped donors: x back along the bone, y the hinge). Body weights come from the MakeHuman
body under the clothes; coat skirt and cape hang on chains. Pure numpy: reads work/low.npz, body.npz, body_joints.json, writes work/rig.npz.
Run with claude_shared/gltf_venv."""
import json, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import fast
P = Path(__file__).resolve().parents[1]; L = dict(np.load(P / 'work/low.npz')); FZ = P / 'work/frozen/low_body.npz'; HEADSET = ('Skin', 'Eye', 'Hair', 'Teeth', 'Cavity'); L = {**{k: v for k, v in L.items() if k.split('|')[0].split('.')[0] in HEADSET}, **{k: v for k, v in np.load(FZ).items() if k.split('|')[0].split('.')[0] not in HEADSET}} if FZ.exists() else L; bd = np.load(P / 'work/body.npz'); J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}
un = lambda v: np.asarray(v, float) / np.linalg.norm(v); X, Y, Z = np.eye(3); j = lambda n: J[n][0]; EZ = j('eye.L')[2]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
JT = []
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up, 'Bip01 Pelvis'); add('B_Spine', 'B_Pelvis', (0, .012, .985), up, 'Bip01 Spine'); add('B_Spine1', 'B_Spine', (0, .018, 1.090), up, 'Bip01 Spine1'); add('B_Spine2', 'B_Spine1', (0, .024, 1.210), up, 'Bip01 Spine2')
add('B_Neck', 'B_Spine2', j('neck01') + [0, .012, -.022], bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head') + [0, .012, 0], up, 'Bip01 Head'); add('B_Jaw', 'B_Head', j('jaw'), up)
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
    add(q + 'Clavicle', 'B_Spine2', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle')
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    kn = [j(f'finger{i}-1{m}') for i in (2, 3, 4, 5)]; F = un(np.mean(kn, 0) - j('wrist' + m)); T = un(kn[0] - kn[3]); T = un(T - F * (T @ F)); T = T * -k; N = np.cross(T, F); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, T, N], D + 'Hand')      # z out of the palm; y runs to the thumb (right) or away from it (left)
    if s == 'L': add('Socket_Palm_L', q + 'Hand', j('wrist' + m) + F * .075 + N * .020, JT[-1][3])
    else: add('Socket_Palm_R', q + 'Hand', j('wrist' + m) + F * .075 + N * .020, JT[-1][3])
    for i in range(1, 6):
        p = [J[f'finger{i}-{x}{m}'] for x in (1, 2, 3)]; pts = [p[0][0], p[1][0], p[2][0], p[2][1]]; hg = np.cross(pts[1] - pts[0], pts[3] - pts[2]); hg = un(hg) if np.linalg.norm(hg) > 1e-5 else T
        if i > 1: hg = un(hg * np.sign(hg @ T) * .4 + T * .6)
        elif hg @ T < 0: hg = -hg
        for x in range(3): add(f'{q}Finger{i}{x + 1}', q + 'Hand' if x == 0 else f'{q}Finger{i}{x}', pts[x], limb(pts[x + 1] - pts[x], hg))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .022], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
TIP = {}
def chain(pre, parent, pts, back=Y):
    for i in range(len(pts) - 1): TIP[f'{pre}{i + 1}'] = pts[i + 1]; add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(pts[i + 1] - pts[i], back))
# hanging cloth: the coat is a ring of ten chains, the cape a sheet of five
C0 = np.array([0, .0]); SK_ANG = np.array([-162, -125, -88, -48, -12, 12, 48, 88, 125, 162.]); SK_Z = np.array([.880, .690, .500, .312]); sv = L['Skirt|v']; sa = np.degrees(np.arctan2(sv[:, 0] - C0[0], -(sv[:, 1] - C0[1]))); sr = np.hypot(sv[:, 0] - C0[0], sv[:, 1] - C0[1])
def sk_r(a, z): d = np.abs((sa - a + 180) % 360 - 180) / 14; w = np.exp(-d ** 2 - ((sv[:, 2] - z) / .08) ** 2) + 1e-12; sl = np.polyfit(sv[:, 2], sr, 1, w=np.sqrt(w)); return sl[0] * z + sl[1]
for i, a in enumerate(SK_ANG): d_ = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); pts = [np.r_[C0 + d_ * (sk_r(a, z) - .008), z] for z in SK_Z]; chain(f'Skirt{i}_', 'B_Pelvis', pts, np.r_[d_, 0])
cg = np.load(P / 'work/g_cape.npz')['Cape|v']; CR, CC = 120, 280; CG = cg[:CR * CC].reshape(CR, CC, 3); CP_U = np.array([.05, .275, .5, .725, .95]); CP_V = np.array([.12, .34, .56, .78, 1.]); NC = 4
def cape_at(u, v): i, k = round(v * (CR - 1)), round(u * (CC - 1)); return CG[max(0, i - 4):i + 5, max(0, k - 13):k + 14].mean((0, 1)) * [1, 1, 0] + [0, 0, CG[i, k, 2]]
CPN = np.array([[cape_at(u, v) for v in CP_V] for u in CP_U])
for i in range(5): chain(f'Cape{i}_', 'B_Spine2', CPN[i], un(CPN[i, 3] * [1, 1, 0] - [0, -.1, 0]))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); pos = np.array([x[2] for x in JT]); print('joints', NJ)
# ---------------------------------------------------------------- weights
def to(b0):
    s = b0[-1] if b0[-2:] in ('.L', '.R') else ''; b = b0[:-2] if s else b0
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b == 'spine04': return 'B_Spine'
    if b in ('spine03', 'spine02'): return 'B_Spine1'
    if b in ('spine01', 'breast'): return 'B_Spine2'
    if b.startswith('neck'): return 'B_Neck'
    if b in ('jaw', 'oris01', 'oris07') or b.startswith('tongue'): return 'B_Jaw'
    if s and b.startswith('finger'): return f'B_{s}_Finger{b[6]}{b[8]}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if b0 in J else None
bw = np.zeros((len(bd['v']), NJ))
for i, n in enumerate(bd['names']):
    t = to(str(n))
    if t: bw[:, ix[t]] += bd['w'][:, i]
bw /= np.maximum(bw.sum(1), 1e-9)[:, None]; BV_, BF = bd['v'], bd['f']; KT = cKDTree(BV_[BF].mean(1))
def sample(p, S=None):
    tree, SV, SF, SW = S or (KT, BV_, BF, bw); _, c = tree.query(p, k=12); out = np.zeros((len(p), NJ))
    for i, q in enumerate(p):
        best = (9, None)
        for f in c[i]:
            a, b, d = SV[SF[f]]; A = np.c_[b - a, d - a]; uv, *_ = np.linalg.lstsq(A, q - a, rcond=None); u, v = np.clip(uv, 0, 1); k = max(1, u + v); u, v = u / k, v / k; h = a + A @ [u, v]; dd = np.linalg.norm(q - h)
            if dd < best[0]: best = (dd, (SF[f], (1 - u - v, u, v)))
        out[i] = np.array(best[1][1]) @ SW[best[1][0]]
    return out
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def smooth_len(w, v, ed, m, it):                            # as smooth(), but close neighbours pull harder: the change is spread by distance
    k = 1 / np.maximum(np.linalg.norm(v[ed[:, 0]] - v[ed[:, 1]], axis=1), .004)[:, None]; n = np.zeros((len(w), 1)); np.add.at(n, ed[:, 0], k); np.add.at(n, ed[:, 1], k); w0 = w.copy(); m = m[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]] * k); np.add.at(a, ed[:, 1], w[ed[:, 0]] * k); w = w0 * (1 - m) + (.3 * w + .7 * a / n) * m
    return w
def along(w, u, ids, par):                                 # u: position along a chain in joints (0 = first joint)
    q = np.clip(u - .5, -.5, len(ids) - 1); lo = np.floor(q).astype(int); fr = q - lo; rows = np.arange(len(w))
    for b, a in ((lo, 1 - fr), (lo + 1, fr)): t = np.where(b < 0, par, np.array(ids)[np.clip(b, 0, len(ids) - 1)]); np.add.at(w, (rows, t), a)
    return w
def lin(t): t = np.clip(t, 0, 1); return .75 * t + .25 * t * t * (3 - 2 * t)      # nearly even between two chains: no spot takes the whole pull
def skirt_w(v):
    a = np.degrees(np.arctan2(v[:, 0] - C0[0], -(v[:, 1] - C0[1]))); A = np.r_[SK_ANG[-1] - 360, SK_ANG, SK_ANG[0] + 360]; k = np.clip(np.searchsorted(A, a) - 1, 0, 10); f = lin((a - A[k]) / (A[k + 1] - A[k])); u = np.interp(-v[:, 2], -SK_Z, np.arange(4)); w = np.zeros((len(v), NJ))
    for c, g in (((k - 1) % 10, 1 - f), (k % 10, f)):
        for i in range(10):
            m = c == i
            if m.any(): w[m] += along(np.zeros((m.sum(), NJ)), u[m], [ix[f'Skirt{i}_{q}'] for q in (1, 2, 3)], ix['B_Pelvis']) * g[m][:, None]
    return w
CT = cKDTree(CG.reshape(-1, 3))
def cape_w(v):
    i = CT.query(v)[1]; r, s = i // CC / (CR - 1), i % CC / (CC - 1); k = np.clip(np.searchsorted(CP_U, s) - 1, 0, 3); f = lin((s - CP_U[k]) / (CP_U[k + 1] - CP_U[k])); w = np.zeros((len(v), NJ)); u = np.interp(r, np.r_[0, CP_V], np.r_[0, np.arange(NC + 1)])
    for c, g in ((k, 1 - f), (k + 1, f)):
        for i in range(5):
            m = c == i
            if m.any(): w[m] += along(np.zeros((m.sum(), NJ)), u[m], [ix[f'Cape{i}_{q}'] for q in range(1, NC + 1)], ix['B_Spine2']) * g[m][:, None]
    return w, r
def trim(w): np.put_along_axis(w, np.argsort(w, 1)[:, :-4], 0, 1); w[w < .01] = 0; return w / w.sum(1)[:, None]
def parts_of(f, n):                                        # connected pieces of a part
    p = np.arange(n)
    for _ in range(60):
        q = p.copy(); m = p[f].min(1); [np.minimum.at(q, f[:, i], m) for i in range(3)]
        if (q == p).all(): break
        p = q
    return p
def top_w(v, ed, base):
    w = sample(v); w[:, ix['B_Spine2']] += w[:, [ix[x] for x in ('B_Neck', 'B_Head', 'B_Jaw')]].sum(1); w[:, [ix[x] for x in ('B_Neck', 'B_Head', 'B_Jaw')]] = 0
    for t, k in (('L', 1), ('R', -1)):
        g = [ix[x] for x in names if x.startswith((f'B_{t}_Hand', f'B_{t}_Finger'))]; w[:, ix[f'B_{t}_Forearm']] += w[:, g].sum(1); w[:, g] = 0; w[:, ix['B_Pelvis']] += w[:, [ix[f'B_{t}_Thigh'], ix[f'B_{t}_Calf']]].sum(1); w[:, [ix[f'B_{t}_Thigh'], ix[f'B_{t}_Calf']]] = 0
        e, wr = j('lowerarm01.' + t), j('wrist.' + t); out = ss(.27, .32, v[:, 0] * k); tt = (v - e) @ (wr - e) / ((wr - e) @ (wr - e)); fa = ss(-.24, .24, tt); w *= (1 - out)[:, None]; w[:, ix[f'B_{t}_Forearm']] += out * fa; w[:, ix[f'B_{t}_UpperArm']] += out * (1 - fa)      # a loose sleeve hangs far below its arm: elbow by distance along the arm, not by the nearest skin
    w = smooth(w, ed, 6 if base == 'Top' else 3)
    for t, k in (('L', 1), ('R', -1)):                      # the wide armhole: the pull of a raised arm is shared by the whole side of the bodice
        x = v[:, 0] * k; m = ss(.09, .15, x) * ss(.34, .27, x) * ss(1.00, 1.05, v[:, 2]) * ss(1.36, 1.24, v[:, 2]); w = smooth_len(w, v, ed, m, 400); g = w[:, ix[f'B_{t}_Forearm']] * (1 - ss(.25, .38, x)) * (x > 0); w[:, ix[f'B_{t}_Forearm']] -= g; w[:, ix[f'B_{t}_UpperArm']] += g; g = w[:, ix['B_Spine']] * m; w[:, ix['B_Spine']] -= g; w[:, ix['B_Spine1']] += g      # few bones in the armpit: what the limit of four would cut off makes jumps
    m = ss(.13, .07, np.abs(v[:, 0])) * ss(1.17, 1.25, v[:, 2]) * ss(.03, -.03, v[:, 1]); w *= (1 - m)[:, None]; w[:, ix['B_Spine2']] += m      # the V with shirt and brooch keeps its shape when the shoulders move
    h = ss(1.010, .945, v[:, 2]) * (np.abs(v[:, 0]) < .27); w *= (1 - h)[:, None]; w[:, ix['B_Pelvis']] += h; return w
def twist(w, v, base):
    for t in 'LR':
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u)
            if b == 'UpperArm' and base in ('Top', 'SleeveIn'): k = np.maximum(k, ss(.37, .23, np.abs(v[:, 0])))
            if b == 'Forearm' and base in ('Top', 'SleeveIn'): k = k * .6      # the wide sleeve turns less than the wrist
            x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    return w
V, Fc, part, W, mat_, col, TOPS = [], [], [], [], [], [], None; pn = sorted({x[:-2] for x in L if x.endswith('|v')}); mats = sorted({str(m) for n in pn for m in L[n + '|m']}); nb = 0
for pi in sorted(range(len(pn)), key=lambda i: {'Top': 0, 'Shirt': 1, 'Skirt': 1}.get(pn[i], 2)):      # the bodice first: what lies on it takes its weights
    n = pn[pi]; v, f = L[n + '|v'].astype(float), L[n + '|f'].astype(int); ed = fast.edges(f); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Eye', 'Hair'): one('B_Head')
    elif base in ('Teeth', 'Cavity'):
        c = parts_of(f, len(v)) if base == 'Teeth' else np.arange(len(v)); lo = np.array([v[c == q][:, 2].mean() for q in c]) - EZ; k = (lo < -.0835).astype(float) if base == 'Teeth' else ss(-.077, -.088, lo) ; w[:, ix['B_Jaw']] = k; w[:, ix['B_Head']] = 1 - k
    elif base in ('Belt', 'Buckle'): one('B_Pelvis')
    elif base in ('Collar', 'Collar_rim'): k = .72 * ss(1.40, 1.52, v[:, 2]) * ss(-.03, .05, v[:, 1]); w[:, ix['B_Neck']] = k; w[:, ix['B_Spine2']] = 1 - k      # its back gives way when the head tips back
    elif base in ('Skirt', 'SkirtIn'):
        w = skirt_w(v)
        if base == 'Skirt': SKS = (cKDTree(v[f].mean(1)), v, f, trim(w.copy()))
    elif base in ('Cape', 'CapeIn'):                       # its shoulders lie on the coat's shoulders and lift with them
        w, r = cape_w(v); a = sample(v, TOPS); c = [ix['B_L_Clavicle'], ix['B_R_Clavicle']]; u = a[:, [ix[x] for x in names if 'UpperArm' in x]].sum(1); q = np.zeros_like(w); q[:, c] = a[:, c]; q[:, ix['B_Spine2']] = 1 - q[:, c].sum(1); k = ss(.34, .10, r)[:, None]; w = w * (1 - k) + q * k
    elif base == 'Leg': w[:, ix[f'B_{s}_Calf']] = k = ss(.56, .44, v[:, 2]); w[:, ix[f'B_{s}_Thigh']] = 1 - k
    elif base == 'Shoe':
        a = j('foot.' + s)[2]; g = ss(a + .075, a + .015, v[:, 2]); t = ss(-.105, -.150, v[:, 1]) * g; w[:, ix[f'B_{s}_Calf']] = 1 - g; w[:, ix[f'B_{s}_Foot']] = g - t; w[:, ix[f'B_{s}_Toe0']] = t
    elif base in ('Top', 'SleeveIn'): w = twist(top_w(v, ed, base), v, base); TOPS = TOPS or (cKDTree(v[f].mean(1)), v, f, trim(w.copy())); w = sample(v, TOPS) if base == 'SleeveIn' else w
    elif base in ('Front', 'Neck_rim', 'Band'): w = sample(v, TOPS)      # the band's back end curls into a small knot at Attack f8..12: every weighting that lays it flat lets the coat through (tried: .12, .2, .4, .6 to the spine, whole band or back end only)
    elif base in ('Brooch', 'Clasps'):                     # metal stays rigid: each piece takes the mean weights of the cloth under it
        c = parts_of(f, len(v))
        for q in np.unique(c): m = c == q; o = v[m].mean(0)[None]; w[m] = sample(o, SKS if o[0, 2] < .917 else TOPS)[0]
    elif base == 'Cuff': w = twist(np.eye(NJ)[np.full(len(v), ix[f'B_{s}_Forearm'])], v, base)
    elif base == 'Nails':
        c = parts_of(f, len(v))
        for q in np.unique(c): m = c == q; b = min(range(1, 6), key=lambda i: np.linalg.norm(J[f'finger{i}-3.{s}'][1] - v[m].mean(0))); w[m] = 0; w[m, ix[f'B_{s}_Finger{b}3']] = 1
    else:
        w = twist(sample(v), v, base)
        if base == 'Skin': w = smooth(w, ed, 2)
        elif base == 'Hand': w = smooth(w, ed, 1)
        elif base in ('Shirt', 'Shirt_rim'): w = smooth(w, ed, 3); w[:, ix['B_Spine2']] += w[:, [ix[x] for x in ('B_Head', 'B_Jaw')]].sum(1); w[:, [ix[x] for x in ('B_Head', 'B_Jaw')]] = 0; k = ss(1.370, 1.410, v[:, 2])[:, None]; w = w * k + smooth(sample(v, TOPS), ed, 2) * (1 - k)      # under the coat it moves with the coat
        if base == 'Shirt': SHS = (cKDTree(v[f].mean(1)), v, f, trim(w.copy()))
        if base == 'Skin': k = np.maximum(ss(1.370, 1.430, v[:, 2]), ss(-.090, -.108, v[:, 1]))[:, None]; m = k[:, 0] < 1; w[m] = w[m] * k[m] + sample(v[m], SHS) * (1 - k[m]); w = smooth_len(w, v, ed, ss(1.345, 1.375, v[:, 2]) * ss(1.525, 1.465, v[:, 2]) * ss(-.125, -.095, v[:, 1]), 300)      # and the skin of neck and breast with the shirt
    w = trim(w); V.append(v); W.append(w); part += [pi] * len(v); Fc.append(f + nb); nb += len(v); mat_ += [mats.index(str(m)) for m in L[n + '|m']]; col.append(L[n + '|c'])
V, W, Fc = np.concatenate(V), np.concatenate(W), np.concatenate(Fc)
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=np.array(part), parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), col=np.concatenate(col), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), tip=np.array([TIP.get(x[0], (9, 9, 9)) for x in JT]))
d = [np.linalg.det(x[3]) for x in JT]; print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist(), 'det', min(d), max(d), 'joints without cloth or skin', [n for i, n in enumerate(names) if W[:, i].max() == 0])
