"""Small plain-glTF writer: static or skinned meshes with flat colours, joints with their own frames, clips at 30 fps from world matrices.
Everything comes in as z up, facing -y; written y up, facing +z. Normals split where faces meet at more than `ang` degrees."""
import json, struct
import numpy as np
from scipy.spatial.transform import Rotation
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
class Glb:
    def __init__(s, name): s.b = bytearray(); s.d = dict(asset=dict(version='2.0', generator=name), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[])
    def acc(s, a, typ, comp='<f4', mm=False):
        a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=a.nbytes)); s.b.extend(a.tobytes())
        q = dict(bufferView=len(s.d['bufferViews']) - 1, componentType={'<f4': 5126, '<u2': 5123, '<u4': 5125, '|u1': 5121}[np.dtype(comp).str], count=len(a), type=typ)
        if mm: r = a.reshape(len(a), -1); q.update(min=r.min(0).tolist(), max=r.max(0).tolist())
        s.d['accessors'].append(q); return len(s.d['accessors']) - 1
    def mat(s, name, rgb, metal=0., rough=.8, emit=None):
        m = dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[*rgb, 1.], metallicFactor=metal, roughnessFactor=rough))
        if emit: m['emissiveFactor'] = list(emit)
        s.d['materials'].append(m); return len(s.d['materials']) - 1
    def mesh(s, name, parts, skin=None, axes=C):
        """parts: (V, F, material, joint index or None, crease angle)"""
        pr = []
        for m in sorted({p[2] for p in parts}):
            VV, NN, JJ, FF, o = [], [], [], [], 0
            for V, F, mm, j, ang in parts:
                if mm != m: continue
                V, F = np.asarray(V, float), np.asarray(F, int); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); un = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-20); at = [[] for _ in V]; c = np.cos(np.radians(ang)); N = np.zeros((len(F), 3, 3))
                for i, t in enumerate(F):
                    for v in t: at[v].append(i)
                for i, t in enumerate(F):
                    for k, v in enumerate(t): q = [x for x in at[v] if un[x] @ un[i] > c]; n = fn[q].sum(0); N[i, k] = n / (np.linalg.norm(n) + 1e-20)
                key, inv = np.unique(np.c_[F.ravel(), N.reshape(-1, 3).round(4)], axis=0, return_inverse=True); VV.append(V[key[:, 0].astype(int)]); n = key[:, 1:]; NN.append(n / (np.linalg.norm(n, axis=1)[:, None] + 1e-20)); FF.append(inv.reshape(-1) + o); JJ.append(np.eye(256)[np.full(len(key), j or 0)] if np.ndim(j) == 0 else j[key[:, 0].astype(int)] @ np.eye(256)[:j.shape[1]]); o += len(key)
            V, N, F = np.vstack(VV), np.vstack(NN), np.concatenate(FF); at = dict(POSITION=s.acc(V @ axes.T, 'VEC3', mm=True), NORMAL=s.acc(N @ axes.T, 'VEC3'))
            if skin is not None: W_ = np.concatenate(JJ); z = np.argsort(-W_, 1)[:, :4]; w = np.take_along_axis(W_, z, 1); z = np.where(w > 0, z, 0); w /= w.sum(1, keepdims=True); at.update(JOINTS_0=s.acc(z, 'VEC4', '|u1'), WEIGHTS_0=s.acc(w, 'VEC4'))
            pr.append(dict(attributes=at, indices=s.acc(F, 'SCALAR', '<u4'), material=m))
        s.d['meshes'].append(dict(name=name, primitives=pr)); n = dict(name=name, mesh=len(s.d['meshes']) - 1)
        if skin is not None: n['skin'] = skin
        s.d['nodes'].append(n); s.d['scenes'][0]['nodes'].append(len(s.d['nodes']) - 1)
    def rig(s, names, par, R, p, clips):
        """R (J,3,3), p (J,3): bind world frames. clips: name -> (R (n,J,3,3), p (n,J,3))"""
        J = len(names); s.names = names; o = len(s.d['nodes']); assert o == 0
        def local(R, p):
            r, t = R.copy(), p.copy()
            for j in range(J):
                k = par[j]
                if k >= 0: r[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); t[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
            return r, t
        def quat(M):
            q = Rotation.from_matrix(M).as_quat()
            for i in range(1, len(q)): q[i] *= -1 if q[i] @ q[i - 1] < 0 else 1
            return q
        W, w = C @ R, p @ C.T; lr, lp = local(W[None], w[None])
        for j in range(J):
            n = dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist()); ch = [k for k in range(J) if par[k] == j]
            if ch: n['children'] = ch
            s.d['nodes'].append(n)
        s.d['scenes'][0]['nodes'] += [j for j in range(J) if par[j] < 0]; ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = W.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', W, w)
        s.d['skins'] = [dict(name='Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=s.acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))]; s.d['animations'] = []
        for c, (R_, p_) in clips.items():
            r, t = local(np.einsum('ab,fjbc->fjac', C, R_), p_ @ C.T); T = s.acc(np.arange(len(r)) / 30, 'SCALAR', mm=True); a = dict(name=c, channels=[], samplers=[])
            for j in range(J):
                for path, v, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
                    if path == 'translation' and np.abs(v - lp[0, j]).max() < 1e-5: continue
                    a['samplers'].append(dict(input=T, output=s.acc(v, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
            s.d['animations'].append(a)
    def save(s, f):
        s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['buffers'] = [dict(byteLength=len(s.b))]; j = json.dumps(s.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b)); print('WROTE', f, f.stat().st_size)
