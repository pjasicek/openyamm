#!/usr/bin/env python3
"""Reviewer 2 work tool: per tier, alpha/outline metrics against the base masters and comparison sheets.

    r2_analyse.py <project references_hd dir> <base references_hd dir> <tier label>:<subdir>:<xm set> ...

Writes into <project>/references_hd/reviews/work_r2/: metrics_<tier>.json, sheet_<tier>.png (Maestro row,
base row, master row, overlay row), and zoom_<tier>_<view>.png (head/hands/feet overlays at full resolution).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
BANDS = [("head", 0.0, 0.12), ("neck", 0.12, 0.19), ("shoulders_arms", 0.19, 0.45), ("waist_hem", 0.45, 0.62),
         ("legs", 0.62, 0.88), ("feet", 0.88, 1.0)]
NATIVE = Path(__file__).resolve().parents[4] / "rise_of_baa" / "native"


def rgba(path):
    return np.array(Image.open(path).convert("RGBA"))


def band_stats(m, b):
    rows = np.where(b.any(axis=1))[0]
    top, bot = int(rows[0]), int(rows[-1]) + 1
    dist_to_b = ndimage.distance_transform_edt(~b)
    dist_to_m = ndimage.distance_transform_edt(~m)
    out = {}
    for name, f0, f1 in BANDS:
        r0, r1 = top + round((bot - top) * f0), top + round((bot - top) * f1)
        mm, bb = m[r0:r1], b[r0:r1]
        union = (mm | bb).sum()
        outward = dist_to_b[r0:r1][mm & ~bb]
        inward = dist_to_m[r0:r1][bb & ~mm]
        out[name] = {
            "rows": [r0, r1],
            "iou": round(float((mm & bb).sum() / union), 4) if union else None,
            "out_px_max": round(float(outward.max()), 1) if outward.size else 0.0,
            "out_px_p99": round(float(np.percentile(outward, 99)), 1) if outward.size else 0.0,
            "out_area": int(outward.size),
            "in_px_max": round(float(inward.max()), 1) if inward.size else 0.0,
            "in_px_p99": round(float(np.percentile(inward, 99)), 1) if inward.size else 0.0,
            "in_area": int(inward.size),
        }
    return out


def alpha_stats(a):
    fig = a >= 128
    near = ndimage.binary_dilation(fig, iterations=6)
    semi = (a > 0) & (a < 255)
    border = np.concatenate([a[:3].ravel(), a[-3:].ravel(), a[:, :3].ravel(), a[:, -3:].ravel()])
    labels, n = ndimage.label(fig)
    sizes = ndimage.sum(fig, labels, range(1, n + 1)) if n else []
    rows = np.where(fig.any(axis=1))[0]
    cols = np.where(fig.any(axis=0))[0]
    holes = ndimage.binary_fill_holes(fig) & ~fig
    return {
        "figure_px": int(fig.sum()),
        "bbox": [int(cols[0]), int(rows[0]), int(cols[-1]), int(rows[-1])],
        "semi_px": int(semi.sum()),
        "semi_far_px": int((semi & ~near).sum()),
        "any_alpha_far_px": int(((a > 0) & ~near).sum()),
        "border_alpha_max": int(border.max()),
        "components": int(n),
        "small_components": int(sum(1 for s in sizes if s < 200)),
        "largest_secondary": int(sorted(sizes)[-2]) if n > 1 else 0,
        "interior_holes_px": int(holes.sum()),
    }


def edge_halo(img):
    a = img[..., 3].astype(int)
    fig = a >= 128
    edge = fig & ~ndimage.binary_erosion(fig, iterations=3)
    inner = ndimage.binary_erosion(fig, iterations=3) & ~ndimage.binary_erosion(fig, iterations=12)
    lum = img[..., :3].astype(float).mean(axis=2)
    return {"edge_lum": round(float(lum[edge].mean()), 1), "inner_lum": round(float(lum[inner].mean()), 1),
            "edge_white_px": int((edge & (lum > 225)).sum())}


def overlay(m, b):
    h, w = m.shape
    o = np.full((h, w, 3), 255, np.uint8)
    o[m & b] = (150, 150, 150)
    o[b & ~m] = (230, 30, 30)
    o[m & ~b] = (30, 60, 230)
    return Image.fromarray(o)


def on_checker(img):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    chk = np.where(((yy // 32) + (xx // 32)) % 2 == 0, 200, 235).astype(np.uint8)
    bg = np.stack([chk] * 3, axis=2).astype(float)
    al = img[..., 3:4].astype(float) / 255
    return Image.fromarray((img[..., :3] * al + bg * (1 - al)).astype(np.uint8))


def main():
    proj = Path(sys.argv[1])
    base = Path(sys.argv[2])
    work = proj / "reviews" / "work_r2"
    work.mkdir(parents=True, exist_ok=True)
    bases = {v: rgba(base / v) for v in VIEWS}
    for spec in sys.argv[3:]:
        tier, sub, xm = spec.split(":")
        tdir = proj / sub if sub != "." else proj
        metrics = {"tier": tier, "dir": str(tdir), "maestro": xm, "views": {}}
        cell_w, cell_h = 340, 510
        sheet = Image.new("RGB", (cell_w * 5, 340 + cell_h * 3), "white")
        sv = Image.open(NATIVE / xm / "standing_views.png").convert("RGBA")
        scale = min(cell_w * 5 / sv.width, 330 / sv.height)
        svs = on_checker(np.array(sv.resize((int(sv.width * scale), int(sv.height * scale)), Image.NEAREST)))
        sheet.paste(svs, (0, 5))
        for i, v in enumerate(VIEWS):
            img = rgba(tdir / v)
            b = bases[v][..., 3] >= 128
            m = img[..., 3] >= 128
            union = (m | b).sum()
            vm = {"size": [img.shape[1], img.shape[0]], "iou": round(float((m & b).sum() / union), 4),
                  "bands": band_stats(m, b), "alpha": alpha_stats(img[..., 3]), "halo": edge_halo(img),
                  "base_alpha": alpha_stats(bases[v][..., 3])}
            metrics["views"][v] = vm
            for row, im in enumerate([on_checker(bases[v]), on_checker(img), overlay(m, b)]):
                sheet.paste(im.resize((cell_w, cell_h), Image.LANCZOS), (i * cell_w, 340 + row * cell_h))
            ov = overlay(m, b)
            ov.save(work / f"overlay_{tier}_{v}")
            # side by side full-res: base | master | overlay, cropped to the union box
            ys, xs = np.where(m | b)
            x0, x1, y0, y1 = max(xs.min() - 10, 0), xs.max() + 10, max(ys.min() - 10, 0), ys.max() + 10
            trip = Image.new("RGB", ((x1 - x0) * 3, y1 - y0), "white")
            trip.paste(on_checker(bases[v]).crop((x0, y0, x1, y1)), (0, 0))
            trip.paste(on_checker(img).crop((x0, y0, x1, y1)), (x1 - x0, 0))
            trip.paste(ov.crop((x0, y0, x1, y1)), (2 * (x1 - x0), 0))
            trip.save(work / f"triple_{tier}_{v}")
        d = ImageDraw.Draw(sheet)
        d.text((5, 345), f"{tier} {xm}: rows base / master / overlay (red base only, blue master only)", fill="black")
        sheet.save(work / f"sheet_{tier}.png")
        (work / f"metrics_{tier}.json").write_text(json.dumps(metrics, indent=1))
        print(tier, {v: metrics["views"][v]["iou"] for v in VIEWS})


if __name__ == "__main__":
    main()
