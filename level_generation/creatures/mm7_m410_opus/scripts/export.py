"""LOD0 on the frozen UVs with the painted maps, the rig and all clips -> work/lod0_base.glb. The dagger is its own attachment on two joints (Dagger, Dagger_Sheathed), one of them at size 0. export.py [out.glb]. Run with claude_shared/gltf_venv."""
import json, struct, sys, re
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0_base.glb'; maps = P / 'work/maps'
g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); parts = [str(x) for x in g['parts']]
blob = bytearray()
doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m410_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], skins=[], animations=[])
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(); blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); blob.extend(a.tobytes())
    d = dict(bufferView=len(doc['bufferViews']) - 1, componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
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
    ch = [k for k in range(J) if par[k] == j]; doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist(), **({'children': ch} if ch else {})))
doc['nodes'][names.index('Dagger')]['scale'] = [0., 0., 0.]
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
doc['skins'].append(dict(name='M410Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((maps / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
prims = []; tris = 0
for which, mat, stem in (('Body', 'M410', 'm410'), ('Head', 'M410Head', 'm410_head')):
    q = np.load(P / f'work/frozen/geo_{which}.npz'); assert np.abs(g['v'] - q['v']).max() < 1e-9; vi = q['f'].ravel(); uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; n = q['n'].reshape(-1, 3); assert np.linalg.norm(n, axis=1).min() > .5
    key, inv = np.unique(np.c_[vi, np.round(n, 4), np.round(uv, 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0; tris += len(q['f'])
    at = dict(POSITION=acc(g['v'][vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))); prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); print(which, len(q['f']), 'tris', len(vid), 'verts')
doc['meshes'].append(dict(name='M410', primitives=prims)); doc['nodes'] += [dict(name='M410', mesh=0, skin=0), dict(name='M410Root', children=[0, J])]; doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}):
    r, t = local(np.einsum('ab,fjbc->fjac', C, c[clip + '|R']), c[clip + '|p'] @ C.T); dur = float(c[clip + '|s']) if clip + '|s' in c.files else (len(r) - 1) / 30; T = acc(np.linspace(0, dur, len(r)), 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[]); moved = []
    for j in range(J):
        if names[j].startswith('Dagger'): continue      # fixed to hand and sheath
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j:
                if np.abs(val - lp[0, j]).max() < 2e-5: continue
                moved.append(names[j])
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    if clip + '|hold' in c.files:                           # two daggers: in the hand and in the sheath, one of them at size 0, changed in a step
        m = c[clip + '|hold']; k = [0] + [i for i in range(1, len(m)) if m[i] != m[i - 1]]; tk = np.array(k) / max(1, len(m) - 1) * dur; tk = tk if len(tk) > 1 else np.r_[tk, dur]; Td = acc(tk, 'SCALAR', mm=True)
        for n_, on_ in (('Dagger', True), ('Dagger_Sheathed', False)):
            v_ = np.array([float(m[i] == on_) for i in k]); v_ = v_ if len(v_) > 1 else np.r_[v_, v_]; a['samplers'].append(dict(input=Td, output=acc(np.repeat(v_[:, None], 3, 1), 'VEC3'), interpolation='STEP')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=names.index(n_), path='scale')))
    doc['animations'].append(a); print(clip, len(r), 'frames; moving joints besides the root:', moved)
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size, 'triangles', tris, 'joints', J)
