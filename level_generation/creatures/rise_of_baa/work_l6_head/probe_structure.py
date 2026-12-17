"""L6 head route probe: meshes, primitives, materials, LOD/shadow extras, variants and images of a GLB.
Usage: probe_structure.py <family> <glb>"""
import json
import sys
from pathlib import Path

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family, path = sys.argv[1:3]
sys.path.insert(0, str(C / f'rob_{family}_claude' / 'scripts'))
from glb import Glb  # noqa: E402

g = Glb(path)
d = g.doc
for i, m in enumerate(d['meshes']):
    prims = []
    for p in m['primitives']:
        n = d['accessors'][p['indices']]['count'] // 3
        v = d['accessors'][p['attributes']['POSITION']]['count']
        var = p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
        prims.append((n, v, p.get('material'), sorted(p['attributes']), [(x['material'], x['variants']) for x in var]))
    print('mesh', i, m['name'], json.dumps(m.get('extras', {})), prims)
for i, n in enumerate(d['nodes']):
    if 'mesh' in n:
        print('node', i, n.get('name'), 'mesh', n['mesh'], 'skin', n.get('skin'), json.dumps(n.get('extras', {}))[:200])
for i, m in enumerate(d['materials']):
    pbr = m.get('pbrMetallicRoughness', {})
    ex = {k: (v if k != 'openyamm_region_ramps' else len(v)) for k, v in m.get('extras', {}).items()}
    print('mat', i, m.get('name'), 'bc', pbr.get('baseColorTexture'), 'mr', pbr.get('metallicRoughnessTexture'),
          'n', m.get('normalTexture'), 'extras', json.dumps(ex)[:300], {k: v for k, v in m.items() if k not in
                                                                      ('name', 'pbrMetallicRoughness', 'extras', 'normalTexture')})
for i, t in enumerate(d['textures']):
    im = d['images'][t['source']]
    print('tex', i, 'img', t['source'], im.get('name'), g.image(t['source']).size, 'sampler', t.get('sampler'))
print('variants', d.get('extensions', {}).get('KHR_materials_variants'))
print('scene extras', json.dumps(d['scenes'][0].get('extras', {}))[:400])
print('extensionsUsed', d.get('extensionsUsed'), 'samplers', d.get('samplers'))
