"""Step 4a: export.py [maps_dir] [out.glb]: LOD0 body and head primitives, rig and clips as plain glTF (no Blender), run with claude_shared/gltf_venv.
Without maps (export.py x <out>) it writes an untextured GLB (one flat colour each) for the shared gait, look and see-through checks."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; maps = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/maps'; out = Path(sys.argv[2]) if len(sys.argv) > 2 else P / 'work/clay.glb'
g = np.load(P / 'work/rig.npz'); c = np.load(Path(sys.argv[3]) if len(sys.argv) > 3 else P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m398_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
def view(b):
    blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):                                               # (n,3,3) -> xyzw, sign-continuous along n
    from scipy.spatial.transform import Rotation
    q = Rotation.from_matrix(M).as_quat()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q
R0 = C @ g['R']; p0 = g['pos'] @ C.T                        # joint frames keep their own axes, the world turns to y up
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
lr, lp = local(R0[None], p0[None])
for j in range(J): doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist()))
for j in range(J):
    ch = [k for k in range(J) if par[k] == j]
    if ch: doc['nodes'][j]['children'] = ch
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
doc['skins'].append(dict(name='SkeletonWarriorRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
prims = []
def tex(f):
    b = (maps / f).read_bytes(); doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view(b))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
if (maps / 'm398_basecolor.png').exists():               # painted: body and head on the frozen UVs
    fz = P / 'work/frozen'; h_ = np.load(fz / 'rig.npz'); assert np.array_equal(h_['v'], g['v']) and np.array_equal(h_['f'], g['f']), 'the rig is not the frozen one'
    for which, mat, stem in (('Body', 'M398', 'm398'), ('Head', 'M398Head', 'm398_head')):
        q = np.load(fz / f'geo_{which}.npz'); vi, uv, n = q['f'].ravel(), q['uv'].reshape(-1, 2) * [1, -1] + [0, 1], q['n'].reshape(-1, 3); key, inv = np.unique(np.c_[vi, np.round(n, 4), np.round(uv, 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
        W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
        at = dict(POSITION=acc(g['v'][vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
        doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0)))
        prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); print(which, len(q['f']), 'tris', len(vid), 'verts')
else:
    V, F, FN = g['v'], g['f'], np.zeros((len(g['f']), 3, 3)); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); un = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-15); at_ = [[] for _ in V]
    for i, t_ in enumerate(F):
        for v in t_: at_[v].append(i)
    for i, t_ in enumerate(F):
        for k, v in enumerate(t_): q = [j for j in at_[v] if un[j] @ un[i] > (-.1 if g['soft'][i] else .5)]; n = fn[q].sum(0); FN[i, k] = n / (np.linalg.norm(n) + 1e-15)
    KIND = [('Steel', [.42, .44, .47, 1], ('Helm', 'Cuir', 'Cuff', 'Hand', 'Finger', 'Boot')), ('Gold', [.62, .46, .20, 1], ('Rim',)), ('Bone', [.72, .66, .54, 1], ('Bone', 'Skull', 'Jaw', 'Teeth')), ('Cloth', [.36, .36, .55, 1], ('Breech',)), ('Dark', [.07, .06, .06, 1], ('Lining',)), ('Sinew', [.45, .17, .12, 1], ('Sinew',))]; pk = [str(g['parts'][p]) for p in g['part'][F[:, 0]]]; g = dict(g); g['mat'] = np.array([next(i for i, x in enumerate(KIND) if q.startswith(x[2])) for q in pk])
    for m_, (mat, col, _) in enumerate(KIND):
        k = g['mat'] == m_; vi, n = F[k].ravel(), FN[k].reshape(-1, 3); key, inv = np.unique(np.c_[vi, np.round(n, 4)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / (np.linalg.norm(key[:, 1:4], axis=1)[:, None] + 1e-15)
        W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
        at = dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')); doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(baseColorFactor=col, metallicFactor=0, roughnessFactor=.8)))
        prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=m_)); print(mat, int(k.sum()), 'tris', len(vid), 'verts')
doc['meshes'].append(dict(name='Skeleton', primitives=prims)); doc['nodes'].append(dict(name='Skeleton', mesh=0, skin=0)); doc['nodes'].append(dict(name='SkeletonRoot', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: val = val[:1]; tt = None
            else: tt = T
            if tt is None: continue
            a['samplers'].append(dict(input=tt, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
if not doc['images']: del doc['images'], doc['textures'], doc['samplers']
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
