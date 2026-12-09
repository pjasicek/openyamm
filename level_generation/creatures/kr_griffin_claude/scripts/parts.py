#!/usr/bin/env python3
"""C-11 griffin: the rigid pheasant tail plume and crest (C.md 6.3 step 4), from the Smart Topology meshes
`meshy/kr_griffin_tail_st_v1` (1,252 triangles, nine barred feathers) and `meshy/kr_griffin_crest_st_v1` (1,054,
seven feathers), each laid out by `kr_shared/part_layout.py` in its masters' frame (base toward +Z, the feathers
trailing to -Z, +Y up) and painted once.

    scripts/parts.py compose <tail|crest> <layout> <job>    textures_<part>/ (palette griffin_tail, griffin_crest)
    scripts/parts.py export <tail|crest> <layout>           export/kr_griffin_<part>.glb in its bone's space

Both parts carry the body's skin names (kr_griffin_a, _b, _c, kr_first_griffin), so each tier's attachment follows
its body. Placement (the griffin's bind pose, model units; the griffin is 2.75 tall):
- tail: the plume's base on Tail5 (the lion tail's tip, where MM7's spear tuft is), its length along Tail4 -> Tail5,
  its top up; 1.0 long, so the barred feathers run on past the tuft;
- crest: the base on the back of the crown (0, 1.86, 0.60), sweeping back and up, 0.5 long; on Head.
"""
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402
import part_export  # noqa: E402

SKINS = ['kr_griffin_a', 'kr_griffin_b', 'kr_griffin_c', 'kr_first_griffin']
BODY = PROJECT / 'export' / 'kr_griffin.glb'
PARTS = {
    # anchor (paint frame), scale, node
    'tail': dict(anchor=(0.0, 0.06, 0.42), scale=1.0, node='Tail5', family='griffin_tail', material='Tail_Body'),
    'crest': dict(anchor=(0.0, -0.40, 0.44), scale=0.5, node='Head', family='griffin_crest', material='Crest_Body',
                  target=(0.0, 1.86, 0.60), pitch=0.0),
}


def regions_of(c):
    return [c['covered']]


def frame(back, up=(0.0, 1.0, 0.0)):
    """Columns: side, up, back (the paint frame's +X, +Y, +Z carried to `back` along the part's length)."""
    back = np.asarray(back, float) / np.linalg.norm(back)
    up = np.asarray(up, float) - np.dot(up, back) * back
    up /= np.linalg.norm(up)
    return np.column_stack([np.cross(up, back), up, back])


def placement(part):
    spec = PARTS[part]
    glb = part_export.glb_pose.Glb(BODY)
    m = np.eye(4)
    if part == 'tail':
        tip, before = (part_export.node_world(glb, name)[:3, 3] for name in ('Tail5', 'Tail4'))
        m[:3, :3] = frame(before - tip)          # the plume's back (+Z, its base) toward Tail4
        m[:3, 3] = tip
    else:
        m[:3, 3] = spec['target']
    move = np.eye(4)
    move[:3, 3] = -np.asarray(spec['anchor'])
    return m @ np.diag([spec['scale']] * 3 + [1.0]) @ move


if __name__ == '__main__':
    command, part, layout = sys.argv[1:4]
    spec = PARTS[part]
    textures = PROJECT / f'textures_{part}'
    if command == 'compose':
        compose_paint.main(PROJECT, layout, sys.argv[4], spec['material'], spec['family'], SKINS, regions_of,
                           dst=textures)
    elif command == 'export':
        part_export.main(PROJECT, layout, textures, spec['material'], BODY, spec['node'], placement(part),
                         PROJECT / 'export' / f'kr_griffin_{part}.glb')
    else:
        raise SystemExit(__doc__)
