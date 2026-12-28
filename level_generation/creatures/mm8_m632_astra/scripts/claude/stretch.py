"""Texture stretch of LOD0 per piece, area weighted as in claude_shared/texture_quality.py: which pieces make the 90th percentile. stretch.py [glb]"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'paint'), str(Path(__file__).resolve().parents[1])]
import numpy as np, geo
from glblib import Glb
def pct(s, a, q): o = np.argsort(s); c = a[o].cumsum(); return s[o][np.searchsorted(c, q * c[-1])]
z = Glb(sys.argv[1] if len(sys.argv) > 1 else geo.P / 'ready/mm8_m632.glb')
for w, p in zip(('Body', 'Head'), z.d['meshes'][0]['primitives']):
    V, U, F = z.acc(p['attributes']['POSITION']).astype(float), z.acc(p['attributes']['TEXCOORD_0']).astype(float), z.acc(p['indices']).reshape(-1, 3).astype(int); pt = geo.load(w)['part']; a, b, c = V[F].transpose(1, 0, 2); e1, e2 = b - a, c - a; n = np.cross(e1, e2); A = np.linalg.norm(n, axis=1) / 2; x = np.linalg.norm(e1, axis=1); X = e1 / (x[:, None] + 1e-12); Y = np.cross(n / (2 * A[:, None] + 1e-15), X); P2 = np.stack([np.stack([x, 0 * x], -1), np.stack([(e2 * X).sum(1), (e2 * Y).sum(1)], -1)], 1); Q = np.stack([U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]], 1); ok = (A > 1e-10); s = np.ones(len(F)); sv = np.linalg.svd(np.linalg.solve(P2[ok], Q[ok]), compute_uv=False); s[ok] = sv[:, 0] / np.maximum(sv[:, 1], 1e-9)
    print(w, 'p90 all %.2f' % pct(s, A, .9)); r = sorted(((A[(pt == k) & (s > 1.5)].sum(), k) for k in np.unique(pt)), reverse=True); t = A[s > 1.5].sum(); print('  area over 1.5: %.1f %% of the surface;' % (100 * t / A.sum()), ', '.join(f'{k} {100 * q / t:.0f} % (own p90 {pct(s[pt == k], A[pt == k], .9):.2f})' for q, k in r[:12]))
