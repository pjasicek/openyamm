"""Debug probe for head_projection.py: facing evidence and, per view, why rendered pixels get no paint
(normal facing away, hidden in the master's depth buffer, or outside the master's alpha).
Usage: head_proj_probe.py <masters dir>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import head_projection as HP  # noqa: E402

D = Path(sys.argv[1])
pos, tri, nrm = HP.head()
print('head bbox', pos.min(0).round(3), pos.max(0).round(3))
# face normals vs stored vertex normals: inverted?
fn = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
vn = nrm[tri].mean(1)
print('face normal . vertex normal < 0 share', float(((fn * vn).sum(1) < 0).mean()))
c = pos.mean(0)
out = ((pos[tri].mean(1) - c) * fn).sum(1)
print('faces pointing inward (vs centroid) share', float((out < 0).mean()))
# frontmost low points: nose guard / face
low = pos[(pos[:, 1] > np.percentile(pos[:, 1], 30)) & (pos[:, 1] < np.percentile(pos[:, 1], 60))]
print('mid-height z range', low[:, 2].min().round(3), low[:, 2].max().round(3), 'x range', low[:, 0].min().round(3),
      low[:, 0].max().round(3))
for face in (1.0, -1.0):
    ms = HP.masters(D, pos, tri, face)
    print('face', face, {k: round(float(m.iou), 3) for k, m in ms.items()})
    for name, m in ms.items():
        d = m.d
        P = pos[tri].mean(1)
        vis_n = (vn @ d) > 0
        px, py = m.pixel(P)
        H, W = m.alpha.shape
        xi, yi = np.clip(px.astype(int), 0, W - 1), np.clip(py.astype(int), 0, H - 1)
        seen = (P @ d) >= m.zbuf[yi, xi] - 0.004
        inal = m.alpha[yi, xi] > 0.5
        print(f'  {name}: faces normal-facing {vis_n.mean():.2f}, of those seen {seen[vis_n].mean():.2f}, '
              f'in alpha {inal[vis_n & seen].mean():.2f}')
# overlays: silhouette (green) vs master alpha (red), both = yellow, per view and facing
from PIL import Image  # noqa: E402
tiles = []
for face in (1.0, -1.0):
    for name, m in HP.masters(D, pos, tri, face).items():
        sil = m.tri_id >= 0
        al = m.alpha > 0.5
        img = np.zeros(sil.shape + (3,), np.uint8)
        img[..., 0] = al * 200
        img[..., 1] = sil * 200
        g = (m.rgb * 255).astype(np.uint8)
        img = (0.6 * img + 0.4 * g).astype(np.uint8)
        tiles.append(Image.fromarray(img).resize((418, 418)))
sheet = Image.new('RGB', (4 * 418, 2 * 418))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % 4) * 418, (i // 4) * 418))
out = Path(__file__).resolve().parents[1] / 'review' / 'head' / 'proj_fit_overlay.png'
sheet.save(out)
print('WROTE', out)
