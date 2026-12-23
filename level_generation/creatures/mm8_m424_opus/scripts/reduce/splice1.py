"""splice1.py <candidate.glb> <lod1.glb> <node> <out.glb>: LOD1 (colour and shadow) of the second file into the first, everything else as it is; at most four joints per vertex."""
import sys, numpy as np, copy; from glblib import Glb; sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude/scripts'); sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/tools')
from splice_lods import compact; from build_actor_lods import write_glb; from pathlib import Path
a, b = Glb(sys.argv[1]), Glb(sys.argv[2]); node = sys.argv[3]; name = lambda g, n: next(m for m in g.d['meshes'] if m['name'] == n); mat = {m['name']: i for i, m in enumerate(a.d['materials'])}
for n in (node + '_LOD1', node + '_LOD1_Shadow'):
    dst = name(a, n); out = []
    for p in name(b, n)['primitives']:
        q = dict(attributes={}, indices=a.add(b.acc(p['indices']), 'SCALAR', b.d['accessors'][p['indices']]['componentType']), material=mat[b.d['materials'][p['material']]['name']])
        for k, i in p['attributes'].items(): x = b.d['accessors'][i]; q['attributes'][k] = a.add(b.acc(i), x['type'], x['componentType'], k == 'POSITION' and 'min' in x); [a.d['accessors'][q['attributes'][k]].update({z: x[z]}) for z in ('normalized',) if z in x]
        old = next((o for o in dst['primitives'] if o['material'] == q['material']), dst['primitives'][0]); q.update({k: copy.deepcopy(v) for k, v in old.items() if k == 'extensions'}); out.append(q)
    dst['primitives'] = out
B = compact(a.d, a.B); write_glb(Path(sys.argv[4]), a.d, bytes(B)); print('spliced', sys.argv[4])
