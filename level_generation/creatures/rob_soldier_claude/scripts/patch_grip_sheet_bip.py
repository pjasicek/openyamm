#!/usr/bin/env python3
"""One-off: point grip_sheet_bip.py's raster at the augmented triangle list (body + drawn prop sub-triangles)."""
from pathlib import Path

f = Path(__file__).with_name('grip_sheet_bip.py')
s = f.read_text()
reps = [
    ("    sel = np.all(np.abs(X[TRI][:, :, :2]).max(1) < span * 0.75, axis=1) & \\\n"
     "        (np.linalg.norm(P[TRI].mean(1) - centre, axis=1) < span)",
     "    sel = np.all(np.abs(X[TRI_R][:, :, :2]).max(1) < span * 0.75, axis=1) & \\\n"
     "        (np.linalg.norm(P[TRI_R].mean(1) - centre, axis=1) < span)"),
    ("        sel &= (DOM[TRI[:, 0]] == hand_j) | is_finger[TRI[:, 0]] | (DOM[TRI[:, 0]] == prop_j)\n    T = TRI[sel]",
     "        sel &= (DOM_R[TRI_R[:, 0]] == hand_j) | IS_FINGER_R[TRI_R[:, 0]] | (DOM_R[TRI_R[:, 0]] == prop_j)\n"
     "    T = TRI_R[sel]"),
    ("        d0 = DOM[t[0]]\n", "        d0 = DOM_R[t[0]]\n"),
    ("        elif is_finger[t[0]]:\n", "        elif IS_FINGER_R[t[0]]:\n"),
    ("        tiles = [raster(P, FIST, v, (u, p, e), bad) for v in VIEWS]",
     "        PA = aug(P)\n        tiles = [raster(PA, FIST, v, (u, p, e), bad) for v in VIEWS]"),
]
for old, new in reps:
    assert s.count(old) == 1, old
    s = s.replace(old, new)
f.write_text(s)
print('patched')
