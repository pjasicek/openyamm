"""glbinfo.py <glb...>: materials, textures, variants, meshes, clips of a GLB."""
import json, struct, sys
for f in sys.argv[1:]:
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); print('=====', f, len(b))
    print('ext', d.get('extensionsUsed'), 'joints', [len(s['joints']) for s in d.get('skins', [])], 'root', d.get('extensions'), str(d.get('extras'))[:1500])
    for i, m in enumerate(d.get('materials', [])): print('mat', i, json.dumps(m)[:900])
    print('images', [(i.get('name'), d['bufferViews'][i['bufferView']]['byteLength']) for i in d.get('images', [])])
    for m in d['meshes']:
        for p in m['primitives']: print('mesh', m['name'], 'tris', d['accessors'][p['indices']]['count'] // 3, 'mat', p.get('material'), p.get('extensions'), str(p.get('extras'))[:300])
    print('nodes', [(x['name'], str(x.get('extras'))[:200], x.get('extensions')) for x in d['nodes'] if 'mesh' in x]); print('clips', [(a['name'], round(max(d['accessors'][s['input']]['max'][0] for s in a['samplers']), 3)) for a in d.get('animations', [])])
