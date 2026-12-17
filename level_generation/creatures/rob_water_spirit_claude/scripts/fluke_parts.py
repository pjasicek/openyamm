"""Find the rigid flat parts (fluke, hip fins) in every mesh of a Water spirit runtime GLB: per primitive the connected
components (positions welded at 0.01 mm), and for each small component its dominant joint, its share of weight on
that joint and its rest bounds (glTF, m). Usage: fluke_parts.py <glb> [max verts per part]"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402


def components(P, T):
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.ravel()
    n = weld.max() + 1
    e = np.concatenate([weld[T[:, [0, 1]]], weld[T[:, [1, 2]]]])
    g = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n))
    k, lab = connected_components(g, directed=False)
    return k, lab[weld]


def parts(G, max_verts=4000):
    """Yield (mesh index, mesh name, primitive index, vertex ids, dominant joint name, share) per small component."""
    gd = G.doc
    names = [nd.get('name') for nd in gd['nodes']]
    joints = [names[j] for j in gd['skins'][0]['joints']]
    for mi, mesh in enumerate(gd['meshes']):
        for pi, p in enumerate(mesh['primitives']):
            a = p['attributes']
            if 'JOINTS_0' not in a:
                continue
            P = G.accessor(a['POSITION'])
            T = G.accessor(p['indices']).reshape(-1, 3)
            J = G.accessor(a['JOINTS_0']).astype(int)
            W = G.accessor(a['WEIGHTS_0']).astype(float)
            if W.max() > 1.5:
                W = W / 255.0 if W.max() <= 255 else W / 65535.0
            k, lab = components(P, T)
            for c in range(k):
                v = np.nonzero(lab == c)[0]
                if len(v) > max_verts or len(v) == len(P):
                    continue
                acc = {}
                for j, w in zip(J[v].ravel(), W[v].ravel()):
                    acc[j] = acc.get(j, 0.0) + w
                jd = max(acc, key=acc.get)
                yield mi, mesh.get('name'), pi, v, joints[jd], acc[jd] / sum(acc.values())


if __name__ == '__main__':
    G = Glb(sys.argv[1])
    mx = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
    for mi, mname, pi, v, jn, share in parts(G, mx):
        P = G.accessor(G.doc['meshes'][mi]['primitives'][pi]['attributes']['POSITION'])[v]
        print(f'mesh {mi} {mname} prim {pi}: part of {len(v)} verts on {jn} ({share:.3f}) '
              f'min {P.min(0).round(3).tolist()} max {P.max(0).round(3).tolist()}')
