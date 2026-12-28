"""bar.py: texture bar of the candidate beside mm6_dwa1, one measure for both: texels per metre of the near model (area weighted median), atlas in use, contrast of the base colour, strength of the normal map"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); from stop_b import *
def one(name, q):
    b = q.b
    for i, m in enumerate(b.mats):
        k = b.m == i; f = b.f[k]; v, uv = b.v[f], b.uv[f]; h, w = m['c'].shape[:2]; a3 = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) / 2; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; a2 = abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2 * w * h; g = a3 > 1e-9; r = np.sqrt(a2[g] / a3[g]); o = np.argsort(r); c = np.cumsum(a3[g][o]) / a3[g].sum(); p = [r[o][np.searchsorted(c, x)] for x in (.1, .5, .9)]
        n = m['n']; tilt = np.degrees(np.arccos(np.clip(n[..., 2] / np.maximum(np.linalg.norm(n, axis=-1), 1e-6), -1, 1))).mean() if n is not None else 0; rough = m['o'][..., 1] if m['o'] is not None else np.zeros(1); print(f'{name:9s} set {i}: {w}x{h} triangles {k.sum()}, px/m p10/p50/p90 {p[0]:.0f}/{p[1]:.0f}/{p[2]:.0f}, sum of the UV areas {a2.sum() / w / h:.3f}, normal map mean tilt {tilt:.1f} deg, roughness p5/p95 {np.percentile(rough, 5):.2f}/{np.percentile(rough, 95):.2f}, shine mask {m["spec"]:.0f}')
one('mm7_m214', cand())
for m in ('mm6_dwa1', 'mm7_m222', 'mm6_mfp'): one(m, acc(m))
