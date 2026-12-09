#!/usr/bin/env python3
"""C-17 Mister: compose the Meshy 4K paint on the dome's locked layout (kr_shared/compose_paint.py). Regions of the
palette family `misters` (shell, fittings, moss). The paint came back warm (the verdigris olive grey, the dome tan),
so regions go by value and saturation rather than by hue, texel by texel (the Smart Topology pieces mix plates and
rings): moss is the saturated yellow-green (hue 45-75, saturation >= 0.72, value >= 0.35); shell is where more than
half of a 13-texel window is light cream (value >= 0.50, saturation < 0.65, hue 25-52: the dome's plates, their panel
lines and grime included); the rest is fittings (the rim ring, the bells and their pipes, the eye rim, the underside).
The ramps replace the paint's cast with the palette's colours.
The moss strands sampled at the layout (sample_small) carry the region of the surface beneath them.

    scripts/compose.py <layout> <job>
"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402

SKINS = ['kr_mister_a', 'kr_mister_b', 'kr_mister_c']


def regions_of(c):
    hue, sat, val, covered = c['hue'], c['sat'], c['val'], c['covered']
    moss = covered & (hue >= 45) & (hue <= 75) & (sat >= 0.72) & (val >= 0.35)
    cream = (covered & (val >= 0.50) & (sat < 0.65) & (hue >= 25) & (hue <= 52) & ~moss).astype(np.float32)
    # The share of cream in a 13-texel window of the same chart's texels: panel lines and grime inside a plate stay
    # shell, a bronze ring beside it stays fittings.
    near = uniform_filter(cream, 13) / np.maximum(uniform_filter(covered.astype(np.float32), 13), 1e-3)
    shell = covered & ~moss & (near > 0.5)
    return [shell, covered & ~moss & ~shell, moss]


if __name__ == '__main__':
    layout, job = sys.argv[1:3]
    compose_paint.main(PROJECT, layout, job, 'Mister_Body', 'misters', SKINS, regions_of)
