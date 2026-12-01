"""Print a GLB's nodes, meshes (triangles per primitive, LOD/shadow extras), materials, variants, clips, images."""
import json, struct, sys
from collections import Counter


def read(path):
    raw = open(path, 'rb').read()
    n = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20 + n])


def tris(doc, prim):
    if 'indices' in prim:
        return doc['accessors'][prim['indices']]['count'] // 3
    return doc['accessors'][prim['attributes']['POSITION']]['count'] // 3


def main(path, verbose=True):
    doc = read(path)
    mats = doc.get('materials', [])
    variants = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    print('FILE', path)
    print('variants', variants)
    print('materials', len(mats), [m.get('name') for m in mats])
    print('images', len(doc.get('images', [])), 'animations', [(a.get('name'), len(a['channels'])) for a in doc.get('animations', [])])
    print('skins', [(s.get('name'), len(s['joints'])) for s in doc.get('skins', [])])
    for i, node in enumerate(doc['nodes']):
        if 'mesh' in node:
            mesh = doc['meshes'][node['mesh']]
            ex = mesh.get('extras', {})
            print('NODE', i, node.get('name'), 'mesh', node['mesh'], mesh.get('name'), 'skin', node.get('skin'),
                  'prims', [(mats[p['material']].get('name') if 'material' in p else None, tris(doc, p)) for p in mesh['primitives']],
                  'lods', ex.get('openyamm_lods'), 'shadow', ex.get('openyamm_shadow_lods'))
            for key in ('openyamm_lods', 'openyamm_shadow_lods'):
                for m in ex.get(key, []) or []:
                    mm = doc['meshes'][m]
                    print('   ', key, m, mm.get('name'), [(mats[p['material']].get('name') if 'material' in p else None, tris(doc, p),
                          len(p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []))) for p in mm['primitives']])
    if verbose:
        print('extras', {k: (v if len(json.dumps(v)) < 300 else '...') for k, v in doc.get('extras', {}).items()} if doc.get('extras') else None)
        names = [n.get('name') for n in doc['nodes'] if 'mesh' not in n]
        print('other nodes', len(names), [n for n in names if n and ('Socket' in n or 'Glow' in n or 'Maw' in n)])


if __name__ == '__main__':
    for p in sys.argv[1:]:
        main(p)
