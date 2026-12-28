"""The skeleton warrior's measures. One native pixel is U metres (173 px standing = 1.652 m, the height of the installed model in Standing at scale 125.67).
Bind pose: upright, legs straight, arms hanging 35 degrees out; faces -Y, x > 0 is his left, z up. Every other script takes its numbers from here.
Trunk heights are given as h = pixels above the waist centre (side view (47, 90) of the sprite), after taking out the 10 degree lean of the stance."""
import numpy as np
U = .00955
HIP = 90.0; WAIST = HIP + 11.5            # px above the floor in the bind pose
def zt(h): return (WAIST + np.asarray(h, float)) * U
def px(x, f, h): return np.array([x * U, -f * U, (WAIST + h) * U])       # trunk point: x to his left, f forward, h above the waist, all px
J = {k: np.array(v, float) for k, v in {
    'pelvis': (0, .010, HIP * U + .020), 'spine': (0, .020, zt(2)), 'spine1': (0, .035, zt(14)), 'neck': (0, .012, zt(45)), 'head': (0, -.020, zt(58.1)),
    'clav': (.030, .010, zt(44)), 'shoulder': (15.8 * U, .020, zt(40.5)),
    'hip': (8.6 * U, .004, HIP * U), 'knee': (9.8 * U, -.012, HIP * U - 42.5 * U), 'ankle': (10.4 * U, .016, 8.2 * U), 'toe': (10.9 * U, -.120, .022)}.items()}
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
_d = unit((np.sin(np.radians(35)), .10, -np.cos(np.radians(35)))); J['elbow'] = J['shoulder'] + _d * 32.0 * U
_e = unit((np.sin(np.radians(24)), -.22, -np.cos(np.radians(24)))); J['wrist'] = J['elbow'] + _e * 26.0 * U; J['palm'] = J['wrist'] + _e * 8.0 * U; FORE = _e
SKULL = np.array([0, -.036, zt(61.2)])     # between the ear holes
