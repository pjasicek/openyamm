"""Step 8b: the painted sword and arrows on their frozen UVs as GLBs of their own. export_props_painted.py [out dir]; axes as the engine attaches them (glTF y = the props' z)."""
import json, struct, sys
import numpy as np
import sets
P = sets.P; O = P / sys.argv[1] if len(sys.argv) > 1 else P / 'export'; O.mkdir(exist_ok=True, parents=True); M = P / 'work/maps'; C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
for which, pre, name, node, shift in (('Sword', '', 'mm7_m398_sword_opus', 'Sword', 0), ('Arrows', 'High.', 'mm7_m398_arrows_opus', 'Arrows', 0), ('Arrows', 'Flank.', 'mm7_m398_arrows_flank_opus', 'ArrowsFlank', 1)):
    q = np.load(P / f'work/frozen/geo_{which}.npz'); lab = sets.labels(q, which); k = np.char.startswith(lab, pre); stem = f'm398_{which.lower()}'; blob = bytearray(); d = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m398_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=node, mesh=0)], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
    def view(b): blob.extend(b'\0' * (-len(blob) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(d['bufferViews']) - 1
    def acc(a, typ, comp, mm=False):
        a = np.ascontiguousarray(a, comp); e = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123}[comp], count=len(a), type=typ)
        if mm: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        d['accessors'].append(e); return len(d['accessors']) - 1
    def tex(f): d['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((M / f).read_bytes()))); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); return dict(index=len(d['textures']) - 1)
    v = (q['v'] - [shift, 0, 0]) @ C; f, uv, n = q['f'][k], q['uv'][k].reshape(-1, 2) * [1, -1] + [0, 1], (q['n'][k] @ C).reshape(-1, 3); key, inv = np.unique(np.c_[f.ravel(), n.round(4), uv.round(6)], axis=0, return_inverse=True); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
    d['meshes'] = [dict(name=node, primitives=[dict(attributes=dict(POSITION=acc(v[key[:, 0].astype(int)], 'VEC3', 'f4', True), NORMAL=acc(n, 'VEC3', 'f4'), TEXCOORD_0=acc(key[:, 4:], 'VEC2', 'f4')), indices=acc(inv.ravel(), 'SCALAR', 'u2'), material=0)])]
    d['materials'] = [dict(name=node, pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))]
    blob.extend(b'\0' * (-len(blob) % 4)); d['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(d).encode(); js += b' ' * (-len(js) % 4); (O / (name + '.glb')).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print(name, int(k.sum()), 'tris')
