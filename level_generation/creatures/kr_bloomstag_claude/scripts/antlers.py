#!/usr/bin/env python3
"""C-13 Bloomstag: the blossom antlers, a rigid part on `Socket_Antlers` (C.md 6.3 step 4), from the Smart Topology
`meshy/kr_bloomstag_antlers_st_v1` (2,542 triangles: the antler wood and 189 blossom pieces), laid out by
`kr_shared/part_layout.py` (antlers_v1: blossoms under 8 triangles sample a larger blossom) and painted once.

    scripts/antlers.py compose <layout> <job>     textures_antlers/ (palette family bloomstag_antlers: wood, blossom)
    scripts/antlers.py export <layout>            export/kr_bloomstag_antlers.glb in Socket_Antlers' space

Regions, texel by texel: blossom is the pink and white of the flowers (hue 300-360 or 0-25 with saturation >= 0.18
and value >= 0.40, or near-white petals: saturation < 0.18, value >= 0.75); the green leaves stay out of both regions
and keep their paint in every skin; wood is the rest (bark, moss). Placement: the antlers' bridge (the bottom of the
U) on the socket between the pedicles, 0.70 model units across before the bend (139 game units at the row's scale
198.6, about the painting's spread against the body), each beam swept back 35 degrees (a V seen from above, so the
antlers read from the side too) and the tines leaning back 20 degrees.
"""
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402
import part_export  # noqa: E402

SKINS = ['kr_antlers_pink', 'kr_antlers_royal', 'kr_antlers_hart']
TEXTURES = PROJECT / 'textures_antlers'
ANCHOR = np.array([0.0, -0.16, 0.0])          # the bridge, paint frame (the Smart Topology's own axes)
SCALE = 0.70
LEAN = np.radians(-20.0)                      # about x: the tines lean back (-z)
SWEEP = np.radians(35.0)                      # each beam turns back about the vertical through the bridge


def bend(points):
    """The flat U of the Smart Topology folded into a V seen from above: each beam turns back by SWEEP about the
    vertical through the bridge, eased in over the bridge's middle 0.16 (paint frame, before scaling)."""
    x = points[:, 0] - ANCHOR[0]
    angle = SWEEP * np.clip(np.abs(x) / 0.16, 0.0, 1.0) ** 2 * (3 - 2 * np.clip(np.abs(x) / 0.16, 0.0, 1.0))
    angle = np.where(x < 0, angle, -angle)             # both beams back (-z)
    c, s = np.cos(angle), np.sin(angle)
    z = points[:, 2] - ANCHOR[2]
    out = points.copy()
    out[:, 0] = ANCHOR[0] + c * x - s * z
    out[:, 2] = ANCHOR[2] + s * x + c * z
    return out


def regions_of(c):
    hue, sat, val, covered = c['hue'], c['sat'], c['val'], c['covered']
    pink = ((hue >= 300) | (hue <= 25)) & (sat >= 0.18) & (val >= 0.40)
    white = (sat < 0.18) & (val >= 0.75)
    leaf = (hue > 60) & (hue < 160) & (sat >= 0.25)
    blossom = covered & (pink | white) & ~leaf
    wood = covered & ~blossom & ~leaf
    return [wood, blossom]


def placement(body_glb):
    socket = part_export.node_world(part_export.glb_pose.Glb(body_glb), 'Socket_Antlers')
    c, s = np.cos(LEAN), np.sin(LEAN)
    lean = np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], float)
    move = np.eye(4)
    move[:3, 3] = -ANCHOR
    return socket @ lean @ np.diag([SCALE, SCALE, SCALE, 1.0]) @ move


if __name__ == '__main__':
    command, layout = sys.argv[1:3]
    if command == 'compose':
        compose_paint.main(PROJECT, layout, sys.argv[3], 'Antlers_Body', 'bloomstag_antlers', SKINS, regions_of,
                           dst=TEXTURES)
    elif command == 'export':
        body = PROJECT / 'export' / 'kr_bloomstag.glb'
        part_export.main(PROJECT, layout, TEXTURES, 'Antlers_Body', body, 'Socket_Antlers', placement(body),
                         PROJECT / 'export' / 'kr_bloomstag_antlers.glb', deform=bend)
    else:
        raise SystemExit(__doc__)
