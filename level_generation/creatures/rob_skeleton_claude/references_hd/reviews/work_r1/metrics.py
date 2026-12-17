#!/usr/bin/env python3
"""Reviewer 1 metrics: alpha IoU vs base, deviations, alpha quality, halo; overlays and side-by-side panels.

    metrics.py <masters_dir> <base_dir> <out_dir> <tag> <view> [<view> ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def checker(size, n=32):
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    c = (((x // n) + (y // n)) % 2) * 40 + 180
    return Image.fromarray(np.dstack([c, c, c]).astype(np.uint8)).convert("RGBA")


def on_bg(im, bg_col=None):
    im = im.convert("RGBA")
    bg = checker(im.size) if bg_col is None else Image.new("RGBA", im.size, bg_col)
    return Image.alpha_composite(bg, im).convert("RGB")


def main():
    mdir, bdir, odir, tag = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    views = sys.argv[5:]
    odir.mkdir(parents=True, exist_ok=True)
    for v in views:
        mi = Image.open(mdir / v)
        bi = Image.open(bdir / v)
        m = np.asarray(mi.convert("RGBA")).astype(np.int32)
        b = np.asarray(bi.convert("RGBA")).astype(np.int32)
        line = f"{tag} {v}: size {mi.size} mode {mi.mode} base {bi.size}"
        if m.shape != b.shape:
            print(line, "SIZE MISMATCH")
            continue
        ma, ba = m[..., 3] >= 128, b[..., 3] >= 128
        inter, union = (ma & ba).sum(), (ma | ba).sum()
        iou = inter / union
        out_d = ndimage.distance_transform_edt(~ba)[ma & ~ba]
        in_d = ndimage.distance_transform_edt(~ma)[ba & ~ma]
        semi = ((m[..., 3] > 0) & (m[..., 3] < 255)).sum()
        # halo: brightness of the outer 3 px ring of the master figure vs inner
        er = ma & ~ndimage.binary_erosion(ma, iterations=3)
        lum = (m[..., 0] * 0.299 + m[..., 1] * 0.587 + m[..., 2] * 0.114)
        inner = ndimage.binary_erosion(ma, iterations=8)
        white_ring = ((lum > 225) & er).sum() / max(er.sum(), 1)
        # stray: alpha>0 components outside the main body
        lab, n = ndimage.label(m[..., 3] > 16)
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)) if n else []
        small = int(sum(1 for s in sizes if s < 200))
        # holes in master where base solid (interior)
        holes = (ba & ~ma & ndimage.binary_erosion(ba, iterations=6)).sum()
        print(f"{line} IoU {iou:.4f} out(n={len(out_d)},p99={np.percentile(out_d,99) if len(out_d) else 0:.1f},"
              f"max={out_d.max() if len(out_d) else 0:.1f}) in(n={len(in_d)},p99={np.percentile(in_d,99) if len(in_d) else 0:.1f},"
              f"max={in_d.max() if len(in_d) else 0:.1f}) semi={semi} whiteRing={white_ring:.3f} "
              f"lumRing={lum[er].mean():.0f} lumIn={lum[inner].mean():.0f} comps={n} small={small} "
              f"interiorHoles={holes}")
        ov = np.zeros(ma.shape + (3,), np.uint8) + 255
        ov[ma & ba] = (150, 150, 150)
        ov[ba & ~ma] = (230, 30, 30)
        ov[ma & ~ba] = (30, 60, 230)
        Image.fromarray(ov).save(odir / f"{tag}_{v[:-4]}_overlay.png")
        pair = Image.new("RGB", (mi.size[0] * 2, mi.size[1]))
        pair.paste(on_bg(bi), (0, 0))
        pair.paste(on_bg(mi), (mi.size[0], 0))
        pair.save(odir / f"{tag}_{v[:-4]}_pair.png")
        on_bg(mi, (255, 0, 255, 255)).save(odir / f"{tag}_{v[:-4]}_mag.png")


if __name__ == "__main__":
    main()
