"""short.py: the arms of the Codex rig were 5 % of the body height too long (lead, STOP A2). One map of the bind height y -> y for everything on the arm: upper arm 28 mm, elbow to cuff 20 mm, cuff 5 mm, back of the hand 18 mm.
Shoulder, limb thickness, fingers and grip round the haft stay as they are; the map only moves them up."""
import numpy as np
from scipy.interpolate import PchipInterpolator
YS = np.array([200., 476, 484, 526, 534, 650, 716, 925, 1200]); UP = np.array([71., 71, 70, 54, 53, 48, 28, 0, 0])
_f = PchipInterpolator(YS, UP); PARTS = ('sleeve', 'brace', 'rivets', 'palm')
def lift(y): return np.asarray(y, float) + _f(np.clip(y, YS[0], YS[-1]))
def arm_bone(k): return k == 'Sword' or (k[:2] == 'B_' and any(q in k for q in ('Forearm', 'Sleeve', 'Hand', 'Finger')))
