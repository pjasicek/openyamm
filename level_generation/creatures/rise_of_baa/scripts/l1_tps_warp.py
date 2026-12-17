"""Lane L1, 2026-12-11 (item 22 fix 1): landmark warp of part of a master onto its base (thin-plate spline).

Each pair "mx,my>bx,by" says the feature drawn at (mx, my) in the master belongs at (bx, by) (the base render's
place). Anchors "x,y" stay where they are (hair, braids, locks, collar). The warp is a backward map: a thin-plate
spline through the pairs and anchors gives, for every output pixel, the master pixel to sample; it is applied only
inside the region polygon, faded to identity over --feather px outside it. Premultiplied bilinear sampling. With
--alpha keep (default) the output keeps the master's alpha (only the paint moves); --alpha warp moves the alpha too.

    l1_tps_warp.py --src in.png --out out.png --pairs "mx,my>bx,by;..." --anchors "x,y;..." --region "x,y;..."
                   [--feather 24] [--alpha keep|warp]

warp() is the same as a function (used by l1_elf_a_fix1.py).
"""
import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.interpolate import RBFInterpolator


def pts(text):
    return [tuple(float(v) for v in p.split(",")) for p in text.split(";") if p.strip()]


def parse_pairs(text):
    return [tuple(tuple(float(v) for v in side.split(",")) for side in p.split(">"))
            for p in text.split(";") if p.strip()]


def poly_mask(shape, poly):
    img = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(img).polygon([tuple(p) for p in poly], fill=255)
    return np.asarray(img) > 0


def warp(im, pairs, anchors, region, feather=24.0, alpha_mode="keep", report=False):
    """im: float32 HxWx4 (0-255). pairs [((mx,my),(bx,by))], anchors [(x,y)], region [(x,y)]. Returns float32."""
    H, W = im.shape[:2]
    ctrl = np.array([b for _, b in pairs] + list(anchors), np.float64)
    disp = np.array([(m[0] - b[0], m[1] - b[1]) for m, b in pairs] + [(0.0, 0.0)] * len(anchors), np.float64)
    rbf = RBFInterpolator(ctrl, disp, kernel="thin_plate_spline")
    inside = poly_mask(im.shape, region)
    dist = ndimage.distance_transform_edt(~inside)
    weight = np.clip(1.0 - dist / feather, 0.0, 1.0)
    weight = weight * weight * (3 - 2 * weight)
    step = 4
    gy, gx = np.mgrid[0:H:step, 0:W:step]
    grid = np.stack([gx.ravel(), gy.ravel()], axis=1).astype(np.float64)
    d = rbf(grid).reshape(gy.shape + (2,))
    zoom = (H / d.shape[0], W / d.shape[1])
    dx = ndimage.zoom(d[..., 0], zoom, order=1)[:H, :W] * weight
    dy = ndimage.zoom(d[..., 1], zoom, order=1)[:H, :W] * weight
    pm = im.copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    out = np.stack([ndimage.map_coordinates(pm[..., c], [yy + dy, xx + dx], order=1, mode="nearest")
                    for c in range(4)], -1)
    a = out[..., 3:4]
    rgb = np.where(a > 0.5, out[..., :3] * 255.0 / np.maximum(a, 1e-3), im[..., :3])
    alpha = im[..., 3:4] if alpha_mode == "keep" else a
    res = np.concatenate([rgb, alpha], -1)
    if report:
        mag = np.hypot(dx, dy)
        print(f"   warp: {len(pairs)} pairs, {len(anchors)} anchors; shift max {mag.max():.1f} px")
        for m, b in pairs:
            bx, by = int(round(b[0])), int(round(b[1]))
            print(f"     {m} > {b}: field ({dx[by, bx]:+.1f}, {dy[by, bx]:+.1f}) wanted "
                  f"({m[0] - b[0]:+.1f}, {m[1] - b[1]:+.1f})")
    return np.clip(res, 0, 255).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--anchors", default="")
    ap.add_argument("--region", required=True)
    ap.add_argument("--feather", type=float, default=24.0)
    ap.add_argument("--alpha", choices=["keep", "warp"], default="keep")
    args = ap.parse_args()
    im = np.asarray(Image.open(args.src).convert("RGBA")).astype(np.float32)
    res = warp(im, parse_pairs(args.pairs), pts(args.anchors) if args.anchors else [], pts(args.region),
               args.feather, args.alpha, report=True)
    res = np.round(res).astype(np.uint8)
    res[res[..., 3] == 0] = 0
    Image.fromarray(res).save(args.out)
    print(args.out)


if __name__ == "__main__":
    main()
