"""attack_glb.py <base.glb> <out.glb>: the finished model with the Attack of work/clips.npz and nothing else changed: its 63 key tables are written over the old ones, every other byte of the file stays.
Also writes work/attack2/clips.npz, the frozen clips with this Attack (socket Spell carried along), for verify_glb.py and as the next work/frozen/clips.npz."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); z = dict(np.load(P / 'work/frozen/clips.npz')); w = np.load(P / 'work/clips.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); s, j = names.index('Spell'), names.index('B_L_Hand')
R, p = w['Attack|R'].astype(z['Attack|R'].dtype), w['Attack|p'].astype(z['Attack|p'].dtype); assert R.shape == z['Attack|R'].shape; p[:, s] = p[:, j] + R[:, j] @ (g['R'][j].T @ (g['pos'][s] - g['pos'][j])); z['Attack|R'], z['Attack|p'] = R, p; (P / 'work/attack2').mkdir(exist_ok=True); np.savez(P / 'work/attack2/clips.npz', **z)
b = bytearray(Path(sys.argv[1]).read_bytes()); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); base = 28 + n; R = np.einsum('ab,fjbc->fjac', C, R); p = p @ C.T; A = next(a for a in d['animations'] if a['name'] == 'Attack')
for c in A['channels']:
    i = names.index(d['nodes'][c['target']['node']]['name']); q = par[i]; a = d['accessors'][A['samplers'][c['sampler']]['output']]; v = d['bufferViews'][a['bufferView']]; o = base + v.get('byteOffset', 0) + a.get('byteOffset', 0); assert a['componentType'] == 5126 and a['count'] == len(R) and 'byteStride' not in v
    if c['target']['path'] == 'rotation':
        x = Ro.from_matrix(R[:, i] if q < 0 else np.einsum('fba,fbc->fac', R[:, q], R[:, i])).as_quat()
        for f in range(1, len(x)): x[f] *= -1 if x[f] @ x[f - 1] < 0 else 1
    else: x = p[:, i] if q < 0 else np.einsum('fba,fb->fa', R[:, q], p[:, i] - p[:, q])
    y = np.asarray(x, '<f4').tobytes(); assert len(y) == v['byteLength'] or len(y) <= v['byteLength']; b[o:o + len(y)] = y
Path(sys.argv[2]).write_bytes(b); print(sys.argv[2], len(b), 'bytes')
