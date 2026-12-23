"""splice.py <model.glb> <donor.glb> <out.glb> <clip>: puts one clip of the donor export into the model by overwriting that clip's key values. Meshes, LODs, textures and all other clips keep their bytes.
Fails if the other clips of the donor differ from the model's (then the donor was made from other sources)."""
import json, struct, sys; import numpy as np; m, dn, out, clip = sys.argv[1:]
def load(f): b = bytearray(open(f, 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; return b, json.loads(bytes(b[20:20 + n])), 28 + n
SZ = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5126: 4}; NC = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}
def span(d, i, base): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; assert 'byteStride' not in v and 'sparse' not in a; o = base + v.get('byteOffset', 0) + a.get('byteOffset', 0); return o, o + SZ[a['componentType']] * NC[a['type']] * a['count']
def tracks(d): return {a['name']: {(d['nodes'][c['target']['node']]['name'], c['target']['path']): a['samplers'][c['sampler']] for c in a['channels']} for a in d['animations']}
B, d, o0 = load(m); E, e, o1 = load(dn); T, U = tracks(d), tracks(e); use = {}
for n, t in T.items():
    for s in t.values(): use.setdefault(s['output'], set()).add(n)
diff = []; n = 0; assert set(T) == set(U), (set(T) ^ set(U))
for name in T:
    assert set(T[name]) == set(U[name]), (name, set(T[name]) ^ set(U[name]))
    for k, s in T[name].items():
        u = U[name][k]; a, b = span(d, s['output'], o0); x, y = span(e, u['output'], o1); i, j = span(d, s['input'], o0); p, q = span(e, u['input'], o1); assert B[i:j] == E[p:q] and b - a == y - x, (name, k)
        if B[a:b] == E[x:y]: continue
        if name != clip: diff.append((name, k, float(np.abs(np.frombuffer(B[a:b], 'f4') - np.frombuffer(E[x:y], 'f4')).max()))); continue
        assert use[s['output']] == {clip}, 'shared key values'; B[a:b] = E[x:y]; n += 1
print('other clips that differ', len(diff), diff[:4]); assert not diff; open(out, 'wb').write(B); print(clip, n, 'tracks replaced of', len(T[clip]))
