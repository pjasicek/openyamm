"""Unlit texture check of a tier's head (and the body round the neck) in the bind pose at 0, 45, ..., 315 degrees: the
four diagonals between the head views, where seams between the master views show as stepped or doubled lines, and
the neck seam where the head paint meets the body paint. Back faces culled, as the engine does.
Head: work/head_before.npz + work/uv_head1.npz + textures/rob_head_<t>_final_basecolor.png (or a given image);
body: work/lod0_before.npz + work/uv_rob1.npz + textures/rob_<t>_final_basecolor.png.
Usage: head_tex_render.py <tier> <out png> [head basecolor png]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import head_projection as HP  # noqa: E402
import texlib  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
t, OUT = sys.argv[1], sys.argv[2]
head_img = sys.argv[3] if len(sys.argv) > 3 else HERE / 'textures' / f'rob_head_{t}_final_basecolor.png'
parts = []
for before, layout, img in ((HERE / 'work' / 'lod0_before.npz', HERE / 'work' / 'uv_rob1.npz',
                             HERE / 'textures' / f'rob_{t}_final_basecolor.png'),
                            (HERE / 'work' / 'head_before.npz', HERE / 'work' / 'uv_head1.npz', head_img)):
    b, lay = np.load(before), np.load(layout)
    parts.append((b['pos'], b['tri'], lay['uv'], np.asarray(Image.open(img).convert('RGB'), np.float64) / 255))
# one triangle soup: positions per corner
P = np.concatenate([p[tr].reshape(-1, 3) for p, tr, _, _ in parts])
UV = np.concatenate([u.reshape(-1, 2) for _, _, u, _ in parts])
TRI = np.arange(len(P)).reshape(-1, 3)
owner = np.concatenate([np.full(len(tr), k) for k, (_, tr, _, _) in enumerate(parts)])
head_pos = parts[1][0]
lo, hi = head_pos.min(0), head_pos.max(0)
lo[1] -= 0.10                                            # show the neck and the collar below the head set
keep_region = (P[TRI].mean(1)[:, 1] > lo[1] - 0.02)
size = 560
tiles = []
for theta in range(0, 360, 45):
    d, r = HP.direction(theta, HP.FACE)
    h, y = P @ r, P[:, 1]
    hh = head_pos @ r
    s = size * 0.88 / max(hi[1] - lo[1], hh.max() - hh.min())
    px = size / 2 + s * (h - (hh.min() + hh.max()) / 2)
    py = size / 2 - s * (y - (hi[1] + lo[1]) / 2)
    keep = HP.front_faces(P, TRI, d) & keep_region
    tri_id, bary, _ = HP.raster(px, py, P @ d, TRI, size, size, keep)
    cov = tri_id >= 0
    img = np.full((size, size, 3), 0.35)
    for k, (_, _, _, tex) in enumerate(parts):
        sel = cov & (owner[np.maximum(tri_id, 0)] == k)
        uv = (UV[TRI[tri_id[sel]]] * bary[sel][:, :, None]).sum(1)
        img[sel] = texlib.bilinear(tex, uv)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    ImageDraw.Draw(im).text((6, 6), f'tier {t}  {theta} deg (unlit, bind pose)', fill=(255, 255, 0))
    tiles.append(im)
sheet = Image.new('RGB', (4 * size, 2 * size))
for i, tile in enumerate(tiles):
    sheet.paste(tile, ((i % 4) * size, (i // 4) * size))
sheet.save(OUT)
print('WROTE', OUT)
