#!/usr/bin/env python3
"""Per-mesh, per-primitive triangle counts of a GLB, with LOD/shadow extras and materials.
    glb_counts.py <file.glb> [...]"""
import json, struct, sys

def load(p):
    b = open(p, 'rb').read()
    n = struct.unpack_from('<I', b, 12)[0]
    return json.loads(b[20:20 + n])

for p in sys.argv[1:]:
    d = load(p)
    print('==', p)
    acc = d['accessors']
    mats = d.get('materials', [])
    for ni, node in enumerate(d['nodes']):
        if 'mesh' not in node:
            continue
        m = d['meshes'][node['mesh']]
        ex = m.get('extras', {})
        print(' node %d %r mesh %d %r skin=%s extras=%s' % (ni, node.get('name'), node['mesh'], m.get('name'),
              node.get('skin'), {k: v for k, v in ex.items()}))
    for mi, m in enumerate(d['meshes']):
        tot = 0
        parts = []
        for pr in m['primitives']:
            t = acc[pr['indices']]['count'] // 3 if 'indices' in pr else acc[pr['attributes']['POSITION']]['count'] // 3
            tot += t
            mat = mats[pr['material']]['name'] if 'material' in pr else None
            nv = len(pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []))
            parts.append('%s:%d%s%s' % (mat, t, ' ds' if 'material' in pr and mats[pr['material']].get('doubleSided') else '', ' v%d' % nv if nv else ''))
        print('  mesh %d %-28s %6d  %s' % (mi, m.get('name'), tot, ' '.join(parts)))
    print('  anims', len(d.get('animations', [])), [a.get('name') for a in d.get('animations', [])])
    print('  skins', [(s.get('name'), len(s['joints'])) for s in d.get('skins', [])])
