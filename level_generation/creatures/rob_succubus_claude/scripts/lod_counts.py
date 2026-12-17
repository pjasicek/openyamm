"""Triangles per LOD of a creature export and its attachment (colour meshes only). Args: <body glb> [<attachment glb>]"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb


def counts(path):
    g = Glb(Path(path)); out = {}
    for me in g.json['meshes']:
        name = me.get('name') or ''
        if 'Shadow' in name: continue
        k = re.search(r'LOD(\d)', name); lod = int(k.group(1)) if k else 0
        out[lod] = out.get(lod, 0) + sum(g.json['accessors'][p['indices']]['count'] // 3 for p in me['primitives'])
        for ext in (me.get('extras') or {}).get('openyamm_lods', []) if isinstance(me.get('extras'), dict) else []:
            pass
    return dict(sorted(out.items()))


for p in sys.argv[1:]:
    print(Path(p).name, counts(p))
