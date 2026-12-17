"""Separate the Magog's horn roots from the scalp in the head region mask."""
import numpy as np
from scipy import ndimage


def fix_roots(mask, colour, covered, faces, xyz, uv):
    # Intersect the horns at the scalp per texel, not per face. The root
    # curves inward at the top. Exclude the eyes, mouth and tail atlas.
    ids = faces[covered]
    centres = xyz.mean(1)[ids]
    root = np.zeros(covered.shape, bool)
    root[covered] = (abs(centres[:, 0]) > .078) & (centres[:, 2] > .63)
    hi = colour.max(2)
    sat = (hi - colour.min(2)) / np.maximum(hi, .001)
    y, x = np.where(root)
    f = faces[root]
    points = np.column_stack((x + .5, len(mask) - y - .5)) / len(mask)
    a, b, c = uv[f].transpose(1, 0, 2)
    def cross(a, b):
        return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    det = cross(b - a, c - a)
    assert np.min(abs(det)) > 1e-12
    u = cross(points - a, c - a) / det
    v = cross(b - a, points - a) / det
    w = np.clip(np.column_stack((1 - u - v, u, v)), 0, 1)
    pos = np.einsum('ij,ijk->ik', w / w.sum(1, keepdims=True), xyz[f])
    d = abs(pos[:, 0]) + .26 * (pos[:, 2] - .70)
    bone = np.zeros_like(hi)
    bone[root] = np.clip((d - .111) / .004, 0, 1) * np.clip((pos[:, 2] - .676) / .005, 0, 1)
    # A pale source patch on skin shines through even a 100% skin mask.
    # Extend the adjacent scalp colour across the patch in model space.
    from scipy.spatial import cKDTree
    good = (sat[root] > .8) & (bone[root] < .05)
    bad = (sat[root] < .7) & (bone[root] < .5)
    _, near = cKDTree(pos[good]).query(pos[bad], k=8)
    colour[y[bad], x[bad]] = colour[y[good], x[good]][near].mean(1)
    assert (bone[root] > .95).sum() > 90000 and (bone[root] < .05).sum() > 15000
    mask[root, 1] = bone[root]
    mask[root, 2] = 1 - bone[root]
    # Extend both weights into the gutter together, so mipmaps do not draw a line.
    dist, (iy, ix) = ndimage.distance_transform_edt(~covered, return_indices=True)
    margin = (dist > 0) & (dist < 8) & root[iy, ix]
    mask[margin] = mask[iy[margin], ix[margin]]
    colour[margin] = colour[iy[margin], ix[margin]]
    assert np.allclose(mask[root, 1] + mask[root, 2], 1)
