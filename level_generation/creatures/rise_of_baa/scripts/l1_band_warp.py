#!/usr/bin/env python3
"""Lane L1, 2026-12-10 (winged priests B/C round 2): piecewise vertical warp of a master onto its base master.

Landmark rows (chin, waist, hem, sole, ...) of the drawing map to the base's rows, linearly between them; above the
first and below the last landmark the drawing is only shifted. At every landmark the horizontal scale is the base's
opaque width over the drawing's (rows +-8, the drawing's part polygons left out), and the body centre moves to the
base's; both are interpolated between landmarks. The first landmark (the chin) keeps scale 1, so the head keeps
its size. The part polygons (drawing coordinates) are mapped forward and printed as "POLY <spec>" lines for
conform_to_base.py, which runs after this on the warped view.

    l1_band_warp.py --src PNG --base PNG --out PNG --src-y "y,y,..." --base-y "y,y,..." [--part-poly SPEC ...]
                    [--record JSON]
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import conform_to_base as ctb


def extent(alpha: np.ndarray, y: int, excl: np.ndarray, r0: int = -8, r1: int = 9) -> tuple:
    lo, hi = [], []
    for r in range(max(0, y + r0), min(alpha.shape[0], y + r1)):
        xs = np.nonzero((alpha[r] >= 128) & ~excl[r])[0]
        if len(xs):
            lo.append(xs.min())
            hi.append(xs.max())
    if not lo:  # the row lies wholly inside a part polygon: measure it unmasked
        return extent(alpha, y, np.zeros_like(excl), r0, r1)
    return float(np.median(lo)), float(np.median(hi))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--src-y", required=True)
    ap.add_argument("--base-y", required=True)
    ap.add_argument("--part-poly", action="append", default=[])
    ap.add_argument("--record")
    ap.add_argument("--width-poly", action="append", default=[], help="polygons left out of the widths instead of the part polygons")
    ap.add_argument("--head-band", help="base rows y0,y1: centre the first landmark on the head's median extent centre "
                                        "over these rows (side views, where the chin row holds the collar)")
    a = ap.parse_args()
    img = np.array(Image.open(a.src).convert("RGBA")).astype(np.float32)
    base = np.array(Image.open(a.base).convert("RGBA"))
    sy = [float(v) for v in a.src_y.split(",")]
    by = [float(v) for v in a.base_y.split(",")]
    h, w = img.shape[:2]
    wpolys = a.width_poly or a.part_poly  # polygons left out of the width measure
    shapes = [p if p.endswith(":not") else p.partition(":")[0] for p in wpolys]  # whole polygons for widths
    excl = ctb.part_mask(img[..., :3].astype(np.uint8), img[..., 3] >= 128, [], shapes) if wpolys \
        else np.zeros((h, w), bool)
    scales, cs, cb = [], [], []
    for i, (ys, yb) in enumerate(zip(sy, by)):
        r0, r1 = (-8, 9) if i == 0 or i == 1 else (-34, -4)  # hem and sole: just above the ragged edge
        s0, s1 = extent(img[..., 3], int(ys), excl, r0, r1)
        b0, b1 = extent(base[..., 3], int(yb), np.zeros((h, w), bool), r0, r1)
        scales.append(1.0 if i == 0 else (b1 - b0) / max(1.0, s1 - s0))
        cs.append((s0 + s1) / 2)
        cb.append((b0 + b1) / 2)
    if a.head_band:  # side views: the chin row holds the collar, so centre the head on the head itself
        parts = a.head_band.split(",")
        y0, y1 = int(parts[0]), int(parts[1])
        side = parts[2] if len(parts) > 2 else "mid"  # lo / hi: match the face edge (min / max x), not the centre
        dy = int(sy[0] - by[0])
        none = np.zeros((h, w), bool)

        def pick(e):
            return e[0] if side == "lo" else e[1] if side == "hi" else (e[0] + e[1]) / 2
        sc = [pick(extent(img[..., 3], y + dy, excl, 0, 1)) for y in range(y0, y1, 4)]
        bc = [pick(extent(base[..., 3], y, none, 0, 1)) for y in range(y0, y1, 4)]
        shift = float(np.median(np.array(bc) - np.array(sc)))
        cs[0], cb[0] = cs[0], cs[0] + shift
    yo = np.arange(h, dtype=np.float64)

    def src_of(y):
        y = np.asarray(y, dtype=np.float64)
        out = np.interp(y, by, sy)
        out = np.where(y < by[0], y + (sy[0] - by[0]), out)
        return np.where(y > by[-1], y + (sy[-1] - by[-1]), out)

    def out_of(y):  # inverse of src_of
        y = np.asarray(y, dtype=np.float64)
        out = np.interp(y, sy, by)
        out = np.where(y < sy[0], y + (by[0] - sy[0]), out)
        return np.where(y > sy[-1], y + (by[-1] - sy[-1]), out)

    s_y = np.interp(yo, by, scales)
    cs_y = np.interp(yo, by, cs)
    cb_y = np.interp(yo, by, cb)
    xx = np.arange(w, dtype=np.float64)[None, :]
    src_x = cs_y[:, None] + (xx - cb_y[:, None]) / s_y[:, None]
    src_y = np.broadcast_to(src_of(yo)[:, None], (h, w))
    pre = img.copy()
    pre[..., :3] *= pre[..., 3:4] / 255.0
    out = np.stack([ndimage.map_coordinates(pre[..., c], [src_y, src_x], order=1, mode="constant", cval=0.0)
                    for c in range(4)], axis=-1)
    al = out[..., 3:4]
    out[..., :3] = np.where(al > 0, out[..., :3] * 255.0 / np.maximum(al, 1e-3), 0)
    out = out.clip(0, 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(a.out)
    polys = []
    for p in a.part_poly:
        spec, _, mode = p.partition(":")
        pts = []
        for xy in spec.split(";"):
            x, y = (float(v) for v in xy.split(","))
            y2 = float(out_of(y))
            i = int(np.clip(round(y2), 0, h - 1))
            x2 = cb_y[i] + (x - cs_y[i]) * s_y[i]
            pts.append(f"{x2:.0f},{y2:.0f}")
        polys.append(";".join(pts) + (f":{mode}" if mode else ""))
    rec = {"src": a.src, "base": a.base, "out": a.out, "src_landmarks": sy, "base_landmarks": by,
           "x_scale": [round(s, 4) for s in scales], "src_centre": [round(c, 1) for c in cs],
           "base_centre": [round(c, 1) for c in cb], "part_polys_src": a.part_poly, "part_polys_out": polys}
    if a.record:
        Path(a.record).parent.mkdir(parents=True, exist_ok=True)
        Path(a.record).write_text(json.dumps(rec, indent=1) + "\n")
    print("scales", rec["x_scale"], "centres", rec["src_centre"], "->", rec["base_centre"])
    for p in polys:
        print("POLY", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
