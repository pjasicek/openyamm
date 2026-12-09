#!/usr/bin/env python3
"""C-07 Arborist: compose the Meshy 4K paint on its locked layout (kr_shared/compose_paint.py). Regions of the palette
family `arborists` (shell, fittings, moss):

    moss      the paint's yellow-green (hue 50-105, saturation >= 0.30), on any piece; a piece more than half moss is
              moss throughout (the moss tufts on the left shoulder and the hips are separate pieces)
    fittings  pieces whose texels are mostly verdigris bronze (hue 95-220 with saturation >= 0.12, or dark: value < 0.42):
              the ball joints, rods, spine rings, hands
    shell     the rest (the bone-white ceramic plates)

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
    moss_px = (hue >= 50) & (hue <= 105) & (sat >= 0.30) & (val >= 0.12)
    bronze_px = (((hue >= 95) & (hue <= 220) & (sat >= 0.12)) | (val < 0.42)) & ~moss_px
    moss_share, piece_of_texel = compose_paint.piece_stat(c, moss_px)
    bronze_share, _ = compose_paint.piece_stat(c, bronze_px)
    moss_piece = moss_share > 0.5
    fitting_piece = (bronze_share > 0.5) & ~moss_piece
    lookup = np.where(covered, piece_of_texel, 0)
    moss = covered & (moss_px | moss_piece[lookup])
    fittings = covered & fitting_piece[lookup] & ~moss
    shell = covered & ~moss & ~fittings
    return [shell, fittings, moss]


if __name__ == '__main__':
    layout, job = sys.argv[1:3]
    compose_paint.main(PROJECT, layout, job, 'Arborist', 'arborists', ['kr_arborist_a', 'kr_arborist_b', 'kr_arborist_c'],
                       regions_of)
