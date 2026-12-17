#!/usr/bin/env python3
"""landmarks.py <base_front> <view_front> <out_prefix> name:x0,y0,x1,y1 ...

Independent landmark offset check (reviewer 1): for each feature box of the base, find the shift (dx, dy) within
+-R px that best matches the base box's luminance-gradient patch in the view (normalised cross-correlation), on
two signals: gradient magnitude and dark-feature map (inverted luminance, blurred). Also writes crops of base and
view side by side with a grid, and a 50/50 blend crop.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

R = 40


def prep(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    g = Image.alpha_composite(bg, im).convert("L")
    a = np.asarray(g.filter(ImageFilter.GaussianBlur(2))).astype(np.float32)
    gy, gx = np.gradient(a)
    dark = 255.0 - np.asarray(g.filter(ImageFilter.GaussianBlur(4))).astype(np.float32)
    return im, np.hypot(gx, gy), dark


def ncc(a, b):
    a = a - a.mean()
    b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d else 0.0


def best(sb, sv, box):
    x0, y0, x1, y1 = box
    patch = sb[y0:y1, x0:x1]
    top = (-2.0, 0, 0)
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            c = ncc(patch, sv[y0 + dy:y1 + dy, x0 + dx:x1 + dx])
            if c > top[0]:
                top = (c, dx, dy)
    return top


def main():
    bpath, vpath, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    bim, bg_, bd = prep(bpath)
    vim, vg, vd = prep(vpath)
    boxes = {}
    for arg in sys.argv[4:]:
        n, c = arg.split(":")
        boxes[n] = tuple(int(v) for v in c.split(","))
    for n, box in boxes.items():
        cg, gx, gy = best(bg_, vg, box)
        cd, dx, dy = best(bd, vd, box)
        print(f"  {n}: grad dx {gx:+d} dy {gy:+d} (ncc {cg:.2f}); dark dx {dx:+d} dy {dy:+d} (ncc {cd:.2f})")
    xs = [b[0] for b in boxes.values()] + [b[2] for b in boxes.values()]
    ys = [b[1] for b in boxes.values()] + [b[3] for b in boxes.values()]
    crop = (min(xs) - 60, min(ys) - 60, max(xs) + 60, max(ys) + 60)
    grey = Image.new("RGBA", bim.size, (128, 128, 128, 255))
    bc = Image.alpha_composite(grey, bim).crop(crop).convert("RGB")
    vc = Image.alpha_composite(grey, vim).crop(crop).convert("RGB")
    w, h = bc.size
    side = Image.new("RGB", (w * 2 + 10, h), (0, 0, 0))
    side.paste(bc, (0, 0))
    side.paste(vc, (w + 10, 0))
    d = ImageDraw.Draw(side)
    for off in (0, w + 10):
        for y in range(0, h, 25):
            d.line([(off, y), (off + w, y)], fill=(0, 255, 0) if (y + crop[1]) % 100 == 0 else (0, 110, 0))
        for n, (x0, y0, x1, y1) in boxes.items():
            d.rectangle([off + x0 - crop[0], y0 - crop[1], off + x1 - crop[0], y1 - crop[1]], outline=(255, 255, 0))
    side.save(outp + "_side.png")
    Image.blend(bc, vc, 0.5).save(outp + "_blend.png")


if __name__ == "__main__":
    main()
