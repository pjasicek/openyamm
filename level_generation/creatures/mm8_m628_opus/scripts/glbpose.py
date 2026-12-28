"""The finished GLB as the game plays it: any time between the keys (rotation slerp, translation linear, scale linear or step, own key times per channel), skinned, z up, face to -Y, with part names from the frozen rig.
from glbpose import Model; m = Model(path); v, W = m.pose('Attack', 26.25) -> vertices of the rig's order (6993), joint worlds {name: 4x4}; m.F, m.PN, m.V as in panel.py"""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; CV = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)        # y up -> z up
class Model:
    def __init__(s, path):
        b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; j = s.j; s.nodes = j['nodes']; s.par = {c: i for i, x in enumerate(s.nodes) for c in x.get('children', [])}; s.jn = j['skins'][0]['joints']; s.nm = [s.nodes[i]['name'] for i in s.jn]; s.ib = s.acc(j['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        v, w, t, f, o = [], [], [], [], 0
        for q in j['meshes'][0]['primitives']: a = q['attributes']; x = s.acc(a['POSITION']); v.append(x); w.append(s.acc(a['WEIGHTS_0'])); t.append(s.acc(a['JOINTS_0'])); f.append(s.acc(q['indices']).reshape(-1, 3).astype(int) + o); o += len(x)
        s.v, s.w, s.t, s.f = np.concatenate(v), np.concatenate(w), np.concatenate(t).astype(int), np.concatenate(f); s.rest = s.v @ CV.T; s.names = [a['name'] for a in j['animations']]; s.an = {}
        for a in j['animations']: s.an[a['name']] = [(c['target']['node'], c['target']['path'], s.acc(a['samplers'][c['sampler']]['input']).ravel(), s.acc(a['samplers'][c['sampler']]['output']), a['samplers'][c['sampler']].get('interpolation', 'LINEAR')) for c in a['channels']]
        ref = Path(path).with_suffix('.parts.npz'); g = np.load(ref if ref.exists() else P / 'work/frozen/rig.npz'); pn = np.array([str(x) for x in g['parts']])[g['part']]; c0 = np.sort(g['v'][g['f']].reshape(-1, 9), 1); c1 = np.sort(s.rest[s.f].reshape(-1, 9), 1); d, i = cKDTree(np.c_[g['v'][g['f']].mean(1), c0]).query(np.c_[s.rest[s.f].mean(1), c1]); assert d.max() < 1e-3, ('the parts file is of another mesh', d.max()); s.pn = pn[i]
    def acc(s, i): a = s.j['accessors'][i]; bv = s.j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; return np.frombuffer(s.b, {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}[a['componentType']], a['count'] * k, bv.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k).astype(float)
    def length(s, clip): return round(max(c[2][-1] for c in s.an[clip]) * 30)
    def joints(s, clip, frame):
        T = [[np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float), np.array(n.get('scale', [1, 1, 1]), float)] for n in s.nodes]; t = frame / 30
        for node, path, tt, o, ip in s.an[clip]:
            k = int(np.clip(np.searchsorted(tt, t + 1e-7, side='right') - 1, 0, len(tt) - 1)); u = 0. if ip == 'STEP' or k == len(tt) - 1 else float(np.clip((t - tt[k]) / (tt[k + 1] - tt[k]), 0, 1)); a, b = o[k], o[min(k + 1, len(tt) - 1)]
            if path == 'rotation': b = b if a @ b >= 0 else -b; q = a * (1 - u) + b * u; T[node][1] = q / np.linalg.norm(q)
            else: T[node][0 if path == 'translation' else 2] = a * (1 - u) + b * u
        M = {}
        def world(i):
            if i in M: return M[i]
            m = np.eye(4); m[:3, :3] = Ro.from_quat(T[i][1]).as_matrix() * T[i][2]; m[:3, 3] = T[i][0]; M[i] = world(s.par[i]) @ m if i in s.par else m; return M[i]
        return np.array([world(i) for i in s.jn])
    def pose(s, clip, frame):
        M = s.joints(clip, frame); A = M @ s.ib; h = np.c_[s.v, np.ones(len(s.v))]; v = np.zeros((len(s.v), 3))
        for k in range(4): v += s.w[:, k:k + 1] * np.einsum('nab,nb->na', A[s.t[:, k]], h)[:, :3]
        C = np.eye(4); C[:3, :3] = CV; return v @ CV.T, {n: C @ m for n, m in zip(s.nm, M)}
    def fs(s, *n): return s.f[[any(p.startswith(q) for q in n) for p in s.pn]]
class Fin:
    """The same interface on work/final.npz and work/fin_<clip>.npz (before export); folder may be a saved state."""
    def __init__(s, folder=None):
        s.d = Path(folder or P / 'work'); g = dict(np.load(s.d / 'final.npz' if (s.d / 'final.npz').exists() else P / 'work/final.npz')); s.g = g; s.rest, s.f, s.W, s.B, s.BR = g['v'].astype(float), g['f'], g['w'].astype(float), g['pos'], g['R']; s.pn = np.array([str(x) for x in g['parts']])[g['part']]; s.nm = [str(x) for x in g['names']]; s.names = [c for c in ('Attack', 'Dead', 'Death', 'Fidget', 'Hit', 'Run', 'Standing', 'Walk')]; s.c = {}
    def clip(s, c): s.c.setdefault(c, None); s.c[c] = s.c[c] or dict(np.load(s.d / f'fin_{c}.npz')); return s.c[c]
    def length(s, c): return len(s.clip(c)['R']) - 1
    def pose(s, c, f):
        d = s.clip(c); f = int(f); A = np.einsum('jab,jcb->jac', d['R'][f], s.BR); T = d['p'][f] - np.einsum('jab,jb->ja', A, s.B); v = np.einsum('vj,jab,vb->va', s.W, A, s.rest) + s.W @ T; a = s.W[:, s.nm.index('Arrow')] == 1; o = d['p'][f, s.nm.index('Arrow')]; v[a] = o + d['s'][f] * (v[a] - o); return v, None
    fs = Model.fs
load = lambda a: Fin(None if a == 'fin' else a) if not str(a).endswith('.glb') else Model(a)
