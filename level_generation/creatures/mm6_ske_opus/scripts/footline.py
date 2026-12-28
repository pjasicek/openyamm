"""The foot as a solid thing: attitude from its heading and pitch, never from the line ankle to ball (which passes the vertical while he runs and then flips the side axis). The toes bend about the line of their five joints, which lies
25 degrees oblique to the foot; the heel rises partly about the same line, so that the toes stay flat on the floor and seated on their metatarsals. All in the bind frame, right side mirrored."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro
from proxy import IX, POS
C = np.array([.2101, -.1013, -.0294]); AX = np.array([.761, .648, 0]) / np.hypot(.761, .648); SD = np.array([.96296, .26963, 0]); ANG = float(np.arctan2(AX[1], AX[0]) - np.arctan2(SD[1], SD[0])); _g = {'L': np.array([1, 1, 1.]), 'R': np.array([-1, 1, 1.])}
def centre(s): return C * _g[s]                              # middle of the toe joints
def arm(s): return centre(s) - POS[IX[dict(L='Left', R='Right')[s] + 'Foot']]
def axis(s, k):
    """side axis of the foot (k = 0) to line of the toe joints (k = 1), pointing to his left; + turns the heel up"""
    a = np.arctan2(SD[1], SD[0]) + ANG * np.asarray(k, float); g = 1 if s == 'L' else -1; return np.stack([np.cos(a), g * np.sin(a), 0 * a], -1)
def yaw(s, out):
    """turn about the vertical that brings the foot from its bind heading (15.6 degrees out) to so many degrees out"""
    g = 1 if s == 'L' else -1; return Ro.from_euler('z', g * (out - np.degrees(np.arctan2(SD[1], SD[0]))), degrees=True).as_matrix()
def foot(s, Y, up, k):
    """Y: heading matrix, up: heel up in degrees per frame (below 0: toes up), k: share of the oblique axis -> (n,3,3)"""
    up = np.asarray(up, float); return Y @ Ro.from_rotvec(axis(s, np.broadcast_to(k, up.shape)) * np.radians(up)[:, None]).as_matrix()
def toes(s, Rf, bend): return Rf @ Ro.from_rotvec(axis(s, np.ones(len(Rf))) * -np.radians(np.asarray(bend, float))[:, None]).as_matrix()
def toepos(s, ank, Rf, Rt):
    """place of the toe bone's joint when the toes turn about the line through C"""
    j = POS[IX[dict(L='Left', R='Right')[s] + 'ToeBase']] - centre(s); return ank + np.einsum('fab,b->fa', Rf, arm(s)) + np.einsum('fab,b->fa', Rt, j)
