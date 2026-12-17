#!/usr/bin/env python3
"""Gate sheet for the bear's HD masters (no native sprite exists, so the brief's checklist replaces Maestro's row).

Row 1: the five masters at one scale in the usual order (01 front, 00 three-quarter, 04 right, 03 left, 02 back),
       each with its paw floor line (lowest opaque row) drawn in red and the canvas/alpha check printed under it.
Row 2: consistency overlays (second view scaled to the first one's height): 04 right against 03 left mirrored, 01 front against 02 back mirrored (grey both, red only
       the first, blue only the second; the IoU of the two alpha masks, bottoms aligned), and the look checklist.

    bear_gate_sheet.py <references_hd dir> [--out <png>] [--scale 0.5]
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ORDER = ["01_front.png", "00_three_quarter.png", "04_right.png", "03_left.png", "02_back.png"]
BG = (150, 150, 150, 255)
LABEL_H = 44
CHECKS = [
    "Brief checks (CODEX_BRIEF.md):",
    "- big brown grizzly-type bear, shoulder hump highest",
    "- dished face, small round ears, black nose",
    "- mouth closed or slightly open",
    "- 4 legs, paws on one floor line, legs separated",
    "- 5 toes, dark claws visible on front paws",
    "- brown fur, lighter frosted tips on hump/back,",
    "  darker legs, darker muzzle; no equipment",
    "- same pose/proportions in all five views",
    "- 03 faces image left, 04 faces image right",
    "- true alpha, 1536x1024, nothing cropped",
]


def font(size):
    for name in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def check(path):
    im = Image.open(path)
    rgba = im.convert("RGBA")
    a = np.array(rgba.getchannel("A"))
    clear = float((a == 0).mean())
    semi = float(((a > 0) & (a < 250)).mean())
    corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
    ys, xs = np.nonzero(a > 16)
    margins = (int(xs.min()), int(ys.min()), int(a.shape[1] - 1 - xs.max()), int(a.shape[0] - 1 - ys.max()))
    cropped = min(margins) <= 2
    solid = a > 128
    sy, sx = np.nonzero(solid)
    bw, bh = int(sx.max() - sx.min() + 1), int(sy.max() - sy.min() + 1)
    text = (f"bbox {bw}x{bh} w/h {bw / bh:.3f} floor y {int(sy.max())} | {im.size[0]}x{im.size[1]} {im.mode} "
            f"clear {clear:.2f} corners {corners} margins {margins}{' CROPPED?' if cropped else ''}")
    print(f"  {Path(path).name}: {text} semi {semi:.3f}")
    return rgba, text, int(ys.max())


def paw_strip(im, frac=0.24):
    """The bottom part of the figure's alpha bbox at full resolution, over grey (toe and claw counts)."""
    a = np.array(im.getchannel("A")) > 128
    ys, xs = np.nonzero(a)
    y0 = int(ys.max() - (ys.max() - ys.min()) * frac)
    box = (int(xs.min()) - 10, y0, int(xs.max()) + 10, int(ys.max()) + 10)
    crop = im.crop(box)
    bg = Image.new("RGBA", crop.size, (128, 128, 128, 255))
    bg.alpha_composite(crop)
    return bg


def mask(im):
    return np.array(im.getchannel("A")) > 128


def bottom_aligned(m, h, w):
    ys, xs = np.nonzero(m)
    crop = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.zeros((h, w), bool)
    ch, cw = crop.shape
    x0 = (w - cw) // 2
    out[h - 10 - ch:h - 10, x0:x0 + cw] = crop[:, :min(cw, w - x0)]
    return out


def height_matched(b, a):
    """b's alpha bbox scaled to a's bbox height (views differ in scale; compare shape, not size)."""
    ys_a = np.nonzero(a)[0]
    ha = int(ys_a.max() - ys_a.min() + 1)
    ys, xs = np.nonzero(b)
    crop = b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = ha / crop.shape[0]
    im = Image.fromarray(crop.astype(np.uint8) * 255).resize((max(1, round(crop.shape[1] * s)), ha), Image.NEAREST)
    return np.array(im) > 128


def overlay(a, b):
    b = height_matched(b, a)
    h, w = a.shape[0] + 40, max(a.shape[1], b.shape[1]) + 40
    ma, mb = bottom_aligned(a, h, w), bottom_aligned(b, h, w)
    iou = (ma & mb).sum() / max(1, (ma | mb).sum())
    img = np.zeros((h, w, 4), np.uint8)
    img[ma & mb] = (110, 110, 110, 255)
    img[ma & ~mb] = (220, 30, 30, 255)
    img[~ma & mb] = (30, 60, 230, 255)
    return Image.fromarray(img), iou


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("masters")
    ap.add_argument("--out")
    ap.add_argument("--scale", type=float, default=0.5)
    args = ap.parse_args()
    d = Path(args.masters)
    print(f"masters {d}")
    loaded = {n: check(d / n) for n in ORDER if (d / n).exists()}
    w0, h0 = next(iter(loaded.values()))[0].size
    cw, ch = round(w0 * args.scale), round(h0 * args.scale)

    row1 = Image.new("RGBA", (cw * 5, ch + LABEL_H + 30), BG)
    dr = ImageDraw.Draw(row1)
    for i, n in enumerate(ORDER):
        dr.text((i * cw + 8, 6), n[:-4], fill=(0, 0, 0, 255), font=font(28))
        if n not in loaded:
            continue
        im, text, floor = loaded[n]
        r = im.resize((cw, ch), Image.LANCZOS)
        row1.alpha_composite(r, (i * cw, LABEL_H))
        y = LABEL_H + round(floor * args.scale)
        dr.line([(i * cw, y), ((i + 1) * cw - 1, y)], fill=(220, 0, 0, 255), width=1)
        dr.text((i * cw + 4, LABEL_H + ch + 4), text[:46], fill=(0, 0, 0, 255), font=font(18))

    tiles = []
    pairs = [("04_right.png", "03_left.png", "04 right (red) vs 03 left mirrored (blue), height-matched"),
             ("01_front.png", "02_back.png", "01 front (red) vs 02 back mirrored (blue), height-matched")]
    for a, b, title in pairs:
        if a in loaded and b in loaded:
            t, iou = overlay(mask(loaded[a][0]), mask(ImageOps.mirror(loaded[b][0])))
            print(f"  overlay {title}: IoU {iou:.3f}")
            tiles.append((t, f"{title}  IoU {iou:.3f}"))
    row2 = Image.new("RGBA", (cw * 5, ch + LABEL_H), BG)
    dr2 = ImageDraw.Draw(row2)
    for i, (t, title) in enumerate(tiles):
        s = min((cw * 2 - 20) / t.width, ch / t.height)
        r = t.resize((round(t.width * s), round(t.height * s)), Image.NEAREST)
        row2.alpha_composite(r, (i * cw * 2, LABEL_H))
        dr2.text((i * cw * 2 + 8, 6), title, fill=(0, 0, 0, 255), font=font(22))
    for k, line in enumerate(CHECKS):
        dr2.text((cw * 4 + 8, LABEL_H + k * 26), line, fill=(0, 0, 0, 255), font=font(17))

    # Row 3: paws at full resolution (toe/claw counts, paw direction in the back view).
    strips = [(n, paw_strip(loaded[n][0])) for n in ("01_front.png", "02_back.png", "00_three_quarter.png")
              if n in loaded]
    gap = 20
    row3 = Image.new("RGBA", (row1.width, max(s.height for _, s in strips) + LABEL_H), BG)
    dr3 = ImageDraw.Draw(row3)
    x = 0
    for n, s in strips:
        if x + s.width > row3.width:
            s = s.resize((row3.width - x, round(s.height * (row3.width - x) / s.width)), Image.LANCZOS)
        row3.alpha_composite(s, (x, LABEL_H))
        dr3.text((x + 8, 6), f"{n[:-4]} paws, full resolution", fill=(0, 0, 0, 255), font=font(24))
        x += s.width + gap

    sheet = Image.new("RGBA", (row1.width, row1.height + row2.height + row3.height + 12), (90, 90, 90, 255))
    sheet.alpha_composite(row1, (0, 0))
    sheet.alpha_composite(row2, (0, row1.height + 6))
    sheet.alpha_composite(row3, (0, row1.height + row2.height + 12))
    out = Path(args.out) if args.out else d / "gate_sheet.png"
    sheet.convert("RGB").save(out)
    print(f"wrote {out} {sheet.size}")


if __name__ == "__main__":
    main()
