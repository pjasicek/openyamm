#!/usr/bin/env python3
"""Silhouette cards for Kore's species (Kore has no sprites; prepare.py reads a card's alpha as the crown envelope
and review.py shows it beside the model). Writes silhouettes/<id>.png (512 tall, RGBA):

- cypress, poplar: drawn here from a profile (an Italian cypress is a narrow flame widest a third up; a Lombardy
  poplar a slightly wider column with a rounded tip), filled with the species colour, a ragged edge of sprays;
- broadleaf: a stand-in envelope from MM8's restored x2 sprites (assets_legacy, archived 2026-10-16): tree17
  squeezed to 0.8 of its width (Kore's broadleaf is 800 across at 900 tall). To be replaced by a Codex-painted card
  (paint_silhouettes.py) when the species is finished;
- blossom, willow: Codex-painted cards (paint_silhouettes.py), not written here.
Usage: make_silhouettes.py"""
import math, os
import numpy as np
from PIL import Image, ImageFilter
import common

OUT = common.SILHOUETTES
LEGACY = os.path.join(common.REPO, 'assets_legacy', 'decorations_x2_mm8_20261016')


def drawn(name, half_width, peak, top_power, base_power, trunk, rgb, seed):
    H, W = 512, 256
    rng = np.random.default_rng(seed)
    a = np.zeros((H, W), np.float32)
    rows = np.arange(H)
    t = 1.0 - rows / (H - 1)                      # 0 at the foot, 1 at the tip
    edge = np.convolve(rng.normal(0, 1, H + 16), np.ones(9) / 9, mode='same')[8:-8]
    for y in range(H):
        tt = t[y]
        if tt < trunk:
            hw = 0.012
        else:
            u = (tt - trunk) / (1 - trunk)
            a_, b_ = top_power, base_power
            shape = (u ** b_) * ((1 - u) ** a_) / ((peak ** b_) * ((1 - peak) ** a_))
            hw = half_width * shape * (1 + 0.06 * edge[y])
        cols = np.abs(np.arange(W) - W / 2 + 0.5) / H
        a[y] = cols <= hw
    img = np.zeros((H, W, 4), np.uint8)
    img[..., :3] = rgb
    img[..., 3] = (a * 255).astype(np.uint8)
    im = Image.fromarray(img, 'RGBA')
    alpha = im.getchannel('A').filter(ImageFilter.GaussianBlur(0.8))
    im.putalpha(alpha.point(lambda v: 255 if v > 127 else 0))
    im.save(os.path.join(OUT, f'{name}.png'))
    print('SILHOUETTE', name, im.getbbox())


def borrowed(name, sprite, squeeze=1.0):
    im = Image.open(os.path.join(LEGACY, sprite)).convert('RGBA')
    im = im.crop(im.getbbox())
    if squeeze != 1.0:
        im = im.resize((max(1, int(im.width * squeeze)), im.height), Image.LANCZOS)
    pad = Image.new('RGBA', (im.width + 8, im.height + 4), (0, 0, 0, 0))
    pad.alpha_composite(im, (4, 4))
    pad.save(os.path.join(OUT, f'{name}.png'))
    print('SILHOUETTE', name, 'from', sprite, pad.size)


os.makedirs(OUT, exist_ok=True)
# Cypress: 1,152 tall, ~224 across: half-width 0.097 of the height at its widest (a third up), trunk to 3 %.
drawn('cypress', 0.097, 0.33, 0.78, 0.38, 0.03, (52, 72, 36), 1152)
# Lombardy poplar: ~1,100 tall, ~260 across: widest a little under half way, rounder tip, trunk to 5 %.
drawn('poplar', 0.118, 0.42, 0.55, 0.45, 0.05, (92, 118, 52), 1100)
borrowed('broadleaf', 'tree17_p337.png', 0.8)
# blossom and willow: Codex-painted cards since 2026-12-05 (paint_silhouettes.py; the MM8 stand-ins they replaced,
# tree62c and tree59, are kept in silhouettes/stand_in_mm8/), so this script no longer writes them.
