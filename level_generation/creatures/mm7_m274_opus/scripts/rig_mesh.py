"""Step 2b: one mesh with skin weights on our joints (axes as the 3ds Biped donors: x back along the bone, y the hinge). Body weights come from
the MakeHuman body under the clothes, hanging cloth gets chains. Pure numpy: reads work/low.npz, body.npz, writes work/rig.npz.
The staff is in his LEFT hand; the donors hold it in the right, so 'donor' names the opposite side (clips.py mirrors)."""
import json, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import fast
P = Path(__file__).resolve().parents[1]; L = np.load(P / 'work/low.npz'); bd = np.load(P / 'work/body.npz'); J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}; GR = {k: np.array(v) for k, v in json.loads((P / 'work/grip.json').read_text()).items()}
un = lambda v: np.asarray(v, float) / np.linalg.norm(v); X, Y, Z = np.eye(3); j = lambda n: J[n][0]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
JT = []
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up, 'Bip01 Pelvis'); add('B_Spine', 'B_Pelvis', (0, .012, 1.095), up, 'Bip01 Spine'); add('B_Spine1', 'B_Spine', (0, .020, 1.215), up, 'Bip01 Spine1'); add('B_Spine2', 'B_Spine1', (0, .030, 1.350), up, 'Bip01 Spine2')
add('B_Neck', 'B_Spine2', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head')
for s, k, o in (('L', 1, 'R'), ('R', -1, 'L')):
    m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {o} '
    add(q + 'Clavicle', 'B_Spine2', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle')
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    if s == 'L':
        F = un(GR['along']); T = un(GR['axis'] - F * (GR['axis'] @ F)); N = np.cross(F, T); assert N @ GR['palm'] > .85, N @ GR['palm']; add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -T, N], D + 'Hand')
        A = un(GR['axis']); x_ = un(F - A * (F @ A)); add('Staff', q + 'Hand', GR['centre'], np.c_[x_, A, np.cross(x_, A)])      # y runs up the staff, towards the thumb
    else:
        kn = [j(f'finger{i}-1.R') for i in (2, 3, 4, 5)]; F = un(np.mean(kn, 0) - j('wrist.R')); T = un(kn[0] - kn[3]); T = un(T - F * (T @ F)); N = np.cross(T, F); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, T, N], D + 'Hand')      # z out of the palm
        for i in range(1, 6):
            p = [J[f'finger{i}-{x}.R'] for x in (1, 2, 3)]; pts = [p[0][0], p[1][0], p[2][0], p[2][1]]; hg = np.cross(pts[1] - pts[0], pts[3] - pts[2]); hg = un(hg) if np.linalg.norm(hg) > 1e-5 else T
            if i > 1: hg = un(hg * np.sign(hg @ T) * .4 + T * .6)
            elif hg @ F < 0: pass
            for x in range(3): add(f'B_R_Finger{i}{x + 1}', q + 'Hand' if x == 0 else f'B_R_Finger{i}{x}', pts[x], limb(pts[x + 1] - pts[x], hg))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .024], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
TIP = {}
def chain(pre, parent, pts, back=Y):
    for i in range(len(pts) - 1): TIP[f'{pre}{i + 1}'] = pts[i + 1]; add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(pts[i + 1] - pts[i], back))
# hanging cloth: the skirt (with the inner robe) is a ring of ten chains, the cape a sheet of five
C0 = np.array([0, .005]); SK_ANG = np.array([-162, -125, -85, -45, -10, 10, 45, 85, 125, 162.]); SK_Z = np.array([1.030, .730, .410, .092]); sv = L['Skirt|v']; sa = np.degrees(np.arctan2(sv[:, 0] - C0[0], -(sv[:, 1] - C0[1]))); sr = np.hypot(sv[:, 0] - C0[0], sv[:, 1] - C0[1])
def sk_r(a, z): d = np.abs((sa - a + 180) % 360 - 180) / 14; w = np.exp(-d ** 2 - ((sv[:, 2] - z) / .10) ** 2) + 1e-12; sl = np.polyfit(sv[:, 2], sr, 1, w=np.sqrt(w)); return sl[0] * z + sl[1]
for i, a in enumerate(SK_ANG): d_ = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); pts = [np.r_[C0 + d_ * (sk_r(a, z) - .008), z] for z in SK_Z]; chain(f'Skirt{i}_', 'B_Pelvis', pts, np.r_[d_, 0])
cg = np.load(P / 'work/g_cape.npz')['Cape|v']; CR, CC = 130, 300; CG = cg[:CR * CC].reshape(CR, CC, 3); CP_U = np.array([.05, .275, .5, .725, .95]); CP_V = np.linspace(0, 1, 6)
def cape_at(u, v): i, k = round(v * (CR - 1)), round(u * (CC - 1)); return CG[max(0, i - 4):i + 5, max(0, k - 13):k + 14].mean((0, 1)) * [1, 1, 0] + [0, 0, CG[i, k, 2]]
CPN = np.array([[cape_at(u, v) for v in CP_V] for u in CP_U])
for i in range(5): chain(f'Cape{i}_', 'B_Spine2', CPN[i], un(CPN[i, 3] * [1, 1, 0] - [0, -.1, 0]))
for s, k in (('L', 1), ('R', -1)):
    e, w = j('lowerarm01.' + s), j('wrist.' + s); t = L['Top|v']; t = t[t[:, 0] * k > .3]; tip = t[t[:, 2].argmin()]; a0 = e + (w - e) * .72 + [0, 0, -.035]; chain(f'Sleeve{s}', f'B_{s}_Forearm', [a0, a0 * .5 + tip * .5, tip])
bv = L['Beard|v']; BZ = [1.560, 1.450, 1.335, bv[:, 2].min()]; chain('Beard', 'B_Spine2', [np.r_[0, bv[np.abs(bv[:, 2] - max(z, BZ[3] + .012)) < .02][:, 1].mean(), z] for z in BZ])
for s, k in (('L', 1), ('R', -1)): add(f'Mantle{s}', 'B_Spine2', (k * .115, .02, 1.520), bone((k, 0, 0), Y))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); pos = np.array([x[2] for x in JT]); print('joints', NJ)
# ---------------------------------------------------------------- weights
def to(b0):
    s = b0[-1] if b0[-2:] in ('.L', '.R') else ''; b = b0[:-2] if s else b0
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b == 'spine04': return 'B_Spine'
    if b in ('spine03', 'spine02'): return 'B_Spine1'
    if b in ('spine01', 'breast'): return 'B_Spine2'
    if b.startswith('neck'): return 'B_Neck'
    if s == 'R' and b.startswith('finger'): return f'B_R_Finger{b[6]}{b[8]}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('finger', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if b0 in J else None
bw = np.zeros((len(bd['v']), NJ))
for i, n in enumerate(bd['names']):
    t = to(str(n))
    if t: bw[:, ix[t]] += bd['w'][:, i]
bw /= np.maximum(bw.sum(1), 1e-9)[:, None]; BV_, BF = bd['v'], bd['f']; cen = BV_[BF].mean(1); KT = cKDTree(cen)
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
def along(w, i, u, ids, par):                              # u: position along a chain in joints (0 = first joint)
    q = np.clip(u - .5, -.5, len(ids) - 1); lo = np.floor(q).astype(int); fr = q - lo; rows = np.arange(len(w)) if i is None else i
    for b, a in ((lo, 1 - fr), (lo + 1, fr)): t = np.where(b < 0, par, np.array(ids)[np.clip(b, 0, len(ids) - 1)]); np.add.at(w, (rows, t), a)
def skirt_w(v):
    a = np.degrees(np.arctan2(v[:, 0] - C0[0], -(v[:, 1] - C0[1]))); A = np.r_[SK_ANG[-1] - 360, SK_ANG, SK_ANG[0] + 360]; k = np.clip(np.searchsorted(A, a) - 1, 0, 10); f = ss(0, 1, (a - A[k]) / (A[k + 1] - A[k])); u = np.interp(-v[:, 2], -SK_Z, np.arange(4)); w = np.zeros((len(v), NJ)); P_ = ix['B_Pelvis']
    for c, g in (((k - 1) % 10, 1 - f), (k % 10, f)):
        t = np.zeros((len(v), NJ))
        for i in range(10): m = c == i; t[m] += (lambda z: (along(z, None, u[m], [ix[f'Skirt{i}_{q}'] for q in (1, 2, 3)], P_), z)[1])(np.zeros((m.sum(), NJ)))
        w += t * g[:, None]
    return w
CT = cKDTree(CG.reshape(-1, 3))
def cape_w(v):
    i = CT.query(v)[1]; r, s = i // CC / (CR - 1), i % CC / (CC - 1); k = np.clip(np.searchsorted(CP_U, s) - 1, 0, 3); f = ss(0, 1, (s - CP_U[k]) / (CP_U[k + 1] - CP_U[k])); w = np.zeros((len(v), NJ))
    for c, g in ((k, 1 - f), (k + 1, f)):
        for i in range(5): m = c == i; t = np.zeros((m.sum(), NJ)); along(t, None, r[m] * 5, [ix[f'Cape{i}_{q}'] for q in range(1, 6)], ix['B_Spine2']); w[m] += t * g[m][:, None]
    return w
def beard_w(v): w = np.zeros((len(v), NJ)); b = np.zeros_like(w); along(b, None, np.interp(-v[:, 2], -np.array(BZ), np.arange(4)) + .5 * ss(1.50, 1.56, v[:, 2]), [ix[f'Beard{q}'] for q in (1, 2, 3)], ix['Beard1']); h = ss(1.505, 1.612, v[:, 2])[:, None]; w = b * (1 - h); w[:, ix['B_Head']] += h[:, 0]; return w
V, Fc, part, W, mat_, col = [], [], [], [], [], []; pn = sorted({x[:-2] for x in L.files if x.endswith('|v')}); mats = sorted({str(L[n + '|m']) for n in pn}); nb = 0
for pi, n in enumerate(pn):
    v, f = L[n + '|v'].astype(float), L[n + '|f'].astype(int); ed = fast.edges(f); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Eye', 'Brow', 'Hair'): one('B_Head')
    elif base in ('Belt', 'Medal', 'Gem'): one('B_Pelvis')
    elif base in ('Collar', 'Collar_rim', 'Roll'): one('B_Spine2')
    elif base in ('Mantle', 'Mantle_rim'):
        for t, k in (('L', 1), ('R', -1)): m = ss(.095, .205, v[:, 0] * k); w[:, ix['Mantle' + t]] = m
        w[:, ix['B_Spine2']] = 1 - w.sum(1)
    elif base in ('Beard', 'Braid', 'Ring', 'Tassel'): w = beard_w(v if base in ('Beard', 'Braid') else np.tile(v.mean(0), (len(v), 1)))
    elif base in ('Skirt', 'SkirtIn', 'Inner', 'InnerBack'): w = skirt_w(v)
    elif base in ('Cape', 'CapeIn'): w = cape_w(v)
    elif base == 'Leg':                                    # hidden legs, slim enough to stay under the robe
        q_ = v[:, 2].round(3); cen = np.array([v[np.abs(v[:, 2] - z) < .02].mean(0) for z in v[:, 2]]); f_ = 1 - .24 * ss(.42, .55, v[:, 2])[:, None]; v[:, :2] = (cen + (v - cen) * f_)[:, :2]; k = ss(.60, .47, v[:, 2]); w[:, ix[f'B_{s}_Calf']] = k; w[:, ix[f'B_{s}_Thigh']] = 1 - k
    elif base == 'Shoe':
        a = j('foot.' + s)[2]; g = ss(a + .075, a + .015, v[:, 2]); t = ss(-.112, -.155, v[:, 1]) * g; w[:, ix[f'B_{s}_Calf']] = 1 - g; w[:, ix[f'B_{s}_Foot']] = g - t; w[:, ix[f'B_{s}_Toe0']] = t
    else:
        w = sample(v)
        if base == 'Skin': h = ss(1.600, 1.650, v[:, 2] - .35 * np.maximum(0, v[:, 1] + .03) + .5 * np.maximum(0, -.06 - v[:, 1])); w = smooth(w, ed, 4) * (1 - h[:, None]); w[:, ix['B_Head']] += h
        if base in ('Top', 'SleeveIn'):
            w[:, ix['B_Spine2']] += w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Neck']] = w[:, ix['B_Head']] = 0; hand_ = [ix[x] for x in names if x.startswith('B_R_Finger')]
            for t in 'LR': g = [ix[f'B_{t}_Hand']] + (hand_ if t == 'R' else []); w[:, ix[f'B_{t}_Forearm']] += w[:, g].sum(1); w[:, g] = 0; w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0
            for t, k in (('L', 1), ('R', -1)):             # the bell reaches far below the arm: decide arm against body by side, not by the nearest skin
                e, wr, sh = j('lowerarm01.' + t), j('wrist.' + t), j('upperarm01.' + t); out = ss(.30, .345, v[:, 0] * k); tt = (v - e) @ (wr - e) / ((wr - e) @ (wr - e)); fa = ss(-.26, .28, tt); w *= (1 - out)[:, None]; w[:, ix[f'B_{t}_Forearm']] += out * fa; w[:, ix[f'B_{t}_UpperArm']] += out * (1 - fa)
            w = smooth(w, ed, 5 if base == 'Top' else 3); h = ss(1.175, 1.115, v[:, 2]) * (np.abs(v[:, 0]) < .27); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h
            for t, k in (('L', 1), ('R', -1)):
                e, wr = j('lowerarm01.' + t), j('wrist.' + t); d = un(wr - e); r = v - e; tt = r @ d; r = r - np.outer(np.clip(tt, 0, 9), d); dep = np.linalg.norm(r, axis=1) * (r[:, 2] < 0) * (v[:, 0] * k > .30); a = [ix[f'Sleeve{t}{q}'] for q in (1, 2)]; nr = .07 * ss(.13, .0, tt); b1 = ss(.045, .125, dep - nr); b2 = ss(.165, .275, dep); w *= (1 - b1)[:, None]; w[:, a[0]] += b1 * (1 - b2); w[:, a[1]] += b1 * b2
        if base == 'Top':                                  # what lies under the mantle moves with the mantle
            q_ = .88 * ss(1.40, 1.48, v[:, 2]) * ss(.275, .215, np.abs(v[:, 0])); w *= (1 - q_)[:, None]; mL = ss(.095, .205, v[:, 0]); mR = ss(.095, .205, -v[:, 0]); w[:, ix['MantleL']] += q_ * mL; w[:, ix['MantleR']] += q_ * mR; w[:, ix['B_Spine2']] += q_ * (1 - mL - mR)
        if base == 'Hand': w = smooth(w, ed, 1)
        for t in 'LR':
            for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
                if base in ('Top', 'SleeveIn') and b == 'Forearm': continue      # the bell does not turn with the wrist
                p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    V.append(v); W.append(w); part += [pi] * len(v); Fc.append(f + nb); nb += len(v); mat_ += [mats.index(str(L[n + '|m']))] * len(f); col.append(L[n + '|c'])
V, W, Fc = np.concatenate(V), np.concatenate(W), np.concatenate(Fc)
from scipy.spatial import cKDTree                          # the sleeve lining bends exactly like the sleeve in front of it, or it comes through at the elbow
pa = np.array(part); a_, b_ = pa == pn.index('SleeveIn'), pa == pn.index('Top'); dd, ii = cKDTree(V[b_]).query(V[a_], 4); q_ = 1 / (dd + 1e-4) ** 2; q_ /= q_.sum(1)[:, None]; near_ = (W[b_][ii] * q_[..., None]).sum(1); g_ = ss(.060, .030, dd[:, 0])[:, None]; x_ = near_ * g_ + W[a_] * (1 - g_)
np.put_along_axis(x_, np.argsort(x_, 1)[:, :-4], 0, 1); x_[x_ < .01] = 0; W[a_] = x_ / x_.sum(1)[:, None]
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=np.array(part), parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), col=np.concatenate(col), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), tip=np.array([TIP.get(x[0], (9, 9, 9)) for x in JT]))
d = [np.linalg.det(x[3]) for x in JT]; print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist(), 'det', min(d), max(d))
