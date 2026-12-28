"""Step 2a: one game mesh with joints and weights -> work/rig.npz (names, parent, pos, R, v, w, f, parts, part, mat, soft) and work/high.npz stays per part. Every bone, plate, tooth and finger is rigid on one joint;
only boots (ankle, toe), breeches, neck and the jaw's cords blend. Joint axes as 3ds Biped: x back along the bone, y the hinge."""
from geo import *; import skel
J = skel.J; X, Y, Z = np.eye(3); JT = []; hf = np.load(P / 'work/hand_frame.npz'); fj = np.load(P / 'work/finger_joints.npz'); AR = json.load(open(P / 'work/arrows.json'))
un = unit
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); q = un(back - x * (back @ x)); return np.c_[x, np.cross(q, x), q]
def add(n, p, pos, R): JT.append((n, p, np.asarray(pos, float), np.asarray(R, float)))
up = np.c_[-Z, X, -Y]; add('B_Pelvis', None, J['pelvis'], up); add('B_Spine', 'B_Pelvis', J['spine'], up); add('B_Spine1', 'B_Spine', J['spine1'], up); add('B_Neck', 'B_Spine1', J['neck'], up); add('B_Head', 'B_Neck', J['head'], up); add('B_Jaw', 'B_Head', np.load(P / 'work/jaw_hinge.npy'), up); add('B_Helmet', 'B_Head', skel.SKULL + [0, 0, .10], up)
FN = ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']; EX = {}
for s, k in (('L', 1), ('R', -1)):
    M = np.array([k, 1, 1]); q = f'B_{s}_'; j = lambda n: J[n] * M; add(q + 'Clavicle', 'B_Spine1', j('clav'), bone((k * .95, 0, -.22), Y)); add(q + 'UpperArm', q + 'Clavicle', j('shoulder'), limb(j('elbow') - j('shoulder'), X)); add(q + 'Forearm', q + 'UpperArm', j('elbow'), limb(j('wrist') - j('elbow'), X)); add(q + 'ForearmTwist', q + 'Forearm', j('elbow') * .75 + j('wrist') * .25, JT[-1][3])
    al, pa = un(hf['along'] * M), un(hf['palm'] * M); pa = un(pa - al * (pa @ al)); H = np.c_[-al, np.cross(pa, -al), pa]; add(q + 'Hand', q + 'Forearm', j('wrist'), H); EX['hand' + s] = np.array([j('wrist'), al, un(hf['side'] * M), pa]); tips = []
    for f, n in enumerate(FN):
        h = fj[n] * M; hin = H[:, 1] if f else un(np.cross(un(h[1] - h[0]), un(h[3] - h[0]))); prev = q + 'Hand'
        for i in range(3): nm = f'{q}Finger{f}{i or ""}'; add(nm, prev, h[i], limb(h[i + 1] - h[i], hin)); prev = nm
        tips.append(h[3])
    EX['tips' + s] = np.array(tips)
    add(q + 'Thigh', 'B_Pelvis', j('hip'), limb(j('knee') - j('hip'), -X)); add(q + 'Calf', q + 'Thigh', j('knee'), limb(j('ankle') - j('knee'), -X)); fw = un((j('toe') - j('ankle')) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('ankle'), np.c_[Z, np.cross(fw, Z), fw]); add(q + 'Toe0', q + 'Foot', j('toe'), np.c_[-fw, np.cross(fw, Z), Z])
gp = P / 'scripts/grip.json'; o, F_, A_, N_ = EX['handR']; w0 = o; g = json.load(open(gp)) if gp.exists() else dict(origin=[.062, 0, .043], axes=[[1, 0, 0], [0, 1, 0]]); FAN = np.c_[F_, A_, N_]
bl = un(FAN @ np.array(g['axes'][1])); ed = FAN @ np.array(g['axes'][0]); ed = un(ed - bl * (ed @ bl)); add('Sword', 'B_R_Hand', w0 + FAN @ np.array(g['origin']), np.c_[ed, bl, np.cross(ed, bl)])            # y the blade, x the leading edge
for n, k in (('Arrows', 'high'), ('ArrowsFlank', 'flank')): add(n, 'B_Spine1', AR[k]['at'], np.c_[X, Z, -Y])
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); U = skel.U; pos = np.array([x[2] for x in JT])
def weights(n, s, v):
    w = np.zeros((len(v), NJ)); q = f'B_{s}_'; k = 1 if s == 'L' else -1; z = v[:, 2] / U
    def one(b): w[:, ix[b]] = 1
    if n in ('Skull', 'Teeth.up'): one('B_Head')
    elif n in ('Jaw', 'Teeth.low'): one('B_Jaw')
    elif n == 'Sinew.jaw': c = skel.SKULL[2]; t = ss(c - .070, c - .015, v[:, 2]); w[:, ix['B_Jaw']] = 1 - t; w[:, ix['B_Head']] = t
    elif n in ('Helm.bowl', 'Helm.spike', 'Rim.helm', 'Lining.helm'): one('B_Helmet')
    elif n == 'Bone.neck': a, b = ss(skel.zt(42.5), skel.zt(48), v[:, 2]), ss(skel.zt(51.5), skel.zt(57), v[:, 2]); w[:, ix['B_Spine1']] = 1 - a; w[:, ix['B_Neck']] = a
    elif n == 'Bone.spine': a, b = ss(skel.zt(-5), skel.zt(3), v[:, 2]), ss(skel.zt(6), skel.zt(16), v[:, 2]); w[:, ix['B_Pelvis']] = 1 - a; w[:, ix['B_Spine']] = a * (1 - b); w[:, ix['B_Spine1']] = a * b
    elif n.startswith(('Cuirass', 'Lining.cuirass', 'Rim.neck', 'Rim.arm', 'Rim.waist', 'Bone.ribs', 'Bone.breast')): one('B_Spine1')
    elif n in ('Bone.collar.L', 'Bone.blade.L'): one(q + 'Clavicle')
    elif n == 'Bone.humerus.L': one(q + 'UpperArm')
    elif n in ('Bone.ulna.L', 'Sinew.elbow.L'): one(q + 'Forearm')
    elif n in ('Bone.radius.L', 'Cuff.plate.L', 'Rim.cuff.L', 'Lining.cuff.L'): one(q + 'ForearmTwist')
    elif n == 'Hand.plate.L': one(q + 'Hand')
    elif n.startswith('Finger'): b = n.split('.')[1]; f = next(i for i, x in enumerate(FN) if b.startswith(x)); one(f'{q}Finger{f}{b[len(FN[f]):]}')
    elif n == 'Bone.femur.L': one(q + 'Thigh')
    elif n in ('Bone.tibia.L', 'Bone.fibula.L', 'Bone.patella.L', 'Sinew.knee.L', 'Rim.boot.L', 'Lining.boot.L'): one(q + 'Calf')
    elif n == 'Boot.L': a = ss(12.5, 6.5, z - (v[:, 1] / U + 2) * .25); a = 1 - (1 - a) * (1 - ss(.034, .062, -v[:, 1]) * ss(13, 9.5, z)); t = ss(-J['toe'][1] - .012, -J['toe'][1] + .014, -v[:, 1]) * a; w[:, ix[q + 'Calf']] = 1 - a; w[:, ix[q + 'Foot']] = a - t; w[:, ix[q + 'Toe0']] = t
    elif 'reeches' in n:
        x = v[:, 0] / U; sd = ss(-3.2, 3.2, x); f = -v[:, 1] / U; low = ss(95.5, 78.5, z + np.where(f < 0, 1.5, -1.0)); w[:, ix['B_L_Thigh']] = low * sd; w[:, ix['B_R_Thigh']] = low * (1 - sd); sp = ss(98, 105, z) * .6; w[:, ix['B_Spine']] = (1 - low) * sp; w[:, ix['B_Pelvis']] = (1 - low) * (1 - sp)
    else: raise SystemExit('no joint for ' + n)
    assert np.allclose(w.sum(1), 1), n
    return w
FILES = ['skull', 'helmet', 'cuirass', 'trunk', 'cloth', 'arm', 'hand', 'leg', 'boot']; SIDED = {'arm', 'hand', 'leg', 'boot'}; HEAD = ('Skull', 'Teeth', 'Jaw', 'Sinew.jaw', 'Helm', 'Rim.helm', 'Lining.helm')
V, W, F, PT, SF, pn, n0 = [], [], [], [], [], [], 0
for fl in FILES:
    z = np.load(P / f'work/s_{fl}.npz', allow_pickle=True)
    for n in map(str, z['names']):
        two_ = fl in SIDED or n in ('Bone.collar.L', 'Bone.blade.L')
        for s in ('L', 'R') if two_ else ('',):
            v, f = z[n + '|lv'].astype(float), z[n + '|lf']; w = weights(n, s or 'L', v)
            if s == 'R': v, f = mirror((v, f))
            V.append(v); W.append(w); F.append(f + n0); PT.append(np.full(len(v), len(pn))); SF.append(np.full(len(f), n.startswith(('Rim', 'Sinew', 'Bone.rib', 'Finger', 'Bone.neck', 'Bone.spine', 'Cuff', 'Boot', 'Hand', 'Helm', 'Cuirass.plate')))); pn.append(n[:-2] + '.' + s if two_ else n); n0 += len(v)
V, W, F, PT, SF = map(np.concatenate, (V, W, F, PT, SF)); hz_ = P / 'work/hidden.npz'; hz_ = np.load(hz_) if hz_.exists() and 'all' not in sys.argv else None
if hz_ is not None:
    if len(hz_['hide']) != len(F): raise SystemExit('hidden.npz is older than the shape: rig.py all, then hidden.py, then rig.py')
    k_ = ~hz_['hide']; F, SF = F[k_], SF[k_]; u_, i_ = np.unique(F, return_inverse=True); V, W, PT, F = V[u_], W[u_], PT[u_], i_.reshape(-1, 3)
mat = np.array([pn[p].startswith(HEAD) for p in PT[F[:, 0]]]).astype(int)
par = np.array([ix[x[1]] if x[1] else -1 for x in JT]); np.savez(P / 'work/rig.npz', names=np.array(names), parent=par, pos=pos, R=np.array([x[3] for x in JT]), v=V, w=W, f=F, parts=np.array(pn), part=PT, mat=mat, soft=SF, **EX)
print(NJ, 'joints', len(F), 'triangles, head', int(mat.sum()), 'height', V[:, 2].min().round(3), V[:, 2].max().round(3), 'most influences', (W > 1e-6).sum(1).max()); c = {}
for p in PT[F[:, 0]]: k = pn[p].split('.')[0]; c[k] = c.get(k, 0) + 1
print(c)
