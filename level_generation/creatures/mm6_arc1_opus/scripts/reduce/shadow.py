"""shadow.py <base.glb> <out.glb> <node> k=<file.glb>:<mesh name> ...: shadow level k of the base gets that mesh's geometry (its own material names, variants from the old shadow). only=k: every shadow level shows level k (test copies)."""
import sys, copy, numpy as np; from pathlib import Path; from glblib import Glb
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude/scripts'); sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/tools'); from splice_lods import compact; from build_actor_lods import write_glb
base, out, node, *a = sys.argv[1:]; g = Glb(base); G = {}; M = g.d['meshes']; root = next(m for m in M if m['name'] == node); sh = root['extras']['openyamm_shadow_lods']; tri = lambda m: sum(g.d['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])
def base_mat(d, i): n = d['materials'][i]['name']; return n.replace('_LOD2', '').replace('_LOD3', '')
for x in a:
    k, v = x.split('=')
    if k == 'only': q = M[sh[int(v)]]; [M[i].update(primitives=copy.deepcopy(q['primitives'])) for i in sh]; continue
    f, nm = v.rsplit(':', 1); h = G.setdefault(f, Glb(f)); src = next(m for m in h.d['meshes'] if m['name'] == nm); dst = M[sh[int(k)]]; ps = []
    for p in src['primitives']:
        q = dict(attributes={}, indices=g.add(h.acc(p['indices']), 'SCALAR', h.d['accessors'][p['indices']]['componentType']))
        for s, i in p['attributes'].items():
            z = h.d['accessors'][i]; q['attributes'][s] = g.add(h.acc(i), z['type'], z['componentType'], 'min' in z)
            if 'normalized' in z: g.d['accessors'][q['attributes'][s]]['normalized'] = z['normalized']
        o = next(o for o in dst['primitives'] if base_mat(g.d, o['material']) == base_mat(h.d, p['material'])); q['material'] = o['material']; q.update({s: copy.deepcopy(o[s]) for s in ('extensions',) if s in o}); ps.append(q)
    dst['primitives'] = ps
print(out, 'colour', [tri(M[i]) for i in [M.index(root)] + root['extras']['openyamm_lods']], 'shadow', [tri(M[i]) for i in sh]); B = compact(g.d, g.B); write_glb(Path(out), g.d, bytes(B))
