#!/usr/bin/env python3
"""Lane L1, 2026-12-10: place the Plague Zombie part views where each part sits in the same view of the drawn body
(review round 1: helmet ~1.4x, boot 1.44-2.2x, shirt 1.04-1.5x too large, and differing between views).

Landmarks on the body were read by Claude from 20 px grid crops of unconformed/<view> (rise_of_baa/work_l1/zh_*,
zb_*, zs_*, z00_*); the part's own landmarks are measured from its alpha:
- helmet: uniform scale, the brim width (the part's widest row) to the body's brim width; brim centre and cap top
  aligned;
- shirt: its alpha box (sleeve tip to sleeve tip, collar to hem) to the body's shirt box (scale x and y separately:
  the back view was drawn about 15 % narrower than the front);
- boot: height top-to-sole from the body's drawn boot; width so the shaft (the part's width just below its top) is
  as wide as the wider of the body's drawn boot top and the base's flared trouser hem plus 4 % (the boot must cover
  that hem); shaft-top centre and boot top aligned.
The part keeps its canvas (1024x1536); the original is kept as raw/preplace/<view>. Writes place.json beside the
parts and an overlay sheet (part over the body view) to the path given.

    l1_place_parts.py <overlay.png>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

Z = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd")
BODY = {"00_three_quarter.png": Z / "raw" / "preconform" / "00_three_quarter.png"}
for v in ("01_front.png", "02_back.png", "03_left.png", "04_right.png"):
    BODY[v] = Z / "unconformed" / v
# helmet: body brim x0, x1, cap top y (aligning the brim rows instead put the drawn brim underside over the eyes)
HELMET = {"00_three_quarter.png": (405, 608, 25), "01_front.png": (430, 598, 120), "03_left.png": (395, 603, 28)}
# shirt: body box x0, y0, x1, y1
SHIRT = {"00_three_quarter.png": (271, 243, 689, 700), "01_front.png": (303, 310, 703, 705),
         "02_back.png": (299, 270, 737, 642)}
# boot: body boot top y, sole y, top x0, x1, base hem width (0: not measurable, the legs overlap in a side view)
BOOT = {"00_three_quarter.png": (1118, 1468, 598, 716, 180), "01_front.png": (1100, 1448, 595, 708, 152),
        "03_left.png": (1150, 1462, 512, 652, 0)}


def load(p: Path) -> np.ndarray:
    return np.array(Image.open(p).convert("RGBA")).astype(np.float32)


def resample(img: np.ndarray, sx: float, sy: float, tx: float, ty: float) -> np.ndarray:
    """x' = sx*x + tx, y' = sy*y + ty, premultiplied, onto the same canvas."""
    h, w = img.shape[:2]
    pre = img.copy()
    pre[..., :3] *= pre[..., 3:4] / 255.0
    im = Image.fromarray(pre.clip(0, 255).astype(np.uint8), "RGBA")
    # PIL affine maps output -> input
    out = im.transform((w, h), Image.AFFINE, (1 / sx, 0, -tx / sx, 0, 1 / sy, -ty / sy), resample=Image.BICUBIC)
    o = np.array(out).astype(np.float32)
    a = o[..., 3:4]
    o[..., :3] = np.where(a > 0, o[..., :3] * 255.0 / np.maximum(a, 1), 0)
    o[o[..., 3] < 8] = 0
    return o.clip(0, 255).astype(np.uint8)


def source(part: str, view: str) -> Path:
    keep = Z / part / "raw" / "preplace" / view
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        Image.open(Z / part / view).save(keep)
    return keep


def place() -> list:
    rec = []
    for view, (bx0, bx1, btop) in HELMET.items():
        img = load(source("part_helmet", view))
        m = img[..., 3] >= 128
        widths = m.sum(axis=1)
        row = int(np.argmax(widths))
        xs = np.where(m[row])[0]
        px0, px1 = int(xs[0]), int(xs[-1]) + 1
        ptop = int(np.where(m.any(axis=1))[0][0])
        s = (bx1 - bx0) / (px1 - px0)
        tx = (bx0 + bx1) / 2 - s * (px0 + px1) / 2
        ty = btop - s * ptop
        rec.append(("part_helmet", view, s, s, tx, ty, {"brim_part": [px0, px1, row], "brim_body": [bx0, bx1],
                                                        "top_body": btop}))
    for view, (bx0, by0, bx1, by1) in SHIRT.items():
        img = load(source("part_shirt", view))
        m = img[..., 3] >= 128
        ys, xs = np.where(m)
        px0, py0, px1, py1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        sx, sy = (bx1 - bx0) / (px1 - px0), (by1 - by0) / (py1 - py0)
        rec.append(("part_shirt", view, sx, sy, bx0 - sx * px0, by0 - sy * py0,
                    {"box_part": [px0, py0, px1, py1], "box_body": [bx0, by0, bx1, by1]}))
    for view, (btop, bsole, bx0, bx1, hem) in BOOT.items():
        img = load(source("part_boot", view))
        m = img[..., 3] >= 128
        rows = np.where(m.any(axis=1))[0]
        ptop, psole = int(rows[0]), int(rows[-1]) + 1
        r = ptop + max(3, round(0.04 * (psole - ptop)))
        xs = np.where(m[r])[0]
        sx0, sx1 = int(xs[0]), int(xs[-1]) + 1
        sy = (bsole - btop) / (psole - ptop)
        need = max(bx1 - bx0, round(hem * 1.04))
        sx = need / (sx1 - sx0)
        tx = (bx0 + bx1) / 2 - sx * (sx0 + sx1) / 2
        ty = btop - sy * ptop
        rec.append(("part_boot", view, sx, sy, tx, ty, {"shaft_part": [sx0, sx1, r], "top_body": [bx0, bx1, btop],
                                                       "sole_body": bsole, "base_hem_width": hem,
                                                       "shaft_width_out": need}))
    return rec


def main() -> int:
    overlay = Path(sys.argv[1])
    rec = place()
    out = {}
    tiles = []
    for part, view, sx, sy, tx, ty, info in rec:
        img = load(Z / part / "raw" / "preplace" / view)
        placed = resample(img, sx, sy, tx, ty)
        tmp = (Z / part / view).with_suffix(".tmp.png")
        Image.fromarray(placed, "RGBA").save(tmp)
        tmp.replace(Z / part / view)
        out.setdefault(part, {})[view] = {"scale_x": round(sx, 4), "scale_y": round(sy, 4), "tx": round(tx, 1),
                                          "ty": round(ty, 1), "source": f"raw/preplace/{view}", **info}
        print(f"{part}/{view}: scale x {sx:.3f} y {sy:.3f} (part was {1 / sx:.2f}x / {1 / sy:.2f}x the body)")
        body = Image.open(BODY[view]).convert("RGBA")
        bg = Image.new("RGBA", body.size, (128, 128, 128, 255))
        bg.alpha_composite(body)
        pa = Image.fromarray(placed, "RGBA")
        ghost = pa.copy()
        ghost.putalpha(Image.fromarray((np.array(pa)[..., 3] * 0.6).astype(np.uint8)))
        bg.alpha_composite(ghost)
        edge = np.array(pa)[..., 3] >= 128
        from scipy import ndimage
        rim = edge & ~ndimage.binary_erosion(edge, iterations=2)
        arr = np.array(bg)
        arr[rim] = (0, 255, 0, 255)
        ys, xs = np.where(edge)
        pad = 40
        box = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(1024, xs.max() + pad), min(1536, ys.max() + pad))
        t = Image.fromarray(arr).crop(box).convert("RGB")
        k = 380 / t.height
        t = t.resize((max(1, round(t.width * k)), 380), Image.LANCZOS)
        ImageDraw.Draw(t).text((4, 4), f"{part} {view}", fill=(255, 255, 0))
        tiles.append(t)
    (Z / "part_place.json").write_text(json.dumps(out, indent=2) + "\n")
    sheet = Image.new("RGB", (sum(t.width for t in tiles) + 4 * len(tiles), 380), (0, 0, 0))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + 4
    sheet.save(overlay)
    print(overlay, sheet.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
