"""Files of the carried things in work/export/: quiver (new mesh, own 512 maps, LOD1-3, laid out like the installed one), bolt (the installed one, moved to its nock and scaled by K). The crossbow is crossbow_glb.py's; the string halves are unit lengths scaled by the body's clips and stay as installed."""
import json, struct, subprocess, os
import attach
from attach import *
from anim import r
K = 1.8453 / r.g['v'][:int(r.g['body']), 2].max(); O = P / 'work/export'; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def pack(doc, blob, out): blob = blob + b'\0' * (-len(blob) % 4); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)); print('WROTE', out, len(blob))
# bolt
b = (A_ / 'mm8_m416_bolt.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = bytearray(b[28 + n:]); done = set(); nk = NOCK @ UP
for m in doc['meshes']:
    for q in m['primitives']:
        i = q['attributes']['POSITION']
        if i in done: continue
        done.add(i); a = doc['accessors'][i]; w = doc['bufferViews'][a['bufferView']]; st = w.get('byteStride', 12); at = w.get('byteOffset', 0) + a.get('byteOffset', 0); y = (np.array([struct.unpack_from('<3f', blob, at + st * k) for k in range(a['count'])], float) - nk) * K
        for k in range(a['count']): struct.pack_into('<3f', blob, at + st * k, *map(float, y[k]))
        y = y.astype('f4'); a['min'], a['max'] = y.min(0).tolist(), y.max(0).tolist()
    print(m['name'], a['count'], a['min'], a['max'])
pack(doc, bytes(blob), O / 'mm8_m416_bolt.glb')
# quiver in its bone's frame
g = np.load(P / 'work/final.npz'); q = np.load(P / 'work/geo_Quiver.npz'); names = [str(x) for x in g['names']]; j = names.index('Quiver'); R0 = C @ g['R'][j]; p0 = g['pos'][j] * K @ C.T; u, inv = np.unique(q['f'], return_inverse=True); assert (g['w'][u].argmax(1) == j).all() and g['w'][u].max(1).min() > .999, 'the quiver is rigid'
v = (g['v'][u] * K @ C.T - p0) @ R0; f = inv.reshape(-1, 3); nr = g['nrm'][u] @ C.T @ R0; uv = q['uv'] * [1, -1] + [0, 1]; T = P / 'work/tmp'; np.savez(T / 'q_in.npz', v=v, f=f, uv=uv, part=q['part'], names=g['parts'])
subprocess.run([str(P.parent / 'opus_wave/heavy3.sh'), '4', '/snap/bin/blender', '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(D / 'quiver_lod.py'), '--', str(T / 'q_in.npz'), str(T / 'q_out.npz')], check=True, stdout=subprocess.DEVNULL); z = np.load(T / 'q_out.npz'); tr = Tree(v, f)
doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m416_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Quiver', mesh=0)], meshes=[], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], materials=[], extensionsUsed=['KHR_materials_variants'], extensions=dict(KHR_materials_variants=dict(variants=[dict(name=f'm416_{t}') for t in 'abc']))); blob = bytearray()
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, t, c='f4', mm=False):
    a = np.ascontiguousarray(a, c); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123}[c], count=len(a), type=t)
    if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
for k in ('basecolor', 'normal', 'orm'): doc['images'].append(dict(name='m416_quiver_' + k, mimeType='image/png', bufferView=view((P / f'work/maps/m416_quiver_{k}.png').read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0))
for t in 'ABC': doc['materials'].append(dict(name='Quiver_' + t, normalTexture=dict(index=1), pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=2)), extras=dict(openyamm_specular=1.0, openyamm_specular_mask=True)))
for l in range(4):
    if l == 0: X, U, N = v[f].reshape(-1, 3), uv.reshape(-1, 2), nr[f].reshape(-1, 3)
    else:
        X, U = z[f'x{l}'], z[f'u{l}'].reshape(-1, 2); fn = un(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])).repeat(3, 0); X = X.reshape(-1, 3); N = tr.near(X)[4]; N = un(N); N = np.where((N * fn).sum(1)[:, None] > .2, N, fn)
    key, inv = np.unique(np.round(np.c_[X, U, N], 5), axis=0, return_inverse=True); at = dict(POSITION=acc(key[:, :3], 'VEC3', mm=True), NORMAL=acc(un(key[:, 5:]), 'VEC3'), TEXCOORD_0=acc(key[:, 3:5], 'VEC2')); ix = acc(inv.ravel(), 'SCALAR', 'u2')
    doc['meshes'].append(dict(name='Quiver' + (f'_LOD{l}' if l else ''), primitives=[dict(attributes=at, indices=ix, material=0, extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=i, variants=[i]) for i in range(3)])))])); print('Quiver LOD', l, len(inv) // 3, 'tris', len(key), 'verts')
doc['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3])
pack(doc, bytes(blob), O / 'mm8_m416_quiver.glb')
