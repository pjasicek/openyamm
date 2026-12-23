"""Step 4a: export.py [maps_dir] [out.glb]: LOD0 body and head primitives on the frozen UVs, the rig and the clips. Plain glTF
writing (no Blender), run with claude_shared/gltf_venv. Needs work/geo_<set>.npz (uv.py). The arrow carries a scale track (0 = not there). Model metres; actors.yml scale sizes it."""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; maps = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/maps'; out = Path(sys.argv[2]) if len(sys.argv) > 2 else P / 'work/lod0.glb'
g = np.load(P / 'work/rig_split.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm6_arc1_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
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
doc['skins'].append(dict(name='ArcherRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
prims = []
def tex(f):
    b = (maps / f).read_bytes(); doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view(b))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
for which, mat, stem in (('Body', 'Archer', 'arc1'), ('Head', 'ArcherHead', 'arc1_head')):
    q = np.load(P / f'work/geo_{which}.npz'); assert np.abs(q['v'] - g['v']).max() < 1e-6 and (g['f'][q['tri']] == q['f']).all(), 'the frozen UVs belong to another mesh'
    N_ = q['n'].copy(); fn = np.cross(q['v'][q['f'][:, 1]] - q['v'][q['f'][:, 0]], q['v'][q['f'][:, 2]] - q['v'][q['f'][:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; bad = ~(np.linalg.norm(N_, axis=2) > .5); N_[bad] = np.repeat(fn[:, None], 3, 1)[bad]; bad = ~(np.linalg.norm(N_, axis=2) > .5); N_[bad] = [0, 0, 1]
    vi = q['f'].ravel(); uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; n = N_.reshape(-1, 3); key, inv = np.unique(np.c_[vi, np.round(n, 4), np.round(uv, 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
    W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
    at = dict(POSITION=acc(g['v'][vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    m = dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))
    if (maps / f'{stem}_basecolor.png').exists(): m['pbrMetallicRoughness'].update(baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')); m['normalTexture'] = tex(f'{stem}_normal.png')
    if m['pbrMetallicRoughness'].get('baseColorTexture') and Image.open(maps / f'{stem}_basecolor.png').mode == 'RGBA': m.update(alphaMode='MASK', alphaCutoff=.5)      # soft ends of the hair (head_paint.py)
    doc['materials'].append(m); prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); print(which, len(q['f']), 'tris', len(vid), 'verts')
doc['meshes'].append(dict(name='Archer', primitives=prims)); doc['nodes'].append(dict(name='Archer', mesh=0, skin=0)); doc['nodes'].append(dict(name='ArcherRoot', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c.files if k[0] != '_'}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: val = val[:1]; tt = None
            else: tt = T
            if tt is None: continue
            a['samplers'].append(dict(input=tt, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    if (clip + '|s') in c.files: q_ = np.repeat(np.maximum(c[clip + '|s'], 0)[:, None], 3, 1); a['samplers'].append(dict(input=T, output=acc(q_, 'VEC3'), interpolation='STEP')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=names.index('Arrow'), path='scale')))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
if not doc['images']: del doc['images'], doc['textures']
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
