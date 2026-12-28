"""samebody.py <old.glb> <new.glb>: after a change of the head only: skeleton, bind pose, clips, every mesh primitive that is not the head, the shadows and every picture that is not the head's are byte for byte the same. Lists what differs."""
import json, struct, sys
def load(f): b = open(f, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def view(g, i): v = g[0]['bufferViews'][i]; o = v.get('byteOffset', 0); return g[1][o:o + v['byteLength']]
def acc(g, i): a = dict(g[0]['accessors'][i]); return ({k: x for k, x in a.items() if k != 'bufferView'}, view(g, a['bufferView']))
A, B = load(sys.argv[1]), load(sys.argv[2]); bad, n = [], 0
def same(name, x, y):
    global n
    n += 1
    if x != y: bad.append(name)
same('nodes', A[0]['nodes'], B[0]['nodes']); same('skins', [(s['joints'], s.get('skeleton'), acc(A, s['inverseBindMatrices'])) for s in A[0]['skins']], [(s['joints'], s.get('skeleton'), acc(B, s['inverseBindMatrices'])) for s in B[0]['skins']]); same('clip names', [a['name'] for a in A[0]['animations']], [a['name'] for a in B[0]['animations']])
for a, b in zip(A[0]['animations'], B[0]['animations']): same('clip ' + a['name'], (a['channels'], [(acc(A, s['input']), acc(A, s['output']), s['interpolation']) for s in a['samplers']]), (b['channels'], [(acc(B, s['input']), acc(B, s['output']), s['interpolation']) for s in b['samplers']]))
mat = lambda g, p: g[0]['materials'][p['material']]['name']; pic = lambda g: {i['name']: view(g, i['bufferView']) for i in g[0]['images']}
same('mesh names', [m['name'] for m in A[0]['meshes']], [m['name'] for m in B[0]['meshes']])
for a, b in zip(A[0]['meshes'], B[0]['meshes']):
    for p, q in zip(a['primitives'], b['primitives']):
        same(f"{a['name']} {mat(A, p)}", (mat(A, p), {k: acc(A, x) for k, x in p['attributes'].items()}, acc(A, p['indices'])), (mat(B, q), {k: acc(B, x) for k, x in q['attributes'].items()}, acc(B, q['indices'])))
P, Q = pic(A), pic(B); same('picture names', sorted(P), sorted(Q)); [same('picture ' + k, P[k], Q.get(k)) for k in P]
strip = lambda g: json.dumps([{k: v for k, v in m.items()} for m in g[0]['materials']]); same('materials', strip(A), strip(B))
print(n, 'things compared; different:', bad or 'none'); sys.exit(any('ead' not in x for x in bad))
