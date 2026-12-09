#!/usr/bin/env python3
"""Placeholder pictures for lane P's set pieces until lane T delivers its own (T0-7 fault tag art; the Fall's snow
column). Written to textures/; each set-piece script embeds them. Run: python3 setpieces/_textures.py

- fault_tag_base.png (256 x 320): the enamel plate, bone white with a verdigris rim, a stamped broken ring;
- fault_tag_emit.png: black but for the lamp's disc (cyan), the plate's emissive map;
- snow_column.png (512 x 1024, RGBA): soft flakes and streaks on transparent, tiling in both directions.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'textures')

BONE = (226, 219, 198)
VERDIGRIS = (74, 140, 122)
STAMP = (92, 84, 72)
CYAN = (90, 236, 255)


def fault_tag():
    w, h = 256, 320
    img = Image.new('RGB', (w, h), BONE)
    d = ImageDraw.Draw(img)
    # Verdigris rim 14 px, rounded corners.
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, outline=VERDIGRIS, width=16)
    d.rounded_rectangle([18, 18, w - 19, h - 19], radius=14, outline=(200, 192, 170), width=3)
    # The stamped broken ring, low middle; the lamp sits at the top middle (u 0.5, v 0.18).
    cx, cy, r = w // 2, int(h * 0.60), 64
    for a0, a1 in ((20, 160), (200, 330)):
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=STAMP, width=14)
    d.line([cx + 30, cy - 70, cx - 10, cy - 10, cx + 20, cy + 20, cx - 25, cy + 72], fill=STAMP, width=6)
    # Lamp socket ring.
    lx, ly = w // 2, int(h * 0.18)
    d.ellipse([lx - 30, ly - 30, lx + 30, ly + 30], fill=(170, 150, 110))
    d.ellipse([lx - 21, ly - 21, lx + 21, ly + 21], fill=(60, 120, 130))
    # Light wear.
    rng = np.random.default_rng(25)
    a = np.asarray(img).astype(np.float32)
    a *= (1.0 - 0.06 * rng.random((h, w, 1)))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img.save(os.path.join(OUT, 'fault_tag_base.png'))
    emit = Image.new('RGB', (w, h), (0, 0, 0))
    e = ImageDraw.Draw(emit)
    e.ellipse([lx - 21, ly - 21, lx + 21, ly + 21], fill=CYAN)
    emit = emit.filter(ImageFilter.GaussianBlur(1.5))
    emit.save(os.path.join(OUT, 'fault_tag_emit.png'))


def snow():
    """Sparse sparkling flakes on transparent (the column in f03_the_fall is thin and see-through), tiling."""
    w, h = 256, 1024
    rng = random.Random(1011)
    layer = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(layer)
    for _ in range(260):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.choice((1.5, 2.0, 2.5, 3.5))
        streak = rng.uniform(1, 5)
        a = int(rng.uniform(110, 255))
        for dx in (-w, 0, w):
            for dy in (-h, 0, h):
                d.ellipse([x + dx - r, y + dy - r - streak, x + dx + r, y + dy + r + streak], fill=a)
    layer = layer.filter(ImageFilter.GaussianBlur(0.8))
    alpha = np.asarray(layer).astype(np.uint8)
    rgb = np.full((h, w, 3), (232, 242, 255), np.uint8)
    Image.fromarray(np.dstack([rgb, alpha]), 'RGBA').save(os.path.join(OUT, 'snow_column.png'))


os.makedirs(OUT, exist_ok=True)
fault_tag()
snow()
print('textures written', sorted(os.listdir(OUT)))
