#!/usr/bin/env python3
"""C-20 Decanting Bank: compose the Meshy 4K paint on the locked layout (kr_shared/compose_paint.py). Regions of the
palette family `banks1` (shell, fittings, glass): glass is every face of the six window domes (bones Lid_1..6: the
amber-lit glass with the sleeping young behind it); on the cabinet, the ivy and moss (hue 55-130, saturation >= 0.3)
stay out of every region and keep their paint; fittings are the bronze texels themselves (verdigris: hue 140-210 with
saturation >= 0.15; bright bronze: hue 25-55, saturation >= 0.45, value >= 0.30: rings, shelf band, pipe, plaque);
the rest is shell (the glazed ceramic, and the dark faces no master shows, which the bone ramp keeps dark). A first
rule (cream by a 25-texel window) gave the narrow ceramic between the windows to the fittings (61 %). Also writes textures/emission.png: the windows' warm light (the glass region times the paint's value), for
emission.py's amber glow.

    scripts/compose.py <layout> <job>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402

SKINS = ['kr_bank_firstleaf', 'kr_bank_lastleaf']
GLOW = {}


def regions_of(c):
    hue, sat, val, covered = c['hue'], c['sat'], c['val'], c['covered']
    lid_faces = np.array([str(b).startswith('Lid_') for b in c['bone']])
    face = c['face']
    glass = covered & lid_faces[np.clip(face, 0, None)] & (face >= 0)
    plant = covered & ~glass & (hue >= 55) & (hue <= 130) & (sat >= 0.3)
    verdigris = (hue >= 140) & (hue <= 210) & (sat >= 0.15)
    bronze = (hue >= 25) & (hue <= 55) & (sat >= 0.45) & (val >= 0.30)
    fittings = covered & ~glass & ~plant & (verdigris | bronze)
    fittings = covered & (uniform_filter(fittings.astype(np.float32), 3) > 0.5)   # no single-texel speckle
    fittings &= ~glass & ~plant
    shell = covered & ~glass & ~plant & ~fittings
    GLOW['mask'] = np.where(glass, np.clip((val - 0.25) / 0.6, 0, 1), 0.0)
    return [shell, fittings, glass]


if __name__ == '__main__':
    layout, job = sys.argv[1:3]
    compose_paint.main(PROJECT, layout, job, 'Bank_Body', 'banks1', SKINS, regions_of)
    glow = Image.fromarray(np.rint(GLOW['mask'] * 255).astype(np.uint8)).resize((1024, 1024), Image.Resampling.LANCZOS)
    glow.save(PROJECT / 'textures' / 'emission.png')
    print('emission.png written')
