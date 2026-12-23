"""Step 6: export.py [withsickle] [nolods]: work/model_base.glb (body, head, LOD1-3 with shadow meshes, rig, clips) and work/sickle_base.glb (attachment on the joint Sword, in its own frame). Plain glTF writing, claude_shared/gltf_venv.
withsickle: the sickle also sits in the model itself (work/whole_base.glb), only for the gates and pictures outside the game."""
import json, struct, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; ARG = sys.argv[1:]; WHOLE = 'withsickle' in ARG; out = P / ('work/whole_base.glb' if WHOLE else 'work/model_base.glb'); M = P / 'work/maps'; sys.path[:0] = [str(P / 'scripts'), str(P.parents[2] / 'tools')]; from geo import load as geo
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m442_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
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
doc['skins'].append(dict(name='M442Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
prims = []; IMG = {}
def tex(f):
    if f not in IMG: doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((M / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); IMG[f] = len(doc['textures']) - 1
    return dict(index=IMG[f])
def material(name, stem):
    for i, m in enumerate(doc['materials']):
        if m['name'] == name: return i
    doc['materials'].append(dict(name=name, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))); return len(doc['materials']) - 1
def prim(V, F, uv, N, W, mat):
    """corner data to shared vertices"""
    vi = F.ravel(); key, inv = np.unique(np.c_[vi, np.round(N.reshape(-1, 3), 4), np.round(uv.reshape(-1, 2) * [1, -1] + [0, 1], 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; at = dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'))
    if W is not None: w0 = W[vid]; top = np.argsort(-w0, axis=1)[:, :4]; w = np.take_along_axis(w0, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0; at.update(JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    return dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=mat)
V, W0 = g['v'].astype(float), g['w'].astype(float); B_, H_, S_ = geo('Body'), geo('Head'), geo('Sickle'); sw = names.index('Sword'); LOD = [[prim(V, B_['f'], B_['uv'], B_['n'], W0, material('M442', 'm442')), prim(V, H_['f'], H_['uv'], H_['n'], W0, material('M442Head', 'm442_head'))]]
if WHOLE: j_ = np.zeros((len(S_['v']), J)); j_[:, sw] = 1; LOD[0].append(prim(S_['v'] @ g['R'][sw].T + g['pos'][sw], S_['f'], S_['uv'], S_['n'] @ g['R'][sw].T, j_, material('Sickle', 'm442_sickle')))
if 'nolods' not in ARG and not WHOLE:
    from geo import corner_normals
    q = np.load(P / 'work/lod/far1.npz'); n1 = corner_normals(q['v'], q['f'], 80); LOD.append([prim(q['v'], q['f'][q['set'] == k], q['uv'][q['set'] == k], n1[q['set'] == k], q['w'], material(m, s)) for k, (m, s) in enumerate((('M442', 'm442'), ('M442Head', 'm442_head')))])
    for lv in (2, 3): q = np.load(P / f'work/lod/far{lv}.npz'); LOD.append([prim(q['v'], q['f'], np.load(P / f'work/lod/uv{lv}.npz')['uv'], np.load(P / f'work/lod/n{lv}.npy'), q['w'], material(f'M442Far{lv}', f'm442_lod{lv}'))])
doc['meshes'] = [dict(name='M442' + (f'_LOD{k}' if k else ''), primitives=p) for k, p in enumerate(LOD)]
if len(LOD) > 1:
    from build_actor_lods import merge_shadow
    sh = []
    for k in range(len(LOD)): m = merge_shadow(doc, blob, doc['meshes'][k]); sh.append(len(doc['meshes'])); doc['meshes'].append(m)
    doc['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3], openyamm_shadow_lods=sh)
print('triangles', [sum(doc['accessors'][p['indices']]['count'] for p in L) // 3 for L in LOD])
doc['nodes'].append(dict(name='M442', mesh=0, skin=0)); doc['nodes'].append(dict(name='M442Root', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: val = val[:1]; tt = None
            else: tt = T
            if tt is None: continue
            a['samplers'].append(dict(input=tt, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); 0
if not doc['images']: del doc['images'], doc['textures']
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
