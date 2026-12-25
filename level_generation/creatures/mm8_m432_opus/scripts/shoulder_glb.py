"""shoulder_glb.py <base.glb> <out.glb>: puts the shoulders of work/shoulder/caps.npz into the finished model, at the end of the body primitive of every level and of every shadow. The tables that grow are written anew at the end of
the file; every other byte (textures, clips, head, old corners and triangles) stays as it was."""
import json, struct, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; caps = np.load(P / 'work/shoulder/caps.npz'); names = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['names']]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); raw = Path(sys.argv[1]).read_bytes(); n = struct.unpack_from('<I', raw, 12)[0]; d = json.loads(raw[20:20 + n]); B = bytearray(raw[28 + n:28 + n + d['buffers'][0]['byteLength']])
JN = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]; to = np.array([JN.index(x) if x in JN else -1 for x in names]); T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def grow(i, new):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]; s = v.get('byteStride', t.itemsize * k); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); old = np.ndarray((a['count'], k), t, bytes(B), o, (s, t.itemsize)).copy(); x = np.concatenate([old, np.asarray(new).reshape(-1, k).astype(t)])
    while len(B) % 4: B.append(0)
    q = {**{y: z for y, z in v.items() if y in ('target', 'buffer')}, 'byteOffset': len(B), 'byteLength': x.nbytes}; B.extend(x.tobytes()); d['bufferViews'].append(q); a.update(bufferView=len(d['bufferViews']) - 1, count=len(x)); a.pop('byteOffset', 0)
    if 'min' in a: a['min'], a['max'] = [float(y) for y in x.min(0)], [float(y) for y in x.max(0)]
for m in d['meshes']:
    l = next((x for x in ('LOD1', 'LOD2', 'LOD3') if x in m['name']), 'LOD0'); p = m['primitives'][0]; A = p['attributes']; assert d['materials'][p['material']]['name'].startswith('M432_A'); before = d['accessors'][p['indices']]['count'] // 3; c = {s: {x: caps[f'{l}|{s}|{x}'] for x in ('v', 't', 'n', 'uv', 'w')} for s in 'LR'}
    o = d['accessors'][A['POSITION']]['count']; tri = np.concatenate([c['L']['t'], c['R']['t'] + len(c['L']['v'])]) + o; v, nn, uv, w = (np.concatenate([c[s][x] for s in 'LR']) for x in ('v', 'n', 'uv', 'w')); j = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, j, 1); jj = np.where(ww > 0, to[j], 0); assert jj.min() >= 0; ww = ww / ww.sum(1, keepdims=True)
    for key, x in dict(POSITION=v @ C.T, NORMAL=nn @ C.T, TEXCOORD_0=uv * [1, -1] + [0, 1], JOINTS_0=jj, WEIGHTS_0=ww).items():
        if key in A: grow(A[key], x)
    grow(p['indices'], tri); print(m['name'], before, '->', d['accessors'][p['indices']]['count'] // 3, 'body triangles')
used = sorted({a['bufferView'] for a in d['accessors']} | {i['bufferView'] for i in d['images']}); new = bytearray(); re = {}      # leave out the tables that were replaced
for k, i in enumerate(used):
    v = d['bufferViews'][i]
    while len(new) % 4: new.append(0)
    re[i] = k; o = v.get('byteOffset', 0); v['byteOffset'] = len(new); new += B[o:o + v['byteLength']]
d['bufferViews'] = [d['bufferViews'][i] for i in used]
for x in d['accessors'] + d['images']: x['bufferView'] = re[x['bufferView']]
while len(new) % 4: new.append(0)
d['buffers'][0]['byteLength'] = len(new); js = json.dumps(d, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); Path(sys.argv[2]).write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(js) + len(new), len(js), 0x4E4F534A) + js + struct.pack('<II', len(new), 0x004E4942) + new); print(sys.argv[2], 28 + len(js) + len(new), 'bytes')
