#!/usr/bin/env python3
"""Textures of xeen_statue_mermaid (D-201).

  compose.py body   the body's base colour from the bake (statue_mermaid.py --stage bake), through MM7 dec94's own
                    compose (../../mm7_3d/dressing/scripts/statue_compose.py, imported read only) with dec94's sprite
                    stone ramp pulled to grey: textures/statue_mermaid_{basecolor,normal,mr}.png, work/mermaid_texture.json
  compose.py tail   a tileable carved-scale stone for the tail: the MM7 batch's neutral stone tile (Poly Haven rock_01,
                    CC0) darkened in the grooves between overlapping scale rows, and a normal map from that relief:
                    textures/statue_mermaidtail_{basecolor,normal,mr}.png (u around the tail, v along it)
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MM7 = os.path.join(REPO, 'level_generation', 'decorations', 'mm7_3d', 'dressing')
sys.path.insert(0, os.path.join(MM7, 'scripts'))
import statue_compose as sc  # noqa: E402

TEX = os.path.join(HERE, 'textures')
WORK = os.path.join(HERE, 'work')
GREY = 0.3                                  # how much of dec94's warm sprite colour stays (0 = luminance only)


def body():
    sc.WORK, sc.TEX = WORK, TEX
    sc.SPECS['mermaid'] = dict(sc.SPECS['dec94'])
    original = sc.sprite_pixels

    def grey_pixels(names, gold, rows=1.0):
        p = original(names, gold, rows)
        lum = (p @ sc.LUMA)[:, None]
        return lum + (p - lum) * GREY
    sc.sprite_pixels = grey_pixels
    sc.compose('mermaid')


def tail(size=512, across=10, rows=4):
    """Overlapping scales: `across` per tile around the tail, `rows` per tile along it, every other row offset by
    half a scale. Each scale is a rounded arc whose free edge points down the tail (toward +v)."""
    stone = np.asarray(Image.open(os.path.join(MM7, 'textures', 'statue_stone_basecolor.png')).convert('RGB')
                       .resize((size, size), Image.LANCZOS), np.float32) / 255
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    height = np.zeros((size, size), np.float32)
    for r in range(-1, rows + 1):
        offset = 0.5 if r % 2 else 0.0
        cy = (r + 0.5) / rows
        for c in range(-1, across + 1):
            cx = (c + offset + 0.5) / across
            dx = ((xx - cx + 0.5) % 1.0 - 0.5) * across
            dy = ((yy - cy + 0.5) % 1.0 - 0.5) * rows
            d = np.sqrt(dx * dx + (dy * 1.1) ** 2)
            inside = (d < 0.75) & (dy > -0.6)
            # a dome rising toward the free edge, which lies over the next row's base
            h = np.where(inside, np.clip(1 - d / 0.75, 0, 1) ** 0.6 * (0.5 + 0.5 * np.clip(dy + 0.6, 0, 1.2) / 1.2), 0)
            height = np.maximum(height, h)
    groove = 1.0 - np.clip(1.0 - height * 3.0, 0, 1)        # 0 in the grooves, 1 on the scales
    base = stone * (0.62 + 0.38 * groove[..., None]) * (0.92 + 0.12 * height[..., None])
    base = 0.5 + (base - base.mean()) + (stone.mean() - 0.5)
    sc.save(os.path.join(TEX, 'statue_mermaidtail_basecolor.png'), base)
    gy, gx = np.gradient(height * 6.0)
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)             # OpenGL convention (+y up in the image's v)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    sc.save(os.path.join(TEX, 'statue_mermaidtail_normal.png'), n * 0.5 + 0.5)
    mr = np.zeros((size // 2, size // 2, 3), np.float32); mr[..., 1] = 0.85
    sc.save(os.path.join(TEX, 'statue_mermaidtail_mr.png'), mr)


if __name__ == '__main__':
    os.makedirs(TEX, exist_ok=True)
    {'body': body, 'tail': tail}[sys.argv[1]]()
