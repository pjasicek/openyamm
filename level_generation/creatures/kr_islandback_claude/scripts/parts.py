#!/usr/bin/env python3
"""C-27 the Islandback: the rigid meadow and canister on its Shell (C.md 6.3 step 4), from the Smart Topology meshes
`meshy/kr_islandback_meadow_st_v1` (2,674 triangles: a turf cap and a young oak, 264 grass and leaf cards) and
`meshy/kr_islandback_canister_st_v1` (3,022: a domed ceramic canister with one cyan eye), each laid out by
`kr_shared/part_layout.py` in its masters' frame (+Y up, the front toward +Z) and painted once. The meadow's layout is
meadow_v2 (the orchestrator's 2026-12-05 ruling: the cards carry the turf's paint, `sample_from_over 64`).

    scripts/parts.py compose <meadow|canister> <layout> <job>    textures_<part>/ (palette islandback_meadow, _canister)
    scripts/parts.py export <meadow|canister> <layout>           export/kr_islandback_<part>.glb in Shell's space

Both carry the body's skin name (kr_islandback, palette `carrier: islandback`). Placement (the turtle's bind pose,
model units; its shell spans x +-0.30, y 0.09 to 0.513, z -0.45 to 0.25, the head toward +z):
- meadow: the turf's underside (paint (0, -0.40, 0)) on the shell's top (0, 0.47, -0.10), the paint's front toward the
  head, 0.55 of the paint frame: the turf 0.55 across, the oak's top 0.95 over the floor (about 1,300 game units);
- canister: its foot (paint (0, -0.5, 0)) on the turf beside the oak toward the head (meadow paint (-0.15, -0.21,
  0.22)), facing the head, 0.13 tall (the concept's ceramic shrine beside the tree, f05 and first_v9).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402
import part_export  # noqa: E402

SKINS = ['kr_islandback']
BODY = PROJECT / 'export' / 'kr_islandback.glb'
MEADOW_ON_SHELL = dict(anchor=(0.0, -0.40, 0.0), scale=0.55, target=(0.0, 0.47, -0.10))
PARTS = {
    'meadow': dict(family='islandback_meadow', material='Meadow_Body', scale=MEADOW_ON_SHELL['scale']),
    'canister': dict(family='islandback_canister', material='Canister_Body', scale=0.13, foot=(0.0, -0.5, 0.0),
                     on_meadow=(-0.15, -0.21, 0.22)),
}
EYE = (0.11, 0.75, 0.79)        # signal cyan, linear (the Archivist's and the Hatch Warden's eye)


def cyan(c):
    return c['covered'] & (c['hue'] >= 165) & (c['hue'] <= 205) & (c['sat'] >= 0.4) & (c['val'] >= 0.45)


def regions_of_meadow(c):
    """`grass`: the green texels of the turf (and so of every card that samples it); soil and bark keep the paint."""
    return [c['covered'] & (c['hue'] >= 55) & (c['hue'] <= 140) & (c['sat'] >= 0.22)]


def regions_of_canister(c):
    """`shell`: the bone-white ceramic; `fittings`: the verdigris bands and the cap; the cyan eye keeps the paint."""
    eye = cyan(c)
    warm_pale = ((c['hue'] < 60) | (c['hue'] > 330)) & (c['sat'] < 0.38)
    shell = c['covered'] & (c['val'] >= 0.48) & (warm_pale | (c['sat'] < 0.12)) & ~eye
    fittings = c['covered'] & ~shell & ~eye & (c['hue'] >= 50) & (c['hue'] <= 175) & (c['sat'] >= 0.12)
    return [shell, fittings]


def meadow_matrix():
    m = np.eye(4)
    m[:3, 3] = MEADOW_ON_SHELL['target']
    move = np.eye(4)
    move[:3, 3] = -np.asarray(MEADOW_ON_SHELL['anchor'])
    return m @ np.diag([MEADOW_ON_SHELL['scale']] * 3 + [1.0]) @ move


def placement(part):
    if part == 'meadow':
        return meadow_matrix()
    spec = PARTS[part]
    m = np.eye(4)
    m[:3, 3] = (meadow_matrix() @ np.array([*spec['on_meadow'], 1.0]))[:3]
    move = np.eye(4)
    move[:3, 3] = -np.asarray(spec['foot'])
    return m @ np.diag([spec['scale']] * 3 + [1.0]) @ move


def eye_mask(textures):
    """The canister's eye as an emission mask, from the composed base colour."""
    rgb = np.asarray(Image.open(textures / 'base.png').convert('RGB')).astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (rgb[..., 1] - rgb[..., 2]),
                                2 * rgb[..., 0] - rgb[..., 1] - rgb[..., 2])) % 360
    mask = (hue >= 165) & (hue <= 205) & (sat >= 0.4) & (mx >= 0.45)
    path = textures / 'eye_mask.png'
    Image.fromarray((mask * 255).astype(np.uint8)).save(path)
    print('EYE MASK', path, f'{mask.mean() * 100:.2f} % of the texture')
    return path


if __name__ == '__main__':
    command, part, layout = sys.argv[1:4]
    spec = PARTS[part]
    textures = PROJECT / f'textures_{part}'
    regions = regions_of_meadow if part == 'meadow' else regions_of_canister
    if command == 'compose':
        compose_paint.main(PROJECT, layout, sys.argv[4], spec['material'], spec['family'], SKINS, regions,
                           dst=textures)
    elif command == 'export':
        emission = None
        if part == 'canister':
            emission = ['--material', spec['material'], '--mask', str(eye_mask(textures)),
                        '--color', ','.join(map(str, EYE)), '--strength', '1.5', '--pulse', '0.06,2.4']
        part_export.main(PROJECT, layout, textures, spec['material'], BODY, 'Shell', placement(part),
                         PROJECT / 'export' / f'kr_islandback_{part}.glb', emission=emission)
    else:
        raise SystemExit(__doc__)
