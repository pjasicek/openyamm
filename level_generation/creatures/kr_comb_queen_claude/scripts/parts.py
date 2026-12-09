#!/usr/bin/env python3
"""C-22 the Comb Queen: her rigid royal abdomen and crown (C.md 6.3 step 4), from the Smart Topology meshes
`meshy/kr_comb_queen_abdomen_st_v1` (2,086 triangles, a banded teardrop with a sting) and
`meshy/kr_comb_queen_crown_st_v1` (2,218, a honeycomb band with five spikes), each laid out by `kr_shared/part_layout.py`
in its masters' frame (+Y up, the front toward +Z) and painted once.

    scripts/parts.py compose <abdomen|crown> <layout> <job>    textures_<part>/ (palette comb_queen_abdomen, _crown)
    scripts/parts.py export <abdomen|crown> <layout>           export/kr_comb_queen_<part>.glb in its bone's space
    scripts/parts.py socket                                     the honey socket (the sting's tip) in Abdomen1's space

Both carry the body's skin name (kr_comb_queen, palette `carrier: comb_queen`). Placement (the wasp's bind pose, model
units; the wasp is 0.86 tall, the Queen's binding scales it 2.4 times the Wasp Warrior's):
- abdomen: the waist (paint (0, 0.42, 0), under the neck) on Abdomen1, its length along Abdomen1 -> Abdomen4 (the
  wasp's own abdomen hangs inside it in every clip), 0.6 of the paint frame: 0.55 long, 0.44 across;
- crown: the band's middle (paint (0, -0.3, 0)) on the head's top (0, 0.77, 0.17), upright, 0.2: 0.17 across.
"""
import json
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402
import part_export  # noqa: E402

SKINS = ['kr_comb_queen']
BODY = PROJECT / 'export' / 'kr_comb_queen.glb'
PARTS = {
    'abdomen': dict(anchor=(0.0, 0.42, 0.0), scale=0.6, node='Abdomen1', family='comb_queen_abdomen',
                    material='Abdomen_Body'),
    'crown': dict(anchor=(0.0, -0.30, 0.0), scale=0.2, node='Head', family='comb_queen_crown', material='Crown_Body',
                  target=(0.0, 0.77, 0.17)),
}
STING = (0.0, -0.5, 0.0)        # the sting's tip in the abdomen's paint frame


def regions_of(c):
    """One region `gold`: the paint's warm bright texels (the gold bands, the crown's metal); dark bands keep the
    paint."""
    gold = c['covered'] & (c['hue'] >= 22) & (c['hue'] <= 62) & (c['sat'] >= 0.35) & (c['val'] >= 0.32)
    return [gold]


def frame(up, front=(0.0, 0.0, 1.0)):
    """Columns: side, up, front (the paint frame's +X, +Y, +Z carried to `up` and the front nearest `front`)."""
    up = np.asarray(up, float) / np.linalg.norm(up)
    front = np.asarray(front, float) - np.dot(front, up) * up
    front /= np.linalg.norm(front)
    return np.column_stack([np.cross(up, front), up, front])


def placement(part):
    spec = PARTS[part]
    glb = part_export.glb_pose.Glb(BODY)
    m = np.eye(4)
    if part == 'abdomen':
        waist, tip = (part_export.node_world(glb, name)[:3, 3] for name in ('Abdomen1', 'Abdomen4'))
        m[:3, :3] = frame(waist - tip)            # the paint's +Y (toward the waist) up the abdomen
        m[:3, 3] = waist
    else:
        m[:3, 3] = spec['target']
    move = np.eye(4)
    move[:3, 3] = -np.asarray(spec['anchor'])
    return m @ np.diag([spec['scale']] * 3 + [1.0]) @ move


def socket():
    """The sting's tip in Abdomen1's node space (the binding's `honey` socket: KRHoney leaves there)."""
    glb = part_export.glb_pose.Glb(BODY)
    tip = placement('abdomen') @ np.array([*STING, 1.0])
    local = np.linalg.inv(part_export.node_world(glb, 'Abdomen1')) @ tip
    return [round(float(v), 4) for v in local[:3]]


if __name__ == '__main__':
    command = sys.argv[1]
    if command == 'socket':
        print(json.dumps(socket()))
        raise SystemExit
    part, layout = sys.argv[2:4]
    spec = PARTS[part]
    textures = PROJECT / f'textures_{part}'
    if command == 'compose':
        compose_paint.main(PROJECT, layout, sys.argv[4], spec['material'], spec['family'], SKINS, regions_of,
                           dst=textures)
    elif command == 'export':
        part_export.main(PROJECT, layout, textures, spec['material'], BODY, spec['node'], placement(part),
                         PROJECT / 'export' / f'kr_comb_queen_{part}.glb')
    else:
        raise SystemExit(__doc__)
