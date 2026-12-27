"""mesh_swap.py <in.glb> <other.glb> <mesh name> <out.glb>: takes one mesh (its vertices and triangles; same materials) from another build of the same model"""
import copy, sys; from pathlib import Path
P = Path(__file__).resolve().parents[2]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb
a, b = Glb(sys.argv[1]), Glb(sys.argv[2]); f = lambda g: next(m for m in g.d['meshes'] if m['name'] == sys.argv[3]); m, q = f(a), f(b); assert len(m['primitives']) == len(q['primitives']); t = lambda j: (b.d['accessors'][j]['type'], b.d['accessors'][j]['componentType'])
for p, r in zip(m['primitives'], q['primitives']):
    assert a.d['materials'][p['material']]['name'] == b.d['materials'][r['material']]['name']; p['attributes'] = {s: a.add(b.acc(j), *t(j), s == 'POSITION') for s, j in r['attributes'].items()}; p['indices'] = a.add(b.acc(r['indices']), *t(r['indices']))
write_glb(Path(sys.argv[4]), a.d, bytes(compact(a.d, bytearray(a.B)))); print('WROTE', sys.argv[4])
