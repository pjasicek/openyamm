"""export_sickle.py: work/sickle_base.glb: the sickle with LOD1-3 in the frame of the joint Sword (the game draws an attachment with that node's matrix). claude_shared/gltf_venv."""
import json, struct
import numpy as np
from geo import P, load, corner_normals
M = P / 'work/maps'; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m442_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Sword', mesh=0)], meshes=[], accessors=[], bufferViews=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123}[comp], count=len(a), type=typ)
    if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((M / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
doc['materials'] = [dict(name='Sickle', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex('m442_sickle_basecolor.png'), metallicRoughnessTexture=tex('m442_sickle_orm.png')), normalTexture=tex('m442_sickle_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))]; q0 = load('Sickle'); cnt = []
for lv in range(4):
    q = q0 if lv == 0 else np.load(P / f'work/lod/sickle{lv}.npz'); V, F, uv = q['v'], q['f'], q['uv']; n = q0['n'] if lv == 0 else corner_normals(V, F, 40); vi = F.ravel(); key, inv = np.unique(np.c_[vi, np.round(n.reshape(-1, 3), 4), np.round(uv.reshape(-1, 2) * [1, -1] + [0, 1], 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); k = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; cnt.append(len(F))
    doc['meshes'].append(dict(name='Sword' + (f'_LOD{lv}' if lv else ''), primitives=[dict(attributes=dict(POSITION=acc(V[vid], 'VEC3', mm=True), NORMAL=acc(k, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2')), indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=0)]))
doc['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3]); blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); (P / 'work/sickle_base.glb').write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('SICKLE', cnt)
