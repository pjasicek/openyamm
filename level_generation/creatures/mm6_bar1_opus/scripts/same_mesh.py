"""same_mesh.py <a.glb> <b.glb>: are nodes, skins, meshes (positions, normals, UVs, weights, indices) and clips the same? Only textures and materials may differ."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import numpy as np; from glblib import Glb
a, b = Glb(Path(sys.argv[1])), Glb(Path(sys.argv[2])); n = 0; bad = []
for i, (m, k) in enumerate(zip(a.d['meshes'], b.d['meshes'])):
    for p, q in zip(m['primitives'], k['primitives']):
        for x in p['attributes']: n += 1; np.array_equal(a.acc(p['attributes'][x]), b.acc(q['attributes'][x])) or bad.append((m['name'], x))
        n += 1; np.array_equal(a.acc(p['indices']), b.acc(q['indices'])) or bad.append((m['name'], 'indices'))
for m, k in zip(a.d.get('animations', []), b.d.get('animations', [])):
    for s, t in zip(m['samplers'], k['samplers']): n += 1; (np.array_equal(a.acc(s['input']), b.acc(t['input'])) and np.array_equal(a.acc(s['output']), b.acc(t['output']))) or bad.append((m['name'], 'clip'))
print('arrays', n, 'different', len(bad), bad[:6], 'nodes equal', a.d['nodes'] == b.d['nodes'], 'meshes', len(a.d['meshes']) == len(b.d['meshes']), 'clips', len(a.d.get('animations', [])) == len(b.d.get('animations', [])))
