"""Pictures of the exported GLB itself (skinned by its own joints, clips and weights): what is seen here is what the game gets, no mirroring by hand. import glbpics as G; G.G_(path).view(clip, seconds, dir, ...)."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
import shot
P = Path(__file__).resolve().parents[1]; T_ = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; K_ = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
class G_:
    def __init__(s, path=P / 'export/clay.glb'):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.d = d = json.loads(b[20:20 + n]); B = b[28 + n:]
        def acc(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; k = K_[a['type']]; return np.frombuffer(B, T_[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k)
        s.name = [x.get('name') for x in d['nodes']]; s.par = {c: i for i, x in enumerate(d['nodes']) for c in x.get('children', [])}; s.J = d['skins'][0]['joints']; s.IB = acc(d['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.pr = []
        for p in d['meshes'][0]['primitives']: q = p['attributes']; s.pr.append((acc(q['POSITION']), acc(q['JOINTS_0']).astype(int), acc(q['WEIGHTS_0']), acc(p['indices']).reshape(-1, 3).astype(int), d['materials'][p['material']]['name']))
        s.an = {a['name']: {(c['target']['node'], c['target']['path']): (acc(a['samplers'][c['sampler']]['input'])[:, 0], acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']} for a in d['animations']}
    def joints(s, clip, t):
        A = s.an[clip]; M = {}
        def world(i):
            if i in M: return M[i]
            x = s.d['nodes'][i]; tr = np.array(x.get('translation', [0, 0, 0]), float); ro = np.array(x.get('rotation', [0, 0, 0, 1]), float)
            if (i, 'translation') in A: a, b = A[i, 'translation']; tr = np.array([np.interp(t, a, b[:, k]) for k in range(3)])
            if (i, 'rotation') in A: a, b = A[i, 'rotation']; ro = Slerp(a, Ro.from_quat(b))(np.clip(t, a[0], a[-1])).as_quat()
            m = np.eye(4); m[:3, :3] = Ro.from_quat(ro).as_matrix(); m[:3, 3] = tr; M[i] = world(s.par[i]) @ m if i in s.par else m; return M[i]
        return np.array([world(j) for j in s.J])
    def pose(s, clip, t, turn=None):
        """Meshes for shot.view, z up, facing -y. turn: (yaw, pitch) degrees shared by neck and head as the game does."""
        W = s.joints(clip, t); nm = [s.name[j] for j in s.J]
        if turn:
            v = (Ro.from_rotvec([0, np.radians(turn[0]), 0]) * Ro.from_rotvec([-np.radians(turn[1]), 0, 0])).as_rotvec() / 2; q = Ro.from_rotvec(v).as_matrix(); kid = lambda j: [j] + [x for k, c in enumerate(s.J) if s.par.get(c) == s.J[j] for x in kid(k)]
            for n in ('B_Neck', 'B_Head'):
                j = nm.index(n); o = W[j][:3, 3].copy()
                for k in kid(j): W[k][:3, :3] = q @ W[k][:3, :3]; W[k][:3, 3] = o + q @ (W[k][:3, 3] - o)
        M = W @ s.IB; s.place = {n: W[i][:3, 3] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T @ np.eye(3) for i, n in enumerate(nm)}; s.place = {n: np.array([W[i][0, 3], -W[i][2, 3], W[i][1, 3]]) for i, n in enumerate(nm)}; o = []
        for v, j, w, f, m in s.pr: x = np.einsum('vk,vkab,vb->va', w, M[j], np.c_[v, np.ones(len(v))])[:, :3]; o.append((np.c_[x[:, 0], -x[:, 2], x[:, 1]], f, m))
        return o
    def view(s, clip, t, d, turn=None, at=None, off=(0, 0, 0), **k):
        ms = s.pose(clip, t, turn)
        if at: k['center'] = s.place[at] + np.array(off, float)
        return shot.small(shot.view(ms, np.asarray(shot.DIR[d] if isinstance(d, str) else d, float), **k))
    def persp(s, clip, t, eye, look, fov=50., w=960, h=540, k=2):
        """As the player sees it: a camera with perspective at eye, looking at look (metres; the figure faces -y)."""
        ms = s.pose(clip, t); eye, look = np.array(eye, float), np.array(look, float); f = look - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); o = []
        for v, fc, m in ms: q = v - eye; z = np.maximum(q @ f, .05); o.append((np.c_[(q @ r) / z, z, (q @ u) / z], fc, m))
        a = np.tan(np.radians(fov / 2)); return shot.small(shot.view(o, (0, -1, 0), box=(-a * w / h, a * w / h, -a, a), h=h * k, ao=0))
