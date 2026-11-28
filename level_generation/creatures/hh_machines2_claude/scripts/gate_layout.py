"""texture_quality.py's measurements on a layout's visible faces (2048 texels). -- <layout> [...]; writes
work/<layout>/quality.json and prints PASS/FAIL against the K7b bars (atlas >= 65, spread <= 1.3, fragments <= 3,
stretch p90 <= 1.5)."""
import json
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'claude_shared'))
from texture_quality import islands, raster_union, weighted_percentile

for name in sys.argv[1:]:
    d = np.load(PROJECT / 'work' / name / 'layout.npz')
    prim = d['primary']
    tri_uv, tri_pos = d['uv'][prim].astype(np.float64), d['xyz'][prim].astype(np.float64)
    size = 2048
    extent = float(np.ptp(tri_pos.reshape(-1, 3), 0).max())
    e1, e2 = tri_pos[:, 1] - tri_pos[:, 0], tri_pos[:, 2] - tri_pos[:, 0]
    area3 = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
    px = tri_uv * size
    d1, d2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]
    area2 = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    ok = area3 > 1e-12
    density = np.sqrt(area2[ok] / area3[ok]) * extent
    w = area3[ok]
    x = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12)
    y = np.cross(np.cross(e1, e2), x)
    y /= np.maximum(np.linalg.norm(y, axis=1, keepdims=True), 1e-12)
    P = np.stack([np.stack([np.einsum('ij,ij->i', e, x), np.einsum('ij,ij->i', e, y)], 1) for e in (e1, e2)], 2)[ok]
    T = np.stack([d1, d2], 2)[ok]
    sv = np.linalg.svd(T @ np.linalg.pinv(P), compute_uv=False)
    stretch = sv[:, 0] / np.maximum(sv[:, 1], 1e-9)
    union = raster_union(tri_uv)
    isl = islands(tri_uv, tri_pos)
    _, inverse, counts = np.unique(isl, return_inverse=True, return_counts=True)
    fragment = counts[inverse] < 8
    p10, p90 = weighted_percentile(density, w, 10), weighted_percentile(density, w, 90)
    r = {'atlas_pct': round(100 * float(union.mean()), 1), 'spread': round(p90 / p10, 2),
         'islands': int(len(counts)), 'fragment_surface_pct': round(100 * float(area3[fragment].sum() / area3.sum()), 1),
         'stretch_p90': round(weighted_percentile(stretch, w, 90), 2), 'triangles': int(prim.sum())}
    r['pass'] = bool(r['atlas_pct'] >= 65 and r['spread'] <= 1.3 and r['fragment_surface_pct'] <= 3
                     and r['stretch_p90'] <= 1.5)
    (PROJECT / 'work' / name / 'quality.json').write_text(json.dumps(r, indent=1))
    print(name, 'PASS' if r['pass'] else 'FAIL', r)
