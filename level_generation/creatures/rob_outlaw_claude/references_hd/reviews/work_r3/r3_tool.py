"""Reviewer 3 helper: alpha checks, local outline fit against the base masters, overlay and comparison sheets.

Usage: python3 r3_tool.py <project_dir> <base_masters_dir> <maestro_A> <maestro_B> <maestro_C>
Writes into <project_dir>/references_hd/reviews/work_r3/ only.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
TIERS = {"A": "", "B": "tier_b", "C": "tier_c"}
BANDS = [("head", 0.0, 0.17), ("shoulders", 0.17, 0.30), ("arms_torso", 0.30, 0.50), ("hips_hands", 0.50, 0.62),
         ("legs", 0.62, 0.90), ("feet", 0.90, 1.0)]
NATIVE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native")


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def edges(mask):
    return mask & ~ndimage.binary_erosion(mask, iterations=2)


def row_edges(mask):
    left = np.full(mask.shape[0], -1)
    right = np.full(mask.shape[0], -1)
    rows = np.where(mask.any(axis=1))[0]
    for r in rows:
        cols = np.where(mask[r])[0]
        left[r] = cols[0]
        right[r] = cols[-1]
    return left, right


def analyse(img, base):
    a = img[..., 3]
    b = base[..., 3]
    res = {"size": [img.shape[1], img.shape[0]], "base_size": [base.shape[1], base.shape[0]]}
    fig = a > 0
    res["alpha_max"] = int(a.max())
    res["semi_alpha_pct"] = round(100.0 * float(((a > 0) & (a < 250)).sum()) / max(1, fig.sum()), 2)
    near = ndimage.binary_dilation(a > 127, iterations=6)
    res["low_alpha_haze_px"] = int(((a > 0) & (a < 64)).sum())
    res["far_haze_px"] = int(((a >= 16) & ~near).sum())
    res["rgb_under_a0_px"] = int(((a == 0) & (img[..., :3].max(axis=2) > 0)).sum())
    m = a > 127
    border = np.zeros_like(m)
    border[:4, :] = True
    border[-4:, :] = True
    border[:, :4] = True
    border[:, -4:] = True
    res["touches_border_px"] = int((a > 16)[border].sum())
    lab, n = ndimage.label(a > 32)
    if n:
        sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
        order = np.argsort(sizes)[::-1]
        res["components"] = int(n)
        res["extra_components"] = [int(s) for s in sizes[order[1:8]] if s >= 10]
    holes = ndimage.binary_fill_holes(m) & ~m
    res["interior_holes_px"] = int(holes.sum())
    if img.shape[:2] != base.shape[:2]:
        res["error"] = "canvas differs from base"
        return res, None
    bm = b > 127
    inter = (m & bm).sum()
    union = (m | bm).sum()
    res["iou"] = round(float(inter) / max(1, union), 4)
    rows = np.where(bm.any(axis=1))[0]
    top, bot = rows[0], rows[-1]
    h = bot - top + 1
    tl, tr = row_edges(m)
    bl, br = row_edges(bm)
    bands = {}
    for name, f0, f1 in BANDS:
        r0 = int(top + f0 * h)
        r1 = int(top + f1 * h)
        sl = slice(r0, r1)
        out_px = int((m[sl] & ~bm[sl]).sum())
        miss_px = int((bm[sl] & ~m[sl]).sum())
        valid = (tl[sl] >= 0) & (bl[sl] >= 0)
        dl = np.abs(tl[sl][valid] - bl[sl][valid]) if valid.any() else np.array([0])
        dr = np.abs(tr[sl][valid] - br[sl][valid]) if valid.any() else np.array([0])
        bands[name] = {"rows": [r0, r1], "out_px": out_px, "missing_px": miss_px,
                       "band_iou": round(float((m[sl] & bm[sl]).sum()) / max(1, (m[sl] | bm[sl]).sum()), 3),
                       "edge_dev_p90": [int(np.percentile(dl, 90)), int(np.percentile(dr, 90))],
                       "edge_dev_max": [int(dl.max()), int(dr.max())]}
    # top-of-head and feet-bottom offsets
    trows = np.where(m.any(axis=1))[0]
    res["top_offset_px"] = int(trows[0] - top) if len(trows) else None
    res["bottom_offset_px"] = int(trows[-1] - bot) if len(trows) else None
    res["bands"] = bands
    # overlay
    rgb = img[..., :3].astype(np.float32)
    af = (a.astype(np.float32) / 255.0)[..., None]
    comp = rgb * af + np.array([128, 128, 128], np.float32) * (1 - af)
    out = m & ~bm
    miss = bm & ~m
    comp[out] = comp[out] * 0.4 + np.array([255, 0, 0]) * 0.6
    comp[miss] = comp[miss] * 0.3 + np.array([0, 80, 255]) * 0.7
    comp[edges(bm)] = [0, 255, 255]
    ov = Image.fromarray(comp.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(ov)
    for name, f0, f1 in BANDS:
        y = int(top + f0 * h)
        d.line([(0, y), (40, y)], fill=(255, 255, 0), width=2)
        d.text((44, y), name, fill=(255, 255, 0))
    # zoom crops at native resolution: head, hands band, feet
    cols = np.where(bm.any(axis=0))[0]
    x0, x1 = max(0, cols[0] - 40), min(bm.shape[1], cols[-1] + 40)
    hb = bands["head"]["rows"]
    head = ov.crop((x0, max(0, hb[0] - 40), x1, min(bm.shape[0], bands["shoulders"]["rows"][1] + 20)))
    hands = ov.crop((x0, bands["arms_torso"]["rows"][0] + int(0.08 * h), x1, bands["hips_hands"]["rows"][1] + 30))
    feet = ov.crop((x0, bands["feet"]["rows"][0] - 30, x1, min(bm.shape[0], bot + 30)))
    res["_zoom"] = [head, hands, feet]
    return res, ov


def on_grey(path, height):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    w = int(im.width * height / im.height)
    return bg.convert("RGB").resize((w, height), Image.LANCZOS)


def hstack(images, gap=6, colour=(40, 40, 40)):
    w = sum(i.width for i in images) + gap * (len(images) - 1)
    h = max(i.height for i in images)
    sheet = Image.new("RGB", (w, h), colour)
    x = 0
    for i in images:
        sheet.paste(i, (x, 0))
        x += i.width + gap
    return sheet


def vstack(images, gap=6, colour=(40, 40, 40)):
    w = max(i.width for i in images)
    h = sum(i.height for i in images) + gap * (len(images) - 1)
    sheet = Image.new("RGB", (w, h), colour)
    y = 0
    for i in images:
        sheet.paste(i, (0, y))
        y += i.height + gap
    return sheet


def maestro_sheet(set_id, height):
    p = NATIVE / set_id / "standing_views.png"
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    scale = height / im.height
    return bg.convert("RGB").resize((int(im.width * scale), height), Image.NEAREST)


def main():
    project = Path(sys.argv[1])
    base_dir = Path(sys.argv[2])
    maestro = dict(zip("ABC", sys.argv[3:6]))
    ref = project / "references_hd"
    work = ref / "reviews" / "work_r3"
    work.mkdir(parents=True, exist_ok=True)
    report = {}
    for tier, sub in TIERS.items():
        tdir = ref / sub if sub else ref
        report[tier] = {}
        ovs = []
        for v in VIEWS:
            img = load(tdir / v)
            base = load(base_dir / v)
            res, ov = analyse(img, base)
            report[tier][v] = res
            if ov is not None:
                z = res.pop("_zoom")
                zs = vstack([hstack([z[0]]), hstack([z[1]]), hstack([z[2]])])
                if zs.height > 1400:
                    zs = zs.resize((zs.width * 1400 // zs.height, 1400), Image.LANCZOS)
                zs.save(work / f"zoom_{tier}_{v}")
                ov.save(work / f"ov_{tier}_{v}")
                ovs.append(ov.resize((ov.width * 420 // ov.height, 420), Image.LANCZOS))
        hstack(ovs).save(work / f"ovsheet_{tier}.png")
        row = [on_grey(tdir / v, 520) for v in VIEWS]
        cmp_rows = [hstack([on_grey(base_dir / v, 520) for v in VIEWS]), hstack(row)]
        vstack(cmp_rows + [maestro_sheet(maestro[tier], 340)]).save(work / f"cmp_{tier}.png")
        # Maestro large: standing views and attack
        maestro_sheet(maestro[tier], 900).save(work / f"maestro_{tier}.png")
        att = NATIVE / maestro[tier] / "attack_front.png"
        if att.exists():
            im = Image.open(att).convert("RGBA")
            bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
            bg.alpha_composite(im)
            s = 500 / im.height
            bg.convert("RGB").resize((int(im.width * s), 500), Image.NEAREST).save(work / f"maestro_attack_{tier}.png")
    # all tiers per view side by side
    for v in VIEWS:
        ims = [on_grey(base_dir / v, 760)] + [on_grey((ref / s) / v if s else ref / v, 760) for s in TIERS.values()]
        hstack(ims).save(work / f"tiers_{v}")
    (work / "r3_metrics.json").write_text(json.dumps(report, indent=1))
    for tier in report:
        for v, r in report[tier].items():
            b = r.get("bands", {})
            band_txt = " ".join(f"{k}:{x['band_iou']}/{x['edge_dev_p90']}" for k, x in b.items())
            print(tier, v, r["size"], "iou", r.get("iou"), "amax", r["alpha_max"], "semi%", r["semi_alpha_pct"], "haze", r["low_alpha_haze_px"], "far", r["far_haze_px"],
                  "rgb0", r["rgb_under_a0_px"], "border", r["touches_border_px"], "extra", r.get("extra_components"),
                  "holes", r["interior_holes_px"], "top", r.get("top_offset_px"), "bot", r.get("bottom_offset_px"))
            print("   ", band_txt)


if __name__ == "__main__":
    main()
