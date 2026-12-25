"""Plain glTF writing for all exports: class Glb (nodes, accessors, images, materials) and the axis change (model z up, she looks along -y -> glTF y up)."""
import json, struct
from pathlib import Path
import numpy as np
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
class Glb:
    def __init__(s): s.b = bytearray(); s.d = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m222_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); s.tx = {}
    def view(s, b): s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(b))); s.b.extend(b); return len(s.d['bufferViews']) - 1
    def acc(s, a, typ, comp='f4', mm=False):
        a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=s.view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
        if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
        s.d['accessors'].append(d); return len(s.d['accessors']) - 1
    def tex(s, f):
        f = Path(f)
        if f not in s.tx: s.d['images'].append(dict(name=f.stem, mimeType='image/png', bufferView=s.view(f.read_bytes()))); s.d['textures'].append(dict(source=len(s.d['images']) - 1, sampler=0)); s.tx[f] = len(s.d['textures']) - 1
        return dict(index=s.tx[f])
    def mat(s, name, folder, stem, spec=1.0, two=False):
        F = Path(folder); s.d['materials'].append(dict(name=name, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=s.tex(F / f'{stem}_basecolor.png'), metallicRoughnessTexture=s.tex(F / f'{stem}_orm.png')), normalTexture=s.tex(F / f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=spec), **({'doubleSided': True} if two else {}))); return len(s.d['materials']) - 1
    def prim(s, v, f, n, uv, mat, W=None):
        """v (V,3), f (F,3) rows of v, n (F,3,3), uv (F,3,2) v down, W (V,J) weights -> primitive; corners with equal data are joined"""
        vi = f.ravel(); key, inv = np.unique(np.c_[vi, np.round(n.reshape(-1, 3), 4), np.round(uv.reshape(-1, 2), 6)], axis=0, return_inverse=True); i = key[:, 0].astype(int); m = key[:, 1:4]; l = np.linalg.norm(m, axis=1); assert l.min() > .5, 'normal without length'; at = dict(POSITION=s.acc(v[i] @ C.T, 'VEC3', mm=True), NORMAL=s.acc(m / l[:, None] @ C.T, 'VEC3'), TEXCOORD_0=s.acc(key[:, 4:], 'VEC2'))
        if W is not None: w = W[i]; t = np.argsort(-w, axis=1)[:, :4]; q = np.take_along_axis(w, t, 1); q[q < .004] = 0; q /= q.sum(1)[:, None]; t[q == 0] = 0; at.update(JOINTS_0=s.acc(t, 'VEC4', 'u1'), WEIGHTS_0=s.acc(q, 'VEC4'))
        return dict(attributes=at, indices=s.acc(inv.reshape(-1), 'SCALAR', 'u2'), material=mat)
    def write(s, out):
        for k in ('skins', 'animations', 'images', 'textures', 'materials'):
            if not s.d[k]: del s.d[k]
        s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['buffers'] = [dict(byteLength=len(s.b))]; j = json.dumps(s.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); Path(out).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.b), 0x004E4942) + bytes(s.b)); print('WROTE', out, Path(out).stat().st_size)
