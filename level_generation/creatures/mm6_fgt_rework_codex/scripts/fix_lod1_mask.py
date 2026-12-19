"""Rebuild the LOD1 region mask with four independent channels, leaving everything else in the GLB unchanged.

paint.py first shrank this mask as one RGBA image. Pillow premultiplies RGB by alpha when it resizes RGBA, and alpha
is the skin region here, so the fabric, leather and copper regions became zero: every tier showed the Thug's green at
LOD1 (Discord report of 2026-12-18).

    fix_lod1_mask.py <in.glb> <out.glb>
"""
from common import *
from PIL import Image
import io


def mask_image(glb, mesh):
    material = glb.json['materials'][glb.json['meshes'][mesh]['primitives'][0]['material']]
    return glb.json['textures'][material['extras']['openyamm_region_mask']['index']]['source']


def image_bytes(glb, image):
    view = glb.json['bufferViews'][glb.json['images'][image]['bufferView']]
    start = view.get('byteOffset', 0)
    return bytes(glb.bin[start:start + view['byteLength']])


source, target = map(Path, sys.argv[1:3])
glb, approved = Glb(source), Glb(BODY)
full = Image.open(io.BytesIO(image_bytes(approved, mask_image(approved, 0)))).convert('RGBA')
small = Image.merge('RGBA', [channel.resize((1040, 512), Image.Resampling.LANCZOS) for channel in full.split()])
means = [np.asarray(image, float).reshape(-1, 4).mean(0) for image in (full, small)]
assert np.allclose(*means, atol=1), means
data = io.BytesIO()
small.save(data, format='PNG')

index = mask_image(glb, 1)
assert Image.open(io.BytesIO(image_bytes(glb, index))).size == small.size
# Swap the PNG in place, so every accessor, view and image keeps its index.
view = glb.json['bufferViews'][glb.json['images'][index]['bufferView']]
start, length = view.get('byteOffset', 0), view['byteLength']
end = start + length + (-length % 4)
data = data.getvalue()
padded = data + b'\0' * (-len(data) % 4)
glb.bin = bytearray(glb.bin[:start]) + padded + glb.bin[end:]
view['byteLength'] = len(data)
for other in glb.json['bufferViews']:
    if other.get('byteOffset', 0) >= end:
        other['byteOffset'] += len(padded) - (end - start)
glb.json['buffers'][0]['byteLength'] = len(glb.bin)
temporary = target.with_suffix('.tmp')
glb.write(temporary)

before, after = Glb(source), Glb(temporary)
assert all(np.array_equal(after.accessor(i), before.accessor(i)) for i in range(len(before.json['accessors'])))
for key in ('animations', 'skins', 'materials', 'meshes', 'nodes', 'textures'):
    assert after.json[key] == before.json[key], key
changed = [i for i in range(len(before.json['images'])) if image_bytes(after, i) != image_bytes(before, i)]
assert changed == [index], changed
temporary.replace(target)
print(target, 'mask means', means[1].round(1))
