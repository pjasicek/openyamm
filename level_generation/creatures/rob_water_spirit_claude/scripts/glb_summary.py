"""Summary of a GLB's structure: nodes with mesh/skin, meshes (primitives, attribute sets, materials, extras),
materials (textures, extras keys), images, skins, animations, extensions. Usage: glb_summary.py <glb>"""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

g = Glb(sys.argv[1])
d = g.doc
print('extensionsUsed', d.get('extensionsUsed'), 'root ext', list(d.get('extensions', {}).keys()))
for i, n in enumerate(d['nodes']):
    if 'mesh' in n or 'skin' in n or n.get('name', '').startswith('Socket') or 'children' not in n:
        print('node', i, n.get('name'), 'mesh', n.get('mesh'), 'skin', n.get('skin'),
              {k: n[k] for k in ('translation', 'rotation', 'scale') if k in n})
for i, m in enumerate(d['meshes']):
    print('mesh', i, m.get('name'), m.get('extras'))
    for p in m['primitives']:
        print('   prim mat', p.get('material'), 'attrs', sorted(p['attributes']), 'tris',
              d['accessors'][p['indices']]['count'] // 3, 'verts', d['accessors'][p['attributes']['POSITION']]['count'],
              'ext', json.dumps(p.get('extensions', {}))[:200])
for i, m in enumerate(d['materials']):
    pbr = m.get('pbrMetallicRoughness', {})
    print('mat', i, m.get('name'), {k: v for k, v in pbr.items()}, 'normal', m.get('normalTexture'),
          'occl', m.get('occlusionTexture'), 'extras', {k: (v if k != 'openyamm_region_ramps' else '...')
                                                       for k, v in m.get('extras', {}).items()})
for i, t in enumerate(d.get('textures', [])):
    im = d['images'][t['source']]
    print('tex', i, 'img', t['source'], im.get('name'), im.get('mimeType'), 'sampler', t.get('sampler'))
for i, s in enumerate(d.get('skins', [])):
    print('skin', i, 'joints', len(s['joints']), 'skeleton', s.get('skeleton'))
print('anims', [(a['name'], len(a['channels'])) for a in d.get('animations', [])])
print('scene nodes', d['scenes'][0]['nodes'])
