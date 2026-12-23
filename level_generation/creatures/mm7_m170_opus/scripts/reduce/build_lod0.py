#!/usr/bin/env python3
"""build_lod0.py <config.json> <source.glb> <out.glb> <L0_name>: LOD0 without the triangles nobody can see (seen.py) and with the parts of "reduce0" at the budgets of rd.py; all vertices, weights and texture coordinates are LOD0's own. All other meshes stay byte for byte."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import build_rd as r; b = r.b
conf, src, out, name = sys.argv[1:5]; r.ready(src, conf, True, True); r.pick = json.loads((Path(r.cfg['project']) / f'work/reduce/rd/{name}.json').read_text()); doc, binary = b.read_glb(Path(src)); binary = bytearray(binary); node = next(n for n in doc['nodes'] if n.get('name') == r.cfg['node'] and 'mesh' in n); mesh = doc['meshes'][node['mesh']]
mesh['primitives'] = [b.subset_primitive(doc, binary, p, *b.decimate_primitive(doc, binary, p, 1., 0.)) for p in mesh['primitives']]; packed = b.compact(doc, binary); b.write_glb(Path(out), doc, bytes(packed)); print('LOD0', b.triangles(doc, node['mesh']))
