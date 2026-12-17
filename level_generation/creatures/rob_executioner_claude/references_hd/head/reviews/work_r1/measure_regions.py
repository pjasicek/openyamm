"""Inner layout check: horn, skin and hair regions of each master against its input render (reviewer 1).

Also reports the partial-alpha band width (anti-aliasing versus haze).
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews/work_r1'
VIEWS = ('01_front', '00_three_quarter', '03_left', '02_back', '04_right')


def classify(rgba: np.ndarray) -> dict:
    rgb = rgba[..., :3].astype(int)
    a = rgba[..., 3] >= 250
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = (r + g + b) / 3
    red = a & (r > g + 45) & (r > b + 35) & (r > 70)
    horn = a & (lum > 95) & (r - g < 45) & (r >= b)
    dark = a & (lum < 55) & ~red
    hot = a & (r > 200) & (g > 60) & (b < 120) & (r - b > 120)
    return {'red': red, 'horn': horn, 'dark': dark, 'hot': hot, 'opaque': a}


def iou(x: np.ndarray, y: np.ndarray) -> float:
    u = (x | y).sum()
    return float((x & y).sum() / u) if u else 1.0


def clean(mask: np.ndarray) -> np.ndarray:
    m = ndimage.binary_opening(mask, iterations=2)
    m = ndimage.binary_closing(m, iterations=3)
    return m


def boundary(mask: np.ndarray) -> np.ndarray:
    return mask & ~ndimage.binary_erosion(mask)


def offsets(ma: np.ndarray, mb: np.ndarray) -> tuple:
    ba, bb = boundary(ma), boundary(mb)
    if not ba.any() or not bb.any():
        return (float('nan'), float('nan'))
    d1 = ndimage.distance_transform_edt(~bb)[ba]
    d2 = ndimage.distance_transform_edt(~ba)[bb]
    return (float(np.percentile(np.concatenate([d1, d2]), 95)), float(max(d1.max(), d2.max())))


for view in VIEWS:
    m = np.asarray(Image.open(HEAD / f'{view}.png').convert('RGBA'))
    r = np.asarray(Image.open(HEAD / 'input_renders' / f'{view}.png').convert('RGBA'))
    cm, cr = classify(m), classify(r)
    print(f'== {view}')
    for key in ('horn', 'red', 'dark'):
        a, b = clean(cm[key]), clean(cr[key])
        p95, mx = offsets(a, b)
        print(f'  {key:5s}: master {int(a.sum()):6d} render {int(b.sum()):6d} IoU {iou(a, b):.3f} '
              f'boundary p95 {p95:.1f} max {mx:.1f}')
    print(f'  hot (fire) px master {int(cm["hot"].sum())} render {int(cr["hot"].sum())}')
    # Partial alpha band.
    al = m[..., 3]
    part = (al > 0) & (al < 255)
    d_out = ndimage.distance_transform_edt(al != 0)  # distance to nearest alpha-0 pixel
    d_in = ndimage.distance_transform_edt(al != 255)  # distance to nearest alpha-255 pixel
    wid = d_out[part] + d_in[part]
    print(f'  partial alpha px {int(part.sum())}: band width (d_out+d_in) median {np.median(wid):.2f} '
          f'p99 {np.percentile(wid, 99):.2f} max {wid.max():.2f}; deepest from alpha0 {d_out[part].max():.2f}')
    # Region map overlay: horn masks (yellow both, green master only, magenta render only); red skin outline.
    hm, hr = clean(cm['horn']), clean(cr['horn'])
    ov = np.zeros((1024, 1024, 3), np.uint8) + 255
    ov[cm['opaque'] | cr['opaque']] = (215, 215, 215)
    ov[hm & hr] = (230, 200, 80)
    ov[hm & ~hr] = (0, 170, 0)
    ov[~hm & hr] = (220, 0, 220)
    rm, rr = clean(cm['red']), clean(cr['red'])
    ov[boundary(rr)] = (0, 0, 255)
    ov[boundary(rm)] = (255, 0, 0)
    Image.fromarray(ov).save(OUT / f'regions_{view}.png')
