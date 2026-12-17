"""Summary of the tier C export: LOD triangle counts per node, materials, KHR variants, clips, joints, attachment LODs.
Usage: export_summary.py <glb> [<attachment glb>]"""
import json
import struct
import sys


def load(path):
    raw = open(path, 'rb').read()
    n = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20 + n])


def tris(doc, mesh):
    out = 0
    for p in doc['meshes'][mesh]['primitives']:
        a = doc['accessors'][p['indices']] if 'indices' in p else doc['accessors'][p['attributes']['POSITION']]
        out += a['count'] // 3
    return out


doc = load(sys.argv[1])
rep = {'nodes': {}}
for nd in doc['nodes']:
    if 'mesh' in nd:
        rep['nodes'][nd.get('name')] = tris(doc, nd['mesh'])
        lods = (nd.get('extras') or {}).get('openyamm_lods') or (doc['meshes'][nd['mesh']].get('extras') or {}).get('openyamm_lods')
        if lods:
            rep['nodes'][nd.get('name') + ' lods'] = lods
rep['meshes'] = {m.get('name', i): tris(doc, i) for i, m in enumerate(doc['meshes'])}
rep['materials'] = [m['name'] for m in doc['materials']]
rep['variants'] = doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants')
rep['clips'] = [a['name'] for a in doc['animations']]
rep['joints'] = len(doc['skins'][0]['joints']) if doc.get('skins') else 0
rep['sword_r'] = any(nd.get('name') == 'Sword_R' for nd in doc['nodes'])
print(json.dumps(rep, indent=None)[:3000])
if len(sys.argv) > 2:
    a = load(sys.argv[2])
    print('ATTACHMENT', {m.get('name', i): tris(a, i) for i, m in enumerate(a['meshes'])},
          [(nd.get('name'), (nd.get('extras') or {}).get('openyamm_lods')) for nd in a['nodes']])
