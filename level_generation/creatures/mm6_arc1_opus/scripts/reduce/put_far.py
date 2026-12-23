"""put_far.py <installed.glb> <closed.glb> <out.glb>: LOD2 and LOD3 (colour, shadow, their pictures) of the second file into the first; LOD0, LOD1, skeleton, clips and the rest stay the installed bytes."""
import copy, json, sys; from pathlib import Path; from glblib import Glb
sys.path[:0] = [str(Path(__file__).resolve().parents[3] / 'lod_repair_claude/scripts'), str(Path(__file__).resolve().parents[5] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
g, h = Glb(sys.argv[1]), Glb(sys.argv[2]); A, B = g.d, h.d; assert [n.get('name') for n in A['nodes']] == [n.get('name') for n in B['nodes']]; mi = {m['name']: i for i, m in enumerate(A['materials'])}; pic = lambda x, i: (lambda v: bytes(x.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]))(x.d['bufferViews'][x.d['images'][i]['bufferView']]); made = {}
def tex(i):      # a texture of the second file, added to the first
    if i not in made:
        t = B['textures'][i]; b = pic(h, t['source']); im = {k: v for k, v in B['images'][t['source']].items() if k != 'bufferView'}; g.B.extend(bytes(-len(g.B) % 4)); A['bufferViews'].append(dict(buffer=0, byteOffset=len(g.B), byteLength=len(b))); g.B.extend(b); A['images'].append(dict(im, bufferView=len(A['bufferViews']) - 1)); q = {k: v for k, v in t.items() if k != 'source'}; A['textures'].append(dict(q, source=len(A['images']) - 1)); made[i] = len(A['textures']) - 1
    return made[i]
def walk(o):
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()):
        if isinstance(v, dict) and 'index' in v and k != 'extensions': v['index'] = tex(v['index'])
        walk(v)
for m in B['materials']:
    if m['name'].endswith(('_LOD2', '_LOD3')): q = copy.deepcopy(m); walk(q); A['materials'][mi[m['name']]] = q
remap = lambda i: mi[B['materials'][i]['name']]
for n in B['meshes']:
    if '_LOD2' not in n['name'] and '_LOD3' not in n['name']: continue
    dst = next(m for m in A['meshes'] if m['name'] == n['name']); ps = []
    for p in n['primitives']:
        q = dict(copy.deepcopy(p), material=remap(p['material']), indices=g.add(h.acc(p['indices']), 'SCALAR', B['accessors'][p['indices']]['componentType'])); q['attributes'] = {}
        for k, i in p['attributes'].items():
            z = B['accessors'][i]; q['attributes'][k] = g.add(h.acc(i), z['type'], z['componentType'], 'min' in z)
            if 'normalized' in z: A['accessors'][q['attributes'][k]]['normalized'] = z['normalized']
        for e in q.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []): e['material'] = remap(e['material'])
        ps.append(q)
    dst['primitives'] = ps
z = compact(A, g.B); write_glb(Path(sys.argv[3]), A, bytes(z)); print({m['name']: sum(A['accessors'][p['indices']]['count'] // 3 for p in m['primitives']) for m in A['meshes']})
