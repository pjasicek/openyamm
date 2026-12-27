"""lodview.py: work/tmp/level1..3.glb = the export with that level as the shown mesh, for tview.py (LOD=<n>)"""
import json, struct, numpy as np; from pathlib import Path
P = Path(__file__).resolve().parents[1]; b = (P / 'export/mm6_bar1_opus.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); rest = bytearray(b[20 + n:])
node = next(x for x in d['nodes'] if x.get('name') == 'Barbarian'); L = d['meshes'][node['mesh']]['extras']['openyamm_lods']
def acc(k): c = d['accessors'][k]; w = d['bufferViews'][c['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[c['componentType']]; q = 3 if c['type'] == 'VEC3' else 1; assert w.get('byteStride', 0) in (0, 4 * q); return np.frombuffer(rest, t, c['count'] * q, 8 + w.get('byteOffset', 0) + c.get('byteOffset', 0)).reshape(-1, q)
for m in L:                                                # a thin slab whose two sides cross by a few mm: in Cycles the inner side then keeps all light from the outer one (black patches); the game has no such shadow. In this copy only the sides are moved apart.
    for p in d['meshes'][m]['primitives']:
        V = acc(p['attributes']['POSITION']); N = acc(p['attributes']['NORMAL']); F = acc(p['indices']).reshape(-1, 3).astype(int); C = V[F].mean(1); e = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); e = e / (np.linalg.norm(e, axis=1)[:, None] + 1e-12)
        D = C[None] - C[:, None]; h = np.einsum('ijk,ik->ij', D, e); near = (e @ e.T < -.6) & (np.abs(h) < .008) & (np.linalg.norm(D, axis=2) < .06); f = np.unique(F[near.any(1)]); V[f] = V[f] + N[f] * .006
for i, m in enumerate(L, 1):
    e = json.loads(json.dumps(d)); next(x for x in e['nodes'] if x.get('name') == 'Barbarian')['mesh'] = m; e['meshes'][m]['name'] = 'Barbarian'; e['meshes'][node['mesh']]['name'] = 'old'; j = json.dumps(e).encode(); j += b' ' * (-len(j) % 4)
    (P / f'work/tmp/level{i}.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(rest)) + struct.pack('<I4s', len(j), b'JSON') + j + rest); print(i, d['meshes'][m]['name'])
