"""Reviewer 2 helper: fit metrics, overlay sheets and identity sheets for R master sets.

Usage: python3 r2_review.py <project_dir> <base_masters_dir> <tier>:<subdir>:<maestro_set> [...]
Writes into <project_dir>/references_hd/reviews/work_r2/.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
NATIVE = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native"


def load(path):
    return np.array(Image.open(path).convert("RGBA"))


def checker(h, w, a=90, b=120, s=32):
    yy, xx = np.mgrid[0:h, 0:w]
    c = np.where(((yy // s) + (xx // s)) % 2 == 0, a, b).astype(np.uint8)
    return np.dstack([c, c, c])


def over_bg(img):
    h, w = img.shape[:2]
    bg = checker(h, w).astype(np.float32)
    a = img[..., 3:4].astype(np.float32) / 255.0
    return (img[..., :3] * a + bg * (1 - a)).astype(np.uint8)


def metrics(base, mast):
    ab = base[..., 3] > 127
    am = mast[..., 3] > 127
    inter = (ab & am).sum()
    union = (ab | am).sum()
    iou = inter / max(union, 1)
    dist_out = ndimage.distance_transform_edt(~ab)  # distance from base for master-only pixels
    dist_in = ndimage.distance_transform_edt(ab)
    dist_m_in = ndimage.distance_transform_edt(am)
    dist_m_out = ndimage.distance_transform_edt(~am)
    ys = np.where(ab.any(axis=1))[0]
    y0, y1 = ys[0], ys[-1]
    bands = {}
    edges = [0, 0.12, 0.25, 0.45, 0.65, 0.85, 1.0]
    names = ["b0_top", "b1", "b2", "b3", "b4", "b5_bottom"]
    for i, n in enumerate(names):
        r0 = int(y0 + edges[i] * (y1 - y0))
        r1 = int(y0 + edges[i + 1] * (y1 - y0)) + 1
        mo = am[r0:r1] & ~ab[r0:r1]
        bo = ab[r0:r1] & ~am[r0:r1]
        d_out = dist_out[r0:r1][mo]
        d_in = dist_m_out[r0:r1][bo]
        bands[n] = {
            "rows": [r0, r1],
            "master_only_px": int(mo.sum()),
            "base_only_px": int(bo.sum()),
            "out_p99": round(float(np.percentile(d_out, 99)), 1) if d_out.size else 0.0,
            "out_max": round(float(d_out.max()), 1) if d_out.size else 0.0,
            "in_p99": round(float(np.percentile(d_in, 99)), 1) if d_in.size else 0.0,
            "in_max": round(float(d_in.max()), 1) if d_in.size else 0.0,
        }
    a = mast[..., 3]
    semi = ((a > 0) & (a < 255)).sum()
    rgb_under_zero = int((mast[..., :3][a == 0].max(axis=1) > 0).sum()) if (a == 0).any() else 0
    # edge halo: luminance of the 3 px inner rim vs 6-12 px inside
    rim = am & (dist_m_in <= 3)
    inner = am & (dist_m_in > 6) & (dist_m_in <= 12)
    lum = mast[..., :3].astype(np.float32).mean(axis=2)
    # corner / border pixels
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    edges_hit = {k: int((e > 0).sum()) for k, e in {"top": a[0], "bottom": a[-1], "left": a[:, 0], "right": a[:, -1]}.items()}
    hist = np.histogram(a, bins=[0, 1, 64, 128, 192, 250, 255, 256])[0].tolist()
    return {
        "iou": round(float(iou), 4),
        "bands": bands,
        "semi_alpha_px": int(semi),
        "rgb_under_alpha0_px": rgb_under_zero,
        "rim_lum": round(float(lum[rim].mean()), 1) if rim.any() else None,
        "inner_lum": round(float(lum[inner].mean()), 1) if inner.any() else None,
        "border_opaque_px": int((border > 0).sum()),
        "edges_hit": edges_hit,
        "alpha_hist_0_1_64_128_192_250_255": hist,
        "base_edges_hit": {k: int((e > 0).sum()) for k, e in {"top": base[0, :, 3], "bottom": base[-1, :, 3], "left": base[:, 0, 3], "right": base[:, -1, 3]}.items()},
        "bbox_master": [int(v) for v in bbox(am)],
        "bbox_base": [int(v) for v in bbox(ab)],
    }


def bbox(m):
    ys = np.where(m.any(axis=1))[0]
    xs = np.where(m.any(axis=0))[0]
    if not ys.size:
        return [0, 0, 0, 0]
    return [xs[0], ys[0], xs[-1], ys[-1]]


def overlay(base, mast):
    ab = base[..., 3] > 127
    am = mast[..., 3] > 127
    out = over_bg(mast).astype(np.float32) * 0.6
    out[am & ~ab] = [255, 0, 0]
    out[ab & ~am] = [0, 120, 255]
    # base outline in yellow
    edge = ab & ~ndimage.binary_erosion(ab, iterations=2)
    out[edge] = [255, 255, 0]
    return out.astype(np.uint8)


def fit(img, w, h):
    im = Image.fromarray(img)
    im.thumbnail((w, h), Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), (60, 60, 60))
    canvas.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return canvas


def main():
    proj = sys.argv[1]
    base_dir = sys.argv[2]
    out_dir = os.path.join(proj, "references_hd", "reviews", "work_r2")
    os.makedirs(out_dir, exist_ok=True)
    report = {}
    for spec in sys.argv[3:]:
        tier, sub, mset = spec.split(":")
        tdir = os.path.join(proj, "references_hd", sub) if sub != "." else os.path.join(proj, "references_hd")
        bases = [load(os.path.join(base_dir, v)) for v in VIEWS]
        masts = [load(os.path.join(tdir, v)) for v in VIEWS]
        report[tier] = {}
        cw, ch = (400, 600) if bases[0].shape[0] > bases[0].shape[1] else (600, 400)
        sheet = Image.new("RGB", (cw * 5, ch * 3), (40, 40, 40))
        for i, v in enumerate(VIEWS):
            m = metrics(bases[i], masts[i])
            report[tier][v] = m
            sheet.paste(fit(over_bg(bases[i]), cw, ch), (i * cw, 0))
            sheet.paste(fit(over_bg(masts[i]), cw, ch), (i * cw, ch))
            sheet.paste(fit(overlay(bases[i], masts[i]), cw, ch), (i * cw, ch * 2))
            Image.fromarray(overlay(bases[i], masts[i])).save(os.path.join(out_dir, f"ov_{tier}_{v}"))
        d = ImageDraw.Draw(sheet)
        for i, v in enumerate(VIEWS):
            d.text((i * cw + 6, ch + 6), f"{tier} {v} IoU {report[tier][v]['iou']}", fill=(255, 255, 255))
        sheet.save(os.path.join(out_dir, f"sheet_{tier}.png"))
        # Maestro sheet scaled x3 (nearest)
        sv = Image.open(os.path.join(NATIVE, mset, "standing_views.png")).convert("RGBA")
        sv = sv.resize((sv.width * 3, sv.height * 3), Image.NEAREST)
        bg = Image.new("RGBA", sv.size, (128, 128, 128, 255))
        bg.alpha_composite(sv)
        af = os.path.join(NATIVE, mset, "attack_front.png")
        if os.path.exists(af):
            at = Image.open(af).convert("RGBA")
            at = at.resize((at.width * 3, at.height * 3), Image.NEAREST)
            big = Image.new("RGBA", (bg.width + at.width + 10, max(bg.height, at.height)), (128, 128, 128, 255))
            big.alpha_composite(bg, (0, 0))
            big.alpha_composite(at, (bg.width + 10, 0))
            bg = big
        bg.convert("RGB").save(os.path.join(out_dir, f"maestro_{tier}_{mset}.png"))
    with open(os.path.join(out_dir, "metrics.json"), "w") as f:
        json.dump(report, f, indent=1)
    for tier, views in report.items():
        for v, m in views.items():
            worst_out = max(b["out_p99"] for b in m["bands"].values())
            worst_in = max(b["in_p99"] for b in m["bands"].values())
            print(tier, v, "IoU", m["iou"], "out_p99max", worst_out, "in_p99max", worst_in,
                  "semi", m["semi_alpha_px"], "rgb0", m["rgb_under_alpha0_px"], "rim/inner",
                  m["rim_lum"], m["inner_lum"], "edges", m["edges_hit"], "base_edges", m["base_edges_hit"],
                  "hist", m["alpha_hist_0_1_64_128_192_250_255"])
            print("   bands", {k: (b["out_p99"], b["out_max"], b["in_p99"], b["in_max"]) for k, b in m["bands"].items()})


if __name__ == "__main__":
    main()
