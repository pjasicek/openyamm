#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, succubus review r1): 04_right's horns are 45-60 px taller and more upright than
in every other view. They are replaced by 03_left's horns mirrored:

- 03 is mirrored left-right and aligned to 04 by the face profile (the front-most alpha x per row over the face rows),
  searching a vertical and horizontal shift;
- inside REGION (04 coordinates: the horns and the crown of the hair above the forehead, the face kept), 04 becomes the
  aligned mirror of 03, colour and alpha, blended over FEATHER px at the region's edge (in the hair).
The original goes to raw/pre_horn_fix/04_right.png.

    l1_succubus_horns.py [--probe]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_succubus_claude/references_hd")
FACE_ROWS = (240, 330)           # 04's face rows (forehead to chin), for the alignment
# 04: everything above the crown line behind the face, and above the forehead over the face
REGION = [(300, 0), (760, 0), (760, 205), (600, 205), (575, 225), (540, 250), (470, 262), (420, 262), (300, 262)]
FEATHER = 8
SEAM_Y = 262                     # the region's bottom edge behind the head
WARP_ROWS = (222, 272)           # rows whose back-of-hair edge is stretched to 04's
WARP_BAND = 45                   # px behind the pasted hair edge that the stretch spans (the horn roots stay unstretched)


def front_x(a, rows):
    out = []
    for y in range(*rows):
        xs = np.where(a[y])[0]
        out.append(xs[-1] if len(xs) else -1)
    return np.array(out)


def main() -> None:
    keep = R / "raw/pre_horn_fix"
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / "04_right.png").exists():
        shutil.copy2(R / "04_right.png", keep / "04_right.png")
    p4 = np.asarray(Image.open(keep / "04_right.png").convert("RGBA")).astype(np.float32)
    m3 = np.asarray(Image.open(R / "03_left.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)).astype(np.float32)
    a4, a3 = p4[..., 3] > 127, m3[..., 3] > 127
    f4 = front_x(a4, FACE_ROWS)
    best = None
    for dy in range(-80, 81):
        f3 = front_x(a3, (FACE_ROWS[0] - dy, FACE_ROWS[1] - dy))
        ok = (f3 >= 0) & (f4 >= 0)
        d = f4[ok] - f3[ok]
        dx = int(np.round(np.median(d)))
        err = np.abs(d - dx).mean()
        if best is None or err < best[0]:
            best = (err, dx, dy)
    err, dx, dy = best
    print(f"align mirrored 03 -> 04: dx {dx:+d} dy {dy:+d} (profile error {err:.1f} px)")
    if "--probe" in sys.argv:
        return
    h, w = a4.shape
    sh = np.zeros_like(m3)
    ys0, ys1 = max(0, dy), min(h, h + dy)
    xs0, xs1 = max(0, dx), min(w, w + dx)
    sh[ys0:ys1, xs0:xs1] = m3[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    # 04's hair reaches 10-17 px further back than 03's: stretch the back of the pasted hair row by row (anchored at
    # WARP_BAND px inside the edge) so its back edge meets 04's at the seam, fading to no stretch at WARP_ROWS[0]
    w0, w1 = WARP_ROWS
    for y in range(w0, w1 + 1):
        xs4 = np.where(a4[y])[0]
        xss = np.where(sh[y, :, 3] > 127)[0]
        if len(xs4) == 0 or len(xss) == 0:
            continue
        l4, l3 = xs4[0], xss[0]
        t = min(1.0, (y - w0) / max(SEAM_Y - w0, 1))
        e = l3 + t * (l4 - l3)
        anchor = l3 + WARP_BAND
        if abs(e - l3) < 0.5 or e >= anchor - 5:
            continue
        x = np.arange(w, dtype=np.float32)
        src = x.copy()
        span = (x >= min(e, l3) - 3) & (x < anchor)
        # target x in [e, anchor] reads source in [l3, anchor]
        src[span] = l3 + (x[span] - e) * (anchor - l3) / (anchor - e)
        row = sh[y].copy()
        for c in range(4):
            sh[y, :, c] = np.interp(src, np.arange(w), row[:, c], left=0, right=0)
    poly = Image.new("L", (w, h), 0)
    ImageDraw.Draw(poly).polygon(REGION, fill=255)
    m = np.asarray(poly.filter(ImageFilter.GaussianBlur(FEATHER / 2))).astype(np.float32)[..., None] / 255.0
    # premultiplied blend, so a horn fading in over background keeps its colour
    pa, sa = p4[..., 3:4] / 255.0, sh[..., 3:4] / 255.0
    oa = pa * (1 - m) + sa * m
    orgb = (p4[..., :3] * pa * (1 - m) + sh[..., :3] * sa * m) / np.maximum(oa, 1e-6)
    out = np.dstack([orgb, oa * 255.0])
    out[out[..., 3] < 0.5, :3] = 0
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(R / "04_right.png")
    print("04_right.png: horns from 03 mirrored")


main()
