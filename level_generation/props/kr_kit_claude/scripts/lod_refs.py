#!/usr/bin/env python3
"""P-M's own LOD reference check (until lane P's tools/lod_check.py): only a mesh a node uses may carry
`openyamm_lods`; it must list other existing meshes, none twice, none carrying a chain of its own, and no mesh may be
in two chains. Exit 1 on a bad reference. Usage: lod_refs.py <glb> ..."""
import json
import struct
import sys

bad = 0
for path in sys.argv[1:]:
    raw = open(path, 'rb').read()
    doc = json.loads(raw[20:20 + struct.unpack_from('<I', raw, 12)[0]])
    meshes = doc.get('meshes', [])
    used = {n['mesh'] for n in doc.get('nodes', []) if 'mesh' in n}
    seen, problems = set(), []
    for i, m in enumerate(meshes):
        lods = m.get('extras', {}).get('openyamm_lods')
        if lods is None:
            continue
        if i not in used:
            problems.append(f'mesh {i} carries openyamm_lods but no node uses it')
        for x in lods:
            if x == i or not (0 <= x < len(meshes)) or x in seen or meshes[x].get('extras', {}).get('openyamm_lods'):
                problems.append(f'mesh {i}: bad LOD reference {x}')
            seen.add(x)
    print(path.rsplit('/', 1)[-1], 'OK' if not problems else 'BAD ' + '; '.join(problems))
    bad += bool(problems)
sys.exit(1 if bad else 0)
