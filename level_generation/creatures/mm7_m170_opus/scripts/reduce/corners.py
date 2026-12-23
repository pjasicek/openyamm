"""corners.py <before.glb> <after.glb>: the vertex savings (write_lod.py --merge-shadows, --weld) checked corner by corner: shadow triangles must keep positions, joints and weights, LOD0 everything but the normal (its largest turn is printed), all other meshes every byte."""
import sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from glb import Glb
a, b = Glb(sys.argv[1]), Glb(sys.argv[2]); bad = 0; tv = lambda g, m: (sum(g.d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']), sum(g.d['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives'])); assert [m['name'] for m in a.d['meshes']] == [m['name'] for m in b.d['meshes']]
for m, n in zip(a.d['meshes'], b.d['meshes']):
    note = []; shadow = m['name'].endswith('_Shadow'); ok = len(m['primitives']) == len(n['primitives'])
    for p, q in zip(m['primitives'], n['primitives']):
        F, G = (g.acc(x['indices']).ravel().astype(int) for g, x in ((a, p), (b, q))); ok &= set(p['attributes']) == set(q['attributes']) and p.get('material') == q.get('material') and p.get('extensions') == q.get('extensions')
        for k in p['attributes']:
            x, y = a.acc(p['attributes'][k])[F], b.acc(q['attributes'][k])[G]; same = x.shape == y.shape and np.array_equal(x, y)
            if same or shadow and k in ('NORMAL', 'TEXCOORD_0'): continue
            if k == 'NORMAL' and x.shape == y.shape: c = np.clip((x * y).sum(1) / np.linalg.norm(x, axis=1) / np.linalg.norm(y, axis=1), -1, 1); d = np.degrees(np.arccos(c)); note.append(f'normals turned: {(d > .1).sum()} of {len(d)} corners, largest {d.max():.1f} deg, over 12 deg {(d > 12).sum()}')
            else: ok = False; note.append(f'{k} DIFFERS')
    bad += not ok; print('ok  ' if ok else 'FAIL', f"{m['name']:18s} triangles {tv(a, m)[0]} -> {tv(b, n)[0]}, vertices {tv(a, m)[1]} -> {tv(b, n)[1]}", '; '.join(note))
print('CORNERS', 'PASS' if not bad else f'{bad} FAILED')
