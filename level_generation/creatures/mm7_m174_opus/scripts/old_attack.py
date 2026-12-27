"""The attack in the game today as clay (skinned from the installed GLB, read only): old_attack.py <out.png> [clip] f0,f1,... one row front, one row his right side."""
import json, struct, sys; from pathlib import Path; import numpy as np, fast
from scipy.spatial.transform import Rotation as Ro, Slerp
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; b = (P.parents[2] / 'assets_dev/worlds/mm7/models/mm7_m174.glb').read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]; N = d['nodes']; clip = sys.argv[2]; ts = [float(x) for x in sys.argv[3].split(',')]
def acc(i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; t = {5126: 'f4', 5123: 'u2', 5121: 'u1', 5125: 'u4', 5122: 'i2', 5120: 'i1'}[a['componentType']]; z = np.dtype(t).itemsize * k; s = v.get('byteStride', z); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); r = np.stack([np.frombuffer(B, t, k, o + j * s) for j in range(a['count'])]) if s != z else np.frombuffer(B, t, a['count'] * k, o).reshape(a['count'], k); r = r.astype(float); return r / {'u1': 255, 'u2': 65535, 'i2': 32767}.get(t, 1) if a.get('normalized') else r
par = {k: i for i, x in enumerate(N) for k in x.get('children', [])}; s = d['skins'][0]; ib = acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); A = next(a for a in d['animations'] if a['name'] == clip); ch = {(c['target']['node'], c['target']['path']): (acc(A['samplers'][c['sampler']]['input'])[:, 0], acc(A['samplers'][c['sampler']]['output'])) for c in A['channels']}; end = max(t[-1] for t, _ in ch.values()); print(clip, 'seconds', round(float(end), 2), [a['name'] for a in d['animations']])
def pose(t):
    W = {}
    def world(i):
        if i in W: return W[i]
        M = np.eye(4); x = N[i]; q = x.get('rotation', [0, 0, 0, 1]); tr = x.get('translation', [0, 0, 0]); sc = x.get('scale', [1, 1, 1])
        if (i, 'rotation') in ch: k, v = ch[i, 'rotation']; q = Slerp(k, Ro.from_quat(v))(np.clip(t, k[0], k[-1])).as_quat() if len(k) > 1 else v[0]
        if (i, 'translation') in ch: k, v = ch[i, 'translation']; tr = [np.interp(t, k, v[:, j]) for j in range(3)]
        M[:3, :3] = Ro.from_quat(q).as_matrix() * np.array(sc); M[:3, 3] = tr; W[i] = world(par[i]) @ M if i in par else M; return W[i]
    S = np.stack([world(j) for j in s['joints']]) @ ib; vs, fs, o = [], [], 0; m = next(x for x in N if 'mesh' in x and 'skin' in x)['mesh']
    for q in d['meshes'][m]['primitives']: a = q['attributes']; v = np.c_[acc(a['POSITION']), np.ones(d['accessors'][a['POSITION']]['count'])]; X = np.einsum('vk,vkab,vb->va', acc(a['WEIGHTS_0']), S[acc(a['JOINTS_0']).astype(int)], v)[:, :3]; vs.append(np.c_[X[:, 0], -X[:, 2], X[:, 1]]); fs.append(acc(q['indices']).astype(int).reshape(-1, 3) + o); o += len(v)
    return np.concatenate(vs), np.concatenate(fs)
rows = []; H = None
for az, nm in ((0, 'front'), (-90, 'his right')):
    row = []
    for t in ts:
        X, F = pose(t); H = H or 2.1 / np.ptp(X[:, 2]); X = X * H; im = Image.fromarray((fast.draw(X, F, np.full((len(F), 3), .62), az, 0, [0, -.05, .95], 2.1, 300) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 3), f'today: {clip} {nm} {t:.2f} s', fill=(255, 255, 255)); row.append(np.asarray(im) / 255)
    rows.append(row)
fast.save(rows, sys.argv[1])
