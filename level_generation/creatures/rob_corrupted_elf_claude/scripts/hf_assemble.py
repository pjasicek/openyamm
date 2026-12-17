"""Head-fix lane: the new head set into the body GLB (after hf_carry.py and hf_far.py).

1. LOD0 head shell to its own primitive: its 1682 triangles leave LOD0 primitive 0 (the body keeps every vertex; the
   index list loses them) and come back as three primitives ElfHead_A/B/C (one per tier: its variant shows it, the
   others Elf_Hidden; default material: A's own, B/C Elf_Hidden) with the head layout (hf_uv.py) and each tier's 1K
   base colour, normal and metal/roughness maps. Positions, normals, joints and weights are the body vertices' own
   (split only where the new layout has a seam): the shell's border stays exactly on the body. LOD1-3 and the shadow
   meshes keep the head in the body (hf_carry.py and hf_far.py put the new paint into their maps).
2. Tier A hair: every primitive of material Elf_hair_a (the Meshy hair cap, every LOD and shadow mesh) gets the new
   hair and ears (hf_hair_part.py npz, outer surface) in its own accessors; Elf_hair_a takes the new maps (base colour
   image replaced, normal and metal/roughness added). Variant mappings unchanged (A only).
Usage: hf_assemble.py <in glb> <out glb> <head npz> <uv_head npz> <hair part npz> <maps dir>
maps dir: head_{a,b,c}_final_{basecolor,normal,metal_rough}.png, hair_a_final_{basecolor,normal,metal_rough}.png"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

SRC, OUT, HEAD, UVH, HAIR, MAPS = sys.argv[1:7]
M = Path(MAPS)
g = Glb(SRC)
doc = g.doc
mats = doc['materials']
mid = {m['name']: i for i, m in enumerate(mats)}
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
skin_names = [doc['nodes'][j].get('name') for j in doc['skins'][0]['joints']]
ex = doc['meshes'][0]['extras']
LOD_MESHES = [0] + ex['openyamm_lods']
SHADOW_MESHES = ex['openyamm_shadow_lods']
hid = mid['Elf_Hidden']
sampler = 0 if doc.get('samplers') else None


def new_accessor(values, gl_type, component, target):
    values = np.ascontiguousarray(values)
    doc['bufferViews'].append({'buffer': 0, 'byteLength': 0, **({'target': target} if target else {})})
    a = {'bufferView': len(doc['bufferViews']) - 1, 'componentType': component, 'count': 0, 'type': gl_type}
    if gl_type == 'VEC3' and component == 5126:
        a['min'] = [0, 0, 0]
        a['max'] = [0, 0, 0]
    doc['accessors'].append(a)
    i = len(doc['accessors']) - 1
    g.set_accessor(i, values if values.ndim > 1 else values.reshape(-1))
    return i


def add_texture(png_path):
    doc.setdefault('images', []).append({'name': Path(png_path).stem, 'mimeType': 'image/png', 'bufferView': 0})
    ii = len(doc['images']) - 1
    g.set_image(ii, open(png_path, 'rb').read())
    tex = {'source': ii}
    if sampler is not None:
        tex['sampler'] = sampler
    doc.setdefault('textures', []).append(tex)
    return len(doc['textures']) - 1


# 1. head shell
body = doc['meshes'][0]['primitives'][0]
A = body['attributes']
P = g.accessor(A['POSITION']).astype(np.float32)
N = g.accessor(A['NORMAL']).astype(np.float32)
J = g.accessor(A['JOINTS_0'])
W = g.accessor(A['WEIGHTS_0']).astype(np.float32)
T = g.accessor(body['indices']).reshape(-1, 3).astype(np.int64)
h = np.load(HEAD)
src_tri = h['src_tri']
assert np.allclose(P[T[src_tri]], h['P'][h['T']], atol=1e-6), 'head.npz was not taken from this GLB'
huv = np.load(UVH)['uv'].astype(np.float32)
keep = np.ones(len(T), bool)
keep[src_tri] = False
g.set_accessor(body['indices'], T[keep].reshape(-1).astype(np.dtype(g.accessor(body['indices']).dtype)))
cv = T[src_tri].reshape(-1)
key = np.c_[cv, np.round(huv.reshape(-1, 2) * 1e6).astype(np.int64)]
_, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
hv, huv_v, htri = cv[first], huv.reshape(-1, 2)[first], inv.reshape(-1, 3)
print(f'HEAD: {len(src_tri)} triangles out of LOD0 primitive 0 ({keep.sum()} left); head primitive {len(hv)} '
      f'vertices ({len(np.unique(cv))} body vertices)')
shared = {
    'POSITION': new_accessor(P[hv], 'VEC3', 5126, 34962),
    'NORMAL': new_accessor(N[hv], 'VEC3', 5126, 34962),
    'TEXCOORD_0': new_accessor(huv_v, 'VEC2', 5126, 34962),
    'JOINTS_0': new_accessor(J[hv].astype(J.dtype), 'VEC4', 5121 if J.dtype == np.uint8 else 5123, 34962),
    'WEIGHTS_0': new_accessor(W[hv], 'VEC4', 5126, 34962),
}
hidx = new_accessor(htri.astype(np.uint16).reshape(-1), 'SCALAR', 5123, 34963)
for vi, vname in enumerate(variants):
    t = vname[-1]
    m = {'name': f'ElfHead_{t.upper()}', 'doubleSided': False,
         'normalTexture': {'index': add_texture(M / f'head_{t}_final_normal.png')},
         'pbrMetallicRoughness': {'baseColorTexture': {'index': add_texture(M / f'head_{t}_final_basecolor.png')},
                                  'metallicRoughnessTexture': {'index': add_texture(M / f'head_{t}_final_metal_rough.png')},
                                  'metallicFactor': 0.0}}
    mats.append(m)
    mi = len(mats) - 1
    others = [i for i in range(len(variants)) if i != vi]
    doc['meshes'][0]['primitives'].append({
        'attributes': dict(shared), 'indices': hidx, 'material': mi if vi == 0 else hid, 'mode': 4,
        'extensions': {'KHR_materials_variants': {'mappings': [{'material': mi, 'variants': [vi]},
                                                               {'material': hid, 'variants': others}]}}})
    print(f'HEAD material {m["name"]} for variant {vname}')

# 2. tier A hair
z = np.load(HAIR)
remap = np.array([skin_names.index(n) for n in z['joint_names']])
hm = mid['Elf_hair_a']
for li in range(4):
    for mesh in (LOD_MESHES[li], SHADOW_MESHES[li]):
        prims = [p for p in doc['meshes'][mesh]['primitives'] if p['material'] == hm]
        assert len(prims) == 1, (mesh, len(prims))
        pa = prims[0]['attributes']
        g.set_accessor(pa['POSITION'], z[f'lod{li}_outer_positions'])
        g.set_accessor(pa['NORMAL'], z[f'lod{li}_outer_normals'])
        if 'TEXCOORD_0' in pa:
            g.set_accessor(pa['TEXCOORD_0'], z[f'lod{li}_outer_uv'])
        jt = doc['accessors'][pa['JOINTS_0']]['componentType']
        g.set_accessor(pa['JOINTS_0'], remap[z[f'lod{li}_outer_joints']].astype(np.uint8 if jt == 5121 else np.uint16))
        g.set_accessor(pa['WEIGHTS_0'], z[f'lod{li}_outer_weights'])
        g.set_accessor(prims[0]['indices'], z[f'lod{li}_outer_triangles'].reshape(-1))
        for k in list(pa):
            if k not in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0'):
                pa.pop(k)
    print(f'HAIR LOD{li}: {len(z[f"lod{li}_outer_triangles"])} triangles')
hmat = mats[hm]
src = doc['textures'][hmat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
g.set_image(src, open(M / 'hair_a_final_basecolor.png', 'rb').read(), name='hair_a_final_basecolor')
hmat['normalTexture'] = {'index': add_texture(M / 'hair_a_final_normal.png')}
hmat['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': add_texture(M / 'hair_a_final_metal_rough.png')}
hmat['pbrMetallicRoughness'].pop('roughnessFactor', None)
hl = mats[mid['Elf_hair_a_lining']]               # unused (the cap had no lining); keeps the same base colour
hl['pbrMetallicRoughness']['baseColorTexture'] = dict(hmat['pbrMetallicRoughness']['baseColorTexture'])
g.save(OUT)
print('WROTE', OUT)
