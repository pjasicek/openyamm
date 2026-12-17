#!/usr/bin/env python3
"""One-off edit of fist_solve_rob.py: the remaining B_R_ names become the detected rig (HAND, TWIST, CH, FING)."""
from pathlib import Path

p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/fist_solve_rob.py')
s = p.read_text()
subs = [
    ("    j_tw, j_hand = jn.index('B_R_ForearmTwist'), jn.index('B_R_Hand')",
     "    if TWIST is None:\n        return 0\n    j_tw, j_hand = jn.index(TWIST), jn.index(HAND)"),
    ("hand_idx = {k for k, n in enumerate(jn) if n == 'B_R_Hand' or n.startswith('B_R_Finger')}",
     "hand_idx = {k for k, n in enumerate(jn) if n == HAND or n in ALL}"),
    ("wrist = J('B_R_Hand')", "wrist = J(HAND)"),
    ("acr = mcp[0] - mcp[3]", "acr = mcp[0] - mcp[-1]"),
    ("nrm = np.cross(acr, fdir)", "nrm = NSIGN * np.cross(acr, fdir)  # palmar normal (a left hand mirrors it)"),
    ("    palm = (domn == 'B_R_Hand') & (np.linalg.norm(X0 - kn, axis=1) < 0.07)",
     "    palm = (domn == HAND) & (np.linalg.norm(X0 - kn, axis=1) < 0.07)"),
    ("    dl = np.linalg.inv(W[ni['B_R_Hand']][:3, :3]) @ delta",
     "    dl = np.linalg.inv(W[ni[HAND]][:3, :3]) @ delta"),
    ("        dn = prev_tree.query(skin(Wcur, np.isin(domn, CH[i - 1])))[0]",
     "        dn = prev_tree.query(skin(Wcur, np.isin(domn, CH[FING[FING.index(i) - 1]])))[0]"),
    ("for i in (0, 1, 2, 3, 4):\n    parent = 'B_R_Hand'\n    for n in CH[i]:\n"
     "        local[n] = matrix_quaternion(Rn(Wcur, parent).T @ Rn(Wcur, n))\n        parent = n",
     "for i in sorted(CH):\n    for n in CH[i]:\n        parent = names[m.parent[ni[n]]]\n"
     "        local[n] = matrix_quaternion(Rn(Wcur, parent).T @ Rn(Wcur, n))"),
    ("for i in (0, 1, 2, 3, 4):\n    k = np.isin(domn, CH[i])", "for i in sorted(CH):\n    k = np.isin(domn, CH[i])"),
    ("r, al = radial(X1[domn == 'B_R_Hand'])", "r, al = radial(X1[domn == HAND])"),
    ("Works on the GLB's own rig (B_R_Hand, thumb B_R_Finger0/.001/.002, fingers B_R_Finger{1..4}{,1,2}) with the prop\n"
     "rigid on a socket node under B_R_Hand",
     "Works on the GLB's own rig, either hand (--side; chains found by joint name: B_R_Finger0..4, Bip01 L Index1..,\n"
     "Index1_L..; a hand without a ring finger too) with the prop rigid on a socket node under the hand"),
]
for a, b in subs:
    if s.count(a) != 1:
        raise SystemExit(f'not found once: {a[:70]!r} ({s.count(a)})')
    s = s.replace(a, b)
p.write_text(s)
print('patched', len(subs))
