"""Upload meshes must carry the frozen triangles and UVs."""
import json, struct, sys
import numpy as np
for s in ('Head', 'Body'):
    b = open(f'work/{s.lower()}_upload.glb', 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]; p = d['meshes'][0]['primitives']; assert len(d['meshes']) == 1 and len(p) == 1
    def acc(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; return np.frombuffer(B, {5126: 'f4', 5123: 'u2', 5125: 'u4'}[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k)
    q = np.load(f'work/geo_{s}.npz'); f = acc(p[0]['indices']).reshape(-1, 3); uv = acc(p[0]['attributes']['TEXCOORD_0'])[f]; pos = acc(p[0]['attributes']['POSITION'])[f]; ref = q['uv'] * [1, -1] + [0, 1]; rp = q['v'][q['f']] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T
    key = lambda a, u: np.sort(np.round(np.concatenate([a, u], 2).mean(1), 4).view(), axis=0); print(s, len(f), len(ref), 'max diff', np.abs(key(pos, uv) - key(rp, ref)).max() if len(f) == len(ref) else 'COUNT DIFFERS')
