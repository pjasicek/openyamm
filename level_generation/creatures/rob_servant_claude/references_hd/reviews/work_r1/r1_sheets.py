"""Reviewer 1 sheets: Maestro / base / tier masters / outline overlay, plus alpha stats.

usage: python3 r1_sheets.py <tier_dir> <base_dir> <native_set_dir> <out_dir> <tag>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def load(p):
    return Image.open(p).convert("RGBA")


def edge(mask):
    m = Image.fromarray((mask * 255).astype(np.uint8))
    dil = np.array(m.filter(ImageFilter.MaxFilter(5))) > 0
    ero = np.array(m.filter(ImageFilter.MinFilter(5))) > 0
    return dil & ~ero


def on_grey(im):
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def main():
    tier, base, nat, out, tag = [Path(a) for a in sys.argv[1:5]] + [sys.argv[5]]
    out.mkdir(parents=True, exist_ok=True)
    stats = {}
    cols = []
    for v in VIEWS:
        m = load(tier / v)
        b = load(base / v)
        ma = np.array(m)
        ba = np.array(b)
        s = {"size": m.size}
        a = ma[:, :, 3]
        s["alpha_partial_pct"] = round(float(((a > 0) & (a < 255)).mean() * 100), 3)
        s["alpha_opaque_pct"] = round(float((a == 255).mean() * 100), 2)
        ys, xs = np.nonzero(a > 127)
        s["bbox"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
        border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        s["border_alpha_max"] = int(border.max())
        mk = a > 127
        bk = ba[:, :, 3] > 127 if m.size == b.size else None
        if bk is not None:
            inter = (mk & bk).sum()
            uni = (mk | bk).sum()
            s["iou_raw"] = round(float(inter / uni), 4)
            s["out_of_base_pct"] = round(float((mk & ~bk).sum() / bk.sum() * 100), 2)
            s["missing_base_pct"] = round(float((bk & ~mk).sum() / bk.sum() * 100), 2)
        # edge luminance (white halo check): pixels on the mask edge, inside
        ed = edge(mk) & (a > 0)
        rgb = ma[:, :, :3].astype(float)
        lum = (rgb[:, :, 0] * 0.299 + rgb[:, :, 1] * 0.587 + rgb[:, :, 2] * 0.114)
        s["edge_lum_mean"] = round(float(lum[ed].mean()), 1)
        s["edge_white_pct"] = round(float((lum[ed] > 230).mean() * 100), 2)
        s["inner_lum_mean"] = round(float(lum[a == 255].mean()), 1)
        stats[v] = s
        # overlay: master on grey + base edge red + master edge cyan
        ov = np.array(on_grey(m))
        if bk is not None:
            be = edge(bk)
            me = edge(mk)
            ov[be] = [255, 0, 0]
            ov[me & ~be] = [0, 255, 255]
        cols.append((on_grey(b), on_grey(m), Image.fromarray(ov)))
    # sheet: rows base / master / overlay at half size
    w, h = 512, 768
    sheet = Image.new("RGB", (w * 5, h * 3 + 40), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for i, (bi, mi, oi) in enumerate(cols):
        for r, im in enumerate((bi, mi, oi)):
            sheet.paste(im.resize((w, h), Image.LANCZOS), (i * w, 40 + r * h))
        d.text((i * w + 5, 5), f"{tag} {VIEWS[i]}  rows: base / master / overlay(red=base edge, cyan=master)",
               fill=(255, 255, 255))
    sheet.save(out / f"{tag}_sheet.jpg", quality=88)
    # maestro sheet x4 nearest
    sv = load(nat / "standing_views.png")
    af = load(nat / "attack_front.png")
    sv4 = on_grey(sv).resize((sv.width * 3, sv.height * 3), Image.NEAREST)
    af3 = on_grey(af).resize((af.width * 3, af.height * 3), Image.NEAREST)
    ms = Image.new("RGB", (sv4.width + af3.width + 10, max(sv4.height, af3.height)), (40, 40, 40))
    ms.paste(sv4, (0, 0))
    ms.paste(af3, (sv4.width + 10, 0))
    ms.save(out / f"{tag}_maestro.png")
    (out / f"{tag}_stats.json").write_text(json.dumps(stats, indent=1))
    print(tag, json.dumps(stats))


main()
