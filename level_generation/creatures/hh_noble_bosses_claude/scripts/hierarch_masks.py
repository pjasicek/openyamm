"""The Hierarch's old export had no region masks, so tp_apply had none to repoint and his ramps did nothing (raw paint:
red wings); his two skins also shared one material per primitive, so kc_apply's last-keyed skin won for both. This
step, on the pre-LOD GLB:

1. adds region masks: Noble_Body / Noble_Head take the carried body/head masks (the same overseer layout as the
   Conductor's: copied from <mask source glb>), <Shell> takes <shell mask png>;
2. gives `hierarch_dark` its own copy of every material it shares with another variant (same name, so kc_apply's
   reference lookup and prefixes still match).

    hierarch_masks.py <in.glb> <out.glb> <mask source glb> <shell material> <shell mask png> [split variant]
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from region_variants import read_glb, write_glb  # noqa: E402

src, dst, mask_src, shell_name, shell_png = sys.argv[1:6]
split = sys.argv[6] if len(sys.argv) > 6 else 'hierarch_dark'
doc, binary = read_glb(src)
binary = bytearray(binary)
sdoc, sbin = read_glb(mask_src)


def image_bytes(d, b, texture):
    image = d['images'][d['textures'][texture]['source']]
    view = d['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    return bytes(b[start:start + view['byteLength']]), image.get('mimeType', 'image/png')


def add_texture(data, mime, like_texture):
    global binary
    binary += b'\0' * (-len(binary) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
    binary += data
    doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': mime})
    texture = {'source': len(doc['images']) - 1}
    if 'sampler' in doc['textures'][like_texture]:
        texture['sampler'] = doc['textures'][like_texture]['sampler']
    doc['textures'].append(texture)
    return len(doc['textures']) - 1


masks = {}
for name in ('Noble_Body', 'Noble_Head'):
    source = next(m for m in sdoc['materials'] if m['name'] == name)
    masks[name] = image_bytes(sdoc, sbin, source['extras']['openyamm_region_mask']['index'])
masks[shell_name] = (Path(shell_png).read_bytes(), 'image/png')
created = {}
for material in doc['materials']:
    base = material['name'].split('_LOD')[0]
    if base not in masks or material['name'] != base:
        continue          # LOD0/LOD1 materials only (repair re-bakes the far LODs from LOD0)
    if base not in created:
        like = material['pbrMetallicRoughness']['baseColorTexture']['index']
        created[base] = add_texture(*masks[base], like)
    material.setdefault('extras', {})['openyamm_region_mask'] = {'index': created[base]}
print('MASKS', {k: v for k, v in created.items()})

names = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
vi = names.index(split)
copies = {}
for mesh in doc['meshes']:
    for primitive in mesh['primitives']:
        mappings = primitive.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
        for mapping in list(mappings):
            if vi in mapping['variants'] and len(mapping['variants']) > 1:
                mapping['variants'].remove(vi)
                m = mapping['material']
                if m not in copies:
                    doc['materials'].append(copy.deepcopy(doc['materials'][m]))
                    copies[m] = len(doc['materials']) - 1
                mappings.append({'material': copies[m], 'variants': [vi]})
print('SPLIT', split, len(copies), 'materials copied')
write_glb(dst, doc, bytes(binary))
print('WROTE', dst)
