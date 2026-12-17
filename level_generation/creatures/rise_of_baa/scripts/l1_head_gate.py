#!/usr/bin/env python3
"""Lane L1, 2026-12-10: gate sheet of a head turnaround (head/ folder of a project's references_hd).

Per view: canvas, opaque bounding box, the opaque height and the top row, the alpha aura (pixels at alpha 1-15), the
mean colour of the skin-coloured opaque pixels (a rough identity check across views). The sheet shows the given
reference crops (the body masters' heads) and the views side by side at one scale over grey, with red lines at the
mean top row and the mean bottom row so framing differences show. Run after the alpha clean (alpha < 8 -> 0).

    l1_head_gate.py <head dir> <out sheet> [--ref PNG ...]
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

VIEWS = ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]
H = 520


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("head")
    ap.add_argument("out")
    ap.add_argument("--ref", action="append", default=[])
    a = ap.parse_args()
    d = Path(a.head)
    stats, tiles = {}, []
    for r in a.ref:
        im = Image.open(r).convert("RGBA")
        tiles.append((Path(r).stem, im))
    tops, bots = [], []
    for v in VIEWS:
        p = d / f"{v}.png"
        if not p.exists():
            continue
        im = Image.open(p).convert("RGBA")
        arr = np.array(im)
        al = arr[..., 3]
        ys, xs = np.nonzero(al >= 128)
        rgb = arr[..., :3].astype(np.float32)
        mx, mn = rgb.max(-1), rgb.min(-1)
        sat = (mx - mn) / np.maximum(mx, 1)
        skin = (al >= 200) & (rgb[..., 0] > rgb[..., 1]) & (rgb[..., 1] > rgb[..., 2]) & (sat > 0.25) & (sat < 0.65) \
            & (mx > 60)
        stats[v] = {"size": list(im.size), "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                    "height_frac": round((ys.max() - ys.min() + 1) / im.size[1], 3),
                    "aura_px": int(((al > 0) & (al < 16)).sum()),
                    "skin_rgb": [round(float(c)) for c in rgb[skin].mean(0)] if skin.any() else None}
        tops.append(ys.min() / im.size[1])
        bots.append(ys.max() / im.size[1])
        tiles.append((v, im))
    ims = []
    for name, im in tiles:
        s = H / im.size[1]
        im2 = im.resize((round(im.size[0] * s), H), Image.LANCZOS)
        bg = Image.new("RGBA", im2.size, (128, 128, 128, 255))
        bg.alpha_composite(im2)
        dr = ImageDraw.Draw(bg)
        dr.text((4, 4), name, fill=(255, 255, 0, 255))
        ims.append(bg)
    w = sum(i.size[0] for i in ims) + 8 * (len(ims) - 1)
    sheet = Image.new("RGBA", (w, H), (60, 60, 60, 255))
    x = 0
    for i in ims:
        sheet.paste(i, (x, 0))
        x += i.size[0] + 8
    dr = ImageDraw.Draw(sheet)
    x0 = sum(i.size[0] + 8 for i in ims[:len(a.ref)])
    for f in (np.mean(tops), np.mean(bots)):
        y = round(f * H)
        dr.line([(x0, y), (w, y)], fill=(255, 0, 0, 255), width=1)
    sheet.convert("RGB").save(a.out)
    (d / "head_gate.json").write_text(json.dumps(stats, indent=1) + "\n")
    for v, s in stats.items():
        print(v, s)
    print("sheet", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
