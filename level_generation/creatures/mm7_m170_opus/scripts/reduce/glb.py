"""Small GLB helpers of the reduction round (2026-12-23): read, pose, bounds as the engine computes them, frozen poses as clips."""
import copy, json, struct
import numpy as np
T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


class Glb:
    def __init__(self, path):
        raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; self.d = json.loads(raw[20:20 + n]); self.b = bytearray(raw[28 + n:]); self.path = path
        self.par = {c: i for i, x in enumerate(self.d['nodes']) for c in x.get('children', [])}

    def acc(self, i):
        q = self.d['accessors'][i]; v = self.d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]
        return np.ndarray((q['count'], k), t, self.b, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()

    def add(self, x, ty, ct=5126, **extra):
        x = np.ascontiguousarray(x.astype(T[ct])); self.b.extend(b'\0' * (-len(self.b) % 4))
        self.d['bufferViews'].append(dict(buffer=0, byteOffset=len(self.b), byteLength=x.nbytes)); self.b.extend(x.tobytes())
        a = dict(bufferView=len(self.d['bufferViews']) - 1, componentType=ct, count=len(x), type=ty, **extra)
        if ty in ('VEC3', 'SCALAR') and ct == 5126: a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
        self.d['accessors'].append(a); return len(self.d['accessors']) - 1

    def save(self, path):
        self.d['buffers'][0]['byteLength'] = len(self.b); b = bytes(self.b) + b'\0' * (-len(self.b) % 4); j = json.dumps(self.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        open(path, 'wb').write(struct.pack('<III', 0x46546c67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(b), 0x4e4942) + b)

    def clip(self, name): return next(a for a in self.d['animations'] if a['name'] == name)
    def end(self, name): return max(float(self.acc(s['input']).max()) for s in self.clip(name)['samplers'])

    def local(self, name, t):
        """Per animated (node, path) the value at time t (linear between keys, quaternions normalised)."""
        out = {}; a = self.clip(name)
        for c in a['channels']:
            s = a['samplers'][c['sampler']]; ti = self.acc(s['input'])[:, 0]; v = self.acc(s['output']).astype(float); k = int(np.clip(np.searchsorted(ti, t, 'right') - 1, 0, len(ti) - 1)); m = min(k + 1, len(ti) - 1)
            f = 0. if m == k or s.get('interpolation') == 'STEP' else np.clip((t - ti[k]) / (ti[m] - ti[k]), 0, 1); p, q = v[k], v[m]
            if c['target']['path'] == 'rotation': q = -q if p @ q < 0 else q; r = p + f * (q - p); r /= np.linalg.norm(r)
            else: r = p + f * (q - p)
            out[c['target']['node'], c['target']['path']] = r
        return out

    def world(self, L):
        M = {}
        def w(i):
            if i not in M:
                x = self.d['nodes'][i]; m = np.eye(4); q = np.asarray(L.get((i, 'rotation'), x.get('rotation', [0, 0, 0, 1])), float); X, Y, Z, W = q / np.linalg.norm(q); s = np.asarray(L.get((i, 'scale'), x.get('scale', [1, 1, 1])), float)
                m[:3, :3] = np.array([[1-2*(Y*Y+Z*Z), 2*(X*Y-Z*W), 2*(X*Z+Y*W)], [2*(X*Y+Z*W), 1-2*(X*X+Z*Z), 2*(Y*Z-X*W)], [2*(X*Z-Y*W), 2*(Y*Z+X*W), 1-2*(X*X+Y*Y)]]) * s
                m[:3, 3] = L.get((i, 'translation'), x.get('translation', [0, 0, 0]))
                if 'matrix' in x: m = np.array(x['matrix'], float).reshape(4, 4).T
                M[i] = w(self.par[i]) @ m if i in self.par else m
            return M[i]
        for i in range(len(self.d['nodes'])): w(i)
        return M

    def mesh(self, index):
        """Merged P, N, UV, F, J, W, primitive number per face."""
        P, F, J, W, U, N, pr, o = [], [], [], [], [], [], [], 0
        for k, p in enumerate(self.d['meshes'][index]['primitives']):
            q = p['attributes']; v = self.acc(q['POSITION']); f = self.acc(p['indices']).reshape(-1, 3).astype(int); j = [self.acc(q[s]).astype(int) for s in ('JOINTS_0', 'JOINTS_1') if s in q]; w = []
            for s in ('WEIGHTS_0', 'WEIGHTS_1'):
                if s in q: x = self.acc(q[s]).astype(float); w.append(x / {5121: 255, 5123: 65535, 5126: 1}[self.d['accessors'][q[s]]['componentType']])
            j, w = (np.hstack(j), np.hstack(w)) if j else (np.zeros((len(v), 4), int), np.tile([1., 0, 0, 0], (len(v), 1)))
            if j.shape[1] < 8: j, w = np.pad(j, ((0, 0), (0, 8 - j.shape[1]))), np.pad(w, ((0, 0), (0, 8 - w.shape[1])))
            P.append(v); N.append(self.acc(q['NORMAL'])); U.append(self.acc(q['TEXCOORD_0']) if 'TEXCOORD_0' in q else np.zeros((len(v), 2))); F.append(f + o); J.append(j); W.append(w); pr.append(np.full(len(f), k)); o += len(v)
        return dict(P=np.concatenate(P).astype(float), N=np.concatenate(N), U=np.concatenate(U), F=np.concatenate(F), J=np.concatenate(J), W=np.concatenate(W), prim=np.concatenate(pr))

    def skinned(self, m, L, skin=0):
        s = self.d['skins'][skin]; IB = self.acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); M = self.world(L); S = np.array([M[j] for j in s['joints']]) @ IB
        return np.einsum('vk,vkab,vb->va', m['W'], S[m['J']][:, :, :3], np.c_[m['P'], np.ones(len(m['P']))])

    def box(self, m, L, skin=0):
        """modelPoseBounds of engine/models/ModelAnimation.cpp: the joints' bind boxes, posed."""
        s = self.d['skins'][skin]; IB = self.acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); M = self.world(L); lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for k, j in enumerate(s['joints']):
            use = ((m['J'] == k) & (m['W'] > 0)).any(1)
            if not use.any(): continue
            a, b = m['P'][use].min(0), m['P'][use].max(0); c = np.array([[(a, b)[i & 1][0], (a, b)[i >> 1 & 1][1], (a, b)[i >> 2 & 1][2], 1] for i in range(8)]) @ (M[j] @ IB[k]).T; lo = np.minimum(lo, c[:, :3].min(0)); hi = np.maximum(hi, c[:, :3].max(0))
        return lo, hi

    def freeze(self, poses):
        """Adds one constant clip per (name, clip, time)."""
        tm = self.add(np.array([[0.], [1.]]), 'SCALAR')
        for name, clip, t in poses:
            L = self.local(clip, t); a = dict(name=name, samplers=[], channels=[])
            for (node, path), v in L.items():
                a['samplers'].append(dict(input=tm, output=self.add(np.array([v, v]), 'VEC4' if path == 'rotation' else 'VEC3'), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=node, path=path)))
            self.d['animations'].append(a)
