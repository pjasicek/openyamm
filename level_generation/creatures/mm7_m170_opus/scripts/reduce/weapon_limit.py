"""weapon_limit.py <weapon.glb> <steps.npz>: per piece and step the largest distance to LOD0's surface (mm), the 99th percentile of the turned shading (degrees) and of the moved texture (texels of 1024), from 20,000 points of LOD0: how far LOD0 itself could go down."""
import sys, numpy as np; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[2] / 'lod_repair_claude/scripts'), str(H.parents[4] / 'tools')]
from transfer_textures import closest_on_triangles; from scipy.spatial import cKDTree
z = np.load(sys.argv[2]); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12); L = {}; g = np.random.default_rng(0)
for k in z.files: i, n, c = k.split('|'); L.setdefault(int(i), {}).setdefault(int(n), {})[c] = z[k]
for i in sorted(L):
    A = L[i][max(L[i])]; P = A['p']; a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); t = g.choice(len(P), 6000, p=a / a.sum()); r = np.sqrt(g.random(6000)); s = g.random(6000); w = np.c_[1 - r, r * (1 - s), r * s][:, :, None]; x, n, u = ((w * A[c][t]).sum(1) for c in 'pnu'); n = unit(n); f = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))[t]; out = []
    for m in sorted(L[i], reverse=True)[:8]:
        B = L[i][m]; Q = B['p']; fq = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])); d = np.full(6000, 9.); j = np.zeros(6000, int); b = np.zeros((6000, 3))
        for c in range(0, len(Q), 40): D, W = closest_on_triangles(x, *(np.repeat(Q[None, c:c + 40, e], 6000, 0) for e in range(3))); D = D + .02 * ((f @ fq[c:c + 40].T) < .2); h = D.argmin(1); q = D[np.arange(6000), h]; o = q < d; d[o] = q[o]; j[o] = h[o] + c; b[o] = W[np.arange(6000), h][o]
        nn = unit((b[:, :, None] * B['n'][j]).sum(1)); uu = (b[:, :, None] * B['u'][j]).sum(1); out.append(f'{m}: {1000 * d.max():.2f} mm {np.percentile(np.degrees(np.arccos(np.clip((nn * n).sum(1), -1, 1))), 99):.0f} deg {np.percentile(np.linalg.norm(uu - u, axis=1), 99) * 1024:.1f} tx')
    print('piece', i, ' | '.join(out))
