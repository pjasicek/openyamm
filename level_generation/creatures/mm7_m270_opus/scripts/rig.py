"""One game mesh with skin weights. Bones, plates, teeth and gold are rigid on one joint; only mail and the waist blend. The skirt of mail hangs on
twelve chains of four joints (Skirt<column>_<row>), driven by the solved cloth. -> work/rig.npz (plain numpy). The staff has its own file."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import skel
P = Path(__file__).resolve().parents[1]; J = skel.J; z = np.load(P / 'work/s_low.npz'); hj = np.load(P / 'work/hand_joints.npz'); hf = np.load(P / 'work/hand_frame.npz'); X, Y, Z = np.eye(3)
NC, NR, RT = 12, 4, np.array([.10, .37, .64, .90])         # skirt chains, joints a chain, their place along the cloth
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]        # biped axes: x back along the bone, y the hinge
JT = []; HINGE = np.load(P / 'work/s_skull.npz')['hinge']
def add(n, p, pos, R): JT.append((n, p, np.asarray(pos, float), R))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, J['pelvis'], up); add('B_Spine', 'B_Pelvis', J['spine'], up); add('B_Spine1', 'B_Spine', J['spine1'], up); add('B_Neck', 'B_Spine1', J['neck'], up); add('B_Head', 'B_Neck', J['head'], up); add('B_Jaw', 'B_Head', HINGE, up)
G = {}
for s, k in (('L', 1), ('R', -1)):
    M = np.array([k, 1, 1]); q = f'B_{s}_'; j = lambda n: J[n] * M; HE = un(np.cross(j('wrist') - j('elbow'), j('elbow') - j('shoulder')))
    add(q + 'Clavicle', 'B_Spine1', j('clav'), limb(j('shoulder') - j('clav'), -Y)); add(q + 'Wing', 'B_Spine1', np.array([k * .130, .022, 1.250]), np.eye(3))
    add(q + 'UpperArm', q + 'Clavicle', j('shoulder'), limb(j('elbow') - j('shoulder'), HE)); add(q + 'Sleeve', q + 'UpperArm', j('shoulder') * .72 + j('elbow') * .28, JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('elbow'), limb(j('wrist') - j('elbow'), HE)); add(q + 'ForearmTwist', q + 'Forearm', j('elbow') * .75 + j('wrist') * .25, JT[-1][3])
    al, pa = un(hf['along'] * M), un(hf['palm'] * M); pa = un(pa - al * (pa @ al)); H = np.c_[-al, np.cross(pa, -al), pa]; add(q + 'Hand', q + 'Forearm', j('wrist'), H)
    for f in range(1, 6):
        h = hj[str(f)] * M; segs = range(0, 3) if f == 1 else range(1, 4); prev = q + 'Hand'
        for i, a in enumerate(segs):
            d = h[a + 1] - h[a]; nm = f'{q}Finger{f - 1}{"" if i == 0 else i}'
            if i == 0: hin = H[:, 1] if f > 1 else un(np.cross(un(h[1] - h[0]), un(h[3] - h[0])))
            add(nm, prev, h[a], limb(d, hin)); prev = nm
        G[s, f] = [f'{q}Finger{f - 1}{x}' for x in ('', '1', '2')]
    add(q + 'Thigh', 'B_Pelvis', j('hip'), limb(j('knee') - j('hip'), -X)); add(q + 'Calf', q + 'Thigh', j('knee'), limb(j('ankle') - j('knee'), -X))
    fw = un((j('toe') - j('ankle')) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('ankle'), np.c_[Z, np.cross(fw, Z), fw]); add(q + 'Toe0', q + 'Foot', j('toe'), np.c_[-fw, np.cross(fw, Z), Z])
    add(f'Socket_Palm_{"Left" if k > 0 else "Right"}', q + 'Hand', j('palm') + pa * .030, H)
    if k > 0: side = np.cross(-H[:, 0], H[:, 2]); side = side * np.sign(-side[1]); g_ = j('palm') + pa * .0327 - al * .0210; Rs = np.c_[np.cross(side, pa), side, pa]; Rs[:, 0] *= np.sign(np.linalg.det(Rs)); add('Staff', q + 'Hand', g_, Rs)          # +Y of the node runs up the shaft
NU, NV = skel.SKN; SK = z['Skirt_v'].reshape(NU, NV, 3); C0 = np.array([0, .012, 0]); w = np.linspace(0, 1, NV); COLS = np.arange(NC) * NU // NC
for c in range(NC):
    pts = np.array([[np.interp(t, w, SK[(COLS[c] + np.arange(-2, 3)) % NU].mean(0)[:, i]) for i in range(3)] for t in [*RT, 1.0]])
    for i in range(NR): add(f'Skirt{c}_{i}', 'B_Pelvis' if i == 0 else f'Skirt{c}_{i - 1}', pts[i], limb(pts[i + 1] - pts[i], np.cross(un(pts[i] - C0 - [0, 0, pts[i][2]]), Z)))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); V, F, W, part, PN = [], [], [], [], []; nv = 0
def skirt_w(ci, t):
    """ci: column 0..48 (float), t: 0..1 along the cloth. Bilinear over chains and joints, the top row belongs to the belt."""
    w = np.zeros((len(t), NJ)); a = ci / (60 / NC); a0 = np.floor(a).astype(int); fa = a - a0; fa = fa * fa * (3 - 2 * fa) * .5 + fa * .5; r = np.interp(t, np.r_[0, RT], np.arange(-1, NR)); r0 = np.minimum(np.floor(r).astype(int), NR - 1); fr = np.where(r0 >= NR - 1, 0, r - r0)
    for c, wc in ((a0 % NC, 1 - fa), ((a0 + 1) % NC, fa)):
        for q, wr in ((r0, 1 - fr), (np.minimum(r0 + 1, NR - 1), fr)):
            j = np.array([ix['B_Pelvis'] if b < 0 else ix[f'Skirt{a}_{b}'] for a, b in zip(c, q)]); np.add.at(w, (np.arange(len(t)), j), wc * wr)
    return w
def middle(w, k):
    """The middle of the dark cap inside the skirt hangs between four columns; bound to one side it came out through the back."""
    w[::k] = sum(skirt_w(np.array([a]), np.array([5 / 9])) for a in (0., 15., 30., 45.)) / 4; return w
def weights(n, s, v):
    w = np.zeros((len(v), NJ)); q = f'B_{s}_'
    def one(b): w[:, ix[b]] = 1
    def mix(a, b, t): w[:, ix[a]] += 1 - t; w[:, ix[b]] += t
    al = lambda a, b: (v - J[a]) @ (J[b] - J[a]) / ((J[b] - J[a]) @ (J[b] - J[a]))
    if n in ('Skull', 'Teeth.up', 'Pearl', 'Dome', 'Throat') or n.startswith('Crown'): one('B_Head')
    elif n in ('Jaw', 'Teeth.low'): one('B_Jaw')
    elif n == 'Cheek': mix('B_Head', 'B_Jaw', ss(-.016, -.082, v[:, 2] - skel.SK[2]))
    elif n.startswith('Neck.v'): zc = v[:, 2].mean(); a = ss(1.25, 1.34, zc); b = ss(1.34, 1.43, zc); w[:, ix['B_Spine1']] = 1 - a; w[:, ix['B_Neck']] = a - b; w[:, ix['B_Head']] = b
    elif n.startswith(('Coif', 'NeckPad')): a = ss(1.392, 1.440, v[:, 2]); b = ss(1.420, 1.490, v[:, 2]); a = np.maximum(a, b); w[:, ix['B_Spine1']] = 1 - a; w[:, ix['B_Neck']] = a - b; w[:, ix['B_Head']] = b
    elif n in ('Plate.front', 'Plate.back', 'Strap', 'Trim.neck', 'Trim.arch1', 'Trim.armf', 'Trim.armb', 'Niche', 'Core'): b = ss(1.10, 1.16, v[:, 2]) if n != 'Plate.back' else ss(1.06, 1.20, v[:, 2]); mix('B_Spine', 'B_Spine1', b)
    elif n in ('Tier.two', 'Trim.arch2'): b = ss(1.09, 1.19, v[:, 2]); mix('B_Spine', 'B_Spine1', b)
    elif n == 'Tier.shelf': o_ = np.arange(len(v)) % 2 == 0; mix('B_Spine', 'B_Spine1', ss(1.09, 1.19, v[:, 2]) * o_); q_ = ss(.985, 1.055, v[:, 2]); w[~o_] = 0; w[~o_, ix['B_Pelvis']] = 1 - q_[~o_]; w[~o_, ix['B_Spine']] = q_[~o_]
    elif n == 'Tier.three': mix('B_Pelvis', 'B_Spine', ss(.985, 1.055, v[:, 2]))
    elif n in ('Belt', 'BeltIn', 'Knot.disc', 'Knot.lace'): one('B_Pelvis')
    elif n in ('Wing', 'WingIn', 'Trim.wing'): one(q + 'Wing')
    elif n == 'Blade': one(q + 'Clavicle')
    elif n.startswith('Sleeve'): t = al('shoulder', 'elbow'); mix(q + 'UpperArm', q + 'Sleeve', ss(.20, .60, t)); c = ss(.14, -.04, t) * .85; w *= (1 - c)[:, None]; w[:, ix[q + 'Clavicle']] += c
    elif n == 'Bone.humerus': one(q + 'UpperArm')
    elif n == 'Sinew.upperarm': mix(q + 'UpperArm', q + 'Forearm', ss(.90, 1.04, al('shoulder', 'elbow')))
    elif n in ('Bone.ulna', 'Cuff', 'CuffIn', 'Trim.elbow', 'Trim.wrist', 'Plug.cuff'): one(q + 'Forearm')
    elif n == 'Bone.radius': one(q + 'ForearmTwist')
    elif n == 'Sinew.forearm': mix(q + 'Forearm', q + 'ForearmTwist', ss(.1, .6, al('elbow', 'wrist')))
    elif n in ('Hand.carpus', 'Sinew.hand'): one(q + 'Hand')
    elif n.startswith('Hand.f'): f, i = int(n[6]), int(n[7]); one(G[s, f][i] if f == 1 else q + 'Hand' if i == 0 else G[s, f][i - 1])
    elif n == 'Leg.thigh': one(q + 'Thigh')
    elif n == 'Leg.shin': one(q + 'Calf')
    elif n == 'Shoe': f = ss(.150, .085, v[:, 2]); t = ss(-.070, -.105, v[:, 1]) * f; w[:, ix[q + 'Calf']] = 1 - f; w[:, ix[q + 'Foot']] = f - t; w[:, ix[q + 'Toe0']] = t
    elif n.startswith('Skirt'): tt, k = {'Skirt': (np.linspace(0, 1, NV), NU), 'SkirtIn': (np.array([5, 5, 7, 9]) / 9, NU // 2), 'SkirtEdge': (np.array([1., 1.]), NU)}[n]; w = skirt_w(np.repeat(np.arange(k) * 60. / k, len(tt)), np.tile(tt, k)); w = middle(w, len(tt)) if n == 'SkirtIn' else w
    else: raise SystemExit('no weights for ' + n)
    return w
def put(n, v, f, w):
    global nv
    e = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-10; f = f[e]; V.append(v); F.append(f + nv); w = w.copy(); lo = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, lo, 0, 1); w[w < .015] = 0; W.append(w / w.sum(1)[:, None]); part.append(np.full(len(v), len(PN))); PN.append(n); nv += len(v)
MP = np.array([-1., 1, 1])
for n in map(str, z['names']):
    if n.startswith('Staff'): continue
    v, f = z[n + '_v'], z[n + '_f'][:, :3]
    if n.endswith('.L'): put(n, v, f, weights(n[:-2], 'L', v)); put(n[:-2] + '.R', v * MP, f[:, ::-1], weights(n[:-2], 'R', v))
    else: put(n, v, f, weights(n, '', v))
V, F, W, part = map(np.concatenate, (V, F, W, part)); HEAD = ('Skull', 'Cheek', 'Throat', 'Jaw', 'Crown', 'Pearl', 'Teeth'); ph = np.array([n.startswith(HEAD) for n in PN]); mat = ph[part[F[:, 0]]].astype(int)
np.savez_compressed(P / 'work/new_rig.npz', v=V, f=F, w=W, part=part, parts=np.array(PN), mat=mat, mats=np.array(['Body', 'Head']), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), cols=COLS, rt=RT)
(P / 'work/new_rig.npz').replace(P / 'work/rig.npz'); print('RIG joints', NJ, 'verts', len(V), 'tris', len(F), 'influences', np.bincount((W > 0).sum(1)).tolist(), 'det', np.linalg.det(np.array([x[3] for x in JT])).min().round(3))
