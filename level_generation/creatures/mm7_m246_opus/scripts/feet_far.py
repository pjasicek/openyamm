"""Feet of LOD3 (used by build_far.py). The shaft of the boot has long ragged borders (triangles hidden under the greave are gone); in the plain collapse they took the budget and the
toe ran up from the sole like an open mouth. boot(): one boot with a higher weight on the foot. sole(): a wall from the lower outline of that reduced boot (its own vertices, so no
gap can open) to the ground and a flat bottom."""
import numpy as np, pymeshlab; from scipy.spatial import ConvexHull, cKDTree
good = lambda F: F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
def boot(points, F, target, up, weight=12.0, rim=None, rim_weight=1.0):
    """rim: points of the upper edge of the shaft, weighted too, or the shaft ends slanting and the trousers show below its edge."""
    u, l = np.unique(good(F), return_inverse=True); z = points[u][:, up] - points[u][:, up].min(); q = 1 + (weight - 1) * np.clip((.16 - z) / .06, 0, 1)
    if rim is not None: q[cKDTree(rim).query(points[u])[0] < 1e-4] = rim_weight
    e, c = np.unique(np.sort(l.reshape(-1, 3)[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1), axis=0, return_counts=True); low = np.unique(e[c == 1]); q[low[z[low] < .05]] = 4 * weight      # the free lower edge pulled up at the toe and left a notch
    s = pymeshlab.MeshSet(); s.add_mesh(pymeshlab.Mesh(vertex_matrix=points[u], face_matrix=l.reshape(-1, 3).astype(np.int32), v_scalar_array=q))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target), qualitythr=.3, preserveboundary=False, optimalplacement=False, preservenormal=True, planarquadric=True, qualityweight=True); m = s.current_mesh(); d, n = cKDTree(points[u]).query(m.vertex_matrix()); assert d.max() < 1e-9; return u[n][m.face_matrix().astype(int)]
def sole(points, F, B, up, height=.02):
    """F: triangles of the real sole, B: of the reduced boot."""
    v = np.unique(F); h = [(up + 1) % 3, (up + 2) % 3]; X = points[v]; G = v[X[:, up] < X[:, up].min() + .004]; b = np.unique(B); b = b[points[b][:, up] < points[B][:, :, up].min() + height]; e = b[ConvexHull(points[b][:, h]).vertices]; P = points[e][:, h]      # counter-clockwise from above
    keep = [i for i in range(len(e)) if np.linalg.norm(P[i] - P[i - 1]) > .012]; P, a = P[keep], e[keep]; c = G[cKDTree(points[G][:, h]).query(P)[1]]; n = len(P); out = []
    for i in range(n): j = (i + 1) % n; out += [[a[i], c[i], c[j]], [a[i], c[j], a[j]]]
    return good(np.array(out + [[c[0], c[i + 1], c[i]] for i in range(1, n - 1)]))
