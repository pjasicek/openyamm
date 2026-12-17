"""Minimal GLB static mesh loader (node transforms applied, all primitives)."""
import numpy as np


def load(path):
    from pygltflib import GLTF2
    g = GLTF2().load(path); blob = g.binary_blob()

    def acc(i):
        a = g.accessors[i]; bv = g.bufferViews[a.bufferView]
        comp = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a.componentType]
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a.type]
        off = (bv.byteOffset or 0) + (a.byteOffset or 0)
        return np.frombuffer(blob, comp, count=a.count * n, offset=off).reshape(a.count, n)

    def local(nd):
        if nd.matrix: return np.array(nd.matrix, float).reshape(4, 4).T
        M = np.eye(4)
        if nd.scale: M = np.diag([*nd.scale, 1]) @ M
        if nd.rotation:
            x, y, z, w = nd.rotation
            R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            R4 = np.eye(4); R4[:3, :3] = R; M = R4 @ M
        if nd.translation:
            T = np.eye(4); T[:3, 3] = nd.translation; M = T @ M
        return M
    cos, tris = [], []; base = 0

    def walk(i, P):
        nonlocal base
        nd = g.nodes[i]; M = P @ local(nd)
        if nd.mesh is not None:
            for pr in g.meshes[nd.mesh].primitives:
                co = acc(pr.attributes.POSITION).astype(float); co = co @ M[:3, :3].T + M[:3, 3]
                t = acc(pr.indices).reshape(-1, 3).astype(int)
                cos.append(co); tris.append(t + base); base += len(co)
        for c in nd.children or []: walk(c, M)
    for r in g.scenes[g.scene or 0].nodes: walk(r, np.eye(4))
    return np.vstack(cos), np.vstack(tris)
