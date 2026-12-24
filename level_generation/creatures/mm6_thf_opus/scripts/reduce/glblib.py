"""Plain GLB reading, posing and bounds, as the engine does them (joint boxes)."""
import json, struct, numpy as np
from pathlib import Path
T = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def key(t, sec, q):
    """The key that counts at a time: stepped tracks (daggers shown or hidden) hold the last one, the others are dense."""
    return max(np.searchsorted(t, sec + 1e-4, 'right') - 1, 0) if q.get('interpolation') == 'STEP' else np.abs(t - sec).argmin()
class Glb:
    def __init__(s, path):
        b = Path(path).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; s.d = json.loads(b[20:20 + n]); s.B = bytearray(b[28 + n:]); s.path = Path(path)
    def acc(s, i):
        a = s.d['accessors'][i]; v = s.d['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]
        return np.ndarray((a['count'], k), t, bytes(s.B) if False else s.B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
    def add(s, x, typ, comp=5126, mm=False):
        s.B.extend(bytes(-len(s.B) % 4)); x = np.ascontiguousarray(x, T[comp]); s.d['bufferViews'].append(dict(buffer=0, byteOffset=len(s.B), byteLength=x.nbytes)); s.B.extend(x.tobytes())
        q = dict(bufferView=len(s.d['bufferViews']) - 1, componentType=comp, count=len(x), type=typ)
        if mm: q.update(min=x.reshape(len(x), -1).min(0).tolist(), max=x.reshape(len(x), -1).max(0).tolist())
        s.d['accessors'].append(q); return len(s.d['accessors']) - 1
    def write(s, out):
        s.B.extend(bytes(-len(s.B) % 4)); s.d['buffers'][0]['byteLength'] = len(s.B); j = json.dumps(s.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        Path(out).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.B), 0x004E4942) + s.B)
    def clip(s, name): return next(a for a in s.d['animations'] if a['name'] == name)
    def frame(s, clip, sec):
        """node -> path -> value at the key nearest to sec"""
        out = {}
        for c in s.clip(clip)['channels']:
            q = s.clip(clip)['samplers'][c['sampler']]; t = s.acc(q['input'])[:, 0]; out.setdefault(c['target']['node'], {})[c['target']['path']] = s.acc(q['output'])[key(t, sec, q)].astype(float)
        return out
    def end(s, clip): return max(float(s.acc(q['input'])[-1, 0]) for q in s.clip(clip)['samplers'])
    def pose(s, fr):
        N = s.d['nodes']; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; M = {}
        def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        def w(i):
            if i not in M:
                f = fr.get(i, {}); m = np.eye(4); m[:3, :3] = qm(np.array(f.get('rotation', N[i].get('rotation', [0, 0, 0, 1])), float)) * np.array(f.get('scale', N[i].get('scale', [1, 1, 1])), float); m[:3, 3] = f.get('translation', N[i].get('translation', [0, 0, 0])); M[i] = w(par[i]) @ m if i in par else m
            return M[i]
        k = s.d['skins'][0]; IB = s.acc(k['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); return np.array([w(j) for j in k['joints']]) @ IB, {i: w(i) for i in range(len(N))}
    def skinned_mesh(s): return next(n for n in s.d['nodes'] if 'mesh' in n and 'skin' in n)['mesh']
    def boxes(s):
        lo = {}; hi = {}
        for p in s.d['meshes'][s.skinned_mesh()]['primitives']:
            a = p['attributes']; X = s.acc(a['POSITION']).astype(float); J = s.acc(a['JOINTS_0']); W = s.acc(a['WEIGHTS_0'])
            for j in np.unique(J[W > 0]): x = X[((J == j) & (W > 0)).any(1)]; lo[j] = np.minimum(lo.get(j, 9), x.min(0)); hi[j] = np.maximum(hi.get(j, -9), x.max(0))
        return lo, hi
    def bounds(s, fr, yaw=0.):
        """min, max of the engine's culling box, in model metres, y up, body turned by yaw"""
        S, _ = s.pose(fr); lo, hi = s.boxes(); c, n = np.cos(yaw), np.sin(yaw); R = np.array([[c, 0, n], [0, 1, 0], [-n, 0, c]]); P = []
        for j in lo: q = np.array([[(lo[j], hi[j])[(k >> a) & 1][a] for a in range(3)] for k in range(8)]); P.append((q @ S[j][:3, :3].T + S[j][:3, 3]) @ R.T)
        P = np.concatenate(P); return P.min(0), P.max(0)
    def verts(s, mesh, S):
        out = []
        for p in s.d['meshes'][mesh]['primitives']:
            a = p['attributes']; X = s.acc(a['POSITION']).astype(float); J = s.acc(a['JOINTS_0']).astype(int); W = s.acc(a['WEIGHTS_0']).astype(float); out.append(np.einsum('vk,vkab,vb->va', W, S[J][:, :, :3], np.c_[X, np.ones(len(X))]))
        return np.concatenate(out)
    def freeze(s, moments):
        """adds clips name -> (clip, second) that hold one frame"""
        tm = s.add([[0.], [1.]], 'SCALAR', mm=True)
        for name, (clip, sec) in moments.items():
            A = s.clip(clip); an = dict(name=name, channels=json.loads(json.dumps(A['channels'])), samplers=[])
            for q in A['samplers']: t = s.acc(q['input'])[:, 0]; x = s.acc(q['output'])[key(t, sec, q)]; an['samplers'].append(dict(input=tm, output=s.add(np.array([x, x]), s.d['accessors'][q['output']]['type']), interpolation='LINEAR'))
            s.d['animations'].append(an)
