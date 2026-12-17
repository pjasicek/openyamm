#!/usr/bin/env python3
"""Inner-boundary check of the Executioner head masters against the mesh's part-ID renders (head_parts_ex.py;
references_hd/head/input_renders/parts/<view>_parts.npy: 1 hair, 2 face skin, 3 horn, 4 ear, 5 fire/eyes, 6 other).
Per view: the master's colour class per pixel (hair dark, skin/ear red, horn ivory or its brown tips beyond the ears,
fire orange), then for hair, horn and red (face + ear): pixels of the part painted as another class ("wrong px"),
and the widest such band (twice the largest distance inside it). Fire and black (the new beard, brows) may lie on
face skin, never on hair or horn; the mouth, eyes and
teeth (part 6), the outer horns (7: their outline is the alpha) and a 2 px rim are not counted. Writes <out>/<view>_diff.png (part edges over the master; magenta
where the master's class differs from the part). Usage: head_parts_check.py [masters dir] [out dir]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
E = Path(__file__).resolve().parents[1]
H = Path(sys.argv[1]) if len(sys.argv) > 1 else E / 'references_hd' / 'head'
O = Path(sys.argv[2]) if len(sys.argv) > 2 else E / 'work' / 'headfix'; O.mkdir(parents=True, exist_ok=True)
PARTS = E / 'references_hd' / 'head' / 'input_renders' / 'parts'


def master_class(rgba):
    rgb = rgba[..., :3].astype(float) / 255
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(-1); mn = rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-6)
    c = np.zeros(r.shape, np.uint8)
    inside = rgba[..., 3] >= 128
    hair = (mx < 0.27) & (sat < 0.6)
    red = (r > 0.2) & (r > 1.6 * g) & (r > 1.6 * b) & ~hair
    horn = (mx > 0.3) & (sat < 0.5) & (r >= g) & (g >= 0.9 * b) & ~red
    fire = (r > 0.75) & (g > 0.3) & (b < 0.45) & (sat > 0.45)
    c[inside] = 6; c[inside & hair] = 1; c[inside & red] = 2; c[inside & horn] = 3; c[inside & fire] = 5
    return c


def edge(m):
    return m & ~ndimage.binary_erosion(m)


worst = 0.0
for v in ('01_front', '00_three_quarter', '03_left', '02_back', '04_right'):
    M = np.asarray(Image.open(H / f'{v}.png').convert('RGBA'))
    part = np.load(PARTS / f'{v}_parts.npy')
    mc = master_class(M)
    pr = np.where(part == 4, 2, part)                       # ear and face skin are both red paint
    out = []
    bad = np.zeros(part.shape, bool)
    for k, name in ((1, 'hair'), (3, 'horn'), (2, 'red')):
        P = pr == k
        ok = {1: mc == 1, 3: mc == 3, 2: (mc == 2) | (mc == 5) | (mc == 1)}[k]   # black on skin: beard, brows
        wrong = P & ~ok
        wrong &= ~ndimage.binary_dilation((part == 0) | (part == 6) | (part == 5), iterations=2)   # AA rim, mouth
        wrong = ndimage.binary_opening(wrong, iterations=2)
        bad |= wrong
        band = 2 * ndimage.distance_transform_edt(wrong).max() if wrong.any() else 0.0
        out.append(f'{name} wrong {int(wrong.sum()):5d} px band {band:4.1f}')
        worst = max(worst, band)
    print(f'{v:17s} ' + ' | '.join(out))
    vis = M[..., :3].astype(float) * 0.7 + 255 * 0.3 * (M[..., 3:] < 128)
    for k, col in ((1, (60, 255, 60)), (3, (255, 255, 0)), (2, (0, 200, 255))):
        vis[edge(pr == k)] = col
    vis[bad] = vis[bad] * 0.4 + np.array([255, 0, 255]) * 0.6
    Image.fromarray(vis.clip(0, 255).astype(np.uint8)).save(O / f'{v}_diff.png')
print('PARTSCHECK widest wrong band', round(worst, 1), 'px (a part painted as another class)')
