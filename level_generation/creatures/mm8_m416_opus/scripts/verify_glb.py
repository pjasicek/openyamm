"""verify_glb.py <glb>: skins the exported file the way the engine does with its length in seconds, and compares every clip with work/clips.npz (max error, mm)."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]
def acc(i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; t = {5126: 'f4', 5123: 'u2', 5121: 'u1', 5125: 'u4'}[a['componentType']]; return np.frombuffer(B, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k)
g = np.load(P / 'work/final.npz'); c = np.load(P / 'work/clips.npz'); K = 1.8453 / g['v'][:int(g['body']), 2].max(); want = dict(Standing=3., Walk2=38 / 30, Walking=.8, Jog2=23 / 30, Sprint=20 / 30, Attack=1.2, Hit=.8, Death=1.7, Dead=1., Fidget=3.); GV, GP = g['v'] * K, g['pos'] * K; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); N = d['nodes']; par = {k: i for i, x in enumerate(N) for k in x.get('children', [])}; s = d['skins'][0]; ib = acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
from scipy.spatial import cKDTree
body = next(x for x in N if 'mesh' in x and 'skin' in x); bad = 0
for a in d['animations']:
    T = {}; F = max(d['accessors'][q['output']]['count'] for q in a['samplers'])
    for ch in a['channels']: T[ch['target']['node'], ch['target']['path']] = acc(a['samplers'][ch['sampler']]['output']).astype(float)
    W = {}
    def world(i):
        if i not in W:
            M = np.tile(np.eye(4), (F, 1, 1)); M[:, :3, :3] = Ro.from_quat(T.get((i, 'rotation'), np.array([N[i].get('rotation', [0, 0, 0, 1])] * F))).as_matrix(); M[:, :3, 3] = T.get((i, 'translation'), np.array([N[i].get('translation', [0, 0, 0])] * F)); W[i] = world(par[i]) @ M if i in par else M
        return W[i]
    S = np.stack([world(j) for j in s['joints']], 1) @ ib; R = c[a['name'] + '|R'][:, :len(s['joints'])]; p = c[a['name'] + '|p'][:, :len(s['joints'])] * K; g_w = g['w'][:, :len(s['joints'])]; A = R @ g['R'][:len(s['joints'])].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, GP[:len(s['joints'])]); e = 0
    for q in d['meshes'][body['mesh']]['primitives']:
        q = q['attributes']; v = acc(q['POSITION']).astype(float); dd, ix = cKDTree(GV @ C.T).query(v); w = acc(q['WEIGHTS_0']).astype(float); jn = acc(q['JOINTS_0'])
        for f in range(0, F, max(1, F // 8)):
            m = np.einsum('vk,vkab->vab', w, S[f][jn]); x = np.einsum('vab,vb->va', m[:, :3, :3], v) + m[:, :3, 3]; W0 = np.einsum('vj,jab->vab', g_w[ix], A[f]); y = np.einsum('vab,vb->va', W0, GV[ix]) + g_w[ix] @ t[f]; e = max(e, np.abs(x - y @ C.T).max())
    sec = max(float(acc(q['input'])[-1, 0]) for q in a['samplers']); print(a['name'], F, 'frames', round(sec, 4), 's, wanted', round(want[a['name']], 4), 'max error mm', round(e * 1000, 3)); bad |= e > .003 or abs(sec - want[a['name']]) > 1e-3
sys.exit(int(bad))
