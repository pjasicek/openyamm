"""Step 3a: one game mesh with skin weights on the donor's skeleton. Every bone, plate and tooth is rigid on one joint (a vertebra on one
fixed blend); only sinew, cloth, boots and the waist of the cuirass blend. Writes work/rig.npz. Plain numpy."""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import skel
P = Path(__file__).resolve().parents[1]; J = skel.J; z = np.load(P / 'work/s_low.npz'); hj = np.load(P / 'work/hand_joints.npz'); hf = np.load(P / 'work/hand_frame.npz'); X, Y, Z = np.eye(3)
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]        # 3ds Biped axes: x back along the bone, y the hinge
def bone(d, back): x = -un(d); q = un(back - x * (back @ x)); return np.c_[x, np.cross(q, x), q]
JT = []; HINGE = np.load(P / 'work/s_skull.npz')['hinge']
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, 'Bip01 ' + d if d else None))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, J['pelvis'], up, 'Spine'); add('B_Spine', 'B_Pelvis', J['spine'], up, 'Spine1'); add('B_Spine1', 'B_Spine', J['spine1'], up, 'Spine3')
add('B_Neck', 'B_Spine1', J['neck'], up, 'Neck'); add('B_Head', 'B_Neck', J['head'], up, 'Head'); add('B_Jaw', 'B_Head', HINGE, up)
G = {}
for s, k in (('L', 1), ('R', -1)):
    M = np.array([k, 1, 1]); q = f'B_{s}_'; j = lambda n: J[n] * M; D = s + ' '
    add(q + 'Clavicle', 'B_Spine1', j('clav'), bone((k * .95, 0, -.22), Y), D + 'Clavicle'); add(q + 'Wing', q + 'Clavicle', j('shoulder') + [-k * .035, 0, .02], np.eye(3))
    add(q + 'UpperArm', q + 'Clavicle', j('shoulder'), limb(j('elbow') - j('shoulder'), X), D + 'UpperArm'); add(q + 'Sleeve', q + 'UpperArm', j('shoulder') * .72 + j('elbow') * .28, JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('elbow'), limb(j('wrist') - j('elbow'), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('elbow') * .75 + j('wrist') * .25, JT[-1][3])
    al, pa = un(hf['along'] * M), un(hf['palm'] * M); pa = un(pa - al * (pa @ al)); H = np.c_[-al, np.cross(pa, -al), pa]; add(q + 'Hand', q + 'Forearm', j('wrist'), H, D + 'Hand')
    for f in range(1, 6):
        h = hj[str(f)] * M; segs = range(0, 3) if f == 1 else range(1, 4); prev = q + 'Hand'
        for i, a in enumerate(segs):
            d = h[a + 1] - h[a]; nm = f'{q}Finger{f - 1}{"" if i == 0 else i}'
            if i == 0: hin = H[:, 1] if f > 1 else un(np.cross(un(hj['1'][1] * M - hj['1'][0] * M), un(hj['1'][3] * M - hj['1'][0] * M))); hin = hin * (1 if f > 1 or True else 1)
            R = limb(d, hin); add(nm, prev, h[a], R); prev = nm
        G[s, f] = [f'{q}Finger{f - 1}{x}' for x in ('', '1', '2')]
    add(q + 'Thigh', 'B_Pelvis', j('hip'), limb(j('knee') - j('hip'), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('knee'), limb(j('ankle') - j('knee'), -X), D + 'Calf')
    fw = un((j('toe') - j('ankle')) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('ankle'), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', j('toe'), np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
    add(f'Socket_Palm_{"Left" if k > 0 else "Right"}', q + 'Hand', j('palm') + pa * .035, H)
# the two torn strips: three chains each, side by side
TOP, SEG = 1.000, .100; COL = [('FR', -.046, -1), ('F', 0., -1), ('FL', .046, -1), ('BR', -.046, 1), ('B', 0., 1), ('BL', .046, 1)]; NC = 3
cl = np.concatenate([z[n + '_v'] for n in map(str, z['names']) if n.startswith('Cloth')])
for c, x, sd in COL:
    q = cl[(np.sign(cl[:, 1] - .018) == sd)]; pts = []
    for i in range(NC + 1): zz = TOP - SEG * i; m = (np.abs(q[:, 2] - zz) < .05) & (np.abs(q[:, 0] - x) < .035); pts.append([x, q[m, 1].mean() if m.sum() > 3 else pts[-1][1], zz])
    pts = np.array(pts)
    for i in range(NC): add(f'Cloth_{c}{i + 1}', 'B_Pelvis' if i == 0 else f'Cloth_{c}{i}', pts[i], bone(pts[i + 1] - pts[i], np.array([0, -sd, 0])))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names)
V, F, W, part, PN = [], [], [], [], []; nv = 0
def weights(n, s, v):
    """n: part name without side; v in his own (mirrored back) place."""
    w = np.zeros((len(v), NJ)); q = f'B_{s}_'
    def one(b): w[:, ix[b]] = 1
    def mix(a, b, t): w[:, ix[a]] += 1 - t; w[:, ix[b]] += t
    if n in ('Skull', 'Crown.band', 'Crown.plaque', 'Gem.crown', 'Eye', 'Teeth.up', 'Arch') or n.startswith('Tine'): one('B_Head')
    elif n in ('Jaw', 'Teeth.low'): one('B_Jaw')
    elif n == 'Sinew.jaw': mix('B_Jaw', 'B_Head', ss(1.615, 1.665, v[:, 2]))
    elif n.startswith('Neck.v'):
        zc = v[:, 2].mean(); a = ss(1.42, 1.505, zc); b = ss(1.51, 1.60, zc); w[:, ix['B_Spine1']] = 1 - a; w[:, ix['B_Neck']] = a - b; w[:, ix['B_Head']] = b
    elif n == 'Sinew.neck': a = ss(1.41, 1.505, v[:, 2]); b = ss(1.51, 1.60, v[:, 2]); w[:, ix['B_Spine1']] = 1 - a; w[:, ix['B_Neck']] = a - b; w[:, ix['B_Head']] = b
    elif n in ('Neck.collar', 'Rim', 'Gem.chest', 'Rim.chest', 'Hem', 'Niche'): one('B_Spine1')
    elif n in ('Cuirass', 'Bat.front', 'Bat.back', 'Inner', 'Lip', 'Rib'): a = ss(1.085, 1.135, v[:, 2]); b = ss(1.15, 1.30, v[:, 2]); w[:, ix['B_Pelvis']] = (1 - a) * (1 - b); w[:, ix['B_Spine']] = a * (1 - b); w[:, ix['B_Spine1']] = b
    elif n in ('Belt', 'Disc', 'Buckle', 'Bone.pelvis'): one('B_Pelvis')
    elif n == 'Plug.belt': one('B_Pelvis')
    elif n == 'Plug.neck': one('B_Spine1')
    elif n == 'Plug.boot': one(q + 'Calf')
    elif n == 'Plug.bracer': one(q + 'ForearmTwist')
    elif n == 'Wing': one(q + 'Wing')
    elif n.startswith('Sleeve'): d = J['elbow'] - J['shoulder']; mix(q + 'UpperArm', q + 'Sleeve', ss(.16, .55, (v - J['shoulder']) @ d / (d @ d)))
    elif n == 'Bone.humerus': one(q + 'UpperArm')
    elif n == 'Sinew.upperarm': d = J['elbow'] - J['shoulder']; mix(q + 'UpperArm', q + 'Forearm', ss(.90, 1.04, (v - J['shoulder']) @ d / (d @ d)))
    elif n == 'Bone.ulna': one(q + 'Forearm')
    elif n in ('Bone.radius', 'Bracer', 'Rim.bracer', 'Red.bracer'): one(q + 'ForearmTwist')
    elif n == 'Sinew.forearm': d = J['wrist'] - J['elbow']; mix(q + 'Forearm', q + 'ForearmTwist', ss(.1, .6, (v - J['elbow']) @ d / (d @ d)))
    elif n in ('Hand.carpus', 'Sinew.hand'): one(q + 'Hand')
    elif n.startswith('Hand.f'):
        f, i = int(n[6]), int(n[7]); one(G[s, f][i] if f == 1 else q + 'Hand' if i == 0 else G[s, f][i - 1])
    elif n == 'Bone.femur': one(q + 'Thigh')
    elif n == 'Bone.patella': w[:, ix[q + 'Thigh']] = w[:, ix[q + 'Calf']] = .5
    elif n == 'Sinew.thigh': mix(q + 'Calf', q + 'Thigh', ss(.515, .575, v[:, 2]))
    elif n in ('Bone.tibia', 'Bone.fibula', 'Sinew.shin', 'Cuff', 'Red.boot', 'Gem.boot'): one(q + 'Calf')
    elif n in ('Boot', 'Sole', 'Lace'): f = ss(.165, .095, v[:, 2]); t = ss(-.090, -.125, v[:, 1]) * f; w[:, ix[q + 'Calf']] = 1 - f; w[:, ix[q + 'Foot']] = f - t; w[:, ix[q + 'Toe0']] = t
    elif n.startswith('Cloth'):
        u = np.clip((TOP - v[:, 2]) / SEG - .35, -1, NC - 1.); a = np.clip(v[:, 0] / .046, -1, 1); sd = np.where(v[:, 1] < .018, 'F', 'B')
        for k in range(len(v)):
            i = 0 if a[k] < 0 else 1; t = a[k] + 1 - i; q3 = [sd[k] + x for x in ('R', '', 'L')]
            for c, wc in ((q3[i], 1 - t), (q3[i + 1], t)):
                lo = math.floor(u[k]); fr = u[k] - lo
                for b, x in ((lo, 1 - fr), (lo + 1, fr)): w[k, ix['B_Pelvis'] if b < 0 else ix[f'Cloth_{c}{min(b, NC - 1) + 1}']] += wc * x
    else: raise SystemExit('no weights for ' + n)
    return w
def put(n, v, f, w):
    global nv
    e = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-10; f = f[e]; V.append(v); F.append(f + nv); w = w.copy(); lo = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, lo, 0, 1); w[w < .02] = 0; W.append(w / w.sum(1)[:, None]); part.append(np.full(len(v), len(PN))); PN.append(n); nv += len(v)
MP = np.array([-1., 1, 1]); O, K = skel.SKULL
for n in map(str, z['names']):
    v, f = z[n + '_v'], z[n + '_f'][:, :3]
    if n == 'Sinew.jaw': f = f[np.isin(f[:, 0] // 9, (0, 3, 4, 6))]; u, i = np.unique(f, return_inverse=True); v, f = v[u], i.reshape(-1, 3)      # nine vertices a cord; the cords across the jaw bone would cut through it: those are paint
    if n.startswith('Sleeve'):
        s = n[-1]; put(n, v if s == 'L' else v * MP, f if s == 'L' else f[:, ::-1], weights(n[:-2], s, v)); continue
    if n.endswith('.L'): put(n, v, f, weights(n[:-2], 'L', v)); put(n[:-2] + '.R', v * MP, f[:, ::-1], weights(n[:-2], 'R', v))
    else: put(n, v, f, weights(n, '', v))
g = (1 + 5 ** .5) / 2; iv = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / (1 + g * g) ** .5
fi = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
DM = np.array([(.62 * math.cos(t), -.75, .62 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)] + [(math.cos(t), 0, math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)] + [(0, -1., 0)]); DF = np.array([q for j in range(10) for q in ((20, j, (j + 1) % 10), (j, 10 + j, 10 + (j + 1) % 10), (j, 10 + (j + 1) % 10, (j + 1) % 10))])
for s, k in (('L', 1), ('R', -1)):                         # an ember that fills the socket, tilted with the brow
    t = math.radians(16) * k; q = DM * [.0150, .0070, .0108]; q = np.c_[q[:, 0] * math.cos(t) - q[:, 2] * math.sin(t), q[:, 1], q[:, 0] * math.sin(t) + q[:, 2] * math.cos(t)]; v = (q + [k * .0315, -.0550, .0015]) * K + O; nn = np.cross(v[DF[:, 1]] - v[DF[:, 0]], v[DF[:, 2]] - v[DF[:, 0]]); put(f'Eye.{s}', v, np.where((nn[:, 1] > 0)[:, None], DF[:, ::-1], DF), weights('Eye', s, v))
V, F, W, part = map(np.concatenate, (V, F, W, part)); HEAD = ('Skull', 'Arch', 'Jaw', 'Sinew.jaw', 'Crown', 'Tine', 'Gem.crown', 'Eye', 'Teeth'); ph = np.array([n.startswith(HEAD) for n in PN]); mat = ph[part[F[:, 0]]].astype(int)
np.savez_compressed(P / 'work/rig.npz', v=V, f=F, w=W, part=part, parts=np.array(PN), mat=mat, mats=np.array(['Body', 'Head']), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]))
print('RIG joints', NJ, 'verts', len(V), 'tris', len(F), 'influences', np.bincount((W > 0).sum(1)).tolist())
