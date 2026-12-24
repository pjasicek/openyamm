"""The installed Cast above the new one, same moments counted from the release, same scale -> review/stopA/11_cast_installed_vs_new.png"""
import sys, json, struct
from PIL import Image, ImageDraw
from geo import *
from scipy.spatial.transform import Rotation as Ro, Slerp
import rt
G = P.parents[2] / 'assets_source/worlds/mm7/models/mm7_m294.glb'
b = G.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0); sz = np.dtype(t).itemsize * k
    if st and st != sz: x = np.stack([np.frombuffer(B, t, k, o + st * q) for q in range(a['count'])])
    else: x = np.frombuffer(B, t, a['count'] * k, o).reshape(-1, k)
    return x / {'u1': 255., 'u2': 65535.}[t] if a.get('normalized') else x
N = J['nodes']; par = {c: i for i, q in enumerate(N) for c in q.get('children', [])}; sk = J['skins'][0]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); an = next(a for a in J['animations'] if a['name'] == 'Cast'); tr = {}
for c in an['channels']: s = an['samplers'][c['sampler']]; tr[(c['target']['node'], c['target']['path'])] = (acc(s['input']).ravel(), acc(s['output']))
def pose(t):
    M = {}
    def g(i):
        if i in M: return M[i]
        q = N[i]
        if 'matrix' in q: L = np.array(q['matrix'], float).reshape(4, 4).T
        else:
            val = {}
            for p_, d_ in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1])):
                if (i, p_) in tr: T, V = tr[(i, p_)]; u = np.clip(t, T[0], T[-1]); val[p_] = (Slerp(T, Ro.from_quat(V))(u).as_quat() if len(T) > 1 else V[0]) if p_ == 'rotation' else np.array([np.interp(u, T, V[:, k]) for k in range(3)])
                else: val[p_] = np.array(q.get(p_, d_), float)
            L = np.eye(4); L[:3, :3] = Ro.from_quat(val['rotation']).as_matrix() * val['scale']; L[:3, 3] = val['translation']
        M[i] = (g(par[i]) @ L) if i in par else L; return M[i]
    S = np.stack([g(j) for j in sk['joints']]) @ IB; Vs, Fs, C, o = [], [], [], 0
    m0 = next(q['mesh'] for q in N if 'skin' in q and 'mesh' in q)
    for pr in J['meshes'][m0]['primitives']:
        a = pr['attributes']; v = np.c_[acc(a['POSITION']), np.ones(J['accessors'][a['POSITION']]['count'])]; w = acc(a['WEIGHTS_0']); j = acc(a['JOINTS_0']).astype(int); x = np.einsum('nk,nkab,nb->na', w, S[j], v)[:, :3]; Vs.append(x); f = acc(pr['indices']).reshape(-1, 3).astype(int); Fs.append(f + o); o += len(v)
    v = np.vstack(Vs); return np.c_[v[:, 0], -v[:, 2], v[:, 1]], np.vstack(Fs)
v0, f0 = pose(0.); k = 1.70 / (v0[:, 2].max() - v0[:, 2].min()); print('installed height', np.ptp(v0[:, 2]), 'faces', len(f0), 'depth', v0[:, 1].min(), v0[:, 1].max())
YAW = float(sys.argv[1]) if len(sys.argv) > 1 else 0.; RZ = rt.rz(math.radians(YAW))[0]
r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips.npz'); rows = []; ts = np.array([-.73, -.55, -.42, -.30, -.18, -.08, 0, .10, .22, .36, .56]); H = 450
im_ = lambda V, F, a, t, c: np.asarray((lambda I: (ImageDraw.Draw(I).text((6, 4), t, fill=(255, 235, 140)), I)[1])(Image.fromarray((np.clip(view(V, F, c, a, 0, (0, -.12 if a else 0, .98), 2.25, H, wh=.6), 0, 1) * 255).astype('u1'))))
for a in (0, 90):
    A, Bn = [], []
    for s in ts:
        u = s + .722; v, f = pose(max(u, 0.)); v = v * k @ RZ.T; A.append(im_(v, f, a, f'installed {s:+.2f} s', (.62, .60, .57)))
        i = int(np.clip(round((s + 22 / 30) * 30), 0, len(d['Cast|R']) - 1)); X = r.skin(d['Cast|R'][i:i + 1], d['Cast|p'][i:i + 1])[0]; Bn.append(im_(X, r.g['f'], a, f'new {s:+.2f} s', (.62, .60, .57)))
    rows += [np.concatenate(A, 1), np.concatenate(Bn, 1)]
Image.fromarray(np.concatenate(rows)).save(P / 'review/stopA/11_cast_installed_vs_new.png')
