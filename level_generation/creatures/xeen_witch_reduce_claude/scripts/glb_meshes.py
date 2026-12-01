#!/usr/bin/env python3
"""Meshes, primitives, triangle counts, LOD and shadow chains of a GLB.

python3 glb_meshes.py <model.glb>"""
import json
import struct
import sys


def read_doc(path):
    data = open(path, 'rb').read()
    n = struct.unpack_from('<I', data, 12)[0]
    return json.loads(data[20:20 + n])


def tris(doc, mesh):
    t = 0
    for p in mesh['primitives']:
        acc = doc['accessors'][p['indices']] if 'indices' in p else doc['accessors'][p['attributes']['POSITION']]
        t += acc['count'] // 3
    return t


def main():
    doc = read_doc(sys.argv[1])
    for i, n in enumerate(doc['nodes']):
        if 'mesh' not in n:
            continue
        m = doc['meshes'][n['mesh']]
        ex = m.get('extras', {})
        print(f"node {i} {n.get('name')} mesh {n['mesh']} {m.get('name')} tris {tris(doc, m)} skin {n.get('skin')}")
        for k in ('openyamm_lods', 'openyamm_shadow_lods'):
            if k in ex:
                print('  ', k, [(j, doc['meshes'][j].get('name'), tris(doc, doc['meshes'][j])) for j in ex[k]])
        for p in m['primitives']:
            acc = doc['accessors'][p['indices']]
            mat = doc['materials'][p['material']]['name'] if 'material' in p else None
            print('     prim mat', mat, 'tris', acc['count'] // 3, 'verts', doc['accessors'][p['attributes']['POSITION']]['count'],
                  'attrs', sorted(p['attributes']), 'variants', len(p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])),
                  'extras', p.get('extras'))
    for i, m in enumerate(doc['meshes']):
        print('mesh', i, m.get('name'), tris(doc, m), [doc['materials'][p.get('material', 0)]['name'] for p in m['primitives']])


if __name__ == '__main__':
    main()
