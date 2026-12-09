#!/usr/bin/env python3
"""C-08 Hatch Warden: compose the Meshy 4K paint on the pod's locked layout (kr_shared/compose_paint.py). Regions of
the palette family `turrets` (shell, fittings): a piece whose texels are mostly verdigris bronze (hue 95-220 with
saturation >= 0.12, or dark: value < 0.42) is fittings (the base ring, collars, eye rim, barrels, feet), the rest
shell (the bone-white pod).

    scripts/compose.py <layout> <job>
"""
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402


def regions_of(c):
    hue, sat, val, covered = c['hue'], c['sat'], c['val'], c['covered']
    bronze_px = ((hue >= 95) & (hue <= 220) & (sat >= 0.12)) | (val < 0.42)
    share, piece_of_texel = compose_paint.piece_stat(c, bronze_px)
    fittings = covered & (share > 0.5)[np.where(covered, piece_of_texel, 0)]
    return [covered & ~fittings, fittings]


if __name__ == '__main__':
    layout, job = sys.argv[1:3]
    compose_paint.main(PROJECT, layout, job, 'Turret_Pod', 'turrets', ['kr_hatch_warden'], regions_of)
