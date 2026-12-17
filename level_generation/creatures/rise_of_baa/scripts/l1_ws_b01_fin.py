#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, water spirit review r3): tier B's 01_front lost the right hip fin (image left)
that 00, 02 and 04 show; the left one (image right) is there. The left fin (polygon FIN) is mirrored about the
waist's centre line (x AXIS) and painted over the right hip inside the view's own alpha (the conformed outline),
feathered 2 px. The previous view goes to raw/pre_fin/01_front.png.

    l1_ws_b01_fin.py
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_b")
FIN = [(848, 474), (868, 474), (882, 500), (892, 540), (897, 580), (878, 582), (860, 540), (846, 500)]
AXIS2 = 1554    # x' = AXIS2 - x (waist centre 777)


def main() -> None:
    keep = R / "raw/pre_fin"
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / "01_front.png").exists():
        shutil.copy2(R / "01_front.png", keep / "01_front.png")
    im = Image.open(keep / "01_front.png").convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    mir = np.asarray(im.transpose(Image.FLIP_LEFT_RIGHT)).astype(np.float32)
    w = a.shape[1]
    shift = AXIS2 - (w - 1)    # the flipped image has x' = w-1-x; move it so x' = AXIS2 - x
    mir = np.roll(mir, shift, axis=1)
    poly = [(AXIS2 - x, y) for x, y in FIN]
    m = Image.new("L", (w, a.shape[0]), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[..., None] / 255.0
    m = m * (mir[..., 3:4] / 255.0)
    out = a.copy()
    out[..., :3] = a[..., :3] * (1 - m) + mir[..., :3] * m
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(R / "01_front.png")
    print(f"01_front.png: right hip fin painted from the left one mirrored, {int((m[..., 0] > 0.5).sum())} px")


main()
