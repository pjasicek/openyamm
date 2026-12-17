"""T2R face graft: inspect GLBs (meshes, primitives, triangle counts, materials, skin, head bones, clips).
Usage: face_inspect.py <glb> [...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

for path in sys.argv[1:]:
    g = Glb(path)
    d = g.doc
    print('==', path)
    for mi, m in enumerate(d['meshes']):
        for pi, pr in enumerate(m['primitives']):
            n = d['accessors'][pr['indices']]['count'] // 3
            at = pr['attributes']
            mat = d['materials'][pr['material']].get('name') if 'material' in pr else None
            pmin = d['accessors'][at['POSITION']].get('min')
            pmax = d['accessors'][at['POSITION']].get('max')
            print(f'  mesh {mi} {m.get("name")!r} prim {pi}: tris {n} verts {d["accessors"][at["POSITION"]]["count"]}'
                  f' mat {mat!r} attrs {sorted(at)} min {np.round(pmin, 3).tolist() if pmin else None}'
                  f' max {np.round(pmax, 3).tolist() if pmax else None}'
                  f' variants {len(pr.get("extensions", {}).get("KHR_materials_variants", {}).get("mappings", []))}')
    for ni, nd in enumerate(d['nodes']):
        if 'mesh' in nd:
            print('  node', ni, nd.get('name'), 'mesh', nd['mesh'], 'skin', nd.get('skin'),
                  {k: nd[k] for k in ('translation', 'rotation', 'scale') if k in nd})
    for si, s in enumerate(d.get('skins', [])):
        names = [d['nodes'][j]['name'] for j in s['joints']]
        print('  skin', si, len(names), 'joints;', [n for n in names if 'ead' in n or 'eck' in n or 'aw' in n])
    print('  clips', [a.get('name') for a in d.get('animations', [])])
