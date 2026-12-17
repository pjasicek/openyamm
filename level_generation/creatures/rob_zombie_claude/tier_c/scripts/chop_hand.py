"""Hand correction for the retargeted chop (Attack from donor_attack.py): a local post-rotation Q of B_R_Hand, eased
in and out with the clip's blend, so the pickaxe haft (Sword_R +Y) points TOP_DIR (up and back over the shoulder) at
the top of the swing and IMP_DIR (forward and down) at the blow. Q is the rotation that best maps the haft's hand-local
direction onto the two hand-local targets (Wahba over the two pairs plus the roll pair from the blade); the residual
angles are reported. Ease: smoothstep from 0 at EASE[0] to 1 at EASE[1], held, back to 0 from EASE[2] to EASE[3].
Usage: chop_hand.py <in glb> <out glb> <t_top> <t_imp> [ease t0,t1,t2,t3]   (prints the haft path after the fix)"""
import json
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/tier_c/scripts')
from glb_pose import Glb, Model, quaternion_matrix as quat_to_mat, matrix_quaternion as mat_to_quat  # noqa: E402

SRC, OUT, T_TOP, T_IMP = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
EASE = [float(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else [0.15, 0.45, 1.75, 2.1]
TOP_DIR = np.array([0.0, 0.55, -0.83])        # head end up and behind the shoulder
IMP_DIR = np.array([-0.1, -0.55, 0.83])       # head end forward and down at the blow
BLADE_IMP = np.array([0.0, -0.83, -0.55])     # pick point (Sword_R +Z side of the head) down at the blow
CLIP = 'Attack'

g = Glb(SRC)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
hand, sock = names.index('B_R_Hand'), names.index('Sword_R')


def unit(v):
    return v / np.linalg.norm(v)


def frames(t):
    W = m.world(m.sample(CLIP, float(t)))
    return W[hand][:3, :3] / np.linalg.norm(W[hand][:3, :3], axis=0), W[sock][:3, :3] / np.linalg.norm(W[sock][:3, :3], axis=0)


Rh0, Rs0 = frames(0.0)
S_loc = Rh0.T @ Rs0                           # Sword_R in the hand's frame (constant)
a_h = S_loc @ np.array([0.0, 1.0, 0.0])
b_h = S_loc @ np.array([0.0, 0.0, 1.0])
Rt, _ = frames(T_TOP)
Ri, _ = frames(T_IMP)
pairs = [(a_h, Rt.T @ unit(TOP_DIR), 1.0), (a_h, Ri.T @ unit(IMP_DIR), 1.0), (b_h, Ri.T @ unit(BLADE_IMP), 0.5)]
B = sum(w * np.outer(t, s) for s, t, w in pairs)
U, _, Vt = np.linalg.svd(B)
Q = U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt
import os
if os.environ.get('TWIST_ONLY'):
    # Q only turns the hand about the forearm axis (adds twist, no bend): the best angle on a 1-degree grid
    par = m.parent[hand]
    Wr = m.world({})
    ax_w = Wr[hand][:3, 3] - Wr[par][:3, 3]
    if np.linalg.norm(ax_w) < 1e-6:
        ax_w = Wr[hand][:3, 3] - Wr[m.parent[par]][:3, 3]
    k = unit((Wr[hand][:3, :3] / np.linalg.norm(Wr[hand][:3, :3], axis=0)).T @ unit(ax_w))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    best = None
    for deg in range(-180, 181):
        th = np.radians(deg)
        Qc = np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K
        err = sum(w * np.arccos(np.clip(np.dot(Qc @ s_, t_), -1, 1)) for s_, t_, w in pairs[:2])
        if best is None or err < best[0]:
            best = (err, deg, Qc)
    Q = best[2]
    print('TWIST_ONLY deg', best[1])
res = {k: round(float(np.degrees(np.arccos(np.clip(np.dot(Q @ s, t), -1, 1)))), 1)
       for k, (s, t, _) in zip(('top', 'impact', 'blade'), pairs)}
ang = float(np.degrees(np.arccos(np.clip((np.trace(Q) - 1) / 2, -1, 1))))
print('Q', json.dumps({'angle_deg': round(ang, 1), 'residual_deg': res}))


def ease(t):
    s = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else x * x * (3 - 2 * x)
    if t < EASE[1]:
        return s((t - EASE[0]) / (EASE[1] - EASE[0]))
    if t <= EASE[2]:
        return 1.0
    return 1.0 - s((t - EASE[2]) / (EASE[3] - EASE[2]))


def powq(Q, w):
    ax = np.array([Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]])
    th = np.arccos(np.clip((np.trace(Q) - 1) / 2, -1, 1))
    if np.linalg.norm(ax) < 1e-9:
        return np.eye(3)
    k = ax / np.linalg.norm(ax)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    a = th * w
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


anim = next(a for a in g.json['animations'] if a['name'] == CLIP)
for ch in anim['channels']:
    if ch['target']['node'] == hand and ch['target']['path'] == 'rotation':
        s = anim['samplers'][ch['sampler']]
        times = g.accessor(s['input'])[:, 0]
        q = g.accessor(s['output']).astype(np.float64)
        out = []
        for t, v in zip(times, q):
            R = quat_to_mat(v / np.linalg.norm(v)) @ powq(Q, ease(float(t)))
            out.append(mat_to_quat(R))
        s['output'] = g.append_accessor(np.array(out, np.float32), 'VEC4')
g.write(OUT)
m2 = Model(Glb(OUT))
for t in np.arange(0, m2.clip_times(CLIP)[-1] + 1e-9, 0.1):
    W = m2.world(m2.sample(CLIP, float(t)))
    print(f't {t:4.2f} haft {np.round(W[sock][:3, 1] / np.linalg.norm(W[sock][:3, 1]), 2)} hand_y {W[hand][1, 3]:.2f}')
