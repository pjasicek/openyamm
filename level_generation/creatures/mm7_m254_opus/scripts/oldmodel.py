"""The installed golem (read only) skinned in numpy, in the frame of this project (metres, z up, facing -y): old = Old(); old.at('Attack', t) -> vertices; old.F faces."""
import json, struct
import numpy as np
from scipy.spatial.transform import Rotation as Ro
class Old:
    def __init__(s, path='/home/pjasicek/github/OpenYAMM/assets_dev/worlds/mm7/models/mm7_m254.glb'):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.d = d = json.loads(b[20:20 + n]); s.B = b[28 + n:]; s.par = {c: i for i, x in enumerate(d['nodes']) for c in x.get('children', [])}; m = next(m for m in d['meshes'] if m['name'] == 'Golem'); V, J, W_, F, o = [], [], [], [], 0
        for p in m['primitives']:
            a = p['attributes']; v = s.acc(a['POSITION']); js, ws = [s.acc(a['JOINTS_0'])], [s.acc(a['WEIGHTS_0'])]
            if 'JOINTS_1' in a: js.append(s.acc(a['JOINTS_1'])); ws.append(s.acc(a['WEIGHTS_1']))
            js, ws = (np.pad(np.hstack(q), ((0, 0), (0, 8 - 4 * len(q)))) for q in (js, ws)); V.append(v); J.append(js.astype(int)); W_.append(ws / ws.sum(1, keepdims=True)); F.append(s.acc(p['indices']).reshape(-1, 3).astype(int) + o); o += len(v)
        s.V, s.J, s.W, s.F = map(np.vstack, (V, J, W_, F)); k = next(x for x in d['nodes'] if x.get('mesh') is not None and d['meshes'][x['mesh']]['name'] == 'Golem')['skin']; s.sk = d['skins'][k]; s.IB = s.acc(s.sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.len = {a['name']: max(d['accessors'][x['input']]['max'][0] for x in a['samplers']) for a in d['animations']}
    def acc(s, i):
        q = s.d['accessors'][i]; v = s.d['bufferViews'][q['bufferView']]; t = np.dtype({5121: 'u1', 5122: '<i2', 5120: 'i1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[q['componentType']]); k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[q['type']]; a = np.ndarray((q['count'], k), t, s.B, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).astype(float)
        return a / {5121: 255, 5123: 65535, 5122: 32767, 5120: 127}[q['componentType']] if q.get('normalized') else a
    def at(s, clip, t):
        L = [[np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float), np.array(x.get('scale', [1, 1, 1]), float)] for x in s.d['nodes']]; an = next(a for a in s.d['animations'] if a['name'] == clip)
        for c in an['channels']:
            q = an['samplers'][c['sampler']]; T = s.acc(q['input'])[:, 0]; v = s.acc(q['output']); i = min(max(np.searchsorted(T, t) - 1, 0), max(len(T) - 2, 0)); u = 0 if len(T) < 2 else np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1); a, b = v[i], v[min(i + 1, len(v) - 1)]; r = c['target']['path'] == 'rotation'; b = -b if r and a @ b < 0 else b; L[c['target']['node']][dict(translation=0, rotation=1, scale=2)[c['target']['path']]] = a * (1 - u) + b * u
        M = {}
        def w(i):
            if i not in M: m = np.eye(4); m[:3, :3] = Ro.from_quat(L[i][1]).as_matrix() * L[i][2]; m[:3, 3] = L[i][0]; M[i] = w(s.par[i]) @ m if i in s.par else m
            return M[i]
        A = np.array([w(j) for j in s.sk['joints']]) @ s.IB; H = np.c_[s.V, np.ones(len(s.V))]; X = np.einsum('vk,vkij,vj->vi', s.W, A[s.J], H)[:, :3]; s.M = {s.d['nodes'][j]['name']: M[j] for j in s.sk['joints']}; return np.c_[X[:, 0], -X[:, 2], X[:, 1]]
