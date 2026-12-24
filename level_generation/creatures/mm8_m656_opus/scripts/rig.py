"""Step 2a: one game mesh from all parts (hidden faces off), our skeleton (3ds Biped axes: x back along the bone, y the hinge or towards the thumb) and the weights. Writes work/rig.npz.
Armour is rigid: every plate, stud and rivet rides on one joint mix. Elbow discs turn half of the elbow's bend. The skirt hangs on 8 hinged panels (Skirt1..8, 1 in front, on to his left) with a tab joint each; clips.py opens them before a thigh."""
from nb import *
B = np.load(W / 'body.npz'); J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; j = lambda n: J[n][0]; X, Y, Z = np.eye(3); un = unit; JT = []
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
def add(n, p, pos, R): JT.append((n, p, np.asarray(pos, float), R))
up = np.c_[-Z, X, -Y]; up = np.c_[-Z, X, np.cross(-Z, X)]
add('B_Pelvis', None, j('spine05'), up); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .7, 1], up); add('B_Spine1', 'B_Spine', j('spine02') * [1, .9, 1], up); add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), -Y)); add('B_Head', 'B_Neck', j('head'), up); GR = {}
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone(j('upperarm01' + m) - j('clavicle' + m), Y)); add(q + 'Pauldron', q + 'Clavicle', j('upperarm01' + m), up); ua = limb(j('lowerarm01' + m) - j('upperarm01' + m), X); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), ua); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), ua)
    fa = limb(j('wrist' + m) - j('lowerarm01' + m), X); add(q + 'Elbow', q + 'UpperArm', j('lowerarm01' + m), ua); add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), fa); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, fa)
    w = j('wrist' + m); F_ = un(j('finger3-1' + m) - w); A = j('finger2-1' + m) - j('finger5-1' + m); A = un(A - F_ * (A @ F_)); N = np.cross(F_, A) * k; add(q + 'Hand', q + 'Forearm', w, np.c_[-F_, A, np.cross(-F_, A)]); GR[s] = (w, F_, A, N)      # F along the hand, A towards the thumb, N out of the palm
    for f in range(1, 6):
        J3 = [j(f'finger{f}-{i}{m}') for i in (1, 2, 3)]; tip = J[f'finger{f}-3{m}'][1]; pr = q + 'Hand'
        for i in range(3): d = (J3[i + 1] if i < 2 else tip) - J3[i]; h = np.cross(un(d), N) if f > 1 else np.cross(un(d), un(N * .55 - A * .6 + F_ * .1)); n = f'{q}Finger{f - 1}{i if i else ""}'; add(n, pr, J3[i], limb(d, h)); pr = n      # + about y closes the finger
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X)); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X)); fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw]); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .020], np.c_[-fw, np.cross(fw, Z), Z])
# sword in the right fist (grip.json from grip.py), scabbard at the left hip
G = json.loads((P / 'scripts/grip.json').read_text()) if (P / 'scripts/grip.json').exists() else dict(origin=[.068, 0, .030], axes=[[0, 0, 1], [.2, .98, 0], [-.98, .2, 0]]); w, F_, A, N = GR['R']; FAN = np.c_[F_, A, N]; y_ = un(FAN @ np.array(G['axes'][1])); x_ = FAN @ np.array(G['axes'][0]); x_ = un(x_ - y_ * (x_ @ y_)); add('Sword', 'B_R_Hand', w + FAN @ np.array(G['origin']), np.c_[x_, y_, np.cross(x_, y_)])
tg = np.load(W / 'tunic_grid.npz'); TU = load('Tunic'); tt = Tree(TU.v, TU.f); PZ, YC = .955, .006; SA = np.radians(np.arange(8) * 45.); SD = np.c_[np.sin(SA), -np.cos(SA), 0 * SA]
sd = un([math.sin(math.radians(80)), -math.cos(math.radians(80)), 0]); h = tt.cast(np.array([0, YC, .905]) + sd * .4, -sd, .4); by = un([.10, -.34, .935]); bz = un(sd - by * (sd @ by)); add('Scabbard', 'B_Pelvis', h[0] + sd * .021 + by * .035, np.c_[np.cross(by, bz), by, bz])      # its flat side on the hip, tip back and down
for i, d in enumerate(SD): p = tt.cast(np.array([0, YC, PZ]) + d * .4, -d, .4)[0]; f_ = np.c_[Z, np.cross(Z, d), d]; f_ = np.c_[Z, np.cross(d, Z), np.cross(Z, np.cross(d, Z))]; add(f'Skirt{i + 1}', 'B_Pelvis', p - d * .012, f_); q = tt.cast(np.array([0, YC, .722]) + d * .4, -d, .4)[0]; add(f'Tab{i + 1}', f'Skirt{i + 1}', q - d * .004, f_)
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
def torso(v):                                              # stiff tunic: pelvis, belly, chest by height; the belt is one ring
    z = v[:, 2]; w = np.zeros((len(v), NJ)); c = ss(1.045, 1.190, z); a = .5 + .5 * ss(1.018, 1.075, z) - .5 * ss(.982, .935, z); w[:, ix['B_Spine1']] = c; w[:, ix['B_Spine']] = (1 - c) * a; w[:, ix['B_Pelvis']] = (1 - c) * (1 - a); return w
def skirt(v, w, tab=False):
    z = v[:, 2]; a = np.arctan2(v[:, 0], -(v[:, 1] - YC)) % TAU / (TAU / 8); i = np.floor(a).astype(int) % 8; f = a - np.floor(a); f = .75 * np.clip((f - .06) / .88, 0, 1) + .25 * ss(.06, .94, f); k = ss(.972, .905, z); t = ss(.738, .706, z) if not tab else np.full(len(v), 1.) * ss(.728, .700, z); w = w * (1 - k)[:, None]
    for d, g in ((0, 1 - f), (1, f)): n = (i + d) % 8; np.add.at(w, (np.arange(len(v)), np.array([ix[f'Skirt{q + 1}'] for q in n])), k * g * (1 - t)); np.add.at(w, (np.arange(len(v)), np.array([ix[f'Tab{q + 1}'] for q in n])), k * g * t)
    return w
pn = sorted(f.stem for f in (W / 'parts').glob('*.npz')); PT = {n: load(n) for n in pn}; pn = [n for n in pn if PT[n].lv is not None]; res = {}; HEADJ = ('Eye', 'Helmet', 'Nasal', 'Crest', 'Socket', 'Horn', 'Moustache'); order = sorted(pn, key=lambda n: (n.startswith(('Rivets', 'LimbStuds', 'Studs', 'Strap', 'BeltPlates')), n)); EZ = float(np.load(W / 'skin_cage.npz')['EZ']); ex = {}
for n in order:
    p = PT[n]; v = p.lv.copy(); F = p.lf; T, src = tris(F); q = F[:, 3] >= 0
    alt = [];                                              # quads along the shorter diagonal
    for f in F: alt += [(f[0], f[1], f[2])] if f[3] < 0 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])] if np.linalg.norm(v[f[0]] - v[f[2]]) <= np.linalg.norm(v[f[1]] - v[f[3]]) else [(f[1], f[2], f[3]), (f[1], f[3], f[0])]
    T = np.array(alt); M = np.concatenate([[m] * (1 if f[3] < 0 else 2) for f, m in zip(F, p.lm)]); E = edges(F); base = n.split('.')[0]; s = n[-1] if n[-2:] in ('.L', '.R') else None; z = v[:, 2]
    if base in HEADJ: w = one(len(v), 'B_Head')
    elif base in ('Hair', 'Locks'):
        h = ss(1.400, 1.500, z); w = np.zeros((len(v), NJ)); w[:, ix['B_Head']] = h; c = ss(1.465, 1.405, z) * .70; w[:, ix['B_Neck']] = (1 - h) * (1 - c); w[:, ix['B_Spine1']] = (1 - h) * c
    elif base == 'Collar': w = one(len(v), 'B_Spine1'); move(w, 'B_Spine1', 'B_Neck', .30 * ss(1.360, 1.385, z))
    elif base == 'Pauldron': w = one(len(v), f'B_{s}_Pauldron')
    elif base in ('Tunic', 'Belt', 'Buckle'):
        w = torso(v)
        if base == 'Tunic':
            b = BS['all'](v)
            for t, k in (('L', 1), ('R', -1)): c = np.clip(b[:, ix[f'B_{t}_Clavicle']] + b[:, armj[t]].sum(1), 0, 1) * .55 * ss(1.20, 1.30, z) * ss(.075, .125, v[:, 0] * k); w *= (1 - c)[:, None]; w[:, ix[f'B_{t}_Clavicle']] += c
            w = smooth(w, E, 3); k = (np.abs(z - 1.) < .022); w[k] = torso(np.array([[0, 0, 1.]])); w = skirt(v, w); k = (np.hypot(v[:, 0], v[:, 1] - YC) < .05) & (np.abs(z - .90) < .03); w[k] = one(int(k.sum()), 'B_Pelvis')      # the ceiling's middle
        else: w[:] = torso(np.array([[0, 0, 1.]]))
    elif base == 'Tabs':                                  # every tab is one strip: no weight changes across it
        i_ = islands(len(v), T.tolist()); a_ = np.zeros((len(v), 3)); np.add.at(a_, i_, v); m_ = (a_ / np.maximum(np.bincount(i_, minlength=len(v)), 1)[:, None])[i_]; m_[:, 2] = z; w = skirt(m_, torso(v), True)
    elif base == 'Skin':
        w = BS['all'](v); hd = np.maximum(ss(1.410, 1.445, z) * ss(-.045, -.080, v[:, 1]), ss(1.445, 1.485, z)); w = smooth(w, E, 3) * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
        for t in 'LR': [move(w, names[i], f'B_{t}_Clavicle') for i in armj[t]]
    elif base == 'Shirt':
        r = np.arange(len(v)) // 14; a = np.array([0, .26, .60, .90, 1])[r]; w = np.zeros((len(v), NJ)); w[:, ix['B_Spine1']] = (1 - a) * .55; w[:, ix[f'B_{s}_Clavicle']] = (1 - a) * .45; k_ = np.array([0, 0, .2, .6, 1])[r]; w[:, ix[f'B_{s}_UpperArmTwist']] = a * (1 - k_); w[:, ix[f'B_{s}_UpperArm']] = a * k_
    elif base == 'Crook': r = np.arange(len(v)) // 14; a = np.array([0, .16, .5, .84, 1])[r]; w = np.zeros((len(v), NJ)); w[:, ix[f'B_{s}_UpperArm']] = 1 - a; w[:, ix[f'B_{s}_Forearm']] = a
    elif base == 'UpperArm': w = one(len(v), f'B_{s}_UpperArm')
    elif base in ('Elbow', 'Spikes'): w = one(len(v), f'B_{s}_Elbow')
    elif base == 'Forearm': w = one(len(v), f'B_{s}_Forearm')
    elif base == 'Hand':
        b = np.load(W / f'hand_{s}.npz')['body']; w = bw[b].copy(); move(w, f'B_{s}_Forearm', f'B_{s}_ForearmTwist'); assert np.linalg.norm(bv[b] - v, axis=1).max() < .012, np.linalg.norm(bv[b] - v, axis=1).max()
    elif base == 'Cuff': a0, a1 = j('lowerarm01.' + s), j('wrist.' + s); c = ss(.040, .006, (a1 - v) @ un(a1 - a0)) * .55; w = one(len(v), f'B_{s}_ForearmTwist'); move(w, f'B_{s}_ForearmTwist', f'B_{s}_Hand', c)
    elif base == 'Trousers':
        w = BS['leg' + s](v) * ss(.90, .80, z)[:, None] + BS['all'](v) * ss(.80, .90, z)[:, None]; o_ = 'R' if s == 'L' else 'L'; [move(w, f'B_{o_}_{q_}', f'B_{s}_{q_}') for q_ in ('Thigh', 'Calf', 'Foot', 'Toe0')]; [move(w, q_, 'B_Pelvis') for q_ in ('B_Spine', 'B_Spine1')]; w = smooth(w, E, 2)
        k_ = ss(.44, .41, z); w *= (1 - k_)[:, None]; w[:, ix[f'B_{s}_Calf']] += k_
    elif base == 'Fur': w = one(len(v), f'B_{s}_Calf')
    elif base in ('Boot', 'Sole'):
        ank = j('foot.' + s); fw = un((j('toe2-1.' + s) - ank) * [1, 1, 0]); f = ss(.172, .092, z); u = (v - ank) @ fw; t0 = (j('toe2-1.' + s) - ank) @ fw; t = ss(t0 - .018, t0 + .020, u) * ss(.10, .08, z) * f; w = one(len(v), f'B_{s}_Calf') * (1 - f[:, None]); w[:, ix[f'B_{s}_Foot']] += f - t; w[:, ix[f'B_{s}_Toe0']] += t
    elif base == 'Strap': w = Src(*res['Tunic'][:2], res['Tunic'][2])(v)
    else:                                                  # studs, rivets, belt plates: each rides on the surface it sits on
        on = {'Studs': ['Tunic', 'Tabs'], 'BeltPlates': ['Belt'], 'LimbStuds': ['Cuff.L', 'Cuff.R', 'Hand.L', 'Hand.R', 'Boot.L', 'Boot.R'], 'Rivets': ['Helmet', 'Nasal', 'Collar', 'Pauldron.L', 'Pauldron.R']}[base]; sv, sf, sw_, o_ = [], [], [], 0
        for m in on: a = res[m]; sv.append(a[0]); sf.append(a[1] + o_); sw_.append(a[2]); o_ += len(a[0])
        S = Src(np.vstack(sv), np.vstack(sf), np.vstack(sw_)); isl = islands(len(v), T.tolist()); w = np.zeros((len(v), NJ))
        for k in np.unique(isl): i = isl == k; w[i] = S(v[i].mean(0)[None])
        if base in ('Rivets',): continue                    # rivets are detail only: normal and height, no triangles
    if base == 'Hand': k = (w[:, [ix[f'B_{s}_Finger{q}'] for q in ('0', '01', '1')]].sum(1) > .02) & (w[:, ix[f'B_{s}_Finger02']] < .5) & (w[:, [ix[f'B_{s}_Finger{q}'] for q in ('11', '2')]].sum(1) < .3); w0 = smooth(w, E, 4); w[k] = w0[k]
    if base == 'Skin': k = (z > 1.385) & (z < 1.47); w0 = smooth(w, E, 10); w[k] = w0[k]
    if base in ('Tunic', 'Tabs', 'Skin', 'Collar'):              # both sides of a hem or lining move together
        l_ = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); c_ = islands(len(v), E[l_ < .0085].tolist()); a_ = np.zeros_like(w); np.add.at(a_, c_, w); w = (a_ / np.maximum(np.bincount(c_, minlength=len(v)), 1)[:, None])[c_]
    res[n] = [v, T, w, M]
# ---- faces nobody can see: skin under collar, tunic and helmet
v, T, w, M = res['Skin']; c = v[T].mean(1); cr_ = np.load(W / 'collar_rim.npz'); ca = np.arctan2(c[:, 0], -(c[:, 1] - cr_['c'][1])) % TAU; rm = lambda k: np.interp(ca, np.r_[cr_['a'], TAU], np.r_[cr_[k], cr_[k][0]]); v_low = v[T][:, :, 2].max(1) < rm('z') - .011; v_r = np.hypot(v[T][:, :, 0], v[T][:, :, 1] - cr_['c'][1]).max(1); cut = v_low | (v_r > rm('r') + .003) & (c[:, 2] < rm('z') + .001) | (np.hypot(c[:, 0], c[:, 1] - cr_['c'][1]) > rm('r') + .002) & (c[:, 2] < rm('z') + .004) | (c[:, 2] > EZ + .052); a = np.abs(np.arctan2(c[:, 0], -(c[:, 1] - np.load(W / 'skin_cage.npz')['Y0'] - .105))); cut |= (c[:, 2] > EZ - .004) & (c[:, 1] > -.030); cut |= (np.degrees(a) > 122) & (c[:, 2] > 1.39)
print('skin faces hidden', int(cut.sum()), 'of', len(T)); keep = T[~cut]; hidden = lambda c, vt: ((vt[:, :, 2].max(1) < np.interp(np.arctan2(c[:, 0], -(c[:, 1] - cr_['c'][1])) % TAU, np.r_[cr_['a'], TAU], np.r_[cr_['z'], cr_['z'][0]]) - .011) | (np.hypot(c[:, 0], c[:, 1] - cr_['c'][1]) > np.interp(np.arctan2(c[:, 0], -(c[:, 1] - cr_['c'][1])) % TAU, np.r_[cr_['a'], TAU], np.r_[cr_['r'], cr_['r'][0]]) + .003) & (c[:, 2] < 1.40)) & (c[:, 2] < 1.41); sp = PT['Skin']; hf = tris(sp.f); hc = hidden(sp.v[hf[0]].mean(1), sp.v[hf[0]]); (W / 'high').mkdir(exist_ok=True); np.savez(W / 'high/Skin.npz', v=sp.v.astype('f4'), f=hf[0][~hc].astype('i4'), m=np.asarray(sp.m)[hf[1]][~hc]); print('detailed skin cut', int(hc.sum()), 'of', len(hc)); u, i = np.unique(keep, return_inverse=True); res['Skin'] = [v[u], i.reshape(-1, 3), w[u], M[~cut]]; np.savez(W / 'skin_keep.npz', verts=u, faces=np.nonzero(~cut)[0])
METAL = ('Collar', 'Pauldron', 'Helmet', 'Socket', 'Buckle', 'Sole', 'Belt', 'UpperArm', 'Elbow', 'Forearm', 'Nasal', 'Crest', 'Cuff'); V, FC, WW, part, mat, NR = [], [], [], [], [], []; ps = [n for n in pn if n in res]; o = 0; cnt = {}
for k, n in enumerate(ps): v, T, w, M = res[n]; V.append(v); FC.append(T + o); WW.append(w); part += [k] * len(v); mat += M.tolist(); NR.append(normals(v, T, 1.5 if n.split('.')[0] in METAL else 1.)); o += len(v); cnt[n.split('.')[0]] = cnt.get(n.split('.')[0], 0) + len(T)
V, FC, WW, NR = map(np.vstack, (V, FC, WW, NR)); part, mat = np.array(part), np.array(mat)
np.put_along_axis(WW, np.argsort(WW, 1)[:, :-4], 0, 1); WW[WW < .01] = 0; assert (WW.sum(1) > 0).all(); WW /= WW.sum(1)[:, None]; tips = {s: np.array([J[f'finger{f}-3.{s}'][1] for f in range(1, 6)]) for s in 'LR'}
np.savez_compressed(W / 'rig.npz', v=V, n=NR, f=FC, w=WW, part=part, parts=np.array(ps), mat=mat, names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), handL=np.array(GR['L']), handR=np.array(GR['R']), tipsL=tips['L'], tipsR=tips['R'])
print('RIG', len(V), 'verts', len(FC), 'triangles; influences', np.bincount((WW > 0).sum(1)).tolist()); print(cnt)
