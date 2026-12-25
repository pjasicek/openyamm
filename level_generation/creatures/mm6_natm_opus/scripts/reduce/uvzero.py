"""uvzero.py: triangles of the levels whose UVs have next to no area though the triangle has: their tangent frame breaks and they are drawn black"""
import sys, numpy as np; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from glblib import Glb
P = Path(__file__).resolve().parents[2]; a = Glb(Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm6_bar1_opus.glb')
for m in a.d['meshes']:
    for p in m['primitives']:
        if 'TEXCOORD_0' not in p['attributes']: continue
        V, U, N = (a.acc(p['attributes'][k]).astype(float) for k in ('POSITION', 'TEXCOORD_0', 'NORMAL')); F = a.acc(p['indices']).reshape(-1, 3).astype(int); T, t = V[F], U[F]; A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2 * 1e6; e, g = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; D = e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]; B = np.abs(D) / 2; r = np.sqrt(B / np.maximum(A, 1e-9)); md = np.median(r); k = np.flatnonzero((r < md * .08) & (A > 4)); fl = int((np.linalg.norm(N[F], axis=2).min(1) < .5).sum())
        print(m['name'], a.d['materials'][p['material']]['name'], len(F), 'flat in UV:', len(k), 'areas mm2', A[k].round().astype(int).tolist()[:12], 'mean place', T[k].mean(1).round(2).tolist()[:6], 'zero normals', fl, 'mirrored', int((D > 0).sum()), int((D < 0).sum()))
