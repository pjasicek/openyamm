"""mix.py <before.glb> <new.glb> <out.glb>: the installed LOD0 with the new LOD1-3, only for gates that know LOD0 by its triangle order (bend.py)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb
(d, B), (e, E) = (glb.load(x) for x in sys.argv[1:3])
for m, n in zip(d['meshes'][1:4], e['meshes'][1:4]):
    assert m['name'] == n['name']
    for p, q in zip(m['primitives'], n['primitives']):
        c = lambda i, b=False: glb.add(d, B, glb.acc(e, E, i), e['accessors'][i]['componentType'], e['accessors'][i]['type'], b); p['attributes'] = {k: c(i, k == 'POSITION') for k, i in q['attributes'].items()}; p['indices'] = c(q['indices'])
glb.save(sys.argv[3], d, B)
