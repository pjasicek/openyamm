"""Step 7: export.py [out.glb]: the painted game mesh (two texture sets, the corner normals the bake used), rig and clips as LOD0. Plain glTF writing, run with
claude_shared/gltf_venv. Metres, y up. The linings are modelled, so LOD0 needs no twins."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0_base.glb'; maps = P / 'work/maps'; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; par = g['parent'].astype(int); J = len(N); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); bl = bytearray(); D = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m190_opus'), scene=0, accessors=[], bufferViews=[], animations=[])
def acc(a, typ, ct, mm=False):
    a = np.ascontiguousarray(a); bl.extend(b'\0' * (-len(bl) % 4)); D['bufferViews'].append(dict(buffer=0, byteOffset=len(bl), byteLength=a.nbytes)); bl.extend(a.tobytes()); d = dict(bufferView=len(D['bufferViews']) - 1, componentType=ct, count=len(a), type=typ)
    if typ is None: return len(D['bufferViews']) - 1
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    D['accessors'].append(d); return len(D['accessors']) - 1
def quat(M):
    q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q.astype('f4')
def local(R, p):
    r, t = R.copy(), p.copy()
    for j in range(J):
        k = par[j]
        if k >= 0: r[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); t[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return r, t
R0, p0 = C @ g['R'], g['pos'] @ C.T; r, t = local(R0[None], p0[None]); D['nodes'] = [dict(name=N[j], translation=t[0, j].tolist(), rotation=quat(r[:, j])[0].tolist()) for j in range(J)]
for j in range(J):
    ch = [k for k in range(J) if par[k] == j]
    if ch: D['nodes'][j]['children'] = ch
V, F, CN, W = g['v'] + np.load(P / 'work/tuck.npy'), g['f'], g['cn'].copy(), g['w']; fl = np.linalg.norm(CN, axis=2).min(1) < .99; q = np.cross(V[F[fl, 1]] - V[F[fl, 0]], V[F[fl, 2]] - V[F[fl, 0]]); CN[fl] = (q / np.linalg.norm(q, axis=1)[:, None])[:, None]  # a mail sliver of .35 mm2 whose two sides cancel
bad = np.linalg.norm(CN, axis=2); assert np.isfinite(CN).all() and (abs(bad - 1) < .01).all(), ('broken normals', np.unique(np.nonzero(abs(bad - 1) >= .01)[0])[:10])
UV = np.zeros((len(F), 3, 2)); mat = np.full(len(F), -1)
for k, s in enumerate(('Body', 'Head')): q = np.load(P / f'work/geo_{s}.npz'); assert np.abs(q['v'][q['f']] - V[F[q['fid']]]).max() < .03, s; UV[q['fid']] = q['uv']; mat[q['fid']] = k
assert (mat >= 0).all()
def image(p): D.setdefault('images', []).append(dict(name=p.stem, mimeType='image/png', bufferView=acc(np.frombuffer(p.read_bytes(), 'u1'), None, 0))); D['samplers'] = [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]; D.setdefault('textures', []).append(dict(sampler=0, source=len(D['images']) - 1)); return len(D['textures']) - 1
prim = []; D['materials'] = []
for k, (name, stem) in enumerate((('M190', 'm190'), ('M190Head', 'm190_head'))):      # corners with the same vertex, normal and UV share a vertex
    m = mat == k; key, inv = np.unique(np.c_[F[m].ravel(), np.round(CN[m].reshape(-1, 3), 4), np.round(UV[m].reshape(-1, 2), 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); nk = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; top = np.argsort(-W[vid], 1)[:, :4]; w = np.take_along_axis(W[vid], top, 1).astype('f4'); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
    at = dict(POSITION=acc((V[vid] @ C.T).astype('f4'), 'VEC3', 5126, True), NORMAL=acc((nk @ C.T).astype('f4'), 'VEC3', 5126), TEXCOORD_0=acc((key[:, 4:] * [1, -1] + [0, 1]).astype('f4'), 'VEC2', 5126), JOINTS_0=acc(top.astype('u1'), 'VEC4', 5121), WEIGHTS_0=acc(w, 'VEC4', 5126)); prim.append(dict(attributes=at, indices=acc(inv.reshape(-1).astype('<u2'), 'SCALAR', 5123), material=k)); t = [image(maps / f'{stem}_{x}.png') for x in ('basecolor', 'normal', 'orm')]
    D['materials'].append(dict(name=name, normalTexture=dict(index=t[1]), pbrMetallicRoughness=dict(baseColorTexture=dict(index=t[0]), metallicRoughnessTexture=dict(index=t[2]), metallicFactor=0, roughnessFactor=1), extras=dict(openyamm_specular=1.0, openyamm_specular_mask=True, **(dict(openyamm_edge_darkening=.1) if name == 'M190Head' else {}))))
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
D['meshes'] = [dict(name='M190', primitives=prim)]; D['skins'] = [dict(joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16).astype('f4'), 'MAT4', 5126))]; D['nodes'] += [dict(name='M190', mesh=0, skin=0), dict(name='Root', children=[0, J])]; D['scenes'] = [dict(nodes=[J + 1])]
for k in sorted({x.split('|')[0] for x in c.files}):
    R, p = np.einsum('ab,fjbc->fjac', C, c[k + '|R']), c[k + '|p'] @ C.T; r, t = local(R, p); T = acc((np.arange(len(R)) / 30).astype('f4'), 'SCALAR', 5126, True); a = dict(name=k, channels=[], samplers=[]); D['animations'].append(a)
    for j in range(J):
        for path, v, ty in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j].astype('f4'), 'VEC3')): a['samplers'].append(dict(input=T, output=acc(v, ty, 5126), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
bl.extend(b'\0' * (-len(bl) % 4)); D['buffers'] = [dict(byteLength=len(bl))]; js = json.dumps(D).encode(); js += b' ' * (-len(js) % 4); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bl)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bl), 0x004E4942) + bl); print('WROTE', out, len(F), 'tris', len(bl) // 1024, 'KB')
