"""Step 2a: one game mesh and its body joints (axes as the 3ds Biped donors: x back along the bone, y the hinge). Everything but hanging cloth gets its final weights here. Mantle, skirt and front
cloth get a provisional pose on the body joints ('goal'): the solver (sim.py) starts from it, and ssdr.py replaces it by the cloth's own joints. Pure numpy; writes work/base.npz."""
import json, math, os; HOLD = float(os.environ.get('HOLD', .45))      # how firmly the mantle's front lobe keeps to the chest
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import fast
P = Path(__file__).resolve().parents[1]; L = {}
for f in ('low_garments', 'low_headgear', 'low_arms', 'low_mantle'): q = np.load(P / f'work/{f}.npz'); L |= {k: q[k] for k in q.files}
for q_ in ('Skin', 'Cap'):      # the foot of the neck and of the cap stays inside the collar when the head turns
    v_ = L[q_ + '|v'] = L[q_ + '|v'].astype(float); k_ = (v_[:, 2] < 1.53) & (np.abs(v_[:, 0]) > .078); v_[k_, 0] = np.sign(v_[k_, 0]) * (.078 + (np.abs(v_[k_, 0]) - .078) * .25)
for s_ in 'LR':                                            # the part of the arm under the mantle is up to 8 mm slimmer, so the elbow does not meet the coarse shell (nearest to the elbow, none at cuff and shoulder)
    v_ = L[f'Arm.{s_}|v'].astype(float); z_ = v_[:, 2]; a_ = np.array([[(-1 if s_ == 'R' else 1) * x, y, z] for x, y, z in ((.359, -.092, .941), (.298, -.005, 1.173), (.197, -.020, 1.403))]); c_ = np.stack([np.interp(z_, a_[:, 2], a_[:, i]) for i in range(2)], 1); d_ = v_[:, :2] - c_; l_ = np.linalg.norm(d_, axis=1); k_ = np.interp(z_, [1.02, 1.10, 1.26, 1.36], [0, 1, 1, 0]); v_[:, :2] -= d_ / np.maximum(l_, 1e-6)[:, None] * np.minimum(.008, .2 * l_)[:, None] * k_[:, None]; L[f'Arm.{s_}|v'] = v_
bd = np.load(P / 'work/body.npz'); J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}; HL = np.load(P / 'work/head_lines.npz')
un = lambda v: np.asarray(v, float) / np.linalg.norm(v); X, Y, Z = np.eye(3); j = lambda n: J[n][0]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
JT = []
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up, 'Bip01 Pelvis'); add('B_Spine', 'B_Pelvis', (0, -.010, 1.060), up); add('B_Chest', 'B_Spine', (0, .010, 1.225), up, 'Bip01 Spine2')
add('B_Neck', 'B_Chest', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head'); add('Socket_Rays', 'B_Head', HL['rim'][0] + [0, 0, .045], np.eye(3))
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
    add(q + 'Clavicle', 'B_Chest', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle')
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    kn = [j(f'finger{i}-1' + m) for i in (2, 3, 4, 5)]; F = un(np.mean(kn, 0) - j('wrist' + m)); T = un(kn[0] - kn[3]); T = un(T - F * (T @ F)); N = np.cross(F, T) if k > 0 else np.cross(T, F); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -k * T, N], D + 'Hand')      # z out of the palm
    add(f'Socket_Palm_{s}', q + 'Hand', j('wrist' + m) + F * .085 + N * .030, np.eye(3))
    for i in range(1, 6):
        p = [J[f'finger{i}-{x}{m}'] for x in (1, 2, 3)]; pts = [p[0][0], p[1][0], p[2][0], p[2][1]]; hg = np.cross(pts[1] - pts[0], pts[3] - pts[2]); hg = un(hg) if np.linalg.norm(hg) > 1e-5 else T
        if i > 1: hg = un(hg * np.sign(hg @ T) * .4 + T * .6) * -k      # a positive turn about y closes the finger on both hands
        elif np.cross(hg, pts[1] - pts[0]) @ N * -1 > 0: hg = -hg
        for x in range(3): add(f'{q}Finger{i}{x + 1}', q + 'Hand' if x == 0 else f'{q}Finger{i}{x}', pts[x], limb(pts[x + 1] - pts[x], hg))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .030], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); pos = np.array([x[2] for x in JT])
# ---------------------------------------------------------------- weights
def to(b0):
    s = b0[-1] if b0[-2:] in ('.L', '.R') else ''; b = b0[:-2] if s else b0
    if b.startswith(('root', 'pelvis', 'spine05')): return 'B_Pelvis'
    if b.startswith(('spine04', 'spine03')): return 'B_Spine'
    if b.startswith(('spine', 'breast')): return 'B_Chest'
    if b.startswith(('clavicle', 'shoulder')): return f'B_{s}_Clavicle'
    if b.startswith('neck'): return 'B_Neck'
    if s and b.startswith('finger'): return f'B_{s}_Finger{b[6]}{b[8]}'
    for p, t in (('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if b0 in J else None
bw = np.zeros((len(bd['v']), NJ))
for i, n in enumerate(bd['names']):
    t = to(str(n))
    if t: bw[:, ix[t]] += bd['w'][:, i]
bw /= np.maximum(bw.sum(1), 1e-9)[:, None]; BV_, BF = bd['v'].astype(float), bd['f']
def sample(p, R=.30):
    """Weights of the nearest point of the body's skin."""
    _, h = fast.nearest(p, BV_, BF, R); out = np.zeros((len(p), NJ)); assert (h >= 0).all()
    for i, q in enumerate(p):
        a, b, d = BV_[BF[h[i]]]; A = np.c_[b - a, d - a]; uv, *_ = np.linalg.lstsq(A, q - a, rcond=None); u, v = np.clip(uv, 0, 1); k = max(1, u + v); out[i] = np.array([1 - (u + v) / k, u / k, v / k]) @ bw[BF[h[i]]]
    return out
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def column(z):
    """Trunk below the ribs by height alone, so that bodice, cord and the dress under it move as one."""
    w = np.zeros((len(z), NJ)); a, b = ss(1.020, 1.095, z), ss(1.115, 1.260, z); w[:, ix['B_Pelvis']] = 1 - a; w[:, ix['B_Spine']] = a * (1 - b); w[:, ix['B_Chest']] = a * b; return w
def arm_twists(w, v, s):
    p0, p1, p2 = j(f'upperarm01.{s}'), j(f'lowerarm01.{s}'), j(f'wrist.{s}'); b = lambda x: ix[f'B_{s}_{x}']; u = (v - p1) @ (p2 - p1) / ((p2 - p1) @ (p2 - p1)); k = ss(.10, .62, u); x = w[:, b('Forearm')].copy(); w[:, b('Forearm')] = x * (1 - k); w[:, b('ForearmTwist')] += x * k
    u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(.05, .75, u); x = w[:, b('UpperArm')].copy(); w[:, b('UpperArm')] = x * (1 - k); w[:, b('UpperArmTwist')] += x * k; return w
gR, gC = np.load(P / 'work/low_mantle.npz')['grid']; SG = np.load(P / 'work/skirt_grid.npz'); nz_, nu_ = len(SG['z']), len(SG['u'])
Vv, Fc, part, W, mat_, col, foll, stiff = [], [], [], [], [], [], [], []; pn = sorted({x[:-2] for x in L if x.endswith('|v')}); mats = sorted({str(x) for n in pn for x in L[n + '|m']}); nb = 0; start = {}
def rims(v, f):
    """Open edges of a part as directed loops of corners (corners at one place count as one)."""
    _, a, w = np.unique(np.round(v * 1e5).astype(int), axis=0, return_index=True, return_inverse=True); w = w.ravel(); g = w[f]; e = {(int(x), int(y)) for t in g for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; nx = {x: y for x, y in e if (y, x) not in e}; out = []
    while nx:
        s, y = nx.popitem(); o = [s]
        while y != s and y in nx: o.append(y); y = nx.pop(y)
        out.append(a[np.array(o)])
    return out
BD = []
def close(n, v, f, w):
    """The game draws front faces only: an open rim is turned inwards as a narrow band, so nobody looks through the arm hole, the neck line or behind the mask; the collar's two sheets are joined
    below. The bands are a part of their own ('Band', weights of the rim they hang on): no cloth and no test runs into them."""
    for o in rims(v, f):
        p = v[o]; c = p.mean(0); z = len(o); r = np.arange(z); b = np.roll(r, -1); m = str(L[n + '|m'][0]); cl = np.asarray(L[n + '|c'][0], float) * .45
        if n == 'Bodice' and c[2] > 1.2: q = p + (c - p) * (.62 if abs(c[0]) > .1 else .5) + ([-.018 * np.sign(c[0]), 0, 0] if abs(c[0]) > .1 else [0, 0, -.004])
        elif n == 'Mask' and z > 20: q = p + (np.c_[p[:, 0] * .45, np.full(z, -.045), 1.66 + (p[:, 2] - 1.66) * .55] - p) * .62
        elif n == 'Mask': q = c + (p - c) * [1.0, .6, 1.0] + [.002 * np.sign(c[0]), .018, 0]      # the eye slits: metal down to the face, no look out sideways
        elif n.startswith('Arm'): q = c + (p - c) * .72 - [.060 * np.sign(c[0]), 0, 0]      # the arm goes on into the dress
        elif (n == 'Collar' or n.startswith('Mantle')) and z > 20:
            cost = lambda s_: sum(np.linalg.norm(p[(s_ + i) % z] - p[(s_ - 1 - i) % z]) for i in range(z // 2)); s_ = min(range(z), key=cost); o = np.roll(o, -s_); t, i, k = [], 0, z - 1
            while k - i > 1: t += [(i + 1, i, k)] + ([(i + 1, k, k - 1)] if k - 1 > i + 1 else []); i += 1; k -= 1
            print(n, 'rim: mean gap mm', round(cost(s_) / (z // 2) * 1000, 1)); BD.append((v[o], np.array(t), w[o], m, cl)); continue
        else: continue
        BD.append((np.vstack([p, q]), np.array([(b[i], i, z + i) for i in r] + [(b[i], z + i, z + b[i]) for i in r]), np.vstack([w[o], w[o]]), m, cl))
for pi, n in enumerate(pn):
    v, f = L[n + '|v'].astype(float), L[n + '|f'].astype(int); k_ok = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 2e-8; f = f[k_ok]; ed = fast.edges(f); w = np.zeros((len(v), NJ)); base, _, s = n.partition('.'); one = lambda b: w.__setitem__((slice(None), ix[b]), 1); fo = np.arange(len(v)); st = np.ones(len(v))      # fo: the vertex whose motion this one copies; st: pull of the goal pose
    if base in ('Mask', 'Rim', 'Strap', 'Eye') or base.startswith('Ray'): one('B_Head')
    elif base == 'Collar': one('B_Chest')
    elif base == 'Cord': one('B_Spine')
    elif base == 'Bodice': w = smooth(sample(v), ed, 3); w[:, ix['B_Chest']] += w[:, ix['B_Neck']]; w[:, ix['B_Neck']] = 0; k = ss(1.30, 1.20, v[:, 2])[:, None]; w = w * (1 - k) + column(v[:, 2]) * k
    elif base in ('Skin', 'Cap'):
        w = sample(v); w[:, ix['B_Chest']] += w[:, [ix['B_L_Clavicle'], ix['B_R_Clavicle']]].sum(1); w[:, [ix['B_L_Clavicle'], ix['B_R_Clavicle']]] = 0; w = smooth(w, ed, 2); h = np.maximum(ss(1.565, 1.610, v[:, 2]), (v[:, 1] < -.085) * 1.)[:, None]; w *= 1 - h; w[:, ix['B_Head']] += h[:, 0]; k = ss(1.525, 1.488, v[:, 2])[:, None]; w *= 1 - k; w[:, ix['B_Chest']] += k[:, 0]
    elif base == 'Arm': w = arm_twists(smooth(sample(v), ed, 1), v, s); k = ss(.215, .190, np.abs(v[:, 0]))[:, None] * .5; w *= 1 - k; w[:, ix[f'B_{s}_Clavicle']] += k[:, 0]
    elif base == 'Cuff': one(f'B_{s}_ForearmTwist')
    elif base == 'Shoe': a = j('foot.' + s)[2]; g = ss(a + .075, a + .015, v[:, 2]); t = ss(-.105, -.140, v[:, 1]) * g; w[:, ix[f'B_{s}_Calf']] = 1 - g; w[:, ix[f'B_{s}_Foot']] = g - t; w[:, ix[f'B_{s}_Toe0']] = t
    elif base == 'Mantle':
        m = gR * gC; g = v[:m]; t = sample(g, .4); c = [ix[x] for x in ('B_Chest', f'B_{s}_Clavicle', f'B_{s}_UpperArm')]; q = np.zeros_like(t); q[:, c[2]] = t[:, c[2]] + t[:, [ix[f'B_{s}_{x}'] for x in ('Forearm', 'Hand')]].sum(1); q[:, c[1]] = t[:, c[1]]; q[:, c[0]] = np.maximum(1 - q.sum(1), 0); q /= q.sum(1)[:, None]
        r, k_ = np.divmod(np.arange(m), gC); e = np.r_[np.c_[np.arange(m)[k_ < gC - 1], np.arange(m)[k_ < gC - 1] + 1], np.c_[np.arange(m - gC), np.arange(m - gC) + gC]]; q = smooth(q, e, 14); lb = np.load(P / 'work/low_mantle.npz')['u'][k_]; lb = (np.maximum(.85 * ss(.46, .26, lb), .4 * ss(.66, .84, lb)) * ss(1, 5, r))[:, None]; q *= 1 - lb; q[:, c[0]] += lb[:, 0]; a = ss(1.6, 0, r)[:, None]; q *= 1 - a; q[:, c[0]] += a[:, 0]; w[:m] = q; fo[m:] = np.arange(len(v) - m) % m; w = w[fo]
        st = np.interp(np.load(P / 'work/low_mantle.npz')['s'][r[fo]], [0, .10, .20, .31, .43, .60, 1.0], [1, .55, .24, .10, .045, .030, .024]); u_ = np.load(P / 'work/low_mantle.npz')['u'][fo % gC]; edge = np.maximum(ss(.24, .02, u_), .8 * ss(.76, .98, u_)); st = np.where(st < 1, np.maximum(st, HOLD * ss(.44, .24, u_)), st); st = np.where(st < 1, np.maximum(st, edge * np.interp(r[fo], [1, 4, 8], [.60, .50, .36])), st)      # front and back edges stay with the chest: the petals hang, the arm lifts what lies on it
    elif base == 'Skirt': w = column(v[:, 2]); st = np.interp(np.arange(len(v)) // nu_, [0, 1, 2, 3, 4, 6, nz_ - 1], [1, 1, .40, .16, .07, .035, .012])
    elif base == 'SkirtIn': one('B_Pelvis')
    elif base.startswith('Front'): m = len(v) // 2; w = column(v[:, 2]); fo[m:] = np.arange(m); w[m:] = w[:m]; st = np.interp(L[n + '|v'][fo][:, 2], [.45, .90, 1.00, 1.06, 1.09], [.032, .048, .09, .30, 1])
    else: raise SystemExit('no weights for ' + n)
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    close(n, v, f, w)
    start[n] = nb; Vv.append(v); W.append(w); part += [pi] * len(v); Fc.append(f + nb); foll.append(fo + nb); stiff.append(st); nb += len(v); mat_ += [mats.index(str(x)) for x in L[n + '|m'][k_ok]]; col.append(L[n + '|c'][k_ok])
start['Band'] = nb; pn.append('Band')
for v, f, w, m, cl in BD: Vv.append(v); W.append(w); part += [len(pn) - 1] * len(v); Fc.append(f + nb); foll.append(nb + np.arange(len(v))); stiff.append(np.ones(len(v))); nb += len(v); mat_ += [mats.index(m)] * len(f); col.append(np.tile(cl, (len(f), 1)))
V, W, Fc, foll = np.concatenate(Vv), np.concatenate(W), np.concatenate(Fc), np.concatenate(foll); o, r8 = start['SkirtIn'], start['Skirt'] + 6 * nu_; q = len(L['SkirtIn|v']) - 1; foll[o:o + q] = r8 + np.arange(q)      # the lining copies the cloth's rows from the thighs down
# a light copy of the body for the solver: arms with hands, trunk, legs
np.savez_compressed(P / 'work/base.npz', v=V, f=Fc, w=W, part=np.array(part), parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), col=np.concatenate(col), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), ride=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos, R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), follow=foll, stiff=np.concatenate(stiff), start=np.array([start[n] for n in pn]), grid=np.array([gR, gC, nz_, nu_]), bw=bw)
d = [np.linalg.det(x[3]) for x in JT]; print('BASE', len(V), 'verts', len(Fc), 'tris, joints', NJ, 'influences', np.bincount((W > 0).sum(1)).tolist(), 'det', min(d), max(d))
