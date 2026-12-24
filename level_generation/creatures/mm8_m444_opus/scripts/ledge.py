"""ledge(points) -> 0 to 1: how near a point lies to the ledge under the right armpit of the jumper (close_cuffs.py, compose.py)."""
import numpy as np
LINE = np.array([[-.118, 1.25], [-.122, 1.20], [-.130, 1.165], [-.140, 1.140], [-.162, 1.116]])
def ledge(p, near=.012, far=.034):
    x = p[..., [0, 2]]; d = np.full(x.shape[:-1], 9.)
    for a, b in zip(LINE, LINE[1:]): t = np.clip(((x - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(x - a - t[..., None] * (b - a), axis=-1))
    t = np.clip((far - d) / (far - near), 0, 1); return t * t * (3 - 2 * t) * (p[..., 1] > -.02)
