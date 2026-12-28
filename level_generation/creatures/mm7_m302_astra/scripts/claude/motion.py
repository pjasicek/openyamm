"""Motion kit of the Claude round: donors, body chain, two-bone IK, sleeves, fingers, GLB track writer. Millimetres, y up, z ahead, x his left; every joint's bind rotation is identity (arms and legs hang straight down).
A clip is a Clip: R[joint] (n,3,3) world rotation, p[joint] (n,3)."""
import json, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
D = Path(__file__).resolve().parent; P = D.parents[1]; W = P / 'work/claude'; REPO = P.parents[2]; LIB = REPO / 'anim_library'; sys.path[:0] = [str(D), str(D.parent)]
from fk import G
BEFORE = P / 'work/before_claude/mm7_m302.glb'; X, Y, Z = np.eye(3)
unit = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
rot = lambda a, deg: Ro.from_rotvec(np.outer(np.atleast_1d(np.radians(deg)), a)).as_matrix()      # (n,3,3) about a fixed axis
rx, ry, rz = (lambda d, a=a: rot(a, d) for a in (X, Y, Z)); T_ = lambda R: np.swapaxes(R, -1, -2)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def keys(t, *ks):
    q = PchipInterpolator([k[0] for k in ks], np.array([k[1:] for k in ks], float))(np.clip(t, ks[0][0], ks[-1][0])); return q if q.shape[1] > 1 else q[:, 0]
def minrot(a, b):
    a, b = np.broadcast_arrays(unit(a), unit(b)); q = np.concatenate([np.cross(a, b), 1 + (a * b).sum(-1, keepdims=True)], -1); q = np.where(np.linalg.norm(q, axis=-1, keepdims=True) < 1e-9, [1., 0, 0, 0], q); return Ro.from_quat(q.reshape(-1, 4)).as_matrix().reshape(*a.shape[:-1], 3, 3)
def mixR(A, B, w): A, B = np.broadcast_arrays(A, B); a = Ro.from_matrix(A.reshape(-1, 3, 3)); r = (a.inv() * Ro.from_matrix(B.reshape(-1, 3, 3))).as_rotvec(); return (a * Ro.from_rotvec(r * np.broadcast_to(np.asarray(w, float), len(r))[:, None])).as_matrix().reshape(A.shape)
def smoothR(R, sig, loop=False):
    q = Ro.from_matrix(R).as_quat()
    for i in range(1, len(q)): q[i] *= np.sign(q[i] @ q[i - 1]) or 1
    if loop: m = len(q) - 1; k = np.concatenate([q[:m] * (np.sign(q[0] @ q[m]) or 1), q[:m], q[:m] * (np.sign(q[0] @ q[m]) or 1)]); q = gaussian_filter1d(k, sig, axis=0)[m:2 * m + 1]
    else: q = gaussian_filter1d(q, sig, axis=0, mode='nearest')
    return Ro.from_quat(q).as_matrix()
apply = lambda R, v: np.einsum('...ij,...j->...i', R, v)
class Rig:
    def __init__(s, path=None):
        a = np.load(path or P / 'work/shape.npz', allow_pickle=True); b = a['bones'].item(); s.names = list(b); s.par = {k: q for k, (q, x) in b.items()}; s.bind = {k: np.array(x, float) for k, (q, x) in b.items()}
    def off(s, k, q=None): return s.bind[k] - s.bind[q or s.par[k]]
RIG = Rig(W / 'shape.npz' if (W / 'shape.npz').exists() and not os.environ.get('OLDRIG') else None); L1, L2, LT = (abs(RIG.off(f'B_R_{k}', 'B_R_' + q)[1]) for k, q in (('Forearm', 'UpperArm'), ('Hand', 'Forearm'), ('ForearmTwist', 'Forearm')))        # upper arm, forearm, elbow to twist joint
class Donor:
    """raw world tracks of one library clip; q(joint, times): turn of the joint from its bind pose; pos(joint, times) in millimetres"""
    def __init__(s, path, clip):
        g = s.g = G('', LIB / path); s.t, w = g.world(clip); sk = g.j['skins'][0]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); nm = [g.n[i]['name'] for i in sk['joints']]; b0 = {k: np.linalg.inv(m) for k, m in zip(nm, ib)}; s.dur = float(s.t[-1]); s.t = s.t - s.t[0]
        no = lambda M: M[..., :3, :3] / np.linalg.norm(M[..., :3, :3], axis=-2, keepdims=True)
        biped = 'Bip01 Spine' in nm; pre, sep = ('Bip01 ', ' ') if biped else ('B_', '_'); sp = sorted(n for n in nm if n.startswith(pre + 'Spine')); m = {'B_Pelvis': pre + 'Pelvis' if pre + 'Pelvis' in nm else sp[0], 'B_Spine': sp[min(1, len(sp) - 1)] if len(sp) > 2 else sp[0], 'B_Spine2': sp[-1], 'B_Neck': pre + 'Neck', 'B_Head': pre + 'Head'}
        for S in 'LR':
            for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0'): m[f'B_{S}_{k}'] = pre + S + sep + k
        s.m = {k: v for k, v in m.items() if v in nm}; s.b0 = b0; s.R = {k: no(w[v]) @ T_(no(b0[v])) for k, v in s.m.items()}; s.x = {k: w[v][:, :3, 3] * 1000 for k, v in s.m.items()}; s.x0 = {k: b0[v][:3, 3] * 1000 for k, v in s.m.items()}
        if s.x0['B_L_UpperArm'][0] < s.x0['B_R_UpperArm'][0]:                               # faces -Z: turn the whole figure round
            F = np.diag([-1., 1, -1]); s.R = {k: F @ r @ F for k, r in s.R.items()}; s.x = {k: v @ F for k, v in s.x.items()}; s.x0 = {k: v @ F for k, v in s.x0.items()}
        leg = lambda q: sum(np.linalg.norm(q[f'B_L_{a}'] - q[f'B_L_{b}']) for a, b in (('Thigh', 'Calf'), ('Calf', 'Foot'))); s.K = leg(RIG.bind) / leg(s.x0)
    def q(s, k, tq):
        if k not in s.R: return None
        A = np.eye(3); c = {'UpperArm': 'Forearm', 'Forearm': 'Hand', 'Hand': 'Hand', 'Thigh': 'Calf', 'Calf': 'Foot'}.get(k.split('_')[-1])
        if c: a, b = (k, k[:4] + c) if c != 'Hand' or k.endswith('Forearm') else (k[:4] + 'Forearm', k); A = minrot(-Y, s.x0[b] - s.x0[a])
        return Slerp(s.t, Ro.from_matrix(s.R[k]))(np.clip(tq, 0, s.t[-1])).as_matrix() @ A
    def pos(s, k, tq): return np.stack([np.interp(tq, s.t, s.x[k][:, a]) for a in range(3)], 1)
class Clip:
    def __init__(s, n): s.n = n; s.R = {}; s.p = {}
    def put(s, k, R, p=None):
        q = RIG.par[k]; s.R[k] = np.broadcast_to(R, (s.n, 3, 3)).copy(); s.p[k] = np.broadcast_to(p, (s.n, 3)).copy() if p is not None else s.p[q] + apply(s.R[q], RIG.off(k)); return s.p[k]
    def trunk(s, hip, Rp, Rs, Rc, Rn, Rh): [s.put(k, r, hip if k == 'B_Pelvis' else None) for k, r in zip(('B_Pelvis', 'B_Spine', 'B_Spine2', 'B_Neck', 'B_Head'), (Rp, Rs, Rc, Rn, Rh))]
def ik(o, target, l1, l2, pole):
    """elbow or knee position; pole = direction (n,3) it points to. Returns joint, reach excess"""
    w = target - o; d = np.linalg.norm(w, axis=-1); r = np.clip(d, abs(l1 - l2) + 2, (l1 + l2) * .9985); u = unit(w); e = unit(pole - (pole * u).sum(-1, keepdims=True) * u); m = (r * r + l1 * l1 - l2 * l2) / (2 * r); return o + u * m[:, None] + e * np.sqrt(np.maximum(l1 * l1 - m * m, 0))[:, None], d - (l1 + l2)
def leg(c, S, foot, Rf, pole, toe=None):
    b = f'B_{S}_'; o = c.put(b + 'Thigh', np.eye(3)); kn, ex = ik(o, foot, 279, 250, pole); e = unit(kn - o); u = unit(foot - o); x = unit(np.cross(pole, u))                       # one hinge axis for both bones: no roll when a bone points along the pole
    hinge = lambda y: np.stack([x, y, np.cross(x, y)], -1); c.put(b + 'Thigh', hinge(-e)); end = kn + unit(foot - kn) * 250; c.put(b + 'Calf', hinge(unit(kn - end)), kn); c.put(b + 'Foot', Rf, end); c.put(b + 'Toe0', Rf if toe is None else toe); return ex
def frame(up, ahead):                                        # rotation whose y is up and whose z lies in the plane of `ahead`
    y = unit(up); z = unit(ahead - (ahead * y).sum(-1, keepdims=True) * y); return np.stack([np.cross(y, z), y, z], -1)
def arm(c, S, Ru, Rf, Rh, twist=.62, clav=None):
    """given world turns of upper arm, forearm (direction = -y) and hand; the forearm's roll is shared: elbow end follows the bend plane, wrist end follows the hand"""
    b = f'B_{S}_'; c.put(b + 'Clavicle', c.R['B_Spine2'] if clav is None else clav); c.put(b + 'UpperArm', Ru); c.put(b + 'Forearm', Rf); y = Rf[:, :, 1]; Hf = minrot(Rh[:, :, 1], y) @ Rh; a = np.unwrap(twist_about(Hf, Rf)); a -= 2 * np.pi * np.round(np.median(a) / 2 / np.pi)
    lo = Rf @ rot_y(a * .30); c.R[b + 'Forearm'] = lo; c.put(b + 'ForearmTwist', Rf @ rot_y(a * .80)); c.put(b + 'Hand', Rh); return np.degrees(a)
rot_y = lambda a: Ro.from_rotvec(np.outer(a, Y)).as_matrix()
def twist_about(A, B): r = T_(B) @ A; return np.arctan2(r[:, 0, 2], r[:, 0, 0])
def sleeves(c, S):
    """nine sleeve joints bend round the elbow with circular sections (after the Codex round's sleeves(): it held 91 % of the width)"""
    b = f'B_{S}_'; U, L = c.R[b + 'UpperArm'], c.R[b + 'ForearmTwist']; rel = T_(U) @ minrot(L[:, :, 1], U[:, :, 1]) @ L; roll = np.unwrap(np.arctan2(rel[:, 0, 2], rel[:, 0, 0])); el, cuff = c.p[b + 'Forearm'], c.p[b + 'ForearmTwist']; U2 = U @ rot_y(.21 * roll); q = minrot(U2[:, :, 1], L[:, :, 1]); c.R[b + 'UpperArm'] = U2
    for i, y in enumerate([643, 663, 681, 700, 719, 740, 764, 806, 870]):
        t = float(ss(0, 1, (775 - y) / 118)); ax = mixR(np.tile(np.eye(3), (c.n, 1, 1)), q, t) @ U2 @ rot_y(.79 * roll * float(ss(0, 1, (929 - y) / 296))); c.R[b + f'Sleeve{i}'] = ax; c.p[b + f'Sleeve{i}'] = el + ((RIG.bind[b + f'Sleeve{i}'][1] - RIG.bind[b + 'Forearm'][1]) * U2[:, :, 1] if y >= 716 else (RIG.bind[b + 'Forearm'][1] - RIG.bind[b + f'Sleeve{i}'][1]) / LT * (cuff - el))
from scipy.spatial.transform import Rotation as Rot_
THUMB = [np.eye(3)]                                              # the right thumb lies on the haft (solved by thumb.py): it stood off it in a loop
for q_ in ([.236, .179, -.328], [.440, .636, .289], [.132, .059, -.194]): THUMB.append(THUMB[-1] @ Rot_.from_rotvec(q_).as_matrix())
THUMB = THUMB[1:]
def fingers(c, S, curl=None):
    """right hand: the modelled grip rides on the hand. left hand: curl (n) 0 = as modelled (half closed fist), 1 = closed, -1 = wide open"""
    h = c.R[f'B_{S}_Hand']
    for j in range(5):
        for i in range(3):
            k = f'B_{S}_Finger{j}{i}'; r = h
            if S == 'L' and curl is not None:
                q = np.where(curl > 0, [8, 12, 14][i], [45, 82, 112][i]); r = h @ ry(-np.where(curl > 0, 6, 34) * curl) @ rx(np.where(curl > 0, 6, 30) * curl) if j == 4 else h @ rz(-curl * (q + 2 * j)) @ rx((1.5 - j) * 6 * np.minimum(curl, 0))
            if S == 'R' and j == 4: r = h @ THUMB[i]
            c.put(k, r)
def finish(c, curl=0., eyes=None):
    eyes = getattr(c, 'eyes', None) if eyes is None else eyes
    for S in 'RL': sleeves(c, S)
    fingers(c, 'R'); fingers(c, 'L', np.broadcast_to(np.asarray(curl, float), c.n)); c.put('Sword', c.R['B_R_Hand'] @ rx(90)[0])
    for S in 'RL': c.put('Eye' + S, c.R['B_Head'] if eyes is None else c.R['B_Head'] @ eyes)
def old(clip, tq=None):
    """a clip of the Codex round as a Clip (world tracks, mm)"""
    g = G('', BEFORE); t, w = g.world(clip); tq = t if tq is None else tq; c = Clip(len(tq))
    for k, m in w.items():
        if k in RIG.bind: c.R[k] = Slerp(t, Ro.from_matrix(m[:, :3, :3]))(np.clip(tq, 0, t[-1])).as_matrix(); c.p[k] = np.stack([np.interp(tq, t, m[:, a, 3]) for a in range(3)], 1) * 1000
    return c, t
