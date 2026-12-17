#!/usr/bin/env python3
"""Targeted fix of 02_back (orchestrator, round 2): remove the extra outer pair of legs beside the near hind legs.

The new outer edge of each hind leg follows the seam between the hind leg and the extra leg (the darkest column near
a hand-read guide line, refined per row and smoothed), joined above by a curve into the untouched flank silhouette.
Everything outside the edge loses its alpha; the edge itself gets a soft, slightly jittered fur fringe. Colour is not
repainted: the pixels inside the new edge are the hind leg's own fur.

    fix_02_outer_legs.py <in 02_back.png> <out.png> [<before_after.png>]
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d, uniform_filter

# Guide lines (x at y), read from gridded zooms of the height-matched 02 (work/g02_*.png). 'side' is where the cut
# removes: -1 = everything left of the edge (bear's left leg on image left), +1 = everything right of it.
GUIDES = {
    -1: [(470, 468), (520, 474), (560, 488), (590, 502), (620, 511), (680, 516), (730, 520), (780, 523), (840, 524),
         (896, 522)],
    +1: [(470, 1068), (520, 1062), (560, 1050), (590, 1038), (620, 1030), (680, 1022), (730, 1015), (780, 1013),
         (840, 1012), (896, 1014)],
}
Y_TOP = 470          # rows above keep the original silhouette
Y_END = 852          # rows from here down are the near hind leg's own heel edge: no cut
Y_SEAM = 10000       # seam snapping off (it kept the seam shadow); the guide is read 3-5 px inside the seam
SNAP = 6             # search half-width around the guide (px)
FRINGE = 2.0         # alpha ramp width (px)


def guide_x(points, ys):
    py = np.array([p[0] for p in points], float)
    px = np.array([p[1] for p in points], float)
    return np.interp(ys, py, px)


def edge_for(side, lum, alpha, h):
    ys = np.arange(Y_TOP, h)
    gx = guide_x(GUIDES[side], ys)
    ex = gx.copy()
    smooth = uniform_filter(lum, size=(11, 3))
    for i, y in enumerate(ys):
        if y < Y_SEAM or y >= 845:
            continue
        x0 = int(round(gx[i])) - SNAP
        window = smooth[y, x0:x0 + 2 * SNAP + 1]
        ex[i] = x0 + int(np.argmin(window))
    # Blend the snapped part in over 20 rows and smooth along y.
    w = np.clip((ys - Y_SEAM) / 20.0, 0, 1) * (ys < 845)
    ex = gx * (1 - w) + ex * w
    ex = gaussian_filter1d(ex, 4)
    return ys, ex


def main():
    src, out = sys.argv[1], sys.argv[2]
    im = np.array(Image.open(src).convert("RGBA")).astype(np.float32)
    h, w = im.shape[:2]
    lum = im[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    alpha = im[..., 3].copy()
    rng = np.random.default_rng(7)
    xs = np.arange(w, dtype=np.float32)
    for side in (-1, +1):
        ys, ex = edge_for(side, lum, alpha, h)
        # Fur jitter: short vertical strands (correlated over a few rows), about +-0.6 px.
        jitter = gaussian_filter1d(rng.normal(0, 1.0, len(ys)), 1.5) * 0.6
        for i, y in enumerate(ys):
            if y >= Y_END:
                break
            e = ex[i] + jitter[i]
            d = (xs - e) if side < 0 else (e - xs)   # > 0 inside the leg
            keep = np.clip(d / FRINGE + 0.5, 0, 1)
            # Fade the cut in below Y_TOP (the flank joins smoothly) and out above Y_END (the leg's own heel edge).
            fade = min(1.0, (y - Y_TOP) / 15.0, (Y_END - y) / 6.0)
            keep = 1 - fade * (1 - keep)
            alpha[y] *= keep
    res = im.copy()
    res[..., 3] = alpha
    res = np.clip(np.round(res), 0, 255).astype(np.uint8)
    res[res[..., 3] == 0, :3] = 0
    Image.fromarray(res).save(out)
    print(f"wrote {out}; alpha removed {(im[..., 3] - alpha).sum() / 255:.0f} px")
    if len(sys.argv) > 3:
        before_after(Image.open(src).convert("RGBA"), Image.fromarray(res), sys.argv[3])


def before_after(a, b, path):
    box = (430, 360, 1110, 910)
    tiles = []
    for im, title in ((a, "02_back before"), (b, "02_back after")):
        c = im.crop(box)
        bg = Image.new("RGBA", c.size, (128, 128, 128, 255))
        bg.alpha_composite(c)
        bg = bg.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        d = ImageDraw.Draw(bg)
        try:
            f = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
        except OSError:
            f = ImageFont.load_default()
        d.text((10, 8), title, fill=(0, 0, 0, 255), font=f)
        tiles.append(bg)
    sheet = Image.new("RGB", (tiles[0].width * 2 + 10, tiles[0].height), (60, 60, 60))
    sheet.paste(tiles[0].convert("RGB"), (0, 0))
    sheet.paste(tiles[1].convert("RGB"), (tiles[0].width + 10, 0))
    sheet.save(path)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
