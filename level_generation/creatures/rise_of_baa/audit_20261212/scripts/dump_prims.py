#!/usr/bin/env python3
"""Per primitive of each tier's viewer GLB: material name, vertex count and its dominant joints (rigid props show as
one joint at weight 1). Also hand/head/foot-like joint names.

    dump_prims.py [family ...]
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
REPO = AUDIT.parents[3]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model  # noqa: E402

KEY = re.compile(r'head|hand|foot|toe|wing|tail|sword|spear|staff|bow|weap|axe|club|whip|scythe|dagger|mace|hammer|'
                 r'flail|prop|socket|halo|shield|jaw|wrist|paw|hoof|claw', re.I)


def main():
    inv = json.loads((AUDIT / 'inventory.json').read_text())
    for fam in sys.argv[1:] or list(inv):
        e = inv[fam]
        if not e.get('viewer'):
            continue
        for mi, mod in enumerate(e['models']):
            glb = Glb(REPO / e['viewer'] / mod['url'])
            m = Model(glb)
            names = [n.get('name', '') for n in glb.json['nodes']]
            doc = glb.json
            print(f'== {fam} {mod["id"]}')
            if mi == 0:
                print('  keyjoints:', ' | '.join(names[j] for j in m.joints if KEY.search(names[j])))
            mesh_node = {}
            for nd in doc['nodes']:
                if 'mesh' in nd:
                    mesh_node[nd['mesh']] = nd
            for p in m.primitives:
                if not p['skinned']:
                    print('   rigid node', names[p['node']], len(p['positions']))
                    continue
                dom = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
                c = Counter(dom.tolist()).most_common(3)
                rigid = bool(np.all(p['weights'].max(1) > 0.999)) and len(set(dom.tolist())) == 1
                # material name
                print(f'   prim n={len(p["positions"])} rigid={rigid} top=' +
                      ', '.join(f'{names[m.joints[j]]}:{k}' for j, k in c))
            for mesh in doc['meshes']:
                if 'LOD' in mesh.get('name', ''):
                    continue
                print('   mats:', [doc['materials'][pr.get('material', 0)].get('name') for pr in mesh['primitives']])


if __name__ == '__main__':
    main()
