#!/usr/bin/env python3
"""C-14 Sower: compose the Meshy 4K paint on the tripod's locked layout (kr_shared/compose_paint.py). Regions of the
palette family `sowers` (shell, fittings, moss), texel by texel: moss is the fern green (hue 55-100, saturation
>= 0.45, value >= 0.30); the seeds and the bowl's soil (blobs where more than 60 % of a 15-texel window is red-brown:
hue up to 38, saturation >= 0.55) stay out of every region and keep their paint in all tiers; shell is where more
than 40 % of a 25-texel window is light cream (value >= 0.45, saturation < 0.55, hue 20-60: the ceramic plates with
their crackle and grime); the rest is fittings (the verdigris neck rings, hip collars, foot tips, eye rim and
underside works).

    scripts/compose.py <layout> <job>
"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402

SKINS = ['kr_sower_a', 'kr_sower_b', 'kr_sower_c']


def regions_of(c):
    hue, sat, val, covered = c['hue'], c['sat'], c['val'], c['covered']
    moss = covered & (hue >= 55) & (hue <= 100) & (sat >= 0.45) & (val >= 0.30)
    cover = covered.astype(np.float32)
    brown_px = (covered & (hue <= 38) & (sat >= 0.55) & (val >= 0.12)).astype(np.float32)
    brown = covered & (uniform_filter(brown_px, 15) / np.maximum(uniform_filter(cover, 15), 1e-3) > 0.6)
    cream = (covered & (val >= 0.45) & (sat < 0.55) & (hue >= 20) & (hue <= 60) & ~moss).astype(np.float32)
    near = uniform_filter(cream, 25) / np.maximum(uniform_filter(cover, 25), 1e-3)
    shell = covered & ~moss & ~brown & (near > 0.4)
    return [shell, covered & ~moss & ~brown & ~shell, moss]


if __name__ == '__main__':
    layout, job = sys.argv[1:3]
    compose_paint.main(PROJECT, layout, job, 'Sower_Body', 'sowers', SKINS, regions_of)
