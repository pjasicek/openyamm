"""Humanoid set (anim_library/humanoid_set, B_* skeleton) clips retargeted onto the MM9 EBORA skeleton (Bip01), without
Blender: writes a copy of the EBORA GLB with the new clips added, a source for clips_mm9.py (roles_pw.json).

Frames: the set faces glTF -Z with the figure's right at +X; EBORA faces +Z with the figure's right at -X (its
'Bip01 L' side), so Q = 180 degrees about +Y and B_R_* drives Bip01 L *.
Per mapped bone b, with world rotations: the source's change from its rest (both rests are T-poses)
    D_b(t) = Q Rs_b(t) Rs_b(rest)^-1 Q^-1
and the target's world rotation Rt_b(t) = D_b(t) C_b Rt_b(rest), where C_b swings the target's rest bone direction
(to its mapped child) onto the source's rest direction (turned by Q; not the pelvis and feet), so bone directions match the source through
the clip. Bip01 Spine2 (the set has three spine bones, EBORA four) takes the half-way change of B_Spine1 and B_Spine2.
Locals: Rt_parent(t)^-1 Rt_b(t), parents through EBORA's own hierarchy. Unmapped joints (fingers, wings) keep EBORA's
`stand` frame 0 locals. The pelvis travels with the source pelvis (turned by Q), scaled by the leg length ratio.
The hands (no mapped child) take a whole-frame calibration instead when HANDREF names the plate woman's own GLB
(the grafted MPFB hands sit on EBORA's hand bones at their own turn): C_hand = Q F_s (Rt_ebora Rt_own^-1 F_own)^-1,
F = [h, a, h x a] of the rest hand (h wrist -> index/little MCP middle, a little -> index MCP), so her palm frame
follows the source's palm frame through the clip (v1 had none: her knuckle line ran 92 deg off the source's, and the
sword pointed up through the downward slash).
Args: <source glb> <ebora glb> <out glb> <source clip>:<out clip>[:<fps>] ...   Env: HANDREF=<own glb>"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model, matrix_quaternion

SRC, TGT, OUT = sys.argv[1:4]
JOBS = [a.split(':') for a in sys.argv[4:]]
MAP = {'Bip01 Pelvis': 'B_Pelvis', 'Bip01 Spine': 'B_Spine', 'Bip01 Spine1': 'B_Spine1', 'Bip01 Spine3': 'B_Spine2',
       'Bip01 Neck': 'B_Neck', 'Bip01 Head': 'B_Head'}
for tside, sside in (('L', 'R'), ('R', 'L')):
    for b in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0'):
        MAP[f'Bip01 {tside} {b}'] = f'B_{sside}_{b}'
# the mapped child that gives each bone its direction (target, source)
CHILD = {'Bip01 Pelvis': 'Bip01 Spine', 'Bip01 Spine': 'Bip01 Spine1', 'Bip01 Spine1': 'Bip01 Spine3',
         'Bip01 Spine3': 'Bip01 Neck', 'Bip01 Neck': 'Bip01 Head'}
for s in 'LR':
    for a, b in (('Clavicle', 'UpperArm'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Thigh', 'Calf'),
                 ('Calf', 'Foot'), ('Foot', 'Toe0')):
        CHILD[f'Bip01 {s} {a}'] = f'Bip01 {s} {b}'
SRC_CHILD = {'B_Spine1': 'B_Spine2', 'B_Spine2': 'B_Neck'}   # the source's own spine children differ
# no direction calibration: the pelvis (its 20 degree rest difference is the set's spine leaning back from the hips,
# not a pose: calibrating would tip the hips) and the feet (36 degrees: the bones sit differently in the foot)
NOCAL = {'Bip01 Pelvis', 'Bip01 L Foot', 'Bip01 R Foot'}
Q = np.array([[-1, 0, 0], [0, 1, 0], [0, 0, -1.]])            # 180 degrees about +Y


def swing(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = float(a @ b); s = np.linalg.norm(v)
    if s < 1e-9:
        return np.eye(3)
    k = v / s; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    ang = np.arctan2(s, c)
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def slerp_m(A, B, w):
    R = A.T @ B
    ang = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if ang < 1e-9:
        return A
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang))
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); a = ang * w
    return A @ (np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K)


gs = Glb(SRC); ms = Model(gs)
gt = Glb(TGT); mt = Model(gt)
SN = {n.get('name'): i for i, n in enumerate(gs.json['nodes'])}
TN = {n.get('name'): i for i, n in enumerate(gt.json['nodes'])}
Ws0 = ms.world({}); Wt0 = mt.world({})
stand0 = mt.sample('stand', mt.clip_times('stand')[0])
rot = lambda W, i: W[i][:3, :3] / np.linalg.norm(W[i][:3, :3], axis=0)
C = {}
for tb, sb in MAP.items():
    tc = CHILD.get(tb); sc = SRC_CHILD.get(sb) or (MAP[tc] if tc else None)
    if tc is None or tb in NOCAL:
        C[tb] = np.eye(3); continue
    dt = Wt0[TN[tc]][:3, 3] - Wt0[TN[tb]][:3, 3]
    ds = Q @ (Ws0[SN[sc]][:3, 3] - Ws0[SN[sb]][:3, 3])
    C[tb] = swing(dt, ds)
import os
if os.environ.get('HANDREF'):
    go = Glb(os.environ['HANDREF']); mo = Model(go); ON = {n.get('name'): i for i, n in enumerate(go.json['nodes'])}
    Wo0 = mo.world({})

    def palm(W, N, hand, idx, lit):
        wr, i, l = W[N[hand]][:3, 3], W[N[idx]][:3, 3], W[N[lit]][:3, 3]
        h = (i + l) / 2 - wr; h /= np.linalg.norm(h); a = i - l; a -= h * (a @ h); a /= np.linalg.norm(a)
        return np.stack([h, a, np.cross(h, a)], 1)
    for ts_, ss_ in (('L', 'R'), ('R', 'L')):
        tb = f'Bip01 {ts_} Hand'
        Fo = palm(Wo0, ON, tb, f'Bip01 {ts_} Index1', f'Bip01 {ts_} Pinky1')
        Fs = Q @ palm(Ws0, SN, f'B_{ss_}_Hand', f'B_{ss_}_Finger1', f'B_{ss_}_Finger4')
        Ft = rot(Wt0, TN[tb]) @ rot(Wo0, ON[tb]).T @ Fo
        C[tb] = Fs @ Ft.T
leg_t = Wt0[TN['Bip01 Pelvis']][1, 3] - Wt0[TN['Bip01 L Toe0']][1, 3]
leg_s = Ws0[SN['B_Pelvis']][1, 3] - Ws0[SN['B_L_Toe0']][1, 3]
k_leg = leg_t / leg_s
report = {'k_leg': round(float(k_leg), 3), 'calib_deg': {b: round(float(np.degrees(np.arccos(np.clip((np.trace(c) - 1) / 2, -1, 1)))), 1)
                                                         for b, c in C.items()}}
anims = gt.json.setdefault('animations', [])
for job in JOBS:
    sclip, oname = job[0], job[1]; fps = float(job[2]) if len(job) > 2 else 30.0
    ts = ms.clip_times(sclip); T = np.arange(ts[0], ts[-1] + 1e-6, 1.0 / fps)
    if T[-1] < ts[-1] - 1e-6: T = np.append(T, ts[-1])
    p0 = None
    keys_r = {j: [] for j in mt.joints}; keys_t = []
    for t in T:
        Ws = ms.world(ms.sample(sclip, t))
        D = {tb: Q @ rot(Ws, SN[sb]) @ rot(Ws0, SN[sb]).T @ Q.T for tb, sb in MAP.items()}
        D['Bip01 Spine2'] = slerp_m(D['Bip01 Spine1'], D['Bip01 Spine3'], 0.5)
        Rw = {}
        local = {}
        ps = Ws[SN['B_Pelvis']][:3, 3]
        if p0 is None: p0 = ps.copy()
        for j in mt.order:
            name = gt.json['nodes'][j].get('name')
            par = mt.parent[j]
            Rp = Rw[par] if par >= 0 else np.eye(3)
            if name in D:
                Rj = D[name] @ C.get(name, np.eye(3)) @ rot(Wt0, j)
                lr = Rp.T @ Rj
            else:
                tr = stand0.get(j, mt.rest[j])
                from glb_pose import quaternion_matrix
                lr = quaternion_matrix(tr[1])[:3, :3] if j in mt.joints else quaternion_matrix(mt.rest[j][1])[:3, :3]
                Rj = Rp @ lr
            Rw[j] = Rj
            if j in mt.joints:
                q = matrix_quaternion(np.vstack([np.hstack([lr, [[0], [0], [0]]]), [0, 0, 0, 1]]))
                keys_r[j].append(q)
        # pelvis travel (its parent, Scene Root, is identity at rest)
        pj = TN['Bip01 Pelvis']
        keys_t.append(mt.rest[pj][0] + k_leg * (Q @ (ps - p0)))
    samplers, channels = [], []
    tin = gt.append_accessor(T.reshape(-1, 1).astype(np.float32), 'SCALAR')
    for j in mt.joints:
        qs = np.array(keys_r[j])
        for i in range(1, len(qs)):
            if qs[i] @ qs[i - 1] < 0: qs[i] = -qs[i]
        samplers.append({'input': tin, 'output': gt.append_accessor(qs, 'VEC4'), 'interpolation': 'LINEAR'})
        channels.append({'sampler': len(samplers) - 1, 'target': {'node': j, 'path': 'rotation'}})
    samplers.append({'input': tin, 'output': gt.append_accessor(np.array(keys_t), 'VEC3'), 'interpolation': 'LINEAR'})
    channels.append({'sampler': len(samplers) - 1, 'target': {'node': TN['Bip01 Pelvis'], 'path': 'translation'}})
    anims[:] = [a for a in anims if a.get('name') != oname]
    anims.append({'name': oname, 'samplers': samplers, 'channels': channels})
    report[oname] = {'source': sclip, 'frames': len(T), 'seconds': round(float(T[-1] - T[0]), 3)}
gt.write(OUT)
print('RETARGET', report)
