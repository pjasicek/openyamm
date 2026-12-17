"""Draw the render's horn and skin region edges over each master (reviewer 1).

Cyan line: horn edge in the input render. Yellow line: skin (red) edge in the input render.
Saves full overlays and prints per-horn width statistics along the horn.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews/work_r1'
VIEWS = ('01_front', '00_three_quarter', '03_left', '02_back', '04_right')


def masks(rgba: np.ndarray) -> tuple:
    rgb = rgba[..., :3].astype(int)
    a = rgba[..., 3] >= 250
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = (r + g + b) / 3
    hot = (r > 200) & (r - b > 120) & (g > 60)
    horn = a & (lum > 70) & (r - g < 40) & ~hot
    red = a & (r > g + 40) & (r > b + 30) & ~hot
    horn = ndimage.binary_closing(ndimage.binary_opening(horn, iterations=2), iterations=4)
    red = ndimage.binary_closing(ndimage.binary_opening(red, iterations=2), iterations=4)
    # Keep only big components.
    out = []
    for m in (horn, red):
        lab, n = ndimage.label(m)
        if n:
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 400])
            m = keep
        out.append(ndimage.binary_fill_holes(m))
    return out[0], out[1]


def edge(m: np.ndarray) -> np.ndarray:
    return m & ~ndimage.binary_erosion(m, iterations=2)


for view in VIEWS:
    mi = np.asarray(Image.open(HEAD / f'{view}.png').convert('RGBA'))
    ri = np.asarray(Image.open(HEAD / 'input_renders' / f'{view}.png').convert('RGBA'))
    hm, rm = masks(mi)
    hr, rr = masks(ri)
    canvas = np.zeros((1024, 1024, 3), np.uint8) + 110
    a = mi[..., 3:4].astype(float) / 255
    canvas = (mi[..., :3] * a + canvas * (1 - a)).astype(np.uint8)
    canvas[edge(hr)] = (0, 255, 255)
    canvas[edge(rr)] = (255, 255, 0)
    Image.fromarray(canvas).save(OUT / f'edges_on_master_{view}.png')
    canvas2 = np.zeros((1024, 1024, 3), np.uint8) + 110
    a2 = ri[..., 3:4].astype(float) / 255
    canvas2 = (ri[..., :3] * a2 + canvas2 * (1 - a2)).astype(np.uint8)
    canvas2[edge(hm)] = (0, 255, 255)
    canvas2[edge(rm)] = (255, 255, 0)
    Image.fromarray(canvas2).save(OUT / f'master_edges_on_render_{view}.png')
    inter = (hm & hr).sum()
    union = (hm | hr).sum()
    d_r = ndimage.distance_transform_edt(~edge(hr))
    d_m = ndimage.distance_transform_edt(~edge(hm))
    dm = d_r[edge(hm)]
    dr = d_m[edge(hr)]
    print(f'{view}: horn IoU {inter / union:.3f}; master horn {int(hm.sum())} render horn {int(hr.sum())}; '
          f'edge offset p50 {np.median(np.concatenate([dm, dr])):.1f} p90 {np.percentile(np.concatenate([dm, dr]), 90):.1f} '
          f'p99 {np.percentile(np.concatenate([dm, dr]), 99):.1f}')
    inter = (rm & rr).sum()
    union = (rm | rr).sum()
    print(f'   skin IoU {inter / union:.3f}; master skin {int(rm.sum())} render skin {int(rr.sum())}')
