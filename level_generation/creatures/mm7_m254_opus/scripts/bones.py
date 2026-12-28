"""The bind pose: every joint in metres (z up, he looks towards -y, +x is his left) and the local frame of each limb (axis down the limb, front, outside). The figure is 1.70 m to the crown rim, as the installed one.
Numbers come from the raw stand bitmaps (195 px = 1.70 m, 1 px = 8.72 mm; scripts/sprite_grid.py)."""
import math
import numpy as np
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def dv(out, fwd, k=1): r = np.radians; return un([k * math.tan(r(out)), -math.tan(r(fwd)), -1.])
UA, FA, TH, SH = .272, .248, .372, .372                    # upper arm, forearm, thigh, shin
J = dict(pelvis=[0, .004, .905], spine=[0, .012, .975], spine1=[0, .010, 1.075], spine2=[0, .012, 1.185], neck=[0, .010, 1.372], head=[0, -.018, 1.455])
J = {k: np.array(v, float) for k, v in J.items()}
S = {}
S['clav'] = np.array([.045, -.010, 1.335]); S['shoulder'] = np.array([.236, .006, 1.322]); S['elbow'] = S['shoulder'] + UA * dv(24, 2); S['wrist'] = S['elbow'] + FA * dv(17, 42); S['palm'] = S['wrist'] + .11 * dv(8, 46)
S['hip'] = np.array([.094, .000, .848]); S['knee'] = S['hip'] + TH * dv(8, 9); S['ankle'] = S['knee'] + SH * dv(7.5, -9)
FOOTYAW = 24.                                              # toes outwards, degrees
S['toe'] = S['ankle'] + [.185 * math.sin(math.radians(FOOTYAW)), -.185 * math.cos(math.radians(FOOTYAW)), 0]; S['toe'][2] = .026
def frame(a, b, front):
    """origin a, columns: axis towards b, front, outside (for the left side: front x axis turned so that + is his left)"""
    x = un(np.asarray(b) - a); f = np.asarray(front, float); f = un(f - x * (f @ x)); o = np.cross(x, f); o = o if o[0] >= 0 else -o; return np.c_[x, f, o]
hin = np.cross(S['elbow'] - S['shoulder'], S['wrist'] - S['elbow']); hin = un(hin); fr_u = np.cross(hin, un(S['elbow'] - S['shoulder'])); FR = {}
FR['upper'] = (S['shoulder'], frame(S['shoulder'], S['elbow'], fr_u)); fr_f = np.cross(hin, un(S['wrist'] - S['elbow'])); FR['fore'] = (S['elbow'], frame(S['elbow'], S['wrist'], fr_f)); HINGE_E = FR['upper'][1][:, 2]
FR['thigh'] = (S['hip'], frame(S['hip'], S['knee'], (.10, -1, 0))); FR['shin'] = (S['knee'], frame(S['knee'], S['ankle'], (.10, -1, 0)))
if __name__ == '__main__':
    for k, v in S.items(): print(k, v.round(3), 'at %.1f %%' % (v[2] / 1.7 * 100))
    print('hinge elbow', HINGE_E.round(2), 'bend', math.degrees(math.acos(FR['upper'][1][:, 0] @ FR['fore'][1][:, 0])))
