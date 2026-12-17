#!/usr/bin/env python3
"""Lane L1 gate sheet for prop masters: row 1 Maestro's sheet(s), row 2 the prop masters over grey, same height.

    prop_sheet.py <out.png> --native <png> [<png> ...] --masters <png> [<png> ...] [--h 600]
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--native", nargs="+", required=True)
ap.add_argument("--masters", nargs="+", required=True)
ap.add_argument("--h", type=int, default=600)
args = ap.parse_args()


def row(paths, h):
    ims = []
    for p in paths:
        im = Image.open(p).convert("RGBA")
        k = h / im.height
        im = im.resize((round(im.width * k), h), Image.LANCZOS)
        bg = Image.new("RGBA", im.size, (150, 150, 150, 255))
        bg.alpha_composite(im)
        d = ImageDraw.Draw(bg)
        d.text((6, 4), Path(p).name, fill=(0, 0, 0, 255))
        ims.append(bg)
    r = Image.new("RGBA", (sum(i.width for i in ims) + 6 * len(ims), h), (90, 90, 90, 255))
    x = 0
    for i in ims:
        r.alpha_composite(i, (x, 0))
        x += i.width + 6
    return r


r1 = row(args.native, args.h // 2)
r2 = row(args.masters, args.h)
sheet = Image.new("RGB", (max(r1.width, r2.width), r1.height + r2.height + 6), (90, 90, 90))
sheet.paste(r1.convert("RGB"), (0, 0))
sheet.paste(r2.convert("RGB"), (0, r1.height + 6))
sheet.save(args.out)
print(args.out, sheet.size)
