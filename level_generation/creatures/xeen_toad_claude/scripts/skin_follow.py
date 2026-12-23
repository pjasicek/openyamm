"""Weights for a loose piece that sits in the skin (OY-1315): its vertices take the distance-weighted mean of the nearest
skin vertices' weights, so the piece moves with the skin around it. The toad's eyeballs were rigid on Head while their
sockets follow Head by a third only: when the head looked at the party the balls left the sockets, a second pair of eyes.
numpy only: used inside Blender (rig_toad.py, repair_toad.py) and on a GLB (patch_eye_weights.py)."""
import numpy as np

EYEBALL = dict(neighbours=12, soften=0.010)   # smooth over the lids: the ball stays round
RIDGE = dict(neighbours=6, soften=0.004)      # the loose ridge strip lies on the skin


def follow(points, skin_points, skin_weights, neighbours, soften):
    """Weights (n, columns), rows summing to 1, for `points` (n, 3; metres) from the skin's vertices."""
    points = np.asarray(points, float); skin_points = np.asarray(skin_points, float)
    out = np.zeros((len(points), skin_weights.shape[1]))
    for i, p in enumerate(points):
        d = np.linalg.norm(skin_points - p, axis=1)
        near = np.argpartition(d, neighbours)[:neighbours]
        w = 1.0 / (d[near] + soften) ** 2
        out[i] = (w[:, None] * skin_weights[near]).sum(0) / w.sum()
    # glTF keeps four influences
    order = np.argsort(out, axis=1)[:, :-4]
    np.put_along_axis(out, order, 0.0, axis=1)
    return out / out.sum(1, keepdims=True)
