"""One-off edit of rider_clips_solve.py for r5: forearm roll shared with the wrist (hand unchanged), optional
upper-arm roll price, left elbow pole pushed outward. Idempotent (checks a marker)."""
from pathlib import Path

F = Path(__file__).resolve().parent / 'rider_clips_solve.py'
s = F.read_text()
if 'WRIST_SHARE' in s:
    raise SystemExit('already patched')

old = """# r5 (orchestrator 2026-12-11): the gate's rolls (upper arm 98, forearm 125 deg in r3) priced in the plan; limits with
# a margin: upper arm 55 (gate 60), forearm 80 (gate 90).
ROLL_COST = float(os.environ.get('ROLL_COST', '0'))"""
new = """# r5 (orchestrator 2026-12-11): the gate's rolls (upper arm 98, forearm 125 deg in r3). The rig has no twist bones:
# the forearm's roll past FOREARM_KEEP is handed to the wrist (up to WRIST_SHARE), the hand's world rotation (so the
# blade) unchanged. ROLL_COST (0: off) prices the upper arm's roll past 55 deg (gate 60) and the forearm's past
# FOREARM_KEEP + WRIST_SHARE in the plan.
ROLL_COST = float(os.environ.get('ROLL_COST', '0'))
FOREARM_KEEP = float(os.environ.get('FOREARM_KEEP', '80'))
WRIST_SHARE = float(os.environ.get('WRIST_SHARE', '0'))


def share_roll(P, Ru, Rf):
    \"\"\"Rf rolled back about the forearm axis so the gate's forearm roll is at most FOREARM_KEEP, by at most
    WRIST_SHARE degrees (the wrist takes it: the hand is set separately).\"\"\"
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
    return Rf"""
assert old in s
s = s.replace(old, new)

old = "                U[i, j] += ROLL_COST * (max(0.0, abs(ur) - 55.0) ** 2 + max(0.0, abs(fr) - 80.0) ** 2)"
new = ("                U[i, j] += ROLL_COST * (max(0.0, abs(ur) - 55.0) ** 2\n"
       "                                        + max(0.0, abs(fr) - FOREARM_KEEP - WRIST_SHARE) ** 2)")
assert old in s
s = s.replace(old, new)

old = """    Ru, Rf_, Rh, err, th, E, reach = blade_arm(P, T, bt, phi, psi)
    P = set_world(wolf, P, basis, 'B_R_UpperArm', Ru)"""
new = """    Ru, Rf_, Rh, err, th, E, reach = blade_arm(P, T, bt, phi, psi)
    Rf_ = share_roll(P, Ru, Rf_)
    P = set_world(wolf, P, basis, 'B_R_UpperArm', Ru)"""
assert old in s
s = s.replace(old, new)

old = "        P, rl = arm_ik(wolf, P, basis, 'L', Th[:3, 3], P[I('B_L_Forearm')][:3, 3], Th[:3, :3])\n"
new = """        # r5: the left elbow (and the hand by LARM_OUT m) pushed out to the rider's left, off the trunk
        out_l = rider_frame(P)[:, 0]
        Th[:3, 3] += LARM_OUT * out_l
        P, rl = arm_ik(wolf, P, basis, 'L', Th[:3, 3], P[I('B_L_Forearm')][:3, 3] + LARM_POLE * out_l, Th[:3, :3])
"""
assert s.count(old) == 1
s = s.replace(old, new)

old = "ATT_PLAN = None\n"
new = ("ATT_PLAN = None\n"
       "LARM_OUT = float(os.environ.get('LARM_OUT', '0'))\n"
       "LARM_POLE = float(os.environ.get('LARM_POLE', '0'))\n")
assert s.count(old) == 1
s = s.replace(old, new)
F.write_text(s)
print('patched')
