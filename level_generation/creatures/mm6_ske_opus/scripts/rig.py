"""The real body on the clips. body() gathers the sculpted parts (left ones mirrored) with their joints; extend() turns a clip of the stick skeleton (23 joints) into the full rig (61): a second neck joint,
two shoulder blades, two radius bones that cross over the ulna when the hand turns, two kneecaps, thirty finger joints. Every bone is rigid on one joint; neck and low back vertebrae move whole between two,
only the dark ground of the mouth and the discs bend."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import proxy as X, retarget as T, shape2
from proxy import IX, POS, PA, NAMES, u
from scipy.spatial.transform import Rotation as Ro
nz = T.nz; FN = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'); MIR = np.array([-1, 1, 1.]); FJ = {k: v for k, v in np.load(P / 'work/finger_joints.npz').items()}; AF = dict(np.load(P / 'work/arm_frame.npz').items())
J, JP, JX = [], [], []                                       # names, parents, bind positions
def add(n, par, p): J.append(n); JP.append(-1 if par is None else J.index(par)); JX.append(np.asarray(p, float))
NK1 = np.array([0, -.047, 1.372])
for n in NAMES:
    par = None if PA[IX[n]] < 0 else NAMES[PA[IX[n]]]; add(n, 'Neck1' if n == 'Head' else par, POS[IX[n]])
    if n == 'Neck': add('Neck1', 'Neck', NK1)
for S, s in (('Left', 1), ('Right', -1)):
    m = np.array([s, 1, 1.]); add(S + 'Scapula', 'Spine2', POS[IX[S + 'Arm']]); add(S + 'Radius', S + 'ForeArm', POS[IX[S + 'ForeArm']]); add(S + 'Kneecap', S + 'UpLeg', POS[IX[S + 'Leg']])
    for f in FN:
        for i in range(3): add(f'{S}Hand{f}{i + 1}', f'{S}Hand' if i == 0 else f'{S}Hand{f}{i}', FJ[f][i] * m)
JX = np.array(JX); JP = np.array(JP); JI = {n: i for i, n in enumerate(J)}
def weights(name, v, s):
    """-> joint index, or weights per vertex; s: 'Left' or 'Right'"""
    k = name.split('.')[0]; one = lambda n: JI[n]
    def between(z, stops): w = np.zeros((len(z), len(J))); i = np.clip(np.searchsorted([q for q, _ in stops], z) - 1, 0, len(stops) - 2); a = np.array([q for q, _ in stops]); t = np.clip((z - a[i]) / (a[i + 1] - a[i]), 0, 1); n = np.array([JI[q] for _, q in stops]); np.add.at(w, (np.arange(len(z)), n[i]), 1 - t); np.add.at(w, (np.arange(len(z)), n[i + 1]), t); return w
    LOW = [(.930, 'Hips'), (.968, 'Spine'), (1.004, 'Spine1'), (1.036, 'Spine2')]; NEK = [(1.280, 'Spine2'), (1.327, 'Neck'), (1.375, 'Neck1'), (1.422, 'Head')]
    if k in ('Skull', 'Cheek', 'Eye') or name == 'Teeth.up': return one('Head')
    if k == 'Jaw' or name == 'Teeth.low': return one('Jaw')
    if k == 'Dark': n = (len(v) - 6) // 4; w = np.zeros((len(v), len(J))); t = np.r_[np.repeat([0, 1, 1, 0], n), np.ones(6)]; w[:, JI['Jaw']] = t; w[:, JI['Head']] = 1 - t; return w
    if k in ('Lumbar', 'Neck'): return between(np.full(len(v), v[:, 2].mean() if k == 'Lumbar' else ZN[int(name.split('.')[1])]), LOW if k == 'Lumbar' else NEK)
    if name == 'Pad.low': return between(v[:, 2], LOW)
    if name == 'Pad.neck': return between(v[:, 2], NEK)
    if k in ('Chestbone', 'Rib', 'Arch', 'Sternum'): return one('Spine2')
    if k in ('Wing', 'Sacrum'): return one('Hips')
    if k == 'Finger': f, i = name.split('.')[1][:-1], name.split('.')[1][-1]; return one(f'{s}Hand{f}{i}')
    if k == 'Meta': return one(s + ('Hand' if 'toe' not in name else 'Foot'))
    return one(s + dict(Collar='Shoulder', Scapula='Scapula', Humerus='Arm', Ulna='ForeArm', Radius='Radius', Carpus='Hand', Femur='UpLeg', Tibia='Leg', Fibula='Leg', Kneecap='Kneecap', Foot='Foot', Toe='ToeBase')[k])
ZN = [1.2765 + .0246 * i for i in range(7)]; FILES = ('skull', 'spine', 'ribs', 'shoulder', 'pelvis', 'arm', 'leg', 'hand', 'foot'); CREASE = dict(Skull=62, Jaw=62, Teeth=75, Wing=70, Scapula=66, Sacrum=66, Lumbar=100, Neck=100, Chestbone=100, Foot=75, Carpus=80, Dark=120, Pad=120)
def body(level='l'):
    """-> parts for glbw.mesh (V, F, material 0 bone / 1 dark / 2 eye, joint or weights, crease), names"""
    out, names = [], []
    for fl in FILES:
        z = np.load(P / f'work/s_{fl}.npz', allow_pickle=True)
        for n in map(str, z['names']):
            v, f = shape2.deform(n, z[f'{n}|{level}v'].astype(float)), z[f'{n}|{level}f']; k = n.split('.')[0]; both = n.endswith('.L') and fl != 'skull'
            for s in ('Left', 'Right') if both else ('Left',):
                w, g = (v, f) if s == 'Left' else (shape2.push(n[:-2] + '.R', v * MIR), f[:, ::-1]); out.append((w, g, 1 if k in ('Dark', 'Pad') else 2 if k == 'Eye' else 0, weights(n, w, s), CREASE.get(k, 100))); names.append(n if s == 'Left' else n[:-2] + '.R')
    return out, names
def swing(a, b):                                          # per frame: shortest turn a -> b (n,3)
    v = np.cross(a, b); c = (a * b).sum(1); K = np.zeros((len(a), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 2] = -v[:, 2], v[:, 1], -v[:, 0]; K = K - np.swapaxes(K, 1, 2); return np.eye(3) + K + K @ K / (1 + c)[:, None, None]
def part_of(R, t): return Ro.from_rotvec(Ro.from_matrix(R).as_rotvec() * t).as_matrix()
E3 = lambda R, o: np.einsum('fab,b->fa', R, o)
OPEN = dict(Thumb=(6, 8, 6), Index=(10, 14, 8), Middle=(13, 17, 10), Ring=(16, 20, 12), Pinky=(18, 22, 13)); FIST = dict(Thumb=(12, 24, 28), Index=(78, 90, 44), Middle=(82, 94, 58), Ring=(84, 94, 58), Pinky=(84, 92, 55)); LIMP = dict(Thumb=(10, 16, 14), Index=(24, 30, 18), Middle=(29, 36, 22), Ring=(33, 40, 24), Pinky=(36, 42, 24))
def grip(): f = P / 'scripts/grip.json'; return json.loads(f.read_text()) if f.exists() else None
def axes(S):
    """bend axis of every finger in the bind pose, and the thumb's turning axis"""
    s = 1 if S == 'Left' else -1; m = np.array([s, 1, 1.]); h, t = X.FA0(1), X.BLADE0(1); p = np.cross(h, t) * m; o = {}
    for f in FN[1:]: d = u(FJ[f][1] - FJ[f][0]) * m; o[f] = u(np.cross(d, p))
    d = u(FJ['Thumb'][3] - FJ['Thumb'][0]) * m; side = u(-t); o['Thumb'] = u(np.cross(d, u(side * .75 + p * .66))); return o, X.FA0(1) * m, p
def fingers(S, ang, base=None):
    """ang: finger -> three bends in degrees (n or scalar each); base: thumb root turn as a rotation vector -> turns relative to the hand, (n, 5, 3, 3, 3)"""
    ax, h, p = axes(S); n = max(np.size(a) for v in ang.values() for a in v); R = np.zeros((n, 5, 3, 3, 3))
    for i, f in enumerate(FN):
        q = np.broadcast_to(np.eye(3) if f != 'Thumb' or base is None else Ro.from_rotvec(base).as_matrix(), (n, 3, 3))
        for k in range(3): q = q @ Ro.from_rotvec(np.outer(np.radians(np.broadcast_to(np.asarray(ang[f][k], float), n)), ax[f])).as_matrix(); R[:, i, k] = q
    return R
def mixang(a, b, t): return {f: [np.asarray(x) * (1 - t) + np.asarray(y) * t for x, y in zip(a[f], b[f])] for f in FN}
def turn_of(q, S, deg=True):
    """turn of the hand about the forearm against the elbow's hinge, per frame; 0 = neutral, thumb up; + = palm turned down (right hand)"""
    Rf, Rh = q['R'][:, IX[S + 'ForeArm']], q['R'][:, IX[S + 'Hand']]; z = E3(Rf, u(POS[IX[S + 'Hand']] - POS[IX[S + 'ForeArm']])); q4 = Ro.from_matrix(Rh @ np.swapaxes(Rf, 1, 2)).as_quat(); t = 2 * np.arctan2((q4[:, :3] * z).sum(1), q4[:, 3]); t = (t + np.pi) % (2 * np.pi) - np.pi; return np.degrees(t) if deg else t
def extend(q, left=None):
    """left: bends of the free hand (default: open, relaxed)"""
    n = len(q['R']); R = np.zeros((n, len(J), 3, 3)); p = np.zeros((n, len(J), 3)); Q = lambda k: q['R'][:, IX[k]]; C = lambda k: q['p'][:, IX[k]]
    for k in NAMES: R[:, JI[k]], p[:, JI[k]] = Q(k), C(k)
    a, b = Q('Spine2'), Q('Head'); R[:, JI['Neck']], R[:, JI['Neck1']] = T.mix(a, b, .34), T.mix(a, b, .68); p[:, JI['Neck1']] = p[:, JI['Neck']] + E3(R[:, JI['Neck']], NK1 - POS[IX['Neck']]); h = p[:, JI['Neck1']] + E3(R[:, JI['Neck1']], POS[IX['Head']] - NK1); p[:, JI['Jaw']] += h - p[:, JI['Head']]; p[:, JI['Head']] = h
    for S, s in (('Left', 1), ('Right', -1)):
        m = np.array([s, 1, 1.]); che = Q('Spine2'); d0 = u(POS[IX[S + 'ForeArm']] - POS[IX[S + 'Arm']]); d = np.einsum('fba,fb->fa', che, nz(C(S + 'ForeArm') - C(S + 'Arm'))); w = Ro.from_matrix(swing(np.broadcast_to(d0, d.shape), np.where((d @ d0)[:, None] < -.95, nz(d + [0, .3, 0]), d))).as_rotvec(); g = np.linalg.norm(w, axis=1, keepdims=True); w = w / np.maximum(g, 1e-9) * np.minimum(g * .16, .38)
        i = JI[S + 'Scapula']; R[:, i] = che @ Ro.from_rotvec(w).as_matrix(); p[:, i] = C(S + 'Arm')
        W, El = POS[IX[S + 'Hand']], POS[IX[S + 'ForeArm']]; z0 = u(W - El); Rf, Rh = Q(S + 'ForeArm'), Q(S + 'Hand'); z = E3(Rf, z0); tw = turn_of(q, S, False); Tw = Ro.from_rotvec(z * tw[:, None]).as_matrix()       # how far the hand is turned about the forearm
        hx, y, z_ = (AF[k] * m for k in ('hx', 'y', 'z')); M = np.linalg.norm(W - El)
        for name, a0, b0, roll in ((S + 'ForeArm', El, El - hx * .0112 + z_ * (M - .010), 0), (S + 'Radius', El + hx * .0128 + z_ * .0118, El + hx * .0060 + z_ * (M - .006), 1)):
            Rb = Tw @ Rf if roll else Rf; A = C(S + 'ForeArm') + E3(Rf, a0 - El); B = C(S + 'Hand') + E3(Tw @ Rf, b0 - W); d = E3(Rb, u(b0 - a0)); i = JI[name]; R[:, i] = swing(d, nz(B - A)) @ Rb; p[:, i] = A + E3(R[:, i], El - a0)
        i = JI[S + 'Kneecap']; R[:, i] = T.mix(Q(S + 'UpLeg'), Q(S + 'Leg'), .5); p[:, i] = C(S + 'Leg')
        if S == 'Right': g = grip(); F = fingers(S, g['ang'], g['base']) if g else fingers(S, FIST); F = np.broadcast_to(F, (n,) + F.shape[1:])
        else: F = fingers(S, left or OPEN); F = np.broadcast_to(F, (n,) + F.shape[1:])
        for j, f in enumerate(FN):
            at, par = C(S + 'Hand'), POS[IX[S + 'Hand']]; Rp = Q(S + 'Hand')
            for k in range(3): i = JI[f'{S}Hand{f}{k + 1}']; at = at + E3(Rp, JX[i] - par); par = JX[i]; Rp = Q(S + 'Hand') @ F[:, j, k]; R[:, i], p[:, i] = Rp, at
    return R, p
def bindR(): R = np.repeat(np.eye(3)[None], len(J), 0); R[JI['Sword']] = T.SW0; return R
