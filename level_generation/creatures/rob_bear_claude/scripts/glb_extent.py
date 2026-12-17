#!/usr/bin/env python3
"""Rest extent of a GLB's meshes (LOD0 only: the first mesh node per name stem), in metres and in game units.

    glb_extent.py <glb> <binding scale> [<glb> <scale> ...]

Uses accessor min/max of POSITION with each mesh node's world matrix (skinned meshes: bind space, which these
creature exports keep at identity).
"""
import sys

import numpy as np
from pygltflib import GLTF2


def local(node):
    if node.matrix:
        return np.array(node.matrix, dtype=float).reshape(4, 4).T
    t = np.eye(4)
    if node.translation:
        t[:3, 3] = node.translation
    r = np.eye(4)
    if node.rotation:
        x, y, z, w = node.rotation
        r[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    s = np.eye(4)
    if node.scale:
        s[0, 0], s[1, 1], s[2, 2] = node.scale
    return t @ r @ s


def extent(path):
    g = GLTF2().load(path)
    parent = {}
    for i, n in enumerate(g.nodes):
        for c in n.children or []:
            parent[c] = i

    def world(i):
        m = local(g.nodes[i])
        while i in parent:
            i = parent[i]
            m = local(g.nodes[i]) @ m
        return m

    lo = np.full(3, np.inf)
    hi = np.full(3, -np.inf)
    used = []
    for i, n in enumerate(g.nodes):
        if n.mesh is None:
            continue
        name = (n.name or "").lower()
        if "lod" in name and "lod0" not in name:
            continue
        if "shadow" in name:
            continue
        used.append(n.name)
        w = world(i) if n.skin is None else np.eye(4)
        for prim in g.meshes[n.mesh].primitives:
            acc = g.accessors[prim.attributes.POSITION]
            mn, mx = np.array(acc.min), np.array(acc.max)
            corners = np.array([[a, b, c, 1] for a in (mn[0], mx[0]) for b in (mn[1], mx[1]) for c in (mn[2], mx[2])])
            p = (w @ corners.T).T[:, :3]
            lo = np.minimum(lo, p.min(0))
            hi = np.maximum(hi, p.max(0))
    return lo, hi, used


def main():
    args = sys.argv[1:]
    for path, scale in zip(args[0::2], args[1::2]):
        lo, hi, used = extent(path)
        size = hi - lo
        s = float(scale)
        print(f"{path}\n  nodes {used}\n  glTF size x {size[0]:.3f} y(up) {size[1]:.3f} z {size[2]:.3f} m"
              f"\n  at scale {s}: width {size[0] * s:.0f} height {size[1] * s:.0f} length {size[2] * s:.0f} units")


if __name__ == "__main__":
    main()
