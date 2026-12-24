"""The changed crossbow as a file of its own: work/export/mm8_m416_crossbow.glb. Same meshes, UVs, texture and LODs as the installed one; the longer, thinner handle (attach.crossbow) is carried to every LOD by the nearest point of LOD0, and everything is scaled by K like the figure. Only positions change."""
import json, struct, sys
import attach
from attach import *
from anim import r
K = 1.8453 / r.g['v'][:int(r.g['body']), 2].max(); src = A_ / 'mm8_m416_crossbow.glb'; b = src.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); o = 20 + n + 8; blob = bytearray(b[o:])
v1, f0, _, g = attach.crossbow(); v0 = Glb(src).mesh()[0] @ UP.T; T = Tree(v0, f0); D = v1 - v0; done = set(); assert len(v0) == len(v1)
for m in doc['meshes']:
    for q in m['primitives']:
        i = q['attributes']['POSITION']
        if i in done: continue
        done.add(i); a = doc['accessors'][i]; w = doc['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126; st = w.get('byteStride', 12); at = w.get('byteOffset', 0) + a.get('byteOffset', 0)
        p = np.array([struct.unpack_from('<3f', blob, at + st * k) for k in range(a['count'])], float); x = p @ UP.T; _, fi, _, bc, _ = T.near(x); y = (x + (D[f0[fi]] * bc[..., None]).sum(1)) @ UP * K
        for k in range(a['count']): struct.pack_into('<3f', blob, at + st * k, *map(float, y[k]))
        y = y.astype('f4'); a['min'], a['max'] = y.min(0).tolist(), y.max(0).tolist(); t = sum(doc['accessors'][z['indices']]['count'] for z in m['primitives']) // 3; mv = np.linalg.norm((x @ UP * K) - y, axis=1); ha = ((x - HC) @ HA)[mv > .002]; print(m['name'], t, 'triangles, handle end moved mm', round(1000 * mv.max(), 1), 'points moved', int((mv > .002).sum()))
js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out = P / 'work/export'; out.mkdir(exist_ok=True); out = out / src.name
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)); print('K', round(K, 5), 'WROTE', out, out.stat().st_size, 'was', src.stat().st_size)
if 'pic' in sys.argv:
    from rast import view
    from PIL import Image
    d = json.loads(out.read_bytes()[20:20 + len(js)]); rows = []
    G2 = Glb(out)
    for k in range(len(doc['meshes'])):
        i = doc['meshes'][k]['primitives'][0]; a = doc['accessors'][i['attributes']['POSITION']]; w = doc['bufferViews'][a['bufferView']]; at = w.get('byteOffset', 0) + a.get('byteOffset', 0); st = w.get('byteStride', 12); x = np.array([struct.unpack_from('<3f', blob, at + st * j) for j in range(a['count'])]) @ UP.T
        a = doc['accessors'][i['indices']]; w = doc['bufferViews'][a['bufferView']]; f = np.frombuffer(bytes(blob), {5123: '<u2', 5125: '<u4'}[a['componentType']], a['count'], w.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3).astype(int); c = np.tile([.45, .3, .2], (len(f), 1)); rows.append(np.concatenate([view(x, f, c, az, 10, x.mean(0), .75, 420, cull=True) for az in (60, 150)], 0))
    Image.fromarray((np.clip(np.concatenate(rows, 1), 0, 1) * 255).astype('u1')).save(P / 'review/inputs/xb.png')
