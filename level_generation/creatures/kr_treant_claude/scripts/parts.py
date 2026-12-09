#!/usr/bin/env python3
"""C-25 the Treants: one rigid blossom cluster (C.md 6.3 step 4), from the Smart Topology mesh
`meshy/kr_treant_blossom_st_v1` (a rounded cluster of white blossom and young leaves on short twigs, its stub at the
bottom), laid out by `kr_shared/part_layout.py` in its masters' frame (+Y up) and painted once; bound twelve times,
on the six branches' Limb<k>_2 and Limb<k>_3 bones, so the crown blossoms as b02's Blossom Treant (stint 8: the
coloured bare branches alone read as antlers, not blossom).

    scripts/parts.py compose <layout> <job>    textures_blossom/ (palette treant_blossom)
    scripts/parts.py export <layout>           export/kr_treant_blossom.glb in a branch bone's own space

The cluster is written in a bone's own frame (its stub at the bone's origin, +Y along the bone, toward the branch's
tip), so the same file sits on any of the twelve bones (binding `attachments`). Its skins carry the body's names
(`carrier: treants`): white blossom on A, pink on B and C; russet leaves on the Russet Treants, gold on their C.
Size: 0.55 of the paint frame (about 0.5 model units across; the treant is 4.1 tall).
"""
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import compose_paint  # noqa: E402
import part_export  # noqa: E402

SKINS = ['kr_treant_a', 'kr_treant_b', 'kr_treant_c', 'kr_treant_russet_a', 'kr_treant_russet_b',
         'kr_treant_russet_c']
BODY = PROJECT / 'export' / 'kr_treant.glb'
BONES = [f'Limb{k}_{j}' for k in range(6) for j in (2, 3)]
STUB = (0.0, -0.42, 0.0)        # the cluster's stub in the paint frame
SCALE = 0.55
LIFT = 0.12                      # model units along the bone: the cluster sits a little up the branch from the joint


def regions_of(c):
    """`petals`: the pale blossom (low saturation, bright) and the buds; leaves and twigs keep the paint."""
    petals = c['covered'] & (c['val'] >= 0.55) & (c['sat'] < 0.35)
    return [petals]


def bone_placement():
    """The paint frame into the first bone's model space at bind, so the part lands in that bone's own frame."""
    glb = part_export.glb_pose.Glb(BODY)
    world = part_export.node_world(glb, BONES[0])
    local = np.eye(4)
    local[:3, 3] = (0.0, LIFT, 0.0)
    move = np.eye(4)
    move[:3, 3] = -np.asarray(STUB)
    return world @ local @ np.diag([SCALE] * 3 + [1.0]) @ move


if __name__ == '__main__':
    command, layout = sys.argv[1:3]
    textures = PROJECT / 'textures_blossom'
    if command == 'compose':
        compose_paint.main(PROJECT, layout, sys.argv[3], 'Blossom_Body', 'treant_blossom', SKINS, regions_of,
                           dst=textures)
    elif command == 'export':
        part_export.main(PROJECT, layout, textures, 'Blossom_Body', BODY, BONES[0], bone_placement(),
                         PROJECT / 'export' / 'kr_treant_blossom.glb')
    else:
        raise SystemExit(__doc__)
