"""Reads GLB models with numpy: nodes (world rest matrices), meshes with skin weights, clips. Used for the installed model, its attachments and donors kept as GLB."""
import json, struct
from pathlib import Path
import numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def q2m(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
UP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)     # glTF y-up -> z-up
class Glb:
    def __init__(s, path):
        b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; s.nodes = s.j['nodes']; s.name = [x.get('name', str(i)) for i, x in enumerate(s.nodes)]; s.ix = {k: i for i, k in enumerate(s.name)}; s.par = [-1] * len(s.nodes)
        for i, x in enumerate(s.nodes):
            for c in x.get('children', []): s.par[c] = i
        s.t = np.array([x.get('translation', (0, 0, 0)) for x in s.nodes], float); s.q = np.array([x.get('rotation', (0, 0, 0, 1)) for x in s.nodes], float); s.s = np.array([x.get('scale', (1, 1, 1)) for x in s.nodes], float)
        s.order = []; st = [i for i, p in enumerate(s.par) if p < 0]
        while st: i = st.pop(); s.order.append(i); st += s.nodes[i].get('children', [])
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; c = NC[a['type']]; d = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0)
        r = np.frombuffer(s.b, d, a['count'] * c, o).reshape(-1, c) if st in (0, d.itemsize * c) else np.stack([np.frombuffer(s.b, d, c, o + k * st) for k in range(a['count'])])
        if a.get('normalized'): r = r / np.iinfo(d).max
        return r[:, 0] if c == 1 else r
    def world(s, t=None, q=None, sc=None):
        """(n,4,4) world matrices, y-up; t, q, sc: (F,n,...) allowed"""
        t, q, sc = (s.t if t is None else t), (s.q if q is None else q), (s.s if sc is None else sc); L = np.zeros(q.shape[:-1] + (4, 4)); L[..., :3, :3] = q2m(q) * sc[..., None, :]; L[..., :3, 3] = t; L[..., 3, 3] = 1; W = np.empty_like(L)
        for i in s.order: W[..., i, :, :] = L[..., i, :, :] if s.par[i] < 0 else W[..., s.par[i], :, :] @ L[..., i, :, :]
        return W
    def clip(s, name, fps=30, times=None):
        a = next(x for x in s.j['animations'] if x['name'] == name); T0 = max(s.acc(x['input'])[-1] for x in a['samplers']); tm = np.arange(int(round(T0 * fps)) + 1) / fps if times is None else np.asarray(times, float); F = len(tm); t, q, sc = np.tile(s.t, (F, 1, 1)), np.tile(s.q, (F, 1, 1)), np.tile(s.s, (F, 1, 1))
        for c in a['channels']:
            S = a['samplers'][c['sampler']]; k = s.acc(S['input']).astype(float); v = s.acc(S['output']).astype(float); i = np.clip(np.searchsorted(k, tm, 'right') - 1, 0, max(len(k) - 2, 0)); u = np.clip((tm - k[i]) / np.maximum(k[np.minimum(i + 1, len(k) - 1)] - k[i], 1e-9), 0, 1)[:, None] if len(k) > 1 else np.zeros((F, 1)); A, B = v[i], v[np.minimum(i + 1, len(k) - 1)]
            if S.get('interpolation') == 'STEP': u = 0 * u
            n = c['target']['node']; p = c['target']['path']
            if p == 'rotation': B = np.where((A * B).sum(1, keepdims=True) < 0, -B, B); r = A * (1 - u) + B * u; q[:, n] = r / np.linalg.norm(r, axis=1, keepdims=True)
            elif p == 'translation': t[:, n] = A * (1 - u) + B * u
            elif p == 'scale': sc[:, n] = A * (1 - u) + B * u
        return tm, t, q, sc
    def mesh(s, k=0):
        """first primitive set of mesh k merged: v, f, uv, joints, weights"""
        V, F, U, J, W, o = [], [], [], [], [], 0
        for p in s.j['meshes'][k]['primitives']:
            a = p['attributes']; v = s.acc(a['POSITION']); V.append(v); F.append(s.acc(p['indices']).reshape(-1, 3).astype(int) + o); o += len(v); U.append(s.acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(v), 2)))
            if 'JOINTS_0' in a: J.append(s.acc(a['JOINTS_0'])); W.append(s.acc(a['WEIGHTS_0']))
        return np.vstack(V).astype(float), np.vstack(F), np.vstack(U), (np.vstack(J) if J else None), (np.vstack(W) if W else None)
    def skin(s, W, k=0):
        """posed vertices, z-up, for (F,n,4,4) or (n,4,4) world matrices"""
        v, f, u, J, w = s.mesh(k); sk = s.j['skins'][0]; ib = s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); M = W[..., sk['joints'], :, :] @ ib; h = np.c_[v, np.ones(len(v))]; o = 0
        for c in range(J.shape[1]): o = o + w[:, c, None] * np.einsum('...nij,nj->...ni', M[..., J[:, c], :, :], h)[..., :3]
        return o @ UP.T, f
    def tex(s, k=0):
        """colour picture of the first material as an array"""
        import io; from PIL import Image; m = s.j['materials'][s.j['meshes'][k]['primitives'][0].get('material', 0)]; t = s.j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]; i = t.get('source', (t.get('extensions') or {}).get('EXT_texture_webp', {}).get('source')); v = s.j['bufferViews'][s.j['images'][i]['bufferView']]; return np.asarray(Image.open(io.BytesIO(s.b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('RGB')) / 255.
A_ = Path('/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm8/models')
