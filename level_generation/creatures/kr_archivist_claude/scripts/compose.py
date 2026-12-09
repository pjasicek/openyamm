#!/usr/bin/env python3
"""C-10 Archivist: compose the Meshy 4K paint on the locked layout (kr_shared/compose_paint.py). Regions of the
palette family `great_machines` (shell, fittings), texel by texel: the glass tubes and the seeds inside them (pale
green glass: hue 60-170 with value >= 0.45; the golden seeds: hue 30-58, saturation >= 0.5, value >= 0.45) and the moss
(hue 55-110, saturation >= 0.4, value 0.2-0.45) stay out of both regions and keep their paint in every skin; shell is
where more than 40 % of a 25-texel window is light cream (value >= 0.55, saturation < 0.35: the dome's glazed
ceramic); the rest is fittings (the verdigris hub, arms, joints, lantern neck and tube caps).

    scripts/compose.py <layout> <job>
"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402

SKINS = ['kr_archivist']


def regions_of(c):
    hue, sat, val, covered = c['hue'], c['sat'], c['val'], c['covered']
    cover = covered.astype(np.float32)
    glass = (hue >= 60) & (hue <= 170) & (val >= 0.45) & (sat < 0.5)
    seeds = (hue >= 30) & (hue <= 58) & (sat >= 0.5) & (val >= 0.45)
    moss = (hue >= 55) & (hue <= 110) & (sat >= 0.4) & (val >= 0.2) & (val < 0.45)
    keep = covered & (glass | seeds | moss)
    cream = (covered & (val >= 0.55) & (sat < 0.35) & ~keep).astype(np.float32)
    near = uniform_filter(cream, 25) / np.maximum(uniform_filter(cover, 25), 1e-3)
    shell = covered & ~keep & (near > 0.4)
    return [shell, covered & ~keep & ~shell]


if __name__ == '__main__':
    layout, job = sys.argv[1:3]
    compose_paint.main(PROJECT, layout, job, 'Archivist_Body', 'great_machines', SKINS, regions_of)
