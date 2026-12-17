#!/usr/bin/env python3
"""Crossbowman (lane L6): a GLB's skin joints, animations (name, duration, channels), meshes with primitive counts and
materials, nodes with children (attachment sockets). Usage: glb_summary.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb  # noqa: E402

doc, blob = read_glb(Path(sys.argv[1]))[:2]


def acc_max(i):
    return doc['accessors'][i].get('max', [None])[0]


print('skins', [(s.get('name'), len(s['joints'])) for s in doc.get('skins', [])])
skin = doc['skins'][0]
names = [doc['nodes'][j].get('name') for j in skin['joints']]
print('joints', names)
for a in doc.get('animations', []):
    dur = max(acc_max(s['input']) or 0 for s in a['samplers'])
    print(f"anim {a.get('name')}: {dur:.3f} s, {len(a['channels'])} channels")
for m in doc['meshes']:
    print('mesh', m.get('name'), [(p.get('material'), doc['materials'][p['material']].get('name') if 'material' in p else None,
                                    doc['accessors'][p['indices']]['count'] // 3) for p in m['primitives']])
for i, n in enumerate(doc['nodes']):
    if 'mesh' in n or n.get('name', '').lower() in ('bow', 'arrow', 'quiver') or 'extras' in n:
        print('node', i, n.get('name'), 'mesh' in n and n['mesh'], 'skin' in n, n.get('extras'))
print('variants', [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])])
