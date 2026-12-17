"""Rider clips, solved offline on the master's dump (work/rig_dump_v4.npz) frame by frame, written as per-frame basis
matrices of every rider bone (work/rider_clips_v2.npz) for rider_clips_apply.py to key in Blender.

Layers per frame, in order (rider frame Rf: the B_Rider bone's world rotation against its rest; X left, -Y forward,
Z up when the wolf stands level):
1. carry pose (the master's Standing frame 0 basis: trunk lean, sword carry, fist, left hand on the horn);
2. damping: the trunk turned back against the saddle bone's swing about its clip mean (B_Spine, share DAMP[clip]),
   then the neck against what is left of the head's swing (share 0.6);
3. the clip's own motion: Standing breathing; Running forward lean; Fidget look round; Hit flinch; AttackMelee
   (Maestro's overhead diagonal slash to the right, blow at the wolf's bite 0.414 s, right arm by two-bone IK on
   keyed hand positions and blade directions in the rider frame, trunk twist); Death (lean back, arms flung up, the
   rider thrown off backwards to lie on its back on the floor beside the wolf; never below the floor); Dead = Death's
   last pose;
4. left hand on the saddle horn by two-bone IK (the horn's skinning matrix carries the bind grip), released in Death;
5. legs: per side, thigh abduction a, hip swing h and knee bend k (grid, smallest change) so the lower leg, foot
   and anklet keep CLEAR from the wolf (signed plane distance to the nearest posed wolf vertex), then smoothed in time
   and re-checked (Death and Dead excluded).
Prints per clip: IK reach, wrist angles, leg parameters and clearance, blade-wolf clearance, rider floor.
Usage: python3 rider_clips_solve.py [clip ...]"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402

N = HERE.parent
R = F.Rig()
I = R.i
CLEAR = 0.012
DAMP = {'Standing': 0.4, 'Walking': 0.5, 'Running': 0.55, 'Fidget': 0.4, 'Hit': 0.25, 'AttackMelee': 0.3,
        'Death': 0.0, 'Dead': 0.0}
LOOPS = {'Standing', 'Walking', 'Running'}
CLIPS = sys.argv[1:] or ['Standing', 'Walking', 'Running', 'Fidget', 'Hit', 'AttackMelee', 'Death', 'Dead']
HORN_ROW = {'Bone35': 0.65, 'Bone26': 0.35}
BITE = 0.414
SWORD_Y = np.linspace(-0.27, 2.48, 24)     # blade samples along the Sword joint's +Y (prop space)
REST_POSE = R.rest.copy()                  # the wolf at bind (pose = rest)
P_BIND = R.fk(REST_POSE, R.carry)
HAND_BIND = {s: P_BIND[I(f'B_{s}_Hand')].copy() for s in 'LR'}
LEN = {}
for s in 'LR':
    u, fa, h = (R.rest[I(f'B_{s}_{b}')][:3, 3] for b in ('UpperArm', 'Forearm', 'Hand'))
    LEN[s] = (float(np.linalg.norm(fa - u)), float(np.linalg.norm(h - fa)))
group = R.group
WOLF_V = np.nonzero((group == 0) | (group == 2))[0]     # body and tack (the studs, eyes and teeth: tiny closed pieces whose normals mislead)
WOLF_T = R.tris[np.isin(group[R.tris], (0, 2)).all(1)]
RIDER_V = np.nonzero(group == 3)[0]
names = np.array(R.names)
domi = R.W.argmax(1)
dom = names[domi]


def lower_leg_rows(s):
    return np.nonzero((group == 3) & np.isin(dom, [f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0']))[0]


LEG_ROWS = {s: lower_leg_rows(s) for s in 'LR'}
LEG_ALL = {s: np.nonzero((group == 3) & (R.W[:, [I(f'B_{s}_{b}') for b in ('Thigh', 'Calf', 'Foot', 'Toe0')]]
                                         .sum(1) > 0.01))[0] for s in 'LR'}


def rider_frame(P):
    return P[I('B_Rider')][:3, :3] @ R.rest[I('B_Rider')][:3, :3].T


def apply_world(wolf, P, basis, name, G):
    i = I(name)
    basis[i] = R.set_world_rot(P, basis, i, G @ P[i][:3, :3])
    return R.fk(wolf, basis)


def set_world(wolf, P, basis, name, Rw):
    i = I(name)
    basis[i] = R.set_world_rot(P, basis, i, Rw)
    return R.fk(wolf, basis)


def horn_target(P):
    """The left hand's world matrix that keeps its bind grip on the horn: position = the horn's skinning blend
    applied to the bind hand position (exactly where the horn skin under it goes), rotation = the blend's
    orthonormalised rotation."""
    S = P @ R.rest_inv
    M = sum(w * S[I(b)] for b, w in HORN_ROW.items())
    H = HAND_BIND['L']
    out = np.eye(4)
    out[:3, :3] = F.orthonormal(M[:3, :3]) @ H[:3, :3]
    out[:3, 3] = M[:3, :3] @ H[:3, 3] + M[:3, 3]
    return out


PSI_MAX = np.radians(45.0)       # forearm roll against the upper arm (no twist bones: more candy-wraps the elbow)


def hinge_frames(s, S, E, Hp, psi):
    """Upper arm and forearm world rotations for shoulder S, elbow E, hand head Hp with the elbow a pure hinge about
    its bind bend axis (the upper arm's roll follows the bend plane), the forearm then rolled psi about its axis."""
    ua, fa = I(f'B_{s}_UpperArm'), I(f'B_{s}_Forearm')
    Luf0 = P_BIND[ua][:3, :3].T @ P_BIND[fa][:3, :3]
    y = np.array([0, 1.0, 0])
    a_loc = unit(np.cross(y, Luf0 @ y))
    beta0 = np.arccos(np.clip(y @ (Luf0 @ y), -1, 1))
    Yw = unit(E - S)
    dF = Hp - E
    n = np.cross(Yw, dF)
    if np.linalg.norm(n) < 1e-6:
        n = np.cross(Yw, [0, 0, 1.0])
    Aw = unit(n - (n @ Yw) * Yw)
    Ml = np.column_stack([y, a_loc, np.cross(y, a_loc)])
    Mw = np.column_stack([Yw, Aw, np.cross(Yw, Aw)])
    Ru = Mw @ Ml.T
    beta = np.arccos(np.clip(Yw @ unit(dF), -1, 1))
    Rf = Ru @ F.rot(a_loc, beta - beta0) @ Luf0
    Rf = F.rot(unit(dF), psi) @ Rf
    return Ru, Rf


def elbow_point(S, T, L1, L2, pdir):
    d = T - S
    D = float(np.linalg.norm(d))
    Dc = min(max(D, abs(L1 - L2) + 1e-4), L1 + L2 - 1e-4)
    dn = d / max(D, 1e-9)
    a = (L1 ** 2 - L2 ** 2 + Dc ** 2) / (2 * Dc)
    h = np.sqrt(max(L1 ** 2 - a ** 2, 0))
    p = pdir - (pdir @ dn) * dn
    p = p / max(np.linalg.norm(p), 1e-9)
    return S + dn * a + p * h, S + dn * Dc, D


def arm_ik(wolf, P, basis, s, T_hand, pole_hint, hand_rot=None):
    """Two-bone IK of side s with a hinge elbow: hand head to T_hand (world), elbow toward pole_hint; hand world
    rotation hand_rot (None: keep). The forearm rolls toward the hand's twist up to PSI_MAX, the wrist takes the
    rest. Returns P, reach ratio."""
    ua, fa, ha = I(f'B_{s}_UpperArm'), I(f'B_{s}_Forearm'), I(f'B_{s}_Hand')
    S = P[ua][:3, 3]
    L1, L2 = LEN[s]
    E, Hp, D = elbow_point(S, T_hand, L1, L2, pole_hint - S)
    Rh = P[ha][:3, :3] if hand_rot is None else hand_rot
    Ru, Rf0 = hinge_frames(s, S, E, Hp, 0.0)
    Rl0 = P_BIND[fa][:3, :3].T @ P_BIND[ha][:3, :3]
    Ft = Rh @ Rl0.T
    yv = Rf0[:, 1]
    z_f = Rf0[:, 2]
    z_t = Ft[:, 2] - (Ft[:, 2] @ yv) * yv
    psi = 0.0
    if np.linalg.norm(z_t) > 1e-6:
        z_t /= np.linalg.norm(z_t)
        psi = float(np.clip(np.arctan2(np.cross(z_f, z_t) @ yv, z_f @ z_t), -PSI_MAX, PSI_MAX))
    Ru, Rf = hinge_frames(s, S, E, Hp, psi)
    P = set_world(wolf, P, basis, f'B_{s}_UpperArm', Ru)
    P = set_world(wolf, P, basis, f'B_{s}_Forearm', Rf)
    P = set_world(wolf, P, basis, f'B_{s}_Hand', Rh)
    return P, D / (L1 + L2)


HAND_BLADE = None


WRIST_MAX = np.radians(55.0)
ROLL_MAX = np.radians(float(os.environ.get("ROLL_MAX", "90")))


PHIS = np.radians(np.arange(0, 360, 7.5))
PSIS = np.arange(-ROLL_MAX, ROLL_MAX + 1e-6, np.radians(7.5))


def blade_arm(P, T_hand, b_target, phi, psi):
    """Right arm frames for the elbow angle phi round the shoulder-hand line and the forearm roll psi: hinge elbow,
    the wrist only flexed (about the axis across the hand that tilts the blade, within WRIST_MAX). Returns
    (Ru, Rf, Rh, blade error deg, wrist flex rad, elbow E, reach)."""
    global HAND_BLADE
    ha, fa, sw = I('B_R_Hand'), I('B_R_Forearm'), I('Sword')
    if HAND_BLADE is None:
        HAND_BLADE = P_BIND[ha][:3, :3].T @ P_BIND[sw][:3, :3][:, 1]
    Rl0 = P_BIND[fa][:3, :3].T @ P_BIND[ha][:3, :3]
    S = P[I('B_R_UpperArm')][:3, 3]
    L1, L2 = LEN['R']
    dn = unit(T_hand - S)
    e1 = np.cross(dn, [0, 0, 1.0])
    e1 = unit(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1.0, 0, 0])
    e2 = np.cross(dn, e1)
    E, Hp, D = elbow_point(S, T_hand, L1, L2, np.cos(phi) * e1 + np.sin(phi) * e2)
    Ru, Rf = hinge_frames('R', S, E, Hp, psi)
    Rh0 = Rf @ Rl0
    b0 = Rh0 @ HAND_BLADE
    k = unit(np.cross(Rh0[:, 1], b0))
    th = float(np.clip(np.arctan2(b_target @ np.cross(k, b0), b_target @ b0), -WRIST_MAX, WRIST_MAX))
    b = F.rot(k, th) @ b0
    err = float(np.degrees(np.arccos(np.clip(b @ b_target, -1, 1))))
    return Ru, Rf, F.rot(k, th) @ Rh0, err, th, E, D / (L1 + L2)


def twist_y(Rrel):
    """Twist (deg) of a rest-relative rotation about the bone's own axis (local Y), swing-twist as run_gates."""
    q = F.quat(Rrel)
    tw = 2 * np.arctan2(q[2], q[0])
    return float(np.degrees((tw + np.pi) % (2 * np.pi) - np.pi))


def gate_rolls(P, Ru, Rf, s='R'):
    """run_gates' upper_arm_roll_deg and forearm_roll_deg of the right arm for world rotations Ru, Rf: the twist of
    each bone against its parent's pose carried to it in the rest relation (R.rest: armature-space rest)."""
    c, u, f = I(f'B_{s}_Clavicle'), I(f'B_{s}_UpperArm'), I(f'B_{s}_Forearm')
    rc, ru, rf = (R.rest[k][:3, :3] for k in (c, u, f))
    nu = P[c][:3, :3] @ rc.T @ ru
    nf = Ru @ ru.T @ rf
    return twist_y(nu.T @ Ru), twist_y(nf.T @ Rf)


# r5 (orchestrator 2026-12-11): the gate's rolls (upper arm 98, forearm 125 deg in r3). The rig has no twist bones:
# the forearm's roll past FOREARM_KEEP is handed to the wrist (up to WRIST_SHARE), the hand's world rotation (so the
# blade) unchanged. ROLL_COST (0: off) prices the upper arm's roll past 55 deg (gate 60) and the forearm's past
# FOREARM_KEEP + WRIST_SHARE in the plan.
ROLL_COST = float(os.environ.get('ROLL_COST', '0'))
FOREARM_KEEP = float(os.environ.get('FOREARM_KEEP', '80'))
WRIST_SHARE = float(os.environ.get('WRIST_SHARE', '0'))


def share_roll(P, Ru, Rf):
    """Rf rolled back about the forearm axis so the gate's forearm roll is at most FOREARM_KEEP, by at most
    WRIST_SHARE degrees (the wrist takes it: the hand is set separately)."""
    if not WRIST_SHARE:
        return Rf
    _, fr = gate_rolls(P, Ru, Rf)
    w = np.sign(fr) * min(WRIST_SHARE, max(0.0, abs(fr) - FOREARM_KEEP))
    if not w:
        return Rf
    # twist about local Y: Rf' = Rf @ rot_y(-w); check sign by measuring
    for sgn in (-1.0, 1.0):
        Rt = Rf @ F.rot(np.array([0, 1.0, 0]), np.radians(sgn * w))
        if abs(gate_rolls(P, Ru, Rt)[1]) < abs(fr) - 0.5 * abs(w):
            return Rt
    return Rf


def blade_unary(P, T_hand, b_target):
    right = -rider_frame(P)[:, 0]
    S = P[I('B_R_UpperArm')][:3, 3]
    U = np.zeros((len(PHIS), len(PSIS)))
    for i, phi in enumerate(PHIS):
        for j, psi in enumerate(PSIS):
            Ru, Rf, _, err, th, E, _ = blade_arm(P, T_hand, b_target, phi, psi)
            U[i, j] = err ** 2 + (0.25 * np.degrees(psi)) ** 2 + (0.2 * np.degrees(th)) ** 2 \
                + 200.0 * max(0.0, -(right @ (E - S)))
            if ROLL_COST:
                ur, fr = gate_rolls(P, Ru, Rf)
                U[i, j] += ROLL_COST * (max(0.0, abs(ur) - 55.0) ** 2
                                        + max(0.0, abs(fr) - FOREARM_KEEP - WRIST_SHARE) ** 2)
    return U


def blade_plan(unaries, w=0.3):
    """Viterbi over (phi, psi) states: unary costs per frame plus w * (dphi^2 + dpsi^2) in degrees."""
    nphi, npsi = len(PHIS), len(PSIS)
    dphi = np.degrees(PHIS[:, None] - PHIS[None, :])
    dphi = (dphi + 180) % 360 - 180
    dpsi = np.degrees(PSIS[:, None] - PSIS[None, :])
    pair = w * (dphi[:, None, :, None] ** 2 + dpsi[None, :, None, :] ** 2).reshape(nphi * npsi, nphi * npsi)
    cost = unaries[0].ravel().copy()
    back = []
    for U in unaries[1:]:
        tot = cost[:, None] + pair
        arg = tot.argmin(0)
        cost = tot[arg, np.arange(len(arg))] + U.ravel()
        back.append(arg)
    k = int(cost.argmin())
    path = [k]
    for arg in reversed(back):
        k = int(arg[k])
        path.append(k)
    path.reverse()
    return [(PHIS[k // npsi], PSIS[k % npsi]) for k in path]


ATT_PLAN = None
LARM_OUT = float(os.environ.get('LARM_OUT', '0'))
LARM_POLE = float(os.environ.get('LARM_POLE', '0'))


ATT_ERR = []
ATT_ROLLS = []


def wrist_angles(P, s):
    Rl = P[I(f'B_{s}_Forearm')][:3, :3].T @ P[I(f'B_{s}_Hand')][:3, :3]
    Rl0 = P_BIND[I(f'B_{s}_Forearm')][:3, :3].T @ P_BIND[I(f'B_{s}_Hand')][:3, :3]
    Dl = Rl0.T @ Rl
    ang = np.degrees(np.arccos(np.clip((np.trace(Dl) - 1) / 2, -1, 1)))
    q = F.quat(Dl)
    tw = 2 * np.degrees(np.arctan2(abs(q[2]), q[0]))     # twist about the hand's own Y (the bone axis)
    return float(ang), float(min(tw, 360 - tw))


def blade_points(P):
    M = P[I('Sword')]
    return (M[:3, :3] @ np.c_[np.zeros_like(SWORD_Y), SWORD_Y, np.zeros_like(SWORD_Y)].T).T + M[:3, 3]


class WolfSurf:
    def __init__(self, P):
        V = R.skin(P, WOLF_V)
        self.V = V
        PP = np.zeros((len(R.co), 3))
        PP[WOLF_V] = V
        T = WOLF_T
        fn = np.cross(PP[T[:, 1]] - PP[T[:, 0]], PP[T[:, 2]] - PP[T[:, 0]])
        vn = np.zeros_like(PP)
        for c in range(3):
            np.add.at(vn, T[:, c], fn)
        vn = vn[WOLF_V]
        self.N = vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
        self.kd = cKDTree(V)

    def signed(self, X, reach=0.15):
        """Signed plane distance to the nearest wolf vertex; points farther than `reach` from every wolf vertex
        count as outside at that distance (the nearest vertex's normal says nothing far away)."""
        d, j = self.kd.query(X)
        sd = np.einsum('ij,ij->i', X - self.V[j], self.N[j])
        return np.where(d > reach, d, sd)


def leg_eval(wolf, P, s, a, h, k, surf, rows=None):
    """Lower-leg clearance of side s with thigh abduction a, hip swing h, knee bend k (radians)."""
    Pm = leg_pose(P, s, a, h, k)
    rows = LEG_ROWS[s] if rows is None else rows
    X = R.skin(Pm, rows)
    return surf.signed(X)


def leg_pose(P, s, a, h, k):
    Rf = rider_frame(P)
    fwd, lat = -Rf[:, 1], Rf[:, 0]
    th, ca = I(f'B_{s}_Thigh'), I(f'B_{s}_Calf')
    sub_t = [I(f'B_{s}_{b}') for b in ('Thigh', 'Calf', 'Foot', 'Toe0')]
    sub_c = sub_t[1:]
    out = P.copy()
    sign = 1.0 if s == 'L' else -1.0      # +a moves the leg outward: the left leg toward +X
    G = F.rot(fwd, sign * a) @ F.rot(lat, h)
    hp = P[th][:3, 3]
    for i in sub_t:
        out[i] = out[i].copy()
        out[i][:3, :3] = G @ P[i][:3, :3]
        out[i][:3, 3] = G @ (P[i][:3, 3] - hp) + hp
    # knee hinge: normal of the thigh-calf plane
    tdir = out[ca][:3, 3] - out[th][:3, 3]
    cdir = out[I(f'B_{s}_Foot')][:3, 3] - out[ca][:3, 3]
    ax = np.cross(tdir, cdir)
    ax = ax / np.linalg.norm(ax) if np.linalg.norm(ax) > 1e-9 else lat
    K = F.rot(ax, k)
    kp = out[ca][:3, 3].copy()
    for i in sub_c:
        M = out[i].copy()
        M[:3, :3] = K @ out[i][:3, :3]
        M[:3, 3] = K @ (out[i][:3, 3] - kp) + kp
        out[i] = M
    return out


def legs_to_basis(wolf, P, basis, s, a, h, k):
    Pm = leg_pose(P, s, a, h, k)
    for b in ('Thigh', 'Calf', 'Foot', 'Toe0'):
        P = set_world(wolf, P, basis, f'B_{s}_{b}', Pm[I(f'B_{s}_{b}')][:3, :3])
    return P


GA = np.radians(np.arange(0, 31, 3.0))
GH = np.radians(np.arange(-12, 25, 6.0))
GK = np.radians(np.arange(-15, 41, 5.0))


DGRID = (np.radians(np.arange(0, 61, 6.0)), np.radians(np.arange(-40, 41, 10.0)), np.radians(np.arange(-20, 61, 10.0)))


def leg_solve(wolf, P, surf, s, grids=None):
    ga, gh, gk = grids or (GA, GH, GK)
    best, bc, bmin = None, 1e9, -1e9
    for a in ga:
        for h in gh:
            for k in gk:
                c = np.degrees(a) ** 2 + np.degrees(h) ** 2 + 0.5 * np.degrees(k) ** 2
                if c >= bc:
                    continue
                d = leg_eval(wolf, P, s, a, h, k, surf)
                m = float(d.min())
                if m >= CLEAR:
                    best, bc = (a, h, k), c
                elif best is None and m > bmin:
                    bmin, fallback = m, (a, h, k)
    return (best if best is not None else fallback), best is not None


# ------------------------------------------------------------------ clip layers


def bump(t, t0, t1, t2, t3):
    """0 before t0, up to 1 at t1, held to t2, back to 0 at t3 (smoothstep ramps)."""
    if t <= t0 or t >= t3:
        return 0.0
    if t < t1:
        return float(F.smooth_step((t - t0) / (t1 - t0)))
    if t <= t2:
        return 1.0
    return float(F.smooth_step((t3 - t) / (t3 - t2)))


# AttackMelee keys (rider frame, metres from the right shoulder; blade direction): Maestro's attack_front.png
# r3 (gates, kept): C1 keys (cr_keyed) so the blade keeps its speed through the keys, raise faster, wind-up at 0.21,
# the downswing over 0.2 s, the cocked hand right of the helmet (r2 put the hilt 7 cm into it at 0.31 s). r2 -> r3:
# rotation step 64 -> 35 deg at 48 Hz, scimitar into the body 40 -> 9 mm, edge share 0.60 -> 0.83. A mid-swing
# impact key (r4: the blade forward at 0.414) was tried and dropped: blade error 36 deg, peak speed still 0.11 s early.
ATT_T = [0.0, 0.12, 0.21, 0.32, BITE, 0.52, 0.66, 0.80]
ATT_HAND = None          # filled from the carry pose at the first frame
ATT_OFF = [None, (-0.22, -0.20, 0.52), (-0.15, 0.05, 0.74), (-0.20, -0.40, 0.30), (-0.32, -0.60, -0.30),
           (-0.10, -0.62, -0.52), (-0.30, -0.45, -0.40), None]
ATT_BLADE = [None, (-0.35, 0.25, 0.90), (0.92, 0.25, 0.30), (-0.05, -0.25, 1.0), (-0.75, -0.20, -0.60),
             (-0.55, -0.35, -0.75), (-0.85, -0.50, 0.15), None]
ATT_TWIST = [(0.0, 0.0), (0.12, 10.0), (0.21, 16.0), (BITE, -14.0), (0.52, -16.0), (0.66, -6.0), (0.80, 0.0)]
ATT_LEAN = [(0.0, 0.0), (0.21, -5.0), (BITE, 9.0), (0.55, 10.0), (0.80, 0.0)]


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def attack_trunk(wolf, P, basis, t):
    Rf = rider_frame(P)
    tw = float(F.keyed(t, ATT_TWIST))
    ln = float(F.keyed(t, ATT_LEAN))
    for b, sh in (('B_Spine', 0.35), ('B_Spine1', 0.35), ('B_Spine2', 0.3)):
        G = F.rot(Rf[:, 2], np.radians(-tw * sh)) @ F.rot(Rf[:, 0], np.radians(ln * sh))
        P = apply_world(wolf, P, basis, b, G)
    return apply_world(wolf, P, basis, 'B_Neck', F.rot(Rf[:, 2], np.radians(tw * 0.5)))


def attack_targets(P, t, carry_ref):
    """Right hand head and blade direction (world) keyed in the rider frame, carry at both ends."""
    Rf = rider_frame(P)
    off0, bl0 = carry_ref
    offs = [off0] + [np.array(o) for o in ATT_OFF[1:-1]] + [off0]
    blades = [bl0] + [unit(b) for b in ATT_BLADE[1:-1]] + [bl0]
    off = F.cr_keyed(t, list(zip(ATT_T, offs)))
    bl = unit(F.cr_keyed(t, list(zip(ATT_T, blades))))
    return P[I('B_R_UpperArm')][:3, 3] + Rf @ off, Rf @ bl


def attack_layer(wolf, P, basis, t, carry_ref, f):
    P = attack_trunk(wolf, P, basis, t)
    T, bt = attack_targets(P, t, carry_ref)
    phi, psi = ATT_PLAN[f]
    Ru, Rf_, Rh, err, th, E, reach = blade_arm(P, T, bt, phi, psi)
    Rf_ = share_roll(P, Ru, Rf_)
    P = set_world(wolf, P, basis, 'B_R_UpperArm', Ru)
    P = set_world(wolf, P, basis, 'B_R_Forearm', Rf_)
    P = set_world(wolf, P, basis, 'B_R_Hand', Rh)
    ATT_ERR.append(round(err, 1))
    ATT_ROLLS.append([round(x, 1) for x in gate_rolls(P, Ru, Rf_)])
    return P, reach


# ------------------------------------------------------------------ AttackMelee r7: an arm-driven slash (ATT_MODE=swing)
# Fix lane rob_fix_anim 2026-12-12. The user: r6 "is not a swing, it curves or bends to bad angles": its per-frame
# (elbow, roll) plan matched a blade direction every frame, so the hand stayed near the shoulder and the scimitar
# turned in the fist. Here a few key poses are solved once (hand position, blade direction, clavicle), and the frames
# between them are joint-space interpolations (upper arm against the clavicle, forearm against the upper arm, hand
# against the forearm; C1 quaternion Hermite), so the shoulder and the elbow carry the arc and the wrist only cocks.
# Keys: time, hand head (r right, f forward, u up; metres from the right shoulder), blade direction (r, f, u),
# clavicle (elevation, protraction deg). None = the carry pose. The library route (humanoid set SwordAttackR1-R7,
# scripts/attack_lib.py) gave standing lunges with a flat sweep, not Maestro's overhead diagonal.
ATT_MODE = os.environ.get('ATT_MODE', 'plan')
# The fifth value is the key's tangent scale (sw_hermite): a short hold at the cocked wind-up, speed carried through
# the blow so the tip is fastest at the bite (run_gates blow_time_error_s), a slowing follow-through.
SW_KEYS = [
    (0.00, None, None, (0.0, 0.0), 0.0),
    (0.09, (0.28, 0.32, 0.40), (0.15, -0.50, 0.85), (6.0, 0.0), 1.0),
    (0.19, (0.22, -0.02, 0.78), (-0.80, -0.55, 0.10), (12.0, -4.0), 0.3),
    (0.29, (0.38, 0.38, 0.62), (-0.10, -0.07, 1.0), (10.0, 4.0), 1.0),
    (BITE, (0.55, 0.55, 0.02), (0.55, 0.38, -0.74), (4.0, 9.0), 1.4),
    (0.52, (0.62, 0.32, -0.38), (0.62, 0.15, -0.77), (0.0, 5.0), 0.6),
    (0.66, (0.50, 0.38, -0.25), (0.45, 0.75, 0.0), (0.0, 2.0), 1.0),
    (0.80, None, None, (0.0, 0.0), 0.0),
]
if os.environ.get('SW_KEYS'):
    SW_KEYS = json.loads(open(os.environ['SW_KEYS']).read())
SW_TWIST = [(0.0, 0.0), (0.25, 16.0), (BITE, -12.0), (0.53, -14.0), (0.68, -5.0), (0.80, 0.0)]
SW_LEAN = [(0.0, 0.0), (0.25, -6.0), (BITE, 9.0), (0.55, 9.0), (0.80, 0.0)]
SW_DEV_MAX = float(os.environ.get('SW_DEV_MAX', '40'))     # wrist deviation budget at the keys (deg)
RFU = np.diag([-1.0, -1.0, 1.0])                          # (r, f, u) <-> rider frame (X left, -Y forward, Z up)
SW_LOC = None                                             # per key: (Lua, Lfa, Lh) locals
SW_REP = {}


def sw_clavicle(wolf, P, basis, t):
    Rf = rider_frame(P)
    el, pr = (float(x) for x in sw_hermite(t, [k[0] for k in SW_KEYS], [np.array(k[3], float) for k in SW_KEYS],
                                           sw_scales()))
    G = F.rot(Rf @ RFU @ [0, 0, 1.0], np.radians(pr)) @ F.rot(Rf @ RFU @ [0, 1.0, 0], np.radians(-el))
    return apply_world(wolf, P, basis, 'B_R_Clavicle', G)


def sw_trunk(wolf, P, basis, t):
    Rf = rider_frame(P)
    tw = float(F.keyed(t, SW_TWIST))
    ln = float(F.keyed(t, SW_LEAN))
    for b, sh in (('B_Spine', 0.35), ('B_Spine1', 0.35), ('B_Spine2', 0.3)):
        G = F.rot(Rf[:, 2], np.radians(-tw * sh)) @ F.rot(Rf[:, 0], np.radians(ln * sh))
        P = apply_world(wolf, P, basis, b, G)
    P = apply_world(wolf, P, basis, 'B_Neck', F.rot(Rf[:, 2], np.radians(tw * 0.5)))
    return sw_clavicle(wolf, P, basis, t)


def sw_locals(P):
    c, u, f, h = (P[I(b)][:3, :3] for b in ('B_R_Clavicle', 'B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand'))
    return c.T @ u, u.T @ f, f.T @ h


SW_PAIR = float(os.environ.get('SW_PAIR', '0.05'))      # key-to-key continuity weight on the gate rolls (deg^2)


def sw_key_table(P, hand, blade):
    """One key's candidates over the elbow pole angle and the forearm roll (blade_arm: hinge elbow, wrist deviation
    solved within its budget): unary cost (blade error, wrist deviation past SW_DEV_MAX, the gate's upper-arm and
    forearm rolls past 45 / 75 deg, the elbow inside the body) and the candidate's frames and numbers."""
    Rf = rider_frame(P)
    S = P[I('B_R_UpperArm')][:3, 3]
    T = S + Rf @ RFU @ np.array(hand, float)
    bt = Rf @ RFU @ unit(blade)
    right = -Rf[:, 0]
    out = []
    for phi in PHIS:
        for psi in PSIS:
            Ru, Rf_, Rh, err, th, E, reach = blade_arm(P, T, bt, phi, psi)
            ur, fr = gate_rolls(P, Ru, Rf_)
            dev = float(np.degrees(th))
            c = err ** 2 + 0.05 * dev ** 2 + 4.0 * max(0.0, abs(dev) - SW_DEV_MAX) ** 2 \
                + 2.0 * max(0.0, abs(ur) - 45.0) ** 2 + 2.0 * max(0.0, abs(fr) - 75.0) ** 2 \
                + 400.0 * max(0.0, -(right @ (E - S)))
            out.append((c, Ru, Rf_, Rh, err, dev, ur, fr, reach))
    return out


def sw_plan(stage):
    """Solve the keys on the stage poses nearest their times (after the trunk and clavicle layers) together: a DP over
    the keys' candidates with a continuity cost on the gate's upper-arm and forearm rolls (the carry keys at both
    ends fixed), so the forearm does not flip its roll between keys. Stores the keys' locals."""
    global SW_LOC
    poses, tabs = [], []
    for t, hand, blade, *_ in SW_KEYS:
        f = min(int(round(t * R.fps)), len(stage) - 1)
        wolf, P, basis = stage[f]
        b2 = basis.copy()
        P2 = sw_trunk(wolf, P.copy(), b2, t)
        poses.append((wolf, P2, b2))
        if hand is None:
            ur, fr = gate_rolls(P2, P2[I('B_R_UpperArm')][:3, :3], P2[I('B_R_Forearm')][:3, :3])
            tabs.append([(0.0, None, None, None, 0.0, 0.0, ur, fr, 0.0)])
        else:
            tabs.append(sw_key_table(P2, hand, blade))
    cost = np.array([c[0] for c in tabs[0]])
    back = []
    for k in range(1, len(tabs)):
        prev = np.array([(c[6], c[7]) for c in tabs[k - 1]])
        cur = np.array([(c[6], c[7]) for c in tabs[k]])
        pair = SW_PAIR * ((prev[:, None, :] - cur[None, :, :]) ** 2).sum(-1)
        tot = cost[:, None] + pair
        arg = tot.argmin(0)
        cost = tot[arg, np.arange(len(arg))] + np.array([c[0] for c in tabs[k]])
        back.append(arg)
    j = int(cost.argmin())
    path = [j]
    for arg in reversed(back):
        j = int(arg[j])
        path.append(j)
    path.reverse()
    SW_LOC, rep = [], []
    for (t, hand, blade, *_), (wolf, P2, b2), tab, j in zip(SW_KEYS, poses, tabs, path):
        c, Ru, Rf_, Rh, err, dev, ur, fr, reach = tab[j]
        if hand is not None:
            P2 = set_world(wolf, P2, b2, 'B_R_UpperArm', Ru)
            P2 = set_world(wolf, P2, b2, 'B_R_Forearm', Rf_)
            P2 = set_world(wolf, P2, b2, 'B_R_Hand', Rh)
        SW_LOC.append(sw_locals(P2))
        rep.append({'t': t, 'blade_err': round(err, 1), 'wrist_dev': round(dev, 1), 'ua_roll': round(ur, 1),
                    'fa_roll': round(fr, 1), 'reach': round(reach, 3)})
    SW_REP['keys'] = rep
    return rep


def sw_hermite(t, ts, vs, scales):
    """Cubic Hermite through (ts, vs) with Catmull-Rom tangents (uneven times) times each key's scale: 0 stops at
    the key (the carry ends, a held wind-up), above 1 carries more speed through it (the blow)."""
    n = len(ts)
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    # a negative scale takes |scale| times the incoming chord instead (the blow: the tip still speeding up at the key)
    m = [np.zeros_like(vs[0]) if i in (0, n - 1) else
         (scales[i] * (vs[i + 1] - vs[i - 1]) / (ts[i + 1] - ts[i - 1]) if scales[i] >= 0 else
          -scales[i] * (vs[i] - vs[i - 1]) / (ts[i] - ts[i - 1])) for i in range(n)]
    i = max(j for j in range(n - 1) if ts[j] <= t)
    h = ts[i + 1] - ts[i]
    u = (t - ts[i]) / h
    h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
    return h00 * vs[i] + h10 * h * m[i] + h01 * vs[i + 1] + h11 * h * m[i + 1]


def sw_scales():
    return [float(k[4]) if len(k) > 4 else 1.0 for k in SW_KEYS]


def _q_hermite(t, mats):
    qs = [F.quat(M) for M in mats]
    for k in range(1, len(qs)):
        if qs[k] @ qs[k - 1] < 0:
            qs[k] = -qs[k]
    q = sw_hermite(t, [k[0] for k in SW_KEYS], qs, sw_scales())
    return F.qmat(q / np.linalg.norm(q))


def swing_layer(wolf, P, basis, t):
    P = sw_trunk(wolf, P, basis, t)
    Lua, Lfa, Lh = (_q_hermite(t, [L[k] for L in SW_LOC]) for k in range(3))
    Rc = P[I('B_R_Clavicle')][:3, :3]
    Ru = Rc @ Lua
    Rf_ = Ru @ Lfa
    P = set_world(wolf, P, basis, 'B_R_UpperArm', Ru)
    P = set_world(wolf, P, basis, 'B_R_Forearm', Rf_)
    P = set_world(wolf, P, basis, 'B_R_Hand', Rf_ @ Lh)
    ATT_ROLLS.append([round(x, 1) for x in gate_rolls(P, Ru, Rf_)])
    return P


FID_YAW = [(0.0, 0.0), (0.7, 22.0), (1.3, 22.0), (2.0, -14.0), (2.5, -14.0), (3.0, 0.0)]


def clip_layer(clip, wolf, P, basis, t, T_end, carry_ref, f=0):
    Rf = rider_frame(P)
    info = {}
    if clip == 'Standing':
        P = apply_world(wolf, P, basis, 'B_Spine1', F.rot(Rf[:, 0], np.radians(-1.2 * np.sin(2 * np.pi * t / T_end))))
    elif clip == 'Running':
        P = apply_world(wolf, P, basis, 'B_Spine', F.rot(Rf[:, 0], np.radians(7.0)))
        P = apply_world(wolf, P, basis, 'B_Neck', F.rot(Rf[:, 0], np.radians(-5.0)))
    elif clip == 'Fidget':
        y = float(F.keyed(t, FID_YAW))
        P = apply_world(wolf, P, basis, 'B_Spine1', F.rot(Rf[:, 2], np.radians(y * 0.3)))
        P = apply_world(wolf, P, basis, 'B_Neck', F.rot(rider_frame(P)[:, 2], np.radians(y * 0.7)))
    elif clip == 'Hit':
        b = bump(t, 0.0, 0.18, 0.30, 0.80)
        P = apply_world(wolf, P, basis, 'B_Spine', F.rot(Rf[:, 0], np.radians(-12 * b)))
        P = apply_world(wolf, P, basis, 'B_Neck', F.rot(Rf[:, 0], np.radians(-9 * b)))
        P = apply_world(wolf, P, basis, 'B_R_UpperArm', F.rot(-Rf[:, 1], np.radians(-14 * b)))
    elif clip == 'AttackMelee' and ATT_MODE == 'swing':
        P = swing_layer(wolf, P, basis, t)
        info["rolls"] = ATT_ROLLS[-1]
    elif clip == 'AttackMelee':
        P, info['reach_R'] = attack_layer(wolf, P, basis, t, carry_ref, f)
        info['blade_err'] = ATT_ERR[-1]
    return P, info


# ------------------------------------------------------------------ Death: thrown off backwards

DEATH_DETACH = (0.12, 0.9)


def death_targets():
    """Lying transform of the rider frame at Death's end: on its back, head toward the wolf's tail, beside the wolf on
    its dorsal side. Returns (rotation, landing origin of B_Rider before the floor lift)."""
    nf = R.nframes('Death')
    wolf = R.wolf_pose('Death', nf - 1)
    V = R.skin(wolf, WOLF_V)
    seat = R.fk(wolf, R.carry)[I('B_Rider')][:3, 3]
    back = wolf[I('Bone35')][:3, 3] - V.mean(0)
    back[2] = 0
    side = unit(back)
    tail = wolf[I('Bone33')][:3, 3] - wolf[I('Bone26')][:3, 3]
    tail[2] = 0
    tail = unit(tail - (tail @ side) * side)
    z = tail
    y = np.array([0, 0, -1.0])
    x = np.cross(y, z)
    Rend = np.column_stack([x, y, z])
    p_end = seat + side * DEATH_SIDE + tail * DEATH_BACK
    p_end[2] = 0.3
    return Rend, p_end, seat, side, tail


def death_pose(path, f):
    wolf = R.wolf_pose('Death', f)
    basis = R.carry.copy()
    P = R.fk(wolf, basis)
    P, _ = death_layer(wolf, P, basis, f / R.fps, f, R.nframes('Death'), path)
    return wolf, P


def death_landing():
    """Landing offsets (toward the tail, to the dorsal side) of the smallest size that keep the rider (lifted onto the
    floor where it would go below) 2 cm clear of the wolf on every second frame from 0.75 s on."""
    Rend, _, seat, side, tail = death_targets()
    nf = R.nframes('Death')
    frames = list(range(int(0.75 * R.fps), nf, 2)) + [nf - 1]
    surfs = {}
    best = None
    cands = sorted(((back, sd) for back in np.arange(0.0, 2.81, 0.2) for sd in np.arange(-1.0, 2.01, 0.2)),
                   key=lambda c: c[0] ** 2 + c[1] ** 2)
    for back, sd in cands:
        p = seat + side * sd + tail * back
        p[2] = 0.3
        path = {'R_end': Rend, 'p_end': p, 'arc': DEATH_ARC, 'lift': np.zeros(nf)}
        worst = 1.0
        for f in frames:
            wolf, P = death_pose(path, f)
            X = R.skin(P, RIDER_V)
            X[:, 2] -= min(0.0, float(X[:, 2].min()))
            if f not in surfs:
                surfs[f] = WolfSurf(P)
            worst = min(worst, float(surfs[f].signed(X).min()))
            if worst < 0.02:
                break
        if worst >= 0.02:
            best = (back, sd, p, worst)
            break
    print('LANDING', None if best is None else [round(best[0], 2), round(best[1], 2), round(best[3] * 100, 1)])
    return Rend, best[2]


DEATH_SIDE, DEATH_BACK, DEATH_ARC = 1.0, 0.5, 1.05


def death_layer(wolf, P, basis, t, f, nf, path):
    Rf = rider_frame(P)
    lean = float(F.keyed(t, [(0, 0), (0.30, 28), (0.9, 18), (1.47, 6)]))
    P = apply_world(wolf, P, basis, 'B_Spine', F.rot(Rf[:, 0], np.radians(-lean * 0.6)))
    P = apply_world(wolf, P, basis, 'B_Spine2', F.rot(Rf[:, 0], np.radians(-lean * 0.4)))
    P = apply_world(wolf, P, basis, 'B_Neck', F.rot(Rf[:, 0], np.radians(-lean * 0.5)))
    fl = float(F.keyed(t, [(0, 0), (0.12, 0), (0.55, 1), (1.47, 0.85)]))
    for s, amt in (('L', 100), ('R', 85)):
        Rf = rider_frame(P)
        out = Rf[:, 0] * (1 if s == 'L' else -1)
        P = apply_world(wolf, P, basis, f'B_{s}_UpperArm', F.rot(Rf[:, 0], np.radians(-amt * fl)) @
                        F.rot(-Rf[:, 1], np.radians((1 if s == 'L' else -1) * 25 * fl)))
        P = apply_world(wolf, P, basis, f'B_{s}_Forearm', F.rot(Rf[:, 0], np.radians(25 * fl)))
        del out
    lg = float(F.keyed(t, [(0, 0), (0.4, 0.2), (1.2, 1.0)]))
    for s in 'LR':
        Rf = rider_frame(P)
        P = apply_world(wolf, P, basis, f'B_{s}_Thigh', F.rot(Rf[:, 0], np.radians(55 * lg)))
        P = apply_world(wolf, P, basis, f'B_{s}_Calf', F.rot(rider_frame(P)[:, 0], np.radians(-35 * lg)))
    # B_Rider world transform: seated -> lying
    u = float(F.smooth_step((t - DEATH_DETACH[0]) / (DEATH_DETACH[1] - DEATH_DETACH[0])))
    seat = P[I('B_Rider')].copy()
    Rseat = seat[:3, :3] @ R.rest[I('B_Rider')][:3, :3].T
    Rw = F.slerp_R(Rseat, path['R_end'], u)
    pos = (1 - u) * seat[:3, 3] + u * path['p_end'] + np.array([0, 0, path['arc'] * np.sin(np.pi * min(u * 1.3, 1.0))])
    M = np.eye(4)
    M[:3, :3] = Rw @ R.rest[I('B_Rider')][:3, :3]
    M[:3, 3] = pos + np.array([0, 0, path['lift'][f]])
    i = I('B_Rider')
    Fp = R.parent_frame(P, i)
    basis[i] = np.linalg.inv(Fp) @ M
    P = R.fk(wolf, basis)
    # the blade laid flat on the floor plane as the rider lands (turned at the wrist)
    if u > 0:
        b = P[I('Sword')][:3, :3][:, 1]
        bf = b.copy()
        bf[2] = 0
        if np.linalg.norm(bf) > 1e-6:
            G = F.pow_R(F.swing(b, unit(unit(bf) + np.array([0, 0, 0.15]))), u)
            P = apply_world(wolf, P, basis, 'B_R_UpperArm', G)
    return P, u


def rider_lowest(P):
    X = R.skin(P, RIDER_V)
    return float(min(X[:, 2].min(), blade_points(P)[:, 2].min()))


# ------------------------------------------------------------------ main


def carry_reference():
    P = P_BIND
    Rf = rider_frame(P)
    off = Rf.T @ (P[I('B_R_Hand')][:3, 3] - P[I('B_R_UpperArm')][:3, 3])
    bl = Rf.T @ P[I('Sword')][:3, :3][:, 1]
    return off, unit(bl)


def solve_clip(clip, death_path=None):
    nf = R.nframes(clip)
    T_end = (nf - 1) / R.fps
    carry_ref = carry_reference()
    bases, rep = [], {'frames': nf, 'reach_L_max': 0.0, 'reach_R_max': 0.0, 'wrist': {}}
    Pm = [R.wolf_pose(clip, f) for f in range(nf)]
    R35 = [w[I('Bone35')][:3, :3] for w in Pm]
    qs = np.array([F.quat(x) for x in R35])
    qs[qs @ qs[0] < 0] *= -1
    Rmean = F.qmat(qs.mean(0))
    stage = []
    for f in range(nf):
        t = f / R.fps
        wolf = Pm[f]
        basis = R.carry.copy()
        P = R.fk(wolf, basis)
        k = DAMP.get(clip, 0.0)
        if k > 0:
            Dlt = R35[f] @ Rmean.T
            P = apply_world(wolf, P, basis, 'B_Spine', F.pow_R(Dlt.T, k))
        stage.append((wolf, P, basis))
    # head steadiness: what is left of the head's swing about its clip mean, 60 % back on the neck
    if DAMP.get(clip, 0.0) > 0:
        Hs = [P[I('B_Head')][:3, :3] for _, P, _ in stage]
        qh = np.array([F.quat(x) for x in Hs])
        qh[qh @ qh[0] < 0] *= -1
        Hm = F.qmat(qh.mean(0))
        stage = [(w, apply_world(w, P, b, 'B_Neck', F.pow_R((Hs[f] @ Hm.T).T, 0.6)), b)
                 for f, (w, P, b) in enumerate(stage)]
    if clip == 'AttackMelee' and ATT_MODE == 'swing':
        rep['swing_keys'] = sw_plan(stage)
    elif clip == 'AttackMelee':
        global ATT_PLAN
        un = []
        for f, (wolf, P, basis) in enumerate(stage):
            b2 = basis.copy()
            P2 = attack_trunk(wolf, P.copy(), b2, f / R.fps)
            T, bt = attack_targets(P2, f / R.fps, carry_ref)
            un.append(blade_unary(P2, T, bt))
        ATT_PLAN = blade_plan(un)
        rep['attack_plan_deg'] = [[round(float(np.degrees(a)), 1), round(float(np.degrees(b)), 1)] for a, b in ATT_PLAN]
    out_P = []
    release = []
    for f, (wolf, P, basis) in enumerate(stage):
        t = f / R.fps
        if clip in ('Death', 'Dead'):
            out_P.append((wolf, P, basis))
            continue
        P, info = clip_layer(clip, wolf, P, basis, t, T_end, carry_ref, f)
        if 'blade_err' in info:
            rep.setdefault('blade_err_deg', []).append(info['blade_err'])
            rep.setdefault('gate_rolls_deg', []).append(ATT_ROLLS[-1])
        if 'rolls' in info:
            rep.setdefault('gate_rolls_deg', []).append(info['rolls'])
        if 'reach_R' in info:
            rep['reach_R_max'] = max(rep['reach_R_max'], round(info['reach_R'], 3))
        # left hand on the horn
        Th = horn_target(P)
        # out of reach: the trunk leans toward the horn (B_Spine, at most 20 degrees in 1-degree steps)
        L = sum(LEN['L'])
        for _ in range(20):
            S = P[I('B_L_UpperArm')][:3, 3]
            if np.linalg.norm(Th[:3, 3] - S) <= 0.97 * L:
                break
            c = P[I('B_Spine')][:3, 3]
            ax = np.cross(S - c, Th[:3, 3] - S)
            P = apply_world(wolf, P, basis, 'B_Spine', F.rot(unit(ax), np.radians(1.0)))
            rep['lean_to_horn_deg'] = rep.get('lean_to_horn_deg', 0)
        rep['lean_to_horn_deg'] = max(rep.get('lean_to_horn_deg', 0), _)
        # r5: the left elbow (and the hand by LARM_OUT m) pushed out to the rider's left, off the trunk
        out_l = rider_frame(P)[:, 0]
        Th[:3, 3] += LARM_OUT * out_l
        P, rl = arm_ik(wolf, P, basis, 'L', Th[:3, 3], P[I('B_L_Forearm')][:3, 3] + LARM_POLE * out_l, Th[:3, :3])
        rep['reach_L_max'] = max(rep['reach_L_max'], round(rl, 3))
        lr = gate_rolls(P, P[I('B_L_UpperArm')][:3, :3], P[I('B_L_Forearm')][:3, :3], 'L')
        rep['L_rolls_max'] = [max(a, round(abs(b), 1)) for a, b in zip(rep.get('L_rolls_max', [0, 0]), lr)]
        out_P.append((wolf, P, basis))
    if clip == 'Death':
        out_P = []
        for f, (wolf, P, basis) in enumerate(stage):
            t = f / R.fps
            # the left hand lets go of the horn: IK weight 1 -> 0 over 0.05-0.2 s
            Th = horn_target(P)
            wgt = 1.0 - float(F.smooth_step((t - 0.05) / 0.15))
            if wgt > 0:
                bk = basis.copy()
                arm_ik(wolf, R.fk(wolf, bk), bk, 'L', Th[:3, 3], P[I('B_L_Forearm')][:3, 3], Th[:3, :3])
                for b in ('UpperArm', 'Forearm', 'Hand'):
                    i = I(f'B_L_{b}')
                    basis[i][:3, :3] = F.slerp_R(basis[i][:3, :3], bk[i][:3, :3], wgt)
                P = R.fk(wolf, basis)
            P, u = death_layer(wolf, P, basis, t, f, len(stage), death_path)
            out_P.append((wolf, P, basis))
    if clip == 'Dead':
        out_P = []
        for f, (wolf, P, basis) in enumerate(stage):
            basis = death_path['last_basis'].copy()
            # keep the rider's world transform of Death's last frame (the wolf's Dead pose may differ slightly)
            i = I('B_Rider')
            P0 = R.fk(wolf, basis)
            basis[i] = np.linalg.inv(R.parent_frame(P0, i)) @ death_path['last_world']
            P = R.fk(wolf, basis)
            out_P.append((wolf, P, basis))
    # legs
    if clip != 'Dead':
        grids = DGRID if clip == 'Death' else None
        par = {s: [] for s in 'LR'}
        surfs = [WolfSurf(P) for _, P, _ in out_P]
        for f, (wolf, P, basis) in enumerate(out_P):
            for s in 'LR':
                p, ok = leg_solve(wolf, P, surfs[f], s, grids)
                par[s].append(p)
        for s in 'LR':
            A = np.array(par[s])
            # smooth in time (wrap for loops), never below the per-frame need on the abduction
            from scipy.ndimage import gaussian_filter1d
            mode = 'wrap' if clip in LOOPS else 'nearest'
            Sm = np.stack([gaussian_filter1d(A[:, j], 1.5, mode=mode) for j in range(3)], 1)
            Sm[:, 0] = np.maximum(Sm[:, 0], gaussian_filter1d(A[:, 0], 0.7, mode=mode))
            par[s] = Sm
        legrep = {s: {'a_max': 0, 'h_range': [99, -99], 'k_range': [99, -99], 'min_clear_cm': 99.0} for s in 'LR'}
        new = []
        for f, (wolf, P, basis) in enumerate(out_P):
            for s in 'LR':
                a, h, k = par[s][f]
                # re-check; raise the abduction until clear (at most 12 steps of 1 degree)
                for _ in range(12):
                    d = leg_eval(wolf, P, s, a, h, k, surfs[f], LEG_ALL[s])
                    if d[np.isin(LEG_ALL[s], LEG_ROWS[s])].min() >= CLEAR * 0.75:
                        break
                    a += np.radians(1.0)
                else:
                    (a, h, k), ok = leg_solve(wolf, P, surfs[f], s, grids)
                    rep.setdefault('leg_fresh_solve', []).append([s, f, bool(ok)])
                lr = legrep[s]
                lr['a_max'] = round(max(lr['a_max'], float(np.degrees(a))), 1)
                lr['h_range'] = [round(min(lr['h_range'][0], float(np.degrees(h))), 1),
                                 round(max(lr['h_range'][1], float(np.degrees(h))), 1)]
                lr['k_range'] = [round(min(lr['k_range'][0], float(np.degrees(k))), 1),
                                 round(max(lr['k_range'][1], float(np.degrees(k))), 1)]
                dd = leg_eval(wolf, P, s, a, h, k, surfs[f])
                lr['min_clear_cm'] = round(min(lr['min_clear_cm'], float(dd.min()) * 100), 2)
                P = legs_to_basis(wolf, P, basis, s, a, h, k)
            new.append((wolf, P, basis))
        out_P = new
        rep['legs'] = legrep
    # numbers
    wr = {'L': [0, 0], 'R': [0, 0]}
    bl_min, low = 99.0, 99.0
    for wolf, P, basis in out_P:
        for s in 'LR':
            a, tw = wrist_angles(P, s)
            wr[s] = [round(max(wr[s][0], a), 1), round(max(wr[s][1], tw), 1)]
        surf = WolfSurf(P)
        bl_min = min(bl_min, float(surf.signed(blade_points(P)).min()))
        low = min(low, rider_lowest(P))
    rep['wrist_deg_vs_bind'] = wr
    rep['blade_wolf_min_cm'] = round(bl_min * 100, 2)
    rep['rider_lowest'] = round(low, 4)
    return [b for _, _, b in out_P], out_P, rep


def plan_death():
    """Landing transform and the floor lift per frame (three passes): never below the floor (rider and blade), the
    last fifth of the clip settled onto it (the rider's lowest vertex at 0)."""
    Rend, p_end = death_landing()
    nf = R.nframes('Death')
    path = {'R_end': Rend, 'p_end': p_end, 'arc': DEATH_ARC, 'lift': np.zeros(nf)}
    for it in range(3):
        _, outs, _ = solve_clip('Death', path)
        lb = np.array([float(R.skin(P, RIDER_V)[:, 2].min()) for _, P, _ in outs])
        ls = np.array([float(blade_points(P)[:, 2].min()) for _, P, _ in outs])
        lows = np.minimum(lb, ls)
        lift = path['lift'] - np.minimum(lows, 0.0)
        # in flight (off the saddle), lifted clear of the wolf where the rider would pass through it
        if it < 2:
            from scipy.ndimage import gaussian_filter1d
            fl = np.array([(f / R.fps) > DEATH_DETACH[0] + 0.15 for f in range(nf)])
            pen = np.array([float(WolfSurf(P).signed(R.skin(P, RIDER_V)).min()) for _, P, _ in outs])
            need = np.where(fl, np.maximum(0.0, 0.02 - pen), 0.0)
            lift = lift + np.maximum(need, gaussian_filter1d(need, 1.0))
        tail = np.arange(nf) >= int(nf * 0.8)
        lift[tail] = path['lift'][tail] - np.minimum(lb[tail], ls[tail])
        path['lift'] = lift
        print('DEATHPASS', it, 'lowest', round(float(lows.min()), 4), 'body last', round(float(lb[-1]), 4),
              'blade last', round(float(ls[-1]), 4))
    _, outs, rep = solve_clip('Death', path)
    lows = [rider_lowest(P) for _, P, _ in outs]
    path['last_basis'] = outs[-1][2].copy()
    path['last_world'] = outs[-1][1][I('B_Rider')].copy()
    pen = []
    for wolf, P, basis in outs:
        surf = WolfSurf(P)
        pen.append(float(surf.signed(R.skin(P, RIDER_V)).min()))
    path['report'] = {'p_end': np.round(p_end, 3).tolist(), 'lowest_per_frame_min': round(min(lows), 4),
                      'lowest_last': round(lows[-1], 4), 'body_lowest_last': round(float(
                          R.skin(outs[-1][1], RIDER_V)[:, 2].min()), 4),
                      'rider_vs_wolf_min_cm_per_frame': np.round(np.array(pen) * 100, 1).tolist()}
    return path


if __name__ == '__main__':
    out, report = {}, {}
    death_path = plan_death() if ('Death' in CLIPS or 'Dead' in CLIPS) else None
    if death_path:
        report['death_path'] = death_path['report']
        print('DEATHPATH', json.dumps(death_path['report']))
    for clip in CLIPS:
        bases, _, rep = solve_clip(clip, death_path)
        out['basis_' + clip] = np.array(bases)[:, R.rider]
        report[clip] = rep
        print('CLIP', clip, json.dumps(rep))
    out['rider_names'] = np.array([R.names[i] for i in R.rider])
    # CLIPS_OUT (default work/rider_clips_v2.npz) is written; with fewer than 8 clips the other clips come from
    # CLIPS_BASE (default: CLIPS_OUT itself)
    dst = Path(os.environ.get('CLIPS_OUT', str(N / 'work' / 'rider_clips_v2.npz')))
    base = Path(os.environ.get('CLIPS_BASE', str(dst)))
    if base.exists() and len(CLIPS) < 8:
        old = dict(np.load(base, allow_pickle=True))
        old.update(out)
        out = old
    np.savez_compressed(dst, **out)
    rp = dst.with_suffix('.json')
    prev = json.loads(rp.read_text()) if rp.exists() else {}
    prev.update(report)
    rp.write_text(json.dumps(prev, indent=1))
