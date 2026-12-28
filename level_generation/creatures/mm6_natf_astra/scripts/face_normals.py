"""The game face carries the surface direction of the sculpted face: its few large triangles alone shade the lips and lids as hard planes.
face_normals(v, N): rest-space points of the exported skin (rig space, before scaling) and their own normals -> blended normals."""
from geo import *
from anatomy import lengthen, limb_fit, unlid
def face_normals(v, N, low=1.440, full=1.460):
    s, f, _ = Mesh.load(P / 'work/head.npz').p['Skin']; f = tri(np.asarray(f)); s = lengthen(limb_fit(s)); k = (s[:, 2] > low - .05); g = f[k[f].all(1)]
    n = vnorm(s, f); e = edges(g); n = un(smooth(n, e, 4, .5)); T = Tree(s, g); d, i, q, w, _ = T.near(unlid(v)); m = un((n[g[i]] * w[..., None]).sum(1))
    c = (m * N).sum(1); a = ss(low, full, v[:, 2]) * ss(.35, .70, c) * ss(.006, .003, d); return un(N * (1 - a[:, None]) + m * a[:, None])
