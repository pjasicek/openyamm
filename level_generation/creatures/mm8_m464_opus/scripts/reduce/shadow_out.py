"""shadow_out.py <glb> <pairs s:c ...>: how far each shadow level reaches out of the colour mesh drawn with it, over all clips: signed distance of the shadow's points and face centres to the nearest colour face, in mm of the model"""
import sys; from pathlib import Path; import numpy as np; sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G; from scipy.spatial import cKDTree
BA = np.array([(a, b, 8 - a - b) for a in range(9) for b in range(9 - a)]) / 8
g = G.Glb(sys.argv[1])
def at(m, M): P, F, J, W, _ = g.geo(m); return np.einsum('vk,vkab,vb->va', W, M[J][:, :, :3], np.c_[P, np.ones(len(P))]), F
for x in sys.argv[2:]:
    s, c = map(int, x.split(':')); out = []
    for a in g.d['animations']:
        for k in (.2, .6):
            M = g.pose(a['name'], g.end(a['name']) * k); X, F = at(g.lod(s, True), M); Y, H = at(g.lod(c), M); q = np.concatenate([X, X[F].mean(1)]); pts = np.einsum('ba,fax->fbx', BA, Y[H]); _, i = cKDTree(pts.reshape(-1, 3)).query(q); t = i // len(BA); p = pts.reshape(-1, 3)[i]; n = np.cross(Y[H[t, 1]] - Y[H[t, 0]], Y[H[t, 2]] - Y[H[t, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; out.append(((q - p) * n).sum(1))
    o = np.concatenate(out) * 1000; print(f'shadow {s} ({g.tris(s, True)}) on colour {c} ({g.tris(c)}): outside by p50 {np.percentile(o, 50):.1f} p95 {np.percentile(o, 95):.1f} p99 {np.percentile(o, 99):.1f} max {o.max():.1f} mm')
