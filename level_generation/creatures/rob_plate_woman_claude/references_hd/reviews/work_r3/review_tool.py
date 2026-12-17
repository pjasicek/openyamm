"""Reviewer 3 helper: raw alpha overlay against the base masters, alpha stats, and comparison sheets.

usage: review_tool.py <tier_dir> <base_dir> <maestro_dir> <out_dir> <label>
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def load(path):
    return Image.open(path).convert("RGBA")


def edge(mask):
    m = Image.fromarray((mask * 255).astype(np.uint8))
    er = np.array(m.filter(ImageFilter.MinFilter(5))) > 0
    return mask & ~er


def on_grey(im, grey=(128, 128, 128)):
    bg = Image.new("RGBA", im.size, grey + (255,))
    return Image.alpha_composite(bg, im).convert("RGB")


def main():
    tier, base, maestro, out, label = sys.argv[1:6]
    stats = {}
    overlays = []
    masters = []
    bases = []
    for v in VIEWS:
        m = load(f"{tier}/{v}")
        b = load(f"{base}/{v}")
        ma = np.array(m)[:, :, 3]
        ba = np.array(b)[:, :, 3]
        mm = ma > 128
        bm = ba > 128
        inter = (mm & bm).sum()
        union = (mm | bm).sum()
        semi = ((ma > 8) & (ma < 247)).sum()
        ys, xs = np.nonzero(mm)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        rgb = np.array(m)[:, :, :3].astype(int)
        e = edge(mm)
        edge_lum = float(rgb[e].mean()) if e.any() else 0.0
        # near-white pixels on the outer edge ring
        white_edge = float(((rgb[e].min(axis=1)) > 225).mean()) if e.any() else 0.0
        stats[v] = {
            "size": list(m.size),
            "iou_raw": round(float(inter / union), 4),
            "master_outside_base_px": int((mm & ~bm).sum()),
            "base_not_covered_px": int((bm & ~mm).sum()),
            "semi_alpha_px": int(semi),
            "bbox": bbox,
            "touches_edge": bbox[0] <= 1 or bbox[1] <= 1 or bbox[2] >= m.size[0] - 2 or bbox[3] >= m.size[1] - 2,
            "edge_mean_lum": round(edge_lum, 1),
            "edge_white_frac": round(white_edge, 3),
            "corner_alpha": [int(ma[0, 0]), int(ma[0, -1]), int(ma[-1, 0]), int(ma[-1, -1])],
        }
        ov = np.array(on_grey(m)).copy()
        ov[edge(bm)] = [255, 0, 0]
        ov[edge(mm)] = [0, 255, 0]
        overlays.append(Image.fromarray(ov))
        masters.append(on_grey(m))
        bases.append(on_grey(b))
    with open(f"{out}/stats_{label}.json", "w") as f:
        json.dump(stats, f, indent=1)

    def row(ims, h):
        ims = [i.resize((int(i.width * h / i.height), h), Image.LANCZOS) for i in ims]
        w = sum(i.width for i in ims)
        r = Image.new("RGB", (w, h), (60, 60, 60))
        x = 0
        for i in ims:
            r.paste(i, (x, 0))
            x += i.width
        return r

    sv = on_grey(load(f"{maestro}/standing_views.png"), (128, 128, 128))
    sv = sv.resize((sv.width * 2, sv.height * 2), Image.NEAREST)
    att = on_grey(load(f"{maestro}/attack_front.png"))
    r0 = row([sv, att], 420)
    r1 = row(masters, 420)
    r2 = row(bases, 420)
    w = max(r0.width, r1.width, r2.width)
    sheet = Image.new("RGB", (w, 420 * 3), (40, 40, 40))
    for k, r in enumerate([r0, r1, r2]):
        sheet.paste(r, (0, 420 * k))
    sheet.save(f"{out}/sheet_{label}.png")
    row(overlays, 700).save(f"{out}/overlay_{label}.png")
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
