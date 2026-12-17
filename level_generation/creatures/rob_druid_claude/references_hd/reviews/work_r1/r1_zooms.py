#!/usr/bin/env python3
"""Zoom crops on black: B 03 edge halo vs base 03, and the pouch area in each tier's 01/02/04 vs base."""
from pathlib import Path

from PIL import Image

P = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_claude/references_hd")
W = P / "reviews" / "work_r1"


def on(img, bg):
    c = Image.new("RGBA", img.size, bg)
    c.alpha_composite(img.convert("RGBA"))
    return c.convert("RGB")


def row(paths, box, scale, bg=(0, 0, 0, 255)):
    tiles = [on(Image.open(p).crop(box), bg) for p in paths]
    tiles = [t.resize((int(t.width * scale), int(t.height * scale)), Image.LANCZOS) for t in tiles]
    s = Image.new("RGB", (sum(t.width + 6 for t in tiles), tiles[0].height), (255, 255, 255))
    x = 0
    for t in tiles:
        s.paste(t, (x, 0))
        x += t.width + 6
    return s


row([B / "03_left.png", P / "tier_b/03_left.png", P / "tier_c/03_left.png"], (380, 250, 680, 700), 1.0).save(
    W / "zoom_03_halo_base_B_C.png")
for v, box in (("01_front.png", (300, 600, 480, 800)), ("02_back.png", (560, 600, 720, 800)),
               ("04_right.png", (380, 600, 660, 820))):
    row([B / v, P / v, P / "tier_b" / v, P / "tier_c" / v], box, 1.5, (120, 120, 120, 255)).save(
        W / f"zoom_pouch_{v}")
