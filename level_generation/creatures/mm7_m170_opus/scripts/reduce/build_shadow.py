#!/usr/bin/env python3
"""build_shadow.py <config.json> <source.glb> <out.glb> <level:S0_2000,...>: new shadow meshes from the choices of rd.py --shadow, tucked under LOD0's surface as build_lods.py does. All else stays byte for byte."""
import copy, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import build_rd as r; b = r.b
conf, src, out, plan = sys.argv[1:5]; r.ready(src, conf, False); r.cfg['lining'] = r.cfg['shadow_lining']; doc, binary = b.read_glb(Path(src)); binary = bytearray(binary); node = next(n for n in doc['nodes'] if n.get('name') == r.cfg['node'] and 'mesh' in n); lod0 = doc['meshes'][node['mesh']]; ids = lod0['extras']['openyamm_shadow_lods']
for item in plan.split(','):
    level, name = item.split(':'); level = int(level); r.pick = json.loads((Path(r.cfg['project']) / f'work/reduce/rd/{name}.json').read_text()); r.call[0] = 0
    mesh = {'name': 'x', 'primitives': [b.subset_primitive(doc, binary, p, *b.decimate_primitive(doc, binary, p, .1, 0.)) for p in lod0['primitives']]}; old = doc['meshes'][ids[level]]; s = b.merge_body_shadow(doc, binary, mesh); s['name'] = old['name']
    if 'extensions' in old['primitives'][0]: s['primitives'][0]['extensions'] = copy.deepcopy(old['primitives'][0]['extensions'])
    s['primitives'][0]['material'] = old['primitives'][0]['material']; b.tuck_shadow(doc, binary, s, lod0, max(level, 1)); b.drop_inverted_parts(doc, binary, s['primitives'][0]); doc['meshes'][ids[level]] = s
packed = b.compact(doc, binary); b.write_glb(Path(out), doc, bytes(packed)); print('SHADOWS', [b.triangles(doc, i) for i in ids])
