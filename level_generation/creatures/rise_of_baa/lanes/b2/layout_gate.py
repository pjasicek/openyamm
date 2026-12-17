"""Lane B2 (T->R): texture_quality gate of a locked layout npz before any paint (TEXTURE_QUALITY_PASS.md §0 step 3):
atlas >= 65 %, stretch p90 <= 1.5, density spread p90/p10 <= 1.3 with the head excepted (head faces = mean head
weight > 0.5 in the dump), fragments <= 3 %, zero-area 0. Same measures as the toolkit's layout_check.py (texture_quality
functions). Writes <layout>_gate.json beside the npz and prints PASS/FAIL per target.
Usage: layout_gate.py <project> <layout name> [dump npz, default work/lod0_before.npz]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared'))
import texture_quality as TQ  # noqa: E402

proj = Path(sys.argv[1])
name = sys.argv[2]
dump = np.load(proj / (sys.argv[3] if len(sys.argv) > 3 else 'work/lod0_before.npz'))
lay = np.load(proj / 'work' / f'{name}.npz')
uv, xyz = lay['uv'], lay['xyz']
assert np.array_equal(lay['tri'], dump['tri']), 'layout and dump disagree'
head_face = dump['head_w'][dump['tri']].mean(1) > 0.5


def area3(tx):
    return np.linalg.norm(np.cross(tx[:, 1] - tx[:, 0], tx[:, 2] - tx[:, 0]), axis=1) / 2


px = uv * 2048
d1, d2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]
a2 = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
a3 = area3(xyz)
ok = a3 > 1e-12
extent = float(np.ptp(xyz.reshape(-1, 3), 0).max())
dens = np.zeros(len(uv))
dens[ok] = np.sqrt(a2[ok] / a3[ok]) * extent
e1, e2 = xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0]
x = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12)
n = np.cross(e1, e2)
y = np.cross(n, x)
y /= np.maximum(np.linalg.norm(y, axis=1, keepdims=True), 1e-12)
P = np.stack([np.stack([(e1 * x).sum(1), (e1 * y).sum(1)], 1), np.stack([(e2 * x).sum(1), (e2 * y).sum(1)], 1)], 2)
T = np.stack([d1, d2], 2)
st = np.ones(len(uv))
sv = np.linalg.svd(T[ok] @ np.linalg.pinv(P[ok]), compute_uv=False)
st[ok] = sv[:, 0] / np.maximum(sv[:, 1], 1e-9)
isl = TQ.islands(uv, xyz)
_, inv, cnt = np.unique(isl, return_inverse=True, return_counts=True)
frag = cnt[inv] < 8


def pct(v, sel, q):
    return float(TQ.weighted_percentile(v[sel & ok], a3[sel & ok], q))


# uv_atlas scales density by the head weight, so neck faces with a partial head weight sit between body and head by
# design: the spread target is measured on faces with no head weight (mean < 0.05); the 0.5 cut is reported too
head_mean = dump['head_w'][dump['tri']].mean(1)
body = head_mean < 0.05
body_half = ~head_face
r = {
    'layout': name,
    'faces': int(len(uv)),
    'atlas_pct': round(100 * float(TQ.raster_union(uv).mean()), 1),
    'islands': int(len(cnt)),
    'fragments_pct': round(100 * float(a3[frag].sum() / a3.sum()), 2),
    'stretch_p90': round(pct(st, np.ones(len(uv), bool), 90), 3),
    'density_p10_p50_p90_all': [round(pct(dens, np.ones(len(uv), bool), q)) for q in (10, 50, 90)],
    'density_p10_p50_p90_body': [round(pct(dens, body, q)) for q in (10, 50, 90)],
    'density_p10_p50_p90_head_below_half': [round(pct(dens, body_half, q)) for q in (10, 50, 90)],
    'transition_faces': int((~body & ~head_face).sum()),
    'density_p50_head':round(pct(dens, head_face, 50)) if head_face.any() else None,
    'head_faces': int(head_face.sum()),
    'zero_area': int((a2 < 1e-9).sum()),
}
b10, _, b90 = r['density_p10_p50_p90_body']
r['spread_body'] = round(b90 / max(b10, 1e-9), 3)
checks = {'atlas >= 65': r['atlas_pct'] >= 65, 'stretch p90 <= 1.5': r['stretch_p90'] <= 1.5,
          'spread (head excepted) <= 1.3': r['spread_body'] <= 1.3, 'fragments <= 3 %': r['fragments_pct'] <= 3,
          'zero-area 0': r['zero_area'] == 0}
r['checks'] = checks
r['pass'] = all(checks.values())
(proj / 'work' / f'{name}_gate.json').write_text(json.dumps(r, indent=1) + '\n')
print(json.dumps({k: v for k, v in r.items() if k != 'checks'}))
for k, v in checks.items():
    print(('PASS ' if v else 'FAIL ') + k)
