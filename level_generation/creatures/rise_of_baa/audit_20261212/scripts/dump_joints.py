#!/usr/bin/env python3
"""Joint names, non-skinned mesh nodes and size of the first viewer GLB of each audit family.

    dump_joints.py [family ...]
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
REPO = AUDIT.parents[3]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model  # noqa: E402


def main():
    inv = json.loads((AUDIT / 'inventory.json').read_text())
    for fam in sys.argv[1:] or list(inv):
        e = inv[fam]
        if not e.get('viewer'):
            continue
        path = REPO / e['viewer'] / e['models'][0]['url']
        glb = Glb(path)
        m = Model(glb)
        names = [n.get('name', '') for n in glb.json['nodes']]
        joints = [names[j] for j in m.joints]
        W = m.world(m.sample(next(iter(m.clips)), 0.0))
        posed = m.skinned_positions(W)
        pts = np.concatenate([p for p, _ in posed])
        lo, hi = pts.min(0), pts.max(0)
        meshes = [names[p['node']] + ('*' if p['skinned'] else '') for p in m.primitives]
        print(f'== {fam} {path.name} bbox {np.round(lo, 2)} {np.round(hi, 2)}')
        print('  joints:', ' '.join(joints))
        print('  meshes:', ' '.join(sorted(set(meshes))))


if __name__ == '__main__':
    main()
