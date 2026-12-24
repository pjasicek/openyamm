"""verify_glb.py <glb>: skins the exported file the way the engine does and compares every clip with work/clips.npz (max error, mm)."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]
def acc(i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; t = {5126: 'f4', 5123: 'u2', 5121: 'u1', 5125: 'u4'}[a['componentType']]; return np.frombuffer(B, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k)
sys.path.insert(0, str(P / 'scripts')); g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/frozen/clips.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); N = d['nodes']; par = {k: i for i, x in enumerate(N) for k in x.get('children', [])}; s = d['skins'][0]; ib = acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
from scipy.spatial import cKDTree
body = next(x for x in N if 'mesh' in x and 'skin' in x); bad = 0
for a in d['animations']:
    T = {}; F = max(d['accessors'][q['output']]['count'] for q in a['samplers'])
    for ch in a['channels']:
        sm = a['samplers'][ch['sampler']]; val = acc(sm['output']).astype(float)
        if sm['interpolation'] == 'STEP': tk = acc(sm['input'])[:, 0]; val = val[np.maximum(np.searchsorted(tk, np.linspace(0, float(c[a['name'] + '|s']), F) + 1e-5, side='right') - 1, 0)]      # a key holds until the next
        T[ch['target']['node'], ch['target']['path']] = val
    W = {}
    def world(i):
        if i not in W:
            M = np.tile(np.eye(4), (F, 1, 1)); M[:, :3, :3] = Ro.from_quat(T.get((i, 'rotation'), np.array([N[i].get('rotation', [0, 0, 0, 1])] * F))).as_matrix(); M[:, :3, :3] = M[:, :3, :3] * T.get((i, 'scale'), np.ones((F, 3)))[:, None]; M[:, :3, 3] = T.get((i, 'translation'), np.array([N[i].get('translation', [0, 0, 0])] * F)); W[i] = world(par[i]) @ M if i in par else M
        return W[i]
    S = np.stack([world(j) for j in s['joints']], 1) @ ib; R = c[a['name'] + '|R']; p = c[a['name'] + '|p']; A = R @ g['R'].transpose(0, 2, 1); A = A * c[a['name'] + '|S'][:, :, None, None] if a['name'] + '|S' in c.files else A; t = p - np.einsum('fjab,jb->fja', A, g['pos']); e = 0
    for q in d['meshes'][body['mesh']]['primitives']:
        q = q['attributes']; v = acc(q['POSITION']).astype(float); w = acc(q['WEIGHTS_0']); jn = acc(q['JOINTS_0']); full = np.zeros((len(v), g['w'].shape[1])); np.add.at(full, (np.arange(len(v))[:, None], jn), w); dd, nn = cKDTree(g['v'] @ C.T).query(v, k=8); ix = nn[np.arange(len(v)), (np.abs(g['w'][nn] - full[:, None]).sum(2) + 1e4 * dd).argmin(1)]      # of the vertices at one place, the one with these weights
        for f in range(0, F, max(1, F // 8)):
            m = np.einsum('vk,vkab->vab', w, S[f][jn]); x = np.einsum('vab,vb->va', m[:, :3, :3], v) + m[:, :3, 3]; W0 = np.einsum('vj,jab->vab', g['w'][ix], A[f]); y = np.einsum('vab,vb->va', W0, g['v'][ix]) + g['w'][ix] @ t[f]; e = max(e, np.abs(x - y @ C.T).max())
    sec = float(acc(a['samplers'][0]['input']).max()); want = float(c[a['name'] + '|s']) if a['name'] + '|s' in c.files else (len(R) - 1) / 30; print(a['name'], F, 'max error mm', round(e * 1000, 3), 'seconds', round(sec, 3), 'of', round(want, 3)); bad |= e > .003 or abs(sec - want) > .002
sys.exit(int(bad))
