"""Per-mesh, per-primitive and per-image comparison of two GLBs (same names): attribute and index arrays equal or not,
images equal or not, animation data equal or not. Usage: meshcmp.py <glb a> <glb b> <project scripts dir>"""
import hashlib
import sys

import numpy as np

sys.path.insert(0, sys.argv[3])
from glb import Glb  # noqa: E402

a, b = Glb(sys.argv[1]), Glb(sys.argv[2])
A, B = a.doc, b.doc
mb = {m['name']: m for m in B['meshes']}
for m in A['meshes']:
    n = m['name']
    if n not in mb:
        print('MESH only in a', n)
        continue
    pa, pb = m['primitives'], mb[n]['primitives']
    if len(pa) != len(pb):
        print('MESH', n, 'primitive count', len(pa), len(pb))
        continue
    diffs = []
    for i, (x, y) in enumerate(zip(pa, pb)):
        keys = sorted(set(x['attributes']) | set(y['attributes']))
        for k in keys:
            if k not in x['attributes'] or k not in y['attributes']:
                diffs.append(f'{i}:{k} missing')
            elif not np.array_equal(a.accessor(x['attributes'][k]), b.accessor(y['attributes'][k])):
                diffs.append(f'{i}:{k}')
        if not np.array_equal(a.accessor(x['indices']), b.accessor(y['indices'])):
            diffs.append(f'{i}:indices')
    print('MESH', n, 'same' if not diffs else 'DIFF ' + ' '.join(diffs))
for n in sorted({m['name'] for m in B['meshes']} - {m['name'] for m in A['meshes']}):
    print('MESH only in b', n)
ha = sorted(hashlib.sha256(a.view_bytes(i['bufferView'])).hexdigest()[:12] for i in A.get('images', []))
hb = sorted(hashlib.sha256(b.view_bytes(i['bufferView'])).hexdigest()[:12] for i in B.get('images', []))
print('IMAGES', len(ha), len(hb), 'same set' if ha == hb else f'differ: {len(set(ha) ^ set(hb))} not shared')
same_anim = all(np.array_equal(a.accessor(sa[k]), b.accessor(sb[k]))
                for ca, cb in zip(A['animations'], B['animations'])
                for sa, sb in zip(ca['samplers'], cb['samplers']) for k in ('input', 'output'))
print('ANIMATIONS', len(A['animations']), len(B['animations']), 'same' if same_anim else 'DIFF')
print('MATERIALS same' if A['materials'] == B['materials'] else 'MATERIALS DIFF')
print('NODES same' if A['nodes'] == B['nodes'] else 'NODES DIFF')
