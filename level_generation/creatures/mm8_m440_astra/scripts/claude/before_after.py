"""Before (work/before_claude/mm8_m440.glb) and after (export/c) with one renderer, one camera, one frame -> review/claude/fixes/F<n>_{before,after}.jpg"""
import sys, json, struct
sys.argv = sys.argv[:1]
from posed import *
sys.path.append('/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/motion_trace')
from scipy.spatial.transform import Rotation as Ro, Slerp
class Glb:
    def __init__(s, path):
        b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; N = s.N = s.j['nodes']; s.par = {c: i for i, q in enumerate(N) for c in q.get('children', [])}; s.nm = {q.get('name'): i for i, q in enumerate(N)}
        mi = [i for i, q in enumerate(N) if 'mesh' in q and 'skin' in q][0]; sk = s.j['skins'][N[mi]['skin']]; s.J = sk['joints']; s.IB = s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); V, F, Jn, Wt, o = [], [], [], [], 0
        for p in s.j['meshes'][N[mi]['mesh']]['primitives']:
            a = p['attributes']; v = s.acc(a['POSITION']); V.append(v); F.append(s.acc(p['indices']).reshape(-1, 3).astype(int) + o); Jn.append(s.acc(a['JOINTS_0']).astype(int)); Wt.append(s.acc(a['WEIGHTS_0'])); o += len(v)
        s.V, s.F, s.Jn, s.W = map(np.vstack, (V, F, Jn, Wt)); s.W = s.W / s.W.sum(1, keepdims=True); s.weld = np.unique(np.round(s.V, 5), axis=0, return_inverse=True)[1].ravel()
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'VEC2': 2, 'MAT4': 16}[a['type']]; t = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1', 5122: '<i2', 5120: 'i1'}[a['componentType']]; z = np.dtype(t).itemsize * c; st = v.get('byteStride', z); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        r = np.lib.stride_tricks.as_strided(np.frombuffer(s.b, 'u1', offset=o, count=st * (a['count'] - 1) + z), (a['count'], z), (st, 1)).copy().view(t).reshape(a['count'], c).astype(float); return r / {5123: 65535, 5121: 255, 5122: 32767, 5120: 127}[a['componentType']] if a.get('normalized') else r
    def pose(s, clip, t):
        A_ = next(a for a in s.j['animations'] if a['name'] == clip); ch = {(c['target']['node'], c['target']['path']): (s.acc(A_['samplers'][c['sampler']]['input'])[:, 0], s.acc(A_['samplers'][c['sampler']]['output'])) for c in A_['channels']}; W = {}
        def go(i):
            if i in W: return W[i]
            n = s.N[i]; tr, q, sc = (np.array(n.get(k, d), float) for k, d in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1]))); M = np.eye(4)
            if (i, 'translation') in ch: k, v = ch[i, 'translation']; tr = np.array([np.interp(t, k, v[:, a]) for a in range(3)])
            if (i, 'rotation') in ch: k, v = ch[i, 'rotation']; q = v[0] if len(k) == 1 else Slerp(k, Ro.from_quat(v))(np.clip(t, k[0], k[-1])).as_quat()
            M[:3, :3] = Ro.from_quat(q).as_matrix() * sc; M[:3, 3] = tr; M = np.array(n['matrix']).reshape(4, 4).T if 'matrix' in n else M; W[i] = (go(s.par[i]) if i in s.par else np.eye(4)) @ M; return W[i]
        M = np.stack([go(i) for i in s.J]) @ s.IB; v = (np.einsum('vkab,vb->vka', M[s.Jn], np.c_[s.V, np.ones(len(s.V))]) * s.W[..., None]).sum(1)[:, :3] * 1000; bone = lambda k: go(s.nm[k])[:3, 3] * 1000
        n, f = normals(v, s.F); w = np.zeros((s.weld.max() + 1, 3)); np.add.at(w, s.weld, n); return v, s.F, unit(w)[s.weld], bone
from quick import unit
G = {'before': Glb(P / 'work/before_claude/mm8_m440.glb'), 'after': Glb(P / 'export/c/mm8_m440.glb')}; O = P / 'review/claude/fixes'
JOB = {1: ('Standing', 0, 120, 'B_Head', (0, -60, -60), 800), 2: ('Standing', 0, 90, 'B_Spine2', (0, -40, 60), 900), 3: ('Standing', 0, 25, 'B_Head', (0, -20, 0), 700), 4: ('Attack', .6, 30, 'B_Spine2', (0, 0, 0), 1500), 5: ('Standing', 0, 20, 'B_Spine2', (0, -20, 0), 800), 6: ('Standing', 0, 70, 'B_Pelvis', (0, 90, 0), 800), 7: ('Walking', .45, 80, 'B_Pelvis', (0, -40, 0), 900), 8: ('Walking', .25, 60, 'B_R_Calf', (0, -160, 0), 700), 9: ('Standing', 0, 30, 'B_L_Foot', (0, -20, 60), 480), 10: ('Attack', 1.067, 75, 'B_Spine2', (0, 0, 150), 1100), 11: ('Attack', .55, 0, 'B_Spine2', (0, 100, 0), 1500), 12: ('Attack', 1.067, 180, 'B_Pelvis', (0, 80, 0), 1000), 13: ('Hit', .27, 75, 'B_Spine2', (0, 100, 0), 1100), 14: ('Standing', 0, 0, 'B_Spine1', (0, 0, 0), 1500), 15: ('Dead', 0, 60, 'B_Head', (0, 0, 0), 1000)}
for n, (c, t, az, b, off, w) in JOB.items():
    for k, g in G.items(): v, f, nr, bone = g.pose(c, t); draw(v, f, az, bone(b) + np.array(off, float), w, (640, 600), nrm=nr).save(O / f'F{n}_{k}.jpg', quality=82)
ims = [Image.open(O / f'F{n}_{k}.jpg').resize((400, 375)) for n in JOB for k in G]; s = Image.new('RGB', (400 * 6, 375 * 5))
for i, im in enumerate(ims): ImageDraw.Draw(im).text((6, 6), f'F{list(JOB)[i // 2]} {list(G)[i % 2]}', fill=(120, 0, 0), font_size=22); s.paste(im, (400 * (i % 6), 375 * (i // 6)))
s.save(P / 'review/claude/before_after.png')
