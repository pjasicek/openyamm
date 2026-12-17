#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (L2's Executioner head masters): warp a Codex head master onto L2's head render before
conform_to_base, so that the paint's features sit on the render's geometry (eyes, nose, mouth, horn roots) and the
outline (horns, hair cap, ears, jaw) lands on the render's outline instead of being cut and filled.

Pairs: hand-measured features, "mx,my>bx,by;..." (master point > render point), exact.
Contour pairs: render outline points every --step px; each takes the nearest master outline point within --maxd px
whose outward normal agrees (dot > 0.6), smoothed by --smooth. Boxes in --exclude get no contour pairs (jagged
cuts where conform does better).

The thin-plate spline is a backward map (for each output pixel, the master pixel to sample), premultiplied bilinear,
alpha moved too. Writes the warped master and a debug image of the pairs over the render outline.

    l1_exec_head_warp.py --src master.png --base render.png --out out.png --debug debug.png
                         [--pairs "..."] [--exclude "x0,y0,x1,y1;..."] [--step 10] [--maxd 45] [--smooth 3]
"""
import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree


def parse_pairs(text):
    return [tuple(tuple(float(v) for v in side.split(",")) for side in p.split(">"))
            for p in text.split(";") if p.strip()]


def edge_and_normals(mask):
    edge = mask & ~ndimage.binary_erosion(mask)
    soft = ndimage.gaussian_filter(mask.astype(np.float32), 3.0)
    gy, gx = np.gradient(soft)
    ys, xs = np.nonzero(edge)
    n = np.stack([-gx[ys, xs], -gy[ys, xs]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    return np.stack([xs, ys], 1).astype(np.float64), n


def horn_mask(a):
    """Ivory horn (not its dark tip): bright, r >= g >= b, little red cast; holes filled, small bits dropped."""
    r, g, b = (a[..., i].astype(np.float32) for i in range(3))
    lum = (r + g + b) / 3
    m = (a[..., 3] > 127) & (lum > 110) & (r >= g - 4) & (g >= b - 4) & (r - b <= 95) & (r - g < 45)
    m = ndimage.binary_closing(ndimage.binary_opening(m, iterations=1), iterations=3)
    m = ndimage.binary_fill_holes(m)
    lab, n = ndimage.label(m)
    if n == 0:
        return m
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 800])


def thin(points, normals, step):
    keep = {}
    for i, (x, y) in enumerate(points):
        key = (int(x // step), int(y // step))
        if key not in keep:
            keep[key] = i
    idx = np.array(sorted(keep.values()))
    return points[idx], normals[idx]


def prealign(im, bmask):
    """Fit x' = sx*x + tx, y' = sy*y + ty of the master's alpha onto the render's (IoU at 1/4 size, from the
    bounding boxes, Nelder-Mead). Returns the resampled master and the parameters."""
    mmask = im[..., 3] > 127
    small = 4

    def bbox(m):
        ys, xs = np.nonzero(m)
        return xs.min(), xs.max(), ys.min(), ys.max()

    mx0, mx1, my0, my1 = bbox(mmask)
    bx0, bx1, by0, by1 = bbox(bmask)
    sx0 = (bx1 - bx0) / max(mx1 - mx0, 1)
    sy0 = (by1 - by0) / max(my1 - my0, 1)
    p0 = np.array([sx0, sy0, bx0 - sx0 * mx0, by0 - sy0 * my0])
    ms = ndimage.zoom(mmask.astype(np.float32), 1 / small, order=1)
    bs = ndimage.zoom(bmask.astype(np.float32), 1 / small, order=1) > 0.5
    hs, ws = bs.shape
    yy, xx = np.mgrid[0:hs, 0:ws].astype(np.float32)

    def cost(p):
        sx, sy, tx, ty = p
        src_x = (xx * small - tx) / sx / small
        src_y = (yy * small - ty) / sy / small
        m = ndimage.map_coordinates(ms, [src_y, src_x], order=1, cval=0.0)
        return -np.minimum(m, bf).sum() / max(np.maximum(m, bf).sum(), 1e-6)

    from scipy.optimize import minimize
    bf = bs.astype(np.float32)
    best = min((minimize(cost, p0 + np.array([0, 0, dx, dy]), method="Nelder-Mead",
                         options={"xatol": 0.05, "fatol": 1e-6, "maxiter": 800})
                for dx in (-12, 0, 12) for dy in (-12, 0, 12)), key=lambda r: r.fun)
    sx, sy, tx, ty = best.x
    H, W = im.shape[:2]
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    pm = im.copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    out = np.stack([ndimage.map_coordinates(pm[..., c], [(gy - ty) / sy, (gx - tx) / sx], order=1, cval=0.0)
                    for c in range(4)], -1)
    a = out[..., 3:4]
    out[..., :3] = np.where(a > 0.5, out[..., :3] * 255.0 / np.maximum(a, 1e-3), 0.0)
    print(f"   prealign: sx {sx:.4f} sy {sy:.4f} tx {tx:+.1f} ty {ty:+.1f}; IoU {-cost(p0):.3f} (bbox) -> "
          f"{-best.fun:.3f}")
    return np.clip(out, 0, 255).astype(np.float32), (sx, sy, tx, ty)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prealign", action="store_true",
                    help="first fit a per-axis scale and shift of the whole master by alpha IoU; pairs stay in the "
                         "unaligned master's coordinates")
    ap.add_argument("--src", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--debug", required=True)
    ap.add_argument("--pairs", default="")
    ap.add_argument("--exclude", default="")
    ap.add_argument("--step", type=float, default=10.0)
    ap.add_argument("--maxd", type=float, default=45.0)
    ap.add_argument("--smooth", type=float, default=3.0)
    ap.add_argument("--horn-boxes", default="",
                    help="boxes where the horn's inner edges (against hair or skin, away from the outline) are "
                         "paired too: ivory in the master onto ivory in the render")
    ap.add_argument("--horn-maxd", type=float, default=30.0)
    ap.add_argument("--anchor-boxes", default="",
                    help="boxes whose opaque master pixels stay where they are (zero-shift anchors every 32 px), "
                         "e.g. a face that is already on its base")
    args = ap.parse_args()

    im = np.asarray(Image.open(args.src).convert("RGBA")).astype(np.float32)
    base = np.asarray(Image.open(args.base).convert("RGBA"))
    H, W = im.shape[:2]
    bmask = base[..., 3] > 127
    iou_src = ((im[..., 3] > 127) & bmask).sum() / max(((im[..., 3] > 127) | bmask).sum(), 1)

    manual = parse_pairs(args.pairs) if args.pairs else []
    if args.prealign:
        im, (sx, sy, tx, ty) = prealign(im, bmask)
        manual = [((m[0] * sx + tx, m[1] * sy + ty), b) for m, b in manual]
    mmask = im[..., 3] > 127
    boxes = [tuple(float(v) for v in b.split(",")) for b in args.exclude.split(";") if b.strip()]
    hboxes = [tuple(float(v) for v in b.split(",")) for b in args.horn_boxes.split(";") if b.strip()]

    def match(bmask_part, mmask_part, keep, maxd):
        bp, bn = thin(*edge_and_normals(bmask_part), args.step)
        mp, mn = edge_and_normals(mmask_part)
        tree = cKDTree(mp)
        found = []
        for p, n in zip(bp, bn):
            if not keep(p):
                continue
            if any(np.hypot(p[0] - b[0], p[1] - b[1]) < 12 for _, b in manual):
                continue
            d, idx = tree.query(p, k=12, distance_upper_bound=maxd)
            for dist, j in zip(np.atleast_1d(d), np.atleast_1d(idx)):
                if not np.isfinite(dist):
                    break
                if float(np.dot(mn[j], n)) > 0.6:
                    found.append(((float(mp[j][0]), float(mp[j][1])), (float(p[0]), float(p[1]))))
                    break
        return found

    def in_boxes(p, bxs):
        return any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for x0, y0, x1, y1 in bxs)

    contour = match(bmask, mmask, lambda p: not in_boxes(p, boxes), args.maxd)
    if hboxes:
        near_outline = ndimage.binary_dilation(bmask & ~ndimage.binary_erosion(bmask), iterations=5)
        contour += match(horn_mask(base), horn_mask(im), lambda p: in_boxes(p, hboxes)
                         and not near_outline[int(p[1]), int(p[0])], args.horn_maxd)

    corners = [(0.0, 0.0), (W - 1.0, 0.0), (0.0, H - 1.0), (W - 1.0, H - 1.0)]
    for x0, y0, x1, y1 in (tuple(int(v) for v in s.split(",")) for s in args.anchor_boxes.split(";") if s.strip()):
        for y in range(y0, y1 + 1, 32):
            for x in range(x0, x1 + 1, 32):
                if mmask[min(y, H - 1), min(x, W - 1)]:
                    corners.append((float(x), float(y)))
    pairs = manual + contour
    ctrl = np.array([b for _, b in pairs] + corners, np.float64)
    disp = np.array([(m[0] - b[0], m[1] - b[1]) for m, b in pairs] + [(0.0, 0.0)] * len(corners), np.float64)
    smooth = np.array([0.0] * len(manual) + [args.smooth] * len(contour) + [0.0] * len(corners))
    rbf = RBFInterpolator(ctrl, disp, kernel="thin_plate_spline", smoothing=smooth)
    step = 4
    gy, gx = np.mgrid[0:H:step, 0:W:step]
    d = rbf(np.stack([gx.ravel(), gy.ravel()], 1).astype(np.float64)).reshape(gy.shape + (2,))
    zoom = (H / d.shape[0], W / d.shape[1])
    dx = ndimage.zoom(d[..., 0], zoom, order=1)[:H, :W]
    dy = ndimage.zoom(d[..., 1], zoom, order=1)[:H, :W]

    pm = im.copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    out = np.stack([ndimage.map_coordinates(pm[..., c], [yy + dy, xx + dx], order=1, mode="constant", cval=0.0)
                    for c in range(4)], -1)
    a = out[..., 3:4]
    rgb = np.where(a > 0.5, out[..., :3] * 255.0 / np.maximum(a, 1e-3), 0.0)
    res = np.clip(np.round(np.concatenate([rgb, a], -1)), 0, 255).astype(np.uint8)
    res[res[..., 3] == 0] = 0
    Image.fromarray(res).save(args.out)

    wmask = res[..., 3] > 127
    iou_after = (wmask & bmask).sum() / max((wmask | bmask).sum(), 1)
    inside = ndimage.binary_dilation(bmask, iterations=8)
    print(f"{args.out}: {len(manual)} feature pairs, {len(contour)} contour pairs; "
          f"shift max {np.hypot(dx, dy)[inside].max():.1f} px on the head; IoU {iou_src:.3f} -> {iou_after:.3f}; "
          f"master only {int((wmask & ~bmask).sum())} px, render only {int((bmask & ~wmask).sum())} px")
    for m, b in manual:
        bx, by = int(round(b[0])), int(round(b[1]))
        print(f"   {m} > {b}: field ({dx[by, bx]:+.1f}, {dy[by, bx]:+.1f}) wanted ({m[0] - b[0]:+.1f}, {m[1] - b[1]:+.1f})")

    dbg = Image.new("RGBA", (W, H), (150, 150, 150, 255))
    dbg.alpha_composite(Image.fromarray(res))
    arr = np.asarray(dbg).copy()
    bedge = bmask & ~ndimage.binary_erosion(bmask, iterations=2)
    arr[bedge] = (255, 0, 0, 255)
    dbg = Image.fromarray(arr)
    dr = ImageDraw.Draw(dbg)
    for m, b in contour:
        dr.line([m, b], fill=(0, 0, 255, 255), width=1)
    for m, b in manual:
        dr.line([m, b], fill=(0, 255, 0, 255), width=2)
        dr.ellipse([b[0] - 3, b[1] - 3, b[0] + 3, b[1] + 3], outline=(0, 255, 0, 255))
    for x0, y0, x1, y1 in boxes:
        dr.rectangle([x0, y0, x1, y1], outline=(255, 255, 0, 255))
    dbg.convert("RGB").save(args.debug)
    print(args.debug)


if __name__ == "__main__":
    main()
