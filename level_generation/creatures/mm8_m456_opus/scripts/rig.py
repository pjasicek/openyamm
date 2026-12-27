"""Step 2a: one game mesh from all parts (hidden faces off), our skeleton (3ds Biped axes: x back along the bone, y the hinge or towards the thumb) and the weights. Writes work/rig.npz.
Workshop side: here and in clips.py the sword is in the RIGHT hand, because every donor is right-handed; export.py mirrors the finished figure with all its clips, so in the game it is his left.
Steel is rigid: the cuirass rides on the chest, forearms, knee plates (half of the knee's bend, joint Knee), rings and boots each on one joint; only the mail and the close leg skin bend."""
from nb import *
from scipy.spatial import cKDTree
B = np.load(W / 'body.npz'); J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; j = lambda n: J[n][0]; X, Y, Z = np.eye(3); un = unit; JT = []
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
def add(n, p, pos, R): JT.append((n, p, np.asarray(pos, float), R))
up = np.c_[-Z, X, -Y]; up = np.c_[-Z, X, np.cross(-Z, X)]
add('B_Pelvis', None, j('spine05'), up); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .7, 1], up); add('B_Spine1', 'B_Spine', j('spine02') * [1, .9, 1], up); add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), -Y)); add('B_Head', 'B_Neck', j('head'), up); GR = {}
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone(j('upperarm01' + m) - j('clavicle' + m), Y)); ua = limb(j('lowerarm01' + m) - j('upperarm01' + m), X); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), ua); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), ua)
    fa = limb(j('wrist' + m) - j('lowerarm01' + m), X); add(q + 'Elbow', q + 'UpperArm', j('lowerarm01' + m), ua); add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), fa); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, fa)
    w = j('wrist' + m); F_ = un(j('finger3-1' + m) - w); A = j('finger2-1' + m) - j('finger5-1' + m); A = un(A - F_ * (A @ F_)); N = np.cross(F_, A) * k; add(q + 'Hand', q + 'Forearm', w, np.c_[-F_, A, np.cross(-F_, A)]); GR[s] = (w, F_, A, N)      # F along the hand, A towards the thumb, N out of the palm
    for f in range(1, 6):
        J3 = [j(f'finger{f}-{i}{m}') for i in (1, 2, 3)]; tip = J[f'finger{f}-3{m}'][1]; pr = q + 'Hand'
        for i in range(3): d = (J3[i + 1] if i < 2 else tip) - J3[i]; h = np.cross(un(d), N) if f > 1 else np.cross(un(d), un(N * .55 - A * .6 + F_ * .1)); n = f'{q}Finger{f - 1}{i if i else ""}'; add(n, pr, J3[i], limb(d, h)); pr = n      # + about y closes the finger
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X)); add(q + 'Knee', q + 'Thigh', j('lowerleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X)); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X)); fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw]); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .020], np.c_[-fw, np.cross(fw, Z), Z])
# sword in the right fist (grip.json from grip.py), scabbard at the left hip
G = json.loads((P / 'scripts/grip.json').read_text()) if (P / 'scripts/grip.json').exists() else dict(origin=[.068, 0, .030], axes=[[0, 0, 1], [.2, .98, 0], [-.98, .2, 0]]); w, F_, A, N = GR['R']; FAN = np.c_[F_, A, N]; y_ = un(FAN @ np.array(G['axes'][1])); x_ = FAN @ np.array(G['axes'][0]); x_ = un(x_ - y_ * (x_ @ y_)); add('Sword', 'B_R_Hand', w + FAN @ np.array(G['origin']), np.c_[x_, y_, np.cross(x_, y_)])
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ, 'determinants ok', all(np.linalg.det(x[3]) > .999 for x in JT)); assert all(np.linalg.det(x[3]) > .999 for x in JT)
# ---- body weights
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: f, i = int(b[6]), int(b[8]); return f'B_{s}_Finger{f - 1}{i - 1 if i > 1 else ""}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}'
    return 'B_Head'
bw = np.zeros((len(B['v']), NJ))
for i, n in enumerate(B['names'].tolist()): bw[:, ix[to(n)]] += B['w'][:, i]
bw /= np.maximum(bw.sum(1), 1e-9)[:, None]; bv, bf = B['v'], B['f']; fr = bw[bf].mean(1); armj = {s: [ix[x] for x in names if x.startswith(f'B_{s}_') and any(q in x for q in ('Arm', 'Forearm', 'Hand', 'Finger'))] for s in 'LR'}; legj = {s: [ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')] for s in 'LR'}
class Src:                                                 # weights of a surface, read at the nearest point
    def __init__(s, v, f, w): s.t = Tree(v, f); s.v, s.w = np.asarray(v), w
    def __call__(s, p):
        q, i, _ = s.t.near(p); T = s.t.T[i]; a, b, c = s.v[T[:, 0]], s.v[T[:, 1]], s.v[T[:, 2]]; e0, e1, e2 = b - a, c - a, q - a; d00, d01, d11, d20, d21 = (np.einsum('ij,ij->i', x, y) for x, y in ((e0, e0), (e0, e1), (e1, e1), (e2, e0), (e2, e1))); D = d00 * d11 - d01 ** 2 + 1e-18; u = np.clip((d11 * d20 - d01 * d21) / D, 0, 1); v = np.clip((d00 * d21 - d01 * d20) / D, 0, 1 - u); return s.w[T[:, 0]] * (1 - u - v)[:, None] + s.w[T[:, 1]] * u[:, None] + s.w[T[:, 2]] * v[:, None]
BS = {'all': Src(bv, bf, bw)} | {'arm' + s: Src(bv, bf[fr[:, armj[s]].sum(1) > .45], bw) for s in 'LR'} | {'leg' + s: Src(bv, bf[fr[:, legj[s]].sum(1) > .4], bw) for s in 'LR'}
def smooth(w, E, it):
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, E[:, 0], w[E[:, 1]]); np.add.at(a, E[:, 1], w[E[:, 0]]); w = .5 * w + .5 * a / np.maximum(np.bincount(E.ravel(), minlength=len(w)), 1)[:, None]
    return w
def move(w, a, b, k=1.): x = w[:, ix[a]] * k; w[:, ix[a]] -= x; w[:, ix[b]] += x
def one(n, b): w = np.zeros((n, NJ)); w[:, ix[b]] = 1; return w
def islands(n, f):
    p = np.arange(n)
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for t in f:
        for a, b in zip(t, t[1:]): p[r(a)] = r(b)
    return np.array([r(i) for i in range(n)])
def torso(v):                                              # belt to chest by height, soft all the way: nobody may see a cut at the waist from above
    z = v[:, 2]; w = np.zeros((len(v), NJ)); c = ss(1.025, 1.130, z); a = ss(.965, 1.060, z); w[:, ix['B_Spine1']] = c; w[:, ix['B_Spine']] = (1 - c) * a; w[:, ix['B_Pelvis']] = (1 - c) * (1 - a); return w
pn = sorted(f.stem for f in (W / 'parts').glob('*.npz')); PT = {n: load(n) for n in pn}; pn = [n for n in pn if PT[n].lv is not None]; res = {}; HEADJ = ('Eye', 'Dome', 'Band', 'Prongs', 'Cheek', 'Guard', 'Rail', 'Crest', 'Beard', 'Moustache'); order = sorted(pn, key=lambda n: (n.startswith('Belly'), n)); EZ = float(np.load(W / 'skin_cage.npz')['EZ'])
for n in order:
    p = PT[n]; v = p.lv.copy(); F = p.lf; T, src = tris(F); q = F[:, 3] >= 0
    alt = [];                                              # quads along the shorter diagonal
    for f in F: alt += [(f[0], f[1], f[2])] if f[3] < 0 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])] if np.linalg.norm(v[f[0]] - v[f[2]]) <= np.linalg.norm(v[f[1]] - v[f[3]]) else [(f[1], f[2], f[3]), (f[1], f[3], f[0])]
    T = np.array(alt); M = np.concatenate([[m] * (1 if f[3] < 0 else 2) for f, m in zip(F, p.lm)]); E = edges(F); base = n.split('.')[0]; s = n[-1] if n[-2:] in ('.L', '.R') else None; z = v[:, 2]
    if base in HEADJ: w = one(len(v), 'B_Head')
    elif base == 'Collar': r = np.arange(len(v)) // 18; w = one(len(v), 'B_Spine1'); move(w, 'B_Spine1', 'B_Neck', np.array([0, .10, .23, .37, .50, .61, .64])[r]); move(w, 'B_Neck', 'B_Head', np.array([0, 0, .02, .05, .10, .16, .20])[r])      # a roll of mail: it gives between plate and helmet
    elif base == 'Cuirass':
        w = one(len(v), 'B_Spine1')
        for t, k in (('L', 1), ('R', -1)): move(w, 'B_Spine1', f'B_{t}_Clavicle', .42 * ss(1.24, 1.36, z) * ss(.090, .150, v[:, 0] * k))
        w = smooth(w, E, 2)
    elif base == 'Waist': w = torso(v)
    elif base == 'Belly': w = torso(v * [1, 1, .9] + [0, 0, .1053])      # a shield: bends less than the mail under it
    elif base == 'Belt': w = one(len(v), 'B_Pelvis')
    elif base == 'Skin':
        w = BS['all'](v); hd = np.maximum(ss(1.437, 1.467, z) * ss(-.075, -.110, v[:, 1]), ss(1.449, 1.514, z)); w = smooth(w, E, 4) * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
        for t in 'LR': [move(w, names[i], f'B_{t}_Clavicle') for i in armj[t]]
    elif base == 'Sleeve':
        r = np.arange(len(v)) // 14; dn = ss(.0, -.6, unit(v - np.array([v[r == q].mean(0) for q in range(13)])[r])[:, 2]); a = np.array([0, .10, .36, .68, .92, 1] + [1] * 7)[r]; a = a * (1 - dn) + dn * np.array([0, .08, .20, .36, .54, .73, .90, 1] + [1] * 5)[r]; w = np.zeros((len(v), NJ)); w[:, ix['B_Spine1']] = (1 - a) * np.array([.7, .55, .40, .3, .3, 0] + [0] * 7)[r]; w[:, ix[f'B_{s}_Clavicle']] = (1 - a) - w[:, ix['B_Spine1']]; k_ = np.array([0, 0, 0, .15, .35, .6, .9] + [1] * 6)[r]; w[:, ix[f'B_{s}_UpperArmTwist']] = a * (1 - k_); w[:, ix[f'B_{s}_UpperArm']] = a * k_; move(w, f'B_{s}_UpperArm', f'B_{s}_Forearm', np.array([0] * 7 + [0, .10, .36, .66, .92, 1])[r])
    elif base == 'Forearm': w = one(len(v), f'B_{s}_Forearm')      # a steel tube stays stiff; the glove turns inside it
    elif base == 'Hand':
        b = np.load(W / f'hand_{s}.npz')['body']; w = bw[b].copy(); move(w, f'B_{s}_Forearm', f'B_{s}_ForearmTwist'); assert np.linalg.norm(bv[b] - v, axis=1).max() < .012, np.linalg.norm(bv[b] - v, axis=1).max()
        e0, h0 = j('lowerarm01.' + s), j('wrist.' + s); ax = un(h0 - e0); sa = (v - e0) @ ax; L0_ = np.linalg.norm(h0 - e0); k_ = ss(L0_ - .012, L0_ - .036, sa)[:, None]; v = v - (v - e0 - sa[:, None] * ax) * k_ * .08; w = w * (1 - k_); w[:, ix[f'B_{s}_ForearmTwist']] += k_[:, 0]      # the cuff inside the steel: narrower, with the forearm
    elif base == 'Legs':
        w = np.zeros((len(v), NJ)); sd = {t: ss(-.012, .012, v[:, 0] * k) for t, k in (('L', 1), ('R', -1))}
        for t in 'LR':
            q = BS['leg' + t](v) * ss(.90, .80, z)[:, None] + BS['all'](v) * ss(.80, .90, z)[:, None]; o_ = 'R' if t == 'L' else 'L'; [move(q, f'B_{o_}_{x}', 'B_Pelvis') for x in ('Thigh', 'Calf', 'Foot', 'Toe0')]; w += q * sd[t][:, None]
        [move(w, x, 'B_Pelvis') for x in ('B_Spine', 'B_Spine1')]; w /= w.sum(1)[:, None]; w = smooth(w, E, 2); g_ = (np.exp(-(v[:, 0] / .035) ** 2) * ss(.90, .85, z))[:, None]; w = w * (1 - g_) + smooth(w, E, 22) * g_; tp = ss(.925, .985, z); w *= (1 - tp)[:, None]; w[:, ix['B_Pelvis']] += tp
        for t, k in (('L', 1), ('R', -1)): k_ = ss(.462, .440, z) * (v[:, 0] * k > 0); w *= (1 - k_)[:, None]; w[:, ix[f'B_{t}_Calf']] += k_
    elif base == 'Knee': w = one(len(v), f'B_{s}_Knee')
    elif base == 'Ring': w = one(len(v), f'B_{s}_Calf')
    elif base in ('Boot', 'Sole'):
        ank = j('foot.' + s); fw = un((j('toe2-1.' + s) - ank) * [1, 1, 0]); f = ss(.172, .092, z); u = (v - ank) @ fw; t0 = (j('toe2-1.' + s) - ank) @ fw; t = ss(t0 - .018, t0 + .020, u) * ss(.10, .08, z) * f; w = one(len(v), f'B_{s}_Calf') * (1 - f[:, None]); w[:, ix[f'B_{s}_Foot']] += f - t; w[:, ix[f'B_{s}_Toe0']] += t
    else: raise SystemExit('no weights for ' + n)
    if base == 'Hand': k = (w[:, [ix[f'B_{s}_Finger{q}'] for q in ('0', '01', '1')]].sum(1) > .02) & (w[:, ix[f'B_{s}_Finger02']] < .5) & (w[:, [ix[f'B_{s}_Finger{q}'] for q in ('11', '2')]].sum(1) < .3); w0 = smooth(w, E, 4); w[k] = w0[k]
    if base == 'Skin': k = (z > 1.405) & (z < 1.490); w0 = smooth(w, E, 10); w[k] = w0[k]
    if base in ('Cuirass', 'Skin', 'Collar'):              # both sides of a hem or lining move together
        l_ = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); c_ = islands(len(v), E[l_ < .0085].tolist()); a_ = np.zeros_like(w); np.add.at(a_, c_, w); w = (a_ / np.maximum(np.bincount(c_, minlength=len(v)), 1)[:, None])[c_]
    res[n] = [v, T, w, M]
# ---- faces nobody can see: skin under the collar, outside its rim (the chest in the breastplate), behind the neck guard, under the beard
v, T, w, M = res['Skin']; cr_ = np.load(W / 'collar_rim.npz'); hz = np.load(W / 'helmet.npz'); BD = load('Beard'); bt = Tree(BD.lv, BD.lf); cz = lambda q: np.interp(np.arctan2(q[:, 0], -(q[:, 1] - cr_['c'][1])) % TAU, np.r_[cr_['a'], TAU], np.r_[cr_['z'], cr_['z'][0]])
def nape(q):                                              # behind and beside the neck the skin goes straight down into the collar, so that no daylight shows when the head bends
    q = q.copy(); x, y = q[:, 0], q[:, 1] - cr_['c'][1]; a = np.arctan2(x, -y); R_ = np.hypot(x, y); lim = np.interp(a % TAU, np.r_[cr_['a'], TAU], np.r_[cr_['r'], cr_['r'][0]]) * .84; k_ = ss(100, 118, np.degrees(np.abs(a))) * ss(.004, -.004, q[:, 2] - cz(q)) * (q[:, 2] > cz(q) - .075); f_ = 1 - k_ * (1 - np.minimum(1, lim / np.maximum(R_, 1e-6))); q[:, 0] *= f_; q[:, 1] = cr_['c'][1] + y * f_; return q
v = nape(v); CV, CW = res['Collar'][0], res['Collar'][2]; dc, ic = cKDTree(CV).query(v, k=4); wc = 1 / (dc + .002); cw = (CW[ic] * (wc / wc.sum(1)[:, None])[..., None]).sum(1); u_ = ss(.030, -.004, v[:, 2] - cz(v))[:, None]; rr_ = np.hypot(v[:, 0], v[:, 1] - cr_['c'][1]) - np.interp(np.arctan2(v[:, 0], -(v[:, 1] - cr_['c'][1])) % TAU, np.r_[cr_['a'], TAU], np.r_[cr_['r'], cr_['r'][0]]); chin = (ss(-.004, .034, rr_) * ss(1.420, 1.440, v[:, 2]) * ss(.62, .80, -(v[:, 1] - cr_['c'][1]) / (np.hypot(v[:, 0], v[:, 1] - cr_['c'][1]) + 1e-9)))[:, None]; hw_ = np.zeros_like(w); hw_[:, ix['B_Head']] = 1
w = w * (1 - u_) + cw * u_; w = w * (1 - chin) + hw_ * chin      # the neck moves with the mail that covers it, the chin hanging over the collar with the head
DR = lambda c: -.0075 * (1 - np.cos(np.arctan2(c[:, 0], -(c[:, 1] - float(hz['HY'])))))
def unseen(v, T):
    c = v[T].mean(1); low = (v[T][:, :, 2].max(1) < cz(c) - .028) | (c[:, 1] > 0) & (v[T][:, :, 2].min(1) < cz(c) - .050); a = np.degrees(np.abs(np.arctan2(c[:, 0], -(c[:, 1] - float(hz['HY']) + .015)))); rc = np.hypot(c[:, 0], c[:, 1] - cr_['c'][1]); chest = (v[T][:, :, 2].max(1) < np.where(-(c[:, 1] - cr_['c'][1]) > .70 * np.hypot(c[:, 0], c[:, 1] - cr_['c'][1]), 1.434, cz(c) + .004)) & (rc > np.interp(np.arctan2(c[:, 0], -(c[:, 1] - cr_['c'][1])) % TAU, np.r_[cr_['a'], TAU], np.r_[cr_['r'], cr_['r'][0]]) - .001); low |= chest; cov = np.ones(len(T), bool)
    for q in (c, *(v[T[:, k]] for k in range(3))): d = unit((q - [0, float(hz['HY']), 0]) * [1, 1, 0]); h = bt.rays(q + d * .0006, d, .03); cov &= h[1] >= 0
    return low | (v[T][:, :, 2].min(1) > float(hz['RIM']) + .004 + DR(c)) | cov & (c[:, 2] > EZ - .098)
cut = unseen(v, T); print('skin faces hidden', int(cut.sum()), 'of', len(T)); keep = T[~cut]; sp = PT['Skin']; hf = tris(sp.f); sp.v = nape(np.asarray(sp.v, float)); hc = unseen(sp.v, hf[0]); (W / 'high').mkdir(exist_ok=True); np.savez(W / 'high/Skin.npz', v=sp.v.astype('f4'), f=hf[0][~hc].astype('i4'), m=np.asarray(sp.m)[hf[1]][~hc]); u, i = np.unique(keep, return_inverse=True); res['Skin'] = [v[u], i.reshape(-1, 3), w[u], M[~cut]]; np.savez(W / 'skin_keep.npz', verts=u, faces=np.nonzero(~cut)[0])
def web(s, off=(.0088, .0092, .0086, .0074)):
    """closes the loop of the rolled first finger, seen from the thumb: three triangles on the finger's own middle line, a little towards the thumb. Each corner rides on its bone: inside the finger while it is straight, a wall across the loop in the fist"""
    v, T, w, M = res['Hand.' + s]; F, A, N = (np.asarray(x) for x in GR[s][1:]); k = [ix[f'B_{s}_Finger1{i}'] for i in ('', '1', '2')]; q = [JT[i][2] for i in k]; tip = J[f'finger2-3.{s}'][1]; pts = np.array([q[0], q[1], q[2], q[2] * .25 + tip * .75]) + A * np.array(off)[:, None]; ww = np.zeros((4, NJ)); ww[range(4), [k[0], k[1], k[2], k[2]]] = 1; ww[1, k[0]] = ww[1, k[1]] = .5; ww[2, k[1]] = ww[2, k[2]] = .5; t = np.array([[0, 1, 2], [0, 2, 3]]); n = np.cross(pts[t[0, 1]] - pts[t[0, 0]], pts[t[0, 2]] - pts[t[0, 0]]); t = t if n @ A > 0 else t[:, ::-1]; print('web', s, 'faces the thumb', np.round([unit(np.cross(pts[x[1]] - pts[x[0]], pts[x[2]] - pts[x[0]])) @ A for x in t], 2)); res['Hand.' + s] = [np.vstack([v, pts]), np.vstack([T, t + len(v)]), np.vstack([w, ww]), np.r_[M, ['web'] * len(t)]]
web('L')
METAL = ('Cuirass', 'Belly', 'Belt', 'Dome', 'Band', 'Prongs', 'Cheek', 'Guard', 'Rail', 'Forearm', 'Knee', 'Ring', 'Boot', 'Sole'); V, FC, WW, part, mat, NR = [], [], [], [], [], []; ps = [n for n in pn if n in res]; o = 0; cnt = {}
for k, n in enumerate(ps): v, T, w, M = res[n]; V.append(v); FC.append(T + o); WW.append(w); part += [k] * len(v); mat += M.tolist(); NR.append(normals(v, T, 1.5 if n.split('.')[0] in METAL else 1.)); o += len(v); cnt[n.split('.')[0]] = cnt.get(n.split('.')[0], 0) + len(T)
V, FC, WW, NR = map(np.vstack, (V, FC, WW, NR)); part, mat = np.array(part), np.array(mat)
np.put_along_axis(WW, np.argsort(WW, 1)[:, :-4], 0, 1); WW[WW < .01] = 0; assert (WW.sum(1) > 0).all(); WW /= WW.sum(1)[:, None]; tips = {s: np.array([J[f'finger{f}-3.{s}'][1] for f in range(1, 6)]) for s in 'LR'}
np.savez_compressed(W / 'rig.npz', v=V, n=NR, f=FC, w=WW, part=part, parts=np.array(ps), mat=mat, names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), handL=np.array(GR['L']), handR=np.array(GR['R']), tipsL=tips['L'], tipsR=tips['R'])
print('RIG', len(V), 'verts', len(FC), 'triangles; influences', np.bincount((WW > 0).sum(1)).tolist()); print(cnt)
