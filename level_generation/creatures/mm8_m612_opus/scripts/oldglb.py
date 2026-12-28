"""Reads any creature GLB (read only): Glb(path).verts(clip, t) -> (vertices Z up facing -y, faces, joint positions by name)"""
import json, struct
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
class Glb:
    def __init__(s, path):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; s.N = s.j['nodes']; s.par = {c: i for i, x in enumerate(s.N) for c in x.get('children', [])}; s.clips = [a['name'] for a in s.j['animations']]; m = next(i for i, x in enumerate(s.N) if 'mesh' in x and 'skin' in x); s.sk = s.j['skins'][s.N[m]['skin']]; V, J, W, F, o = [], [], [], [], 0
        for p in s.j['meshes'][s.N[m]['mesh']]['primitives']: a = p['attributes']; v = s.acc(a['POSITION']); V.append(v); J.append(s.acc(a['JOINTS_0']).astype(int)); W.append(s.acc(a['WEIGHTS_0'])); F.append(s.acc(p['indices']).astype(int).reshape(-1, 3) + o); o += len(v)
        s.V, s.J, s.W, s.F = map(np.vstack, (V, J, W, F)); s.W /= s.W.sum(1)[:, None]; s.IB = s.acc(s.sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.ch = {}
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; t = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1', 5122: '<i2', 5120: 'i1'}[a['componentType']]); st = v.get('byteStride', t.itemsize * c); r = np.ndarray((a['count'], c), t, s.b, v.get('byteOffset', 0) + a.get('byteOffset', 0), (st, t.itemsize)).astype(float); return r / {5123: 65535, 5121: 255, 5122: 32767, 5120: 127}[a['componentType']] if a.get('normalized') else r
    def pose(s, clip, t):
        if clip not in s.ch: A = next(a for a in s.j['animations'] if a['name'] == clip); s.ch[clip] = {(c['target']['node'], c['target']['path']): (s.acc(A['samplers'][c['sampler']]['input'])[:, 0], s.acc(A['samplers'][c['sampler']]['output'])) for c in A['channels']}
        ch, M = s.ch[clip], {}
        def go(i):
            if i in M: return M[i]
            n = s.N[i]; L = np.eye(4)
            if 'matrix' in n: L = np.array(n['matrix'], float).reshape(4, 4).T
            else:
                tr, q, sc = n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1])
                if (i, 'translation') in ch: k, v = ch[i, 'translation']; tr = [np.interp(t, k, v[:, a]) for a in range(3)]
                if (i, 'rotation') in ch: k, v = ch[i, 'rotation']; q = v[0] if len(k) == 1 else Slerp(k, Ro.from_quat(v))(np.clip(t, k[0], k[-1])).as_quat()
                L[:3, :3] = Ro.from_quat(q).as_matrix() * np.array(sc); L[:3, 3] = tr
            M[i] = (go(s.par[i]) if i in s.par else np.eye(4)) @ L; return M[i]
        for i in range(len(s.N)): go(i)
        return M
    def dur(s, clip): s.pose(clip, 0); return max(v[0].max() for v in s.ch[clip].values())
    def verts(s, clip, t):
        M = s.pose(clip, t); T = np.stack([M[k] for k in s.sk['joints']]) @ s.IB; H = np.c_[s.V, np.ones(len(s.V))]; X = (np.einsum('vkab,vb->vka', T[s.J], H) * s.W[..., None]).sum(1)[:, :3]; Y = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1); return Y(X), s.F, {s.N[i].get('name', str(i)): Y(m[:3, 3]) for i, m in M.items()}
