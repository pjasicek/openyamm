"""uv_map.py: picture of both frozen layouts coloured by part, review/uv_map.png; prints the texels per centimetre of every part."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; names = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; out = []
for w, S in (('Body', 2048), ('Head', 1024)):
    q = np.load(P / f'work/geo_{w}.npz'); uv = q['uv'] * [1, -1] + [0, 1]; im = Image.new('RGB', (1400, 1400), (30, 32, 36)); d = ImageDraw.Draw(im); rng = np.random.default_rng(5); col = rng.integers(70, 240, (len(names), 3)); T = q['v'][q['f']]; A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; U = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2 * S * S
    for t, p, l in zip(uv, q['part'], q['lin']): d.polygon([tuple(x * 1400) for x in t], fill=tuple(int(x * (.45 if l else 1)) for x in col[p]), outline=(20, 20, 20))
    out.append(im); print(w, 'used', round(U.sum() / S / S, 3), {(names[p].split('.')[0] + (' in' if l else '')): round(float(np.sqrt(U[k].sum() / A[k].sum()) / 100), 1) for p in np.unique(q['part']) for l in (0, 1) if (k := (q['part'] == p) & (q['lin'] == l)).any()})
o = Image.new('RGB', (2800, 1400)); [o.paste(x, (i * 1400, 0)) for i, x in enumerate(out)]; o.save(P / 'review/uv_map.png')
