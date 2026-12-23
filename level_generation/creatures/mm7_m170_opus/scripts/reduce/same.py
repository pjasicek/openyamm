"""same.py <before.glb> <new.glb>: clips, skeleton, sockets, materials, colour tiers and LOD0's textures must be unchanged; every LOD must have every colour tier; bounds and floor contact of every colour level at rest."""
import json, struct, sys, hashlib, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from glb import Glb
a, b = Glb(sys.argv[1]), Glb(sys.argv[2]); bad = 0
def say(n, ok, t=''): global bad; bad += not ok; print(('ok   ' if ok else 'FAIL ') + n, t)
clean = lambda n: [{k: v for k, v in x.items() if k != 'mesh'} for x in n]
say('nodes, sockets', clean(a.d['nodes']) == clean(b.d['nodes'])); say('skin', a.d['skins'][0]['joints'] == b.d['skins'][0]['joints'] and np.array_equal(a.acc(a.d['skins'][0]['inverseBindMatrices']), b.acc(b.d['skins'][0]['inverseBindMatrices'])))
clips = lambda g: {c['name']: [(h['target']['node'], h['target']['path'], g.acc(c['samplers'][h['sampler']]['input']).tobytes(), g.acc(c['samplers'][h['sampler']]['output']).tobytes()) for h in c['channels']] for c in g.d['animations']}
say('clips', clips(a) == clips(b), str(len(b.d['animations']))); say('tiers', a.d.get('extensions') == b.d.get('extensions'), str([v['name'] for v in b.d['extensions']['KHR_materials_variants']['variants']]))
def tex(g):
    o = {}
    for m in g.d['materials']:
        if '_LOD' in m['name']: continue
        ids = [t['index'] for t in (m.get('normalTexture'), m.get('emissiveTexture'), *(m.get('pbrMetallicRoughness', {}).get(k) for k in ('baseColorTexture', 'metallicRoughnessTexture'))) if t]; o[m['name']] = [hashlib.sha1(bytes(g.b[(v := g.d['bufferViews'][g.d['images'][g.d['textures'][i]['source']]['bufferView']]).get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).hexdigest() for i in ids]
    return o
say('LOD0 materials and textures', tex(a) == tex(b), str(len(tex(b))))
node = lambda g: next(n for n in g.d['nodes'] if 'mesh' in n and 'skin' in n); m0 = b.d['meshes'][node(b)['mesh']]; want = len(b.d['extensions']['KHR_materials_variants']['variants'])
for kind in ('openyamm_lods', 'openyamm_shadow_lods'):
    for n, i in enumerate(([node(b)['mesh']] if kind == 'openyamm_lods' else []) + m0['extras'][kind]):
        m = b.d['meshes'][i]; ia = (([node(a)['mesh']] if kind == 'openyamm_lods' else []) + a.d['meshes'][node(a)['mesh']]['extras'][kind])[n]; q = a.d['meshes'][ia]
        tiers = lambda m: [len({x for z in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []) for x in z['variants']}) for p in m['primitives']]; pts = lambda g, m: np.concatenate([g.acc(p['attributes']['POSITION']) for p in m['primitives']]); tri = lambda g, m: sum(g.d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']); A, B = pts(a, q), pts(b, m); lost = [k for g, z, k in ((b, m, 'new'), (a, q, 'before')) if any('min' not in g.d['accessors'][p['attributes']['POSITION']] for p in z['primitives'])]
        say(f"{'colour' if kind == 'openyamm_lods' else 'shadow'} {n}", tiers(m) == tiers(q) and lost != ['new'], f"{tri(a, q)} -> {tri(b, m)} triangles, tier looks per material {tiers(q)} -> {tiers(m)}, box differs {np.abs(np.r_[A.min(0) - B.min(0), A.max(0) - B.max(0)]).max() * 1000:.1f} mm, floor {A[:, 1].min() * 1000:.1f} -> {B[:, 1].min() * 1000:.1f} mm{' no bounds in: ' + ', '.join(lost) if lost else ''}")
print('SAME', 'PASS' if not bad else f'{bad} FAILED')
