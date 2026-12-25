"""same.py <old.glb> <new.glb>: what the reduction must not change, byte by byte: clips, skeleton, LOD0 mesh, materials with tiers, pictures; and the counts of every level"""
import sys, json, hashlib; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
a, b = Glb(sys.argv[1]), Glb(sys.argv[2]); H = lambda g, i: hashlib.sha256(g.acc(i).tobytes()).hexdigest()[:12]
def clip(g): return {x['name']: [(c['target']['node'], c['target']['path'], H(g, x['samplers'][c['sampler']]['input']), H(g, x['samplers'][c['sampler']]['output']), x['samplers'][c['sampler']].get('interpolation')) for c in x['channels']] for x in g.d.get('animations', [])}
def mesh(g, m): return [{**{k: H(g, i) for k, i in sorted(p['attributes'].items())}, 'indices': H(g, p['indices']), 'mat': g.d['materials'][p['material']]['name']} for p in m['primitives']]
def pic(g):
    o = {}
    for t in g.d['images']: v = g.d['bufferViews'][t['bufferView']]; o[t.get('name', '')] = hashlib.sha256(bytes(g.B[v['byteOffset']:v['byteOffset'] + v['byteLength']])).hexdigest()[:12]
    return o
def mats(g):
    o = {}
    for m in g.d['materials']:
        q = json.loads(json.dumps(m)); t = lambda x: g.d['images'][g.d['textures'][x]['source']].get('name')
        def walk(z):
            if isinstance(z, dict):
                for k, v in z.items():
                    if k == 'index': z[k] = t(v)
                    else: walk(v)
            elif isinstance(z, list): [walk(v) for v in z]
        walk(q); o[m['name']] = json.dumps(q, sort_keys=True)
    return o
def say(n, x, y): print('%-34s' % n, 'same' if x == y else 'DIFFERENT')
say('clips (%d)' % len(clip(a)), clip(a), clip(b)); say('nodes', a.d['nodes'], b.d['nodes']); say('skins', [{k: (H(a, v) if k == 'inverseBindMatrices' else v) for k, v in s.items()} for s in a.d.get('skins', [])], [{k: (H(b, v) if k == 'inverseBindMatrices' else v) for k, v in s.items()} for s in b.d.get('skins', [])]); say('LOD0 mesh ' + a.d['meshes'][0]['name'], mesh(a, a.d['meshes'][0]), mesh(b, b.d['meshes'][0])); say('level lists of the mesh', a.d['meshes'][0].get('extras'), b.d['meshes'][0].get('extras')); say('materials and tiers (%d)' % len(a.d['materials']), mats(a), mats(b)); say('top extras', a.d.get('extras'), b.d.get('extras'))
x, y = pic(a), pic(b); print('pictures', len(x), len(y), 'same', sum(x[k] == y.get(k) for k in x), 'changed', sorted(k for k in x if x[k] != y.get(k)))
n = lambda g, m: sum(g.d['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])
for m, k in zip(a.d['meshes'], b.d['meshes']): print('%-22s %6d -> %6d' % (m['name'], n(a, m), n(b, k)))
