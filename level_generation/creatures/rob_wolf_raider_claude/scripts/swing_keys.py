"""AttackMelee r7 keys from a planar swing model (fix lane rob_fix_anim 2026-12-12), written as the SW_KEYS JSON that
rider_clips_solve.py (ATT_MODE=swing) reads.

Each key lies in a vertical plane through the right shoulder whose horizontal direction d is phi degrees from the
rider's right toward forward. In-plane angles run counter-clockwise from d (0 = along d, 90 = up, 180 = against d):
the upper arm at a, the forearm at a + e (elbow flex e), the blade at a + e + s. The scimitar leaves the fist on the
thumb side about 78 deg off the forearm and the wrist only deviates (+/- 55), so the blade lag s stays on one side
(23-133 deg) through the whole swing: cocked at the wind-up (s ~85, the blade over and behind the helmet, Maestro's
frame 3), whipped down to ~25 at the blow (ulnar snap, the blade nearly along the forearm). Keeping s on one side is
what keeps the forearm roll continuous (r6's blade-target keys flipped it). Hand = L1 (a) + L2 (a + e).
Usage: python3 swing_keys.py <out json>"""
import json
import sys

import numpy as np

L1, L2 = 0.423, 0.484
BITE = 0.414
# t, phi, a, e, s, clavicle (elevation, protraction), tangent scale; None rows = the carry pose
PLAN = [
    (0.00, None),
    (0.25, 25, 80, 15, 85, (12, -4), 0.0),
    (0.45, 46, -40, 8, 32, (4, 9), -1.6),
    (0.52, 12, -47, 10, 40, (2, 7), 0.6),
    (0.59, 20, -42, 15, 46, (0, 5), 0.6),
    (0.69, 45, -55, 40, 65, (0, 2), 1.0),
    (0.80, None),
]


def vec(phi, ang):
    p, g = np.radians(phi), np.radians(ang)
    d = np.array([np.cos(p), np.sin(p), 0.0])
    return np.cos(g) * d + np.sin(g) * np.array([0, 0, 1.0])


keys = []
for row in PLAN:
    if row[1] is None:
        keys.append([row[0], None, None, [0.0, 0.0], 0.0])
        continue
    t, phi, a, e, s, cl, sc = row
    hand = L1 * vec(phi, a) + L2 * vec(phi, a + e)
    blade = vec(phi, a + e + s)
    keys.append([t, np.round(hand, 4).tolist(), np.round(blade, 4).tolist(), list(map(float, cl)), sc])
    print(f't {t:.3f} hand {np.round(hand, 2)} blade {np.round(blade, 2)} forearm-blade {s}')
open(sys.argv[1], 'w').write(json.dumps(keys))
print(sys.argv[1])
