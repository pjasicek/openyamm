#!/usr/bin/env python3
"""C-13 Bloomstag: compose the Meshy 4K paint on the body's locked layout (kr_shared/compose_paint.py). Regions of the
palette family `bloomstags` (fur, ruff, moss): moss is the paint's saturated olive (hue 36-120, saturation >= 0.68,
value >= 0.12: the saddle; the coat is a duller tan, saturation 0.4-0.56); ruff is the faces of the two neck bones and of the chest's front (Spine3 faces ahead of y -0.20 in
the layout's Blender frame, where the throat ruff falls), less moss; the rest is the coat. The ruff and moss cards
sample the surface beneath them, so they take its region.

    scripts/compose.py <layout> <job>
"""
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402

SKINS = ['kr_bloomstag_a', 'kr_bloomstag_b', 'kr_bloomstag_c', 'kr_bloomstag_fawn', 'kr_white_hart']


def regions_of(c):
    hue, sat, val, covered = c['hue'], c['sat'], c['val'], c['covered']
    moss = covered & (hue >= 36) & (hue <= 120) & (sat >= 0.68) & (val >= 0.12)
    face, bone, centre = c['face'], c['bone'], c['centre']
    ruff_face = np.isin(bone, ['Neck1', 'Neck2']) | ((bone == 'Spine3') & (centre[:, 1] < -0.20))
    ruff = covered & ~moss & ruff_face[np.maximum(face, 0)]
    return [covered & ~moss & ~ruff, ruff, moss]


if __name__ == '__main__':
    layout, job = sys.argv[1:3]
    compose_paint.main(PROJECT, layout, job, 'Bloomstag_Body', 'bloomstags', SKINS, regions_of)
