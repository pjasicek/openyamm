"""Step 5: export.py [maps_dir] [out.glb]: LOD0 body and head on the frozen UVs, the rig with its sockets and the clips, and the sword as a GLB of its own (export/mm8_ratman_sword_opus.glb, node Sword, in the socket's frame). Plain glTF writing. Model metres; actors.yml scale sizes it."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[2]; import os; WD = P / 'work'; maps = Path(sys.argv[1]) if len(sys.argv) > 1 else WD / 'maps'; out = Path(sys.argv[2]) if len(sys.argv) > 2 else WD / 'lod0_base.glb'
g = np.load(WD / 'frozen/rig.npz'); c = np.load(WD / 'frozen/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); assert J <= 110
blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_ratman_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):                                               # (n,3,3) -> xyzw, sign-continuous along n
    q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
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
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='RatmanRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))); prims = []
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((maps / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
for which, mat, stem in (('Body', 'Ratman', 'ratman'), ('Head', 'RatmanHead', 'ratman_head')):
    if __import__('os').environ.get('ONLY', which) != which: continue
    q = np.load(WD / ('frozen/geo_Body.npz' if which == 'Body' else 'frozen/geo_Head.npz')); assert np.abs(g['v'][q['ri'].ravel()] - q['v'][q['f'].ravel()]).max() < 5e-5; q = {k: q[k] for k in ('ri', 'uv', 'n', *(('n0',) if 'n0' in q.files else ()))}; q['f'] = q['ri']
    vi = q['ri'].ravel(); uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; n = q['n'].reshape(-1, 3); assert np.linalg.norm(n, axis=1).min() > .5
    n0 = q.get('n0', q['n']).reshape(-1, 3); key, at_, inv = np.unique(np.c_[vi, np.round(n0, 4), np.round(uv, 6)], axis=0, return_index=True, return_inverse=True); vid = key[:, 0].astype(int); n = n[at_] / np.linalg.norm(n[at_], axis=1)[:, None]      # corners told apart by the normals of the first freeze, so the vertices keep their numbers (work/lod)
    W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
    at = dict(POSITION=acc(g['v'][vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))); prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); print(which, len(q['f']), 'tris', len(vid), 'verts')
k = len(doc['nodes']); doc['meshes'].append(dict(name='Ratman', primitives=prims)); doc['nodes'].append(dict(name='Ratman', mesh=0, skin=0)); doc['nodes'].append(dict(name='RatmanRoot', children=[0, k])); doc['scenes'].append(dict(name='Scene', nodes=[k + 1]))
for clip in sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(np.linspace(0, float(c[clip + '|s']) if clip + '|s' in c.files else (len(R) - 1) / 30, len(R)), 'SCALAR', mm=True); T1 = None; a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
if (maps / 'ratman_sword_basecolor.png').exists():
    q = np.load(WD / 'frozen/geo_Sword.npz'); blob = bytearray(); doc = dict(asset=doc['asset'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Sword', mesh=0)], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=doc['samplers']); uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; key, at_, inv = np.unique(np.c_[q['f'].ravel(), np.round(q['n'].reshape(-1, 3), 4), np.round(uv, 6)], axis=0, return_index=True, return_inverse=True); n = q['n'].reshape(-1, 3)[at_]; st = 'ratman_sword'
    doc['materials'].append(dict(name='RatmanSword', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{st}_basecolor.png'), metallicRoughnessTexture=tex(f'{st}_orm.png')), normalTexture=tex(f'{st}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))); doc['meshes'].append(dict(name='Sword', primitives=[dict(attributes=dict(POSITION=acc(q['v'][q['f'].ravel()[at_]], 'VEC3', mm=True), NORMAL=acc(n / np.linalg.norm(n, axis=1)[:, None], 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2')), indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=0)]))
    blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); so = P / 'export/mm8_ratman_sword_opus.glb'; so.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', so, so.stat().st_size, len(q['f']), 'tris')
