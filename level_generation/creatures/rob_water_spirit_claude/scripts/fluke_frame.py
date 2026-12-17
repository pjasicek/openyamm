"""The fluke's frame on a Water spirit runtime GLB (rest pose, LOD0): the pivot R (Tail_27's rest position, where the
fluke is fixed), the plate's normal n (least spread of its vertices), the tail direction d (in the plate, horizontal,
away from the body) and up u. Prints the plate in (a along d, b up) coordinates: bounds, the two lobe tips (the
farthest points from R on either side of the fan's middle direction), the tip-to-tip span and the root-to-tip length.
Usage: fluke_frame.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from fluke_parts import parts  # noqa: E402


def joint_rest(G, name):
    gd = G.doc
    names = [nd.get('name') for nd in gd['nodes']]
    joints = [names[j] for j in gd['skins'][0]['joints']]
    ibm = G.accessor(gd['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4)
    return np.linalg.inv(ibm[joints.index(name)].T)[:3, 3]


def fluke_vertices(G, mesh_index):
    """(primitive index, vertex ids) of the fluke plate in one mesh: the component fully on Tail_27."""
    found = [(pi, v) for mi, _, pi, v, jn, share in parts(G) if mi == mesh_index and jn == 'Tail_27' and share > 0.99
             and len(v) >= 12]
    if len(found) != 1:
        raise SystemExit(f'mesh {mesh_index}: {len(found)} fluke components')
    return found[0]


def frame(G):
    R = joint_rest(G, 'Tail_27')
    pi, v = fluke_vertices(G, 0)
    P = G.accessor(G.doc['meshes'][0]['primitives'][pi]['attributes']['POSITION'])[v].astype(float)
    c = P.mean(0)
    _, _, vt = np.linalg.svd(P - c)
    n = vt[2]
    up = np.array([0.0, 1.0, 0.0])
    d = np.cross(up, n)
    d /= np.linalg.norm(d)
    if np.dot(d, c - R) < 0:
        d = -d
    u = np.cross(n, d)
    if u[1] < 0:
        u, n = -u, -n
    return R, d, u, n, P


if __name__ == '__main__':
    G = Glb(sys.argv[1])
    R, d, u, n, P = frame(G)
    q = P - R
    a, b, c = q @ d, q @ u, q @ n
    print('R', R.round(3).tolist(), 'd', d.round(3).tolist(), 'u', u.round(3).tolist(), 'n', n.round(3).tolist(),
          'tilt of u from vertical (deg)', round(float(np.degrees(np.arccos(min(1.0, u[1])))), 1))
    print(f'plate a {a.min():+.3f}..{a.max():+.3f}  b {b.min():+.3f}..{b.max():+.3f}  thickness {c.max() - c.min():.3f}')
    r = np.hypot(a, b)
    ang = np.degrees(np.arctan2(b, a))
    far = r > 0.6 * r.max()
    mid = float(np.median(ang[far]))
    t1 = np.argmax(np.where(far & (ang > mid), r, -1))
    t2 = np.argmax(np.where(far & (ang <= mid), r, -1))
    span = float(np.hypot(a[t1] - a[t2], b[t1] - b[t2]))
    print(f'lobe tips ({a[t1]:+.3f}, {b[t1]:+.3f}) and ({a[t2]:+.3f}, {b[t2]:+.3f}); span {span:.3f}; '
          f'root to tips {r[t1]:.3f} / {r[t2]:.3f}; middle direction {mid:+.1f} deg above d')
    print('floor clearance at rest: lowest y', round(float(P[:, 1].min()), 3))
