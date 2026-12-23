"""The skin hidden under the skirt is slimmer in front of the hip joint, so that a raised thigh has room under the belt. Used by rig.py (game skin) and bake.py (detailed skin)."""
import numpy as np
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def slim(v):
    v = np.array(v, float); k = ss(.745, .835, v[:, 2]) * ss(1.05, 1.0, v[:, 2]) * ss(.10, .0, v[:, 1]) * (np.abs(v[:, 0]) < .2); v[:, 1] += .038 * k; o = ss(.10, .15, np.abs(v[:, 0])) * ss(.77, .85, v[:, 2]) * ss(1.05, 1.0, v[:, 2]) * (np.abs(v[:, 0]) < .2); v[:, 0] -= np.sign(v[:, 0]) * .012 * o; return v
