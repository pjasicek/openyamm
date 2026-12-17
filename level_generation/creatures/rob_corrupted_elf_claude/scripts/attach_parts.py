"""Corrupted Elf: add tier-only cloth parts (hood_shell.py / cloak npz files) to the body GLB.

Each part becomes one primitive in each LOD mesh (lod0..3 of its npz) and, outer surface only, in each shadow mesh,
skinned to the body's skin (the npz joint names are matched to the skin by name). Its material is Elf_<name> for its
tier's variant and Elf_Hidden (alphaMode MASK, base colour alpha 0: every fragment discarded, colour and shadow
passes, as rob_dwarf's hide_horns_c.py) for the other tiers; the primitive's default material is Elf_Hidden.
Elf_<name> is single-sided (the part carries its own lining, or is a closed surface: a part npz with no inner
triangles gets no lining primitive) with a base colour texture when --tex <png> is given
(PNG bytes embedded), else a flat placeholder colour.

Usage: attach_parts.py <in glb> <out glb> <part.npz>:<tier a|b|c>[:<texture png>|:#rrggbb] [...]"""
import copy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

SRC, OUT = sys.argv[1:3]
specs = sys.argv[3:]
g = Glb(SRC)
doc = g.doc
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
skin = doc['skins'][0]
skin_names = [doc['nodes'][j].get('name') for j in skin['joints']]
mats = doc['materials']
lods = doc['meshes'][0].get('extras', {}).get('openyamm_lods', [])
body_mesh = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
ex = doc['meshes'][body_mesh]['extras']
LOD_MESHES = [body_mesh] + ex['openyamm_lods']
SHADOW_MESHES = ex['openyamm_shadow_lods']
assert len(LOD_MESHES) == 4 and len(SHADOW_MESHES) == 4, (LOD_MESHES, SHADOW_MESHES)

hid = next((i for i, mt in enumerate(mats) if mt['name'] == 'Elf_Hidden'), None)
if hid is None:
    mats.append({'name': 'Elf_Hidden', 'alphaMode': 'MASK', 'alphaCutoff': 0.5,
                 'pbrMetallicRoughness': {'baseColorFactor': [1.0, 1.0, 1.0, 0.0], 'metallicFactor': 0.0}})
    hid = len(mats) - 1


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
    data = open(png_path, 'rb').read()
    doc.setdefault('images', []).append({'name': Path(png_path).stem, 'mimeType': 'image/png', 'bufferView': 0})
    ii = len(doc['images']) - 1
    g.set_image(ii, data)
    sampler = 0 if doc.get('samplers') else None
    tex = {'source': ii}
    if sampler is not None:
        tex['sampler'] = sampler
    doc.setdefault('textures', []).append(tex)
    return len(doc['textures']) - 1


report = []
for spec in specs:
    parts = spec.split(':')
    path, tier = parts[0], parts[1]
    look = parts[2] if len(parts) > 2 else '#808080'
    z = np.load(path)
    name = str(z['name'])
    vi = variants.index(next(v for v in variants if v.endswith('_' + tier)))
    mat = {'name': f'Elf_{name}', 'doubleSided': False,
           'pbrMetallicRoughness': {'metallicFactor': 0.0, 'roughnessFactor': 0.9}}
    if look.startswith('#'):
        mat['pbrMetallicRoughness']['baseColorFactor'] = [int(look[i:i + 2], 16) / 255 for i in (1, 3, 5)] + [1.0]
    else:
        mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': add_texture(look)}
    mats.append(mat)
    mi = len(mats) - 1
    lining = copy.deepcopy(mat)                       # the inside: a flat colour darker; a painted texture as it is
    lining['name'] = f'Elf_{name}_lining'                 # (shell_paint.py paints the lining's own chart)
    pbr = lining['pbrMetallicRoughness']
    if look.startswith('#'):
        pbr['baseColorFactor'] = [c * 0.55 for c in pbr.get('baseColorFactor', [1, 1, 1, 1])[:3]] + [1.0]
    mats.append(lining)
    li_mat = len(mats) - 1
    remap = np.array([skin_names.index(n) for n in z['joint_names']])
    others = [i for i in range(len(variants)) if i != vi]

    def primitive(tag, li, material):
        attrs = {
            'POSITION': new_accessor(z[f'lod{li}_{tag}_positions'].astype(np.float32), 'VEC3', 5126, 34962),
            'NORMAL': new_accessor(z[f'lod{li}_{tag}_normals'].astype(np.float32), 'VEC3', 5126, 34962),
            'TEXCOORD_0': new_accessor(z[f'lod{li}_{tag}_uv'].astype(np.float32), 'VEC2', 5126, 34962),
            'JOINTS_0': new_accessor(remap[z[f'lod{li}_{tag}_joints']].astype(np.uint8), 'VEC4', 5121, 34962),
            'WEIGHTS_0': new_accessor(z[f'lod{li}_{tag}_weights'].astype(np.float32), 'VEC4', 5126, 34962),
        }
        tris = z[f'lod{li}_{tag}_triangles']
        assert tris.max() < 65536
        # default material: the part's own (the gates select cloth by material name); the tiers by variant
        return {'attributes': attrs,
                'indices': new_accessor(tris.astype(np.uint16).reshape(-1), 'SCALAR', 5123, 34963),
                'material': material, 'mode': 4,
                'extensions': {'KHR_materials_variants': {'mappings': [
                    {'material': material, 'variants': [vi]}, {'material': hid, 'variants': others}]}}}

    for li in range(4):
        doc['meshes'][LOD_MESHES[li]]['primitives'].append(primitive('outer', li, mi))
        if len(z[f'lod{li}_inner_triangles']):        # a part without a lining (the A hair cap) has none
            doc['meshes'][LOD_MESHES[li]]['primitives'].append(primitive('inner', li, li_mat))
        doc['meshes'][SHADOW_MESHES[li]]['primitives'].append(primitive('outer', li, mi))
        report.append(f'{name} -> tier {tier} LOD{li}: outer {len(z[f"lod{li}_outer_triangles"])} + lining/rim '
                      f'{len(z[f"lod{li}_inner_triangles"])} triangles')
g.save(OUT)
for r in report:
    print('ATTACH', r)
print('WROTE', OUT)
