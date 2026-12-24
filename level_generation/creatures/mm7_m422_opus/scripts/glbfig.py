"""Any skinned GLB posed for the same pictures as our own figure (the installed model beside the new one). GlbFig(path).at(clip, seconds) -> vertices (z up), faces, face colours."""
import io, json, struct; from pathlib import Path; import numpy as np; from PIL import Image
T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
class GlbFig:
    def __init__(s, path, mesh=None):
        b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; s.d = d = json.loads(b[20:20 + n]); s.B = b[28 + n:]; s.par = {c: i for i, x in enumerate(d['nodes']) for c in x.get('children', [])}; m = [x for x in d['nodes'] if 'mesh' in x and 'skin' in x]; m = next((x for x in m if d['meshes'][x['mesh']]['name'] == mesh), m[0]); s.sk = d['skins'][m['skin']]; s.ib = s.acc(s.sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); V, W, J, F, C = [], [], [], [], []; o = 0
        for p in d['meshes'][m['mesh']]['primitives']:
            a = p['attributes']; v = s.acc(a['POSITION']); f = s.acc(p['indices']).reshape(-1, 3).astype(int); w = s.acc(a['WEIGHTS_0']).astype(float); q = d['materials'][p['material']].get('pbrMetallicRoughness', {}); c = np.tile(np.array(q.get('baseColorFactor', [1, 1, 1, 1])[:3], float), (len(f), 1))
            if 'baseColorTexture' in q: im = d['images'][d['textures'][q['baseColorTexture']['index']]['source']]; bv = d['bufferViews'][im['bufferView']]; t = np.asarray(Image.open(io.BytesIO(s.B[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGB')) / 255.; uv = s.acc(a['TEXCOORD_0'])[f].mean(1) % 1; c = c * t[(uv[:, 1] * t.shape[0]).astype(int) % t.shape[0], (uv[:, 0] * t.shape[1]).astype(int) % t.shape[1]] ** 2.2
            V.append(v); W.append(w / w.sum(1)[:, None]); J.append(s.acc(a['JOINTS_0']).astype(int)); F.append(f + o); C.append(c); o += len(v)
        s.V, s.W, s.J, s.F, s.C = np.concatenate(V).astype(float), np.concatenate(W), np.concatenate(J), np.concatenate(F), np.concatenate(C); s.clips = {a['name']: a for a in d['animations']}
    def acc(s, i):
        q = s.d['accessors'][i]; v = s.d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]; a = np.ndarray((q['count'], k), t, s.B, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy(); return a / {'u1': 255, '<u2': 65535}[T[q['componentType']]] if q.get('normalized') else a
    def length(s, clip): return max(float(s.acc(x['input'])[-1, 0]) for x in s.clips[clip]['samplers'])
    def joints(s, clip, t):
        L = [[np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float), np.array(x.get('scale', [1, 1, 1]), float)] for x in s.d['nodes']]; a = s.clips[clip]
        for c in a['channels']:
            q = a['samplers'][c['sampler']]; ti = s.acc(q['input'])[:, 0]; v = s.acc(q['output']).astype(float); k = int(np.clip(np.searchsorted(ti, t) - 1, 0, max(len(ti) - 2, 0))); u = np.clip((t - ti[k]) / (ti[k + 1] - ti[k]), 0, 1) if len(ti) > 1 else 0; e = v[min(k + 1, len(v) - 1)]; p = c['target']['path']; e = -e if p == 'rotation' and e @ v[k] < 0 else e; L[c['target']['node']][('translation', 'rotation', 'scale').index(p)] = v[k] * (1 - u) + e * u
        M = {}
        def w(i):
            if i not in M: m = np.eye(4); m[:3, :3] = qm(L[i][1]) * L[i][2]; m[:3, 3] = L[i][0]; M[i] = w(s.par[i]) @ m if i in s.par else m
            return M[i]
        return np.array([w(j) for j in s.sk['joints']])
    def joint(s, name): return [s.d['nodes'][j]['name'] for j in s.sk['joints']].index(name)
    def at(s, clip, t): A = s.joints(clip, t) @ s.ib; X = np.einsum('vk,vkab,vb->va', s.W, A[s.J], np.c_[s.V, np.ones(len(s.V))])[:, :3]; return X @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).T, s.F, s.C
