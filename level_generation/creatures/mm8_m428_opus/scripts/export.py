"""Step 4: export.py [out.glb] [maps_dir]: plain glTF writing (no Blender), run with claude_shared/gltf_venv. Without maps: clay colours, smooth
normals, one primitive per material. With work/maps: the frozen UVs of work/geo_*.npz, body and head textures (LOD0). Model metres, feet at 0; actors.yml scale sizes it."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/clay.glb'; maps = Path(sys.argv[2]) if len(sys.argv) > 2 else None
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); blob = bytearray()
doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m428_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], skins=[], animations=[])
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):
    q = Rotation.from_matrix(M).as_quat()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q
R0 = C @ g['R']; p0 = g['pos'] @ C.T
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
lr, lp = local(R0[None], p0[None])
for j in range(J):
    doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist())); ch = [k for k in range(J) if par[k] == j]
    if ch: doc['nodes'][j]['children'] = ch
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='WomanRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
V, F = g['v'], g['f']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; N[np.linalg.norm(N, axis=1) < .5] = [0, 0, 1]; k_ = np.linalg.norm(g['nh'], axis=1) > .5; N[k_] = g['nh'][k_]      # skin and hands: normals of the detailed surface
top = np.argsort(-g['w'], axis=1)[:, :4]; w = np.take_along_axis(g['w'], top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0; at = None if maps else dict(POSITION=acc(V @ C.T, 'VEC3', mm=True), NORMAL=acc(N @ C.T, 'VEC3'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')); prims = []
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((maps / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
for which, mat, stem in ((('Body', 'M428', 'm428'), ('Head', 'M428Head', 'm428_head')) if maps else ()):
    q = np.load(P / f'work/geo_{which}.npz'); assert np.abs(g['v'][q['ri'].ravel()] - q['v'][q['f'].ravel()]).max() < 5e-5, 'the rig moved after the freeze'; uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; n = q['n'].reshape(-1, 3); assert np.linalg.norm(n, axis=1).min() > .5
    key, inv = np.unique(np.c_[q['ri'].ravel(), np.round(n, 4), np.round(uv, 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
    at_ = dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'), JOINTS_0=acc(top[vid], 'VEC4', 'u1'), WEIGHTS_0=acc(w[vid], 'VEC4'))
    doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))); prims.append(dict(attributes=at_, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); print(which, len(q['ri']), 'tris', len(vid), 'verts')
for i, n in enumerate([] if maps else g['mats']):
    f = F[g['mat'] == i]
    if len(f): doc['materials'].append(dict(name=str(n), pbrMetallicRoughness=dict(baseColorFactor=[.5, .5, .5, 1]))); prims.append(dict(attributes=at, indices=acc(f.ravel(), 'SCALAR', 'u2'), material=len(prims)))
nm_ = 'M428' if maps else 'Woman'; doc['meshes'].append(dict(name=nm_, primitives=prims)); doc['nodes'] += [dict(name=nm_, mesh=0, skin=0), dict(name=nm_ + 'Root', children=[0, J])]; doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); r, t = local(R, c[clip + '|p'] @ C.T); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a)
doc = {k: x for k, x in doc.items() if x != []}
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
