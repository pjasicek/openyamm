"""Add near-surface relief to large Hesper props on their existing geometry."""
import copy
import io
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
ART = REPO / 'level_generation/projects/hesper_hive/art/textures/source/worlds/hesper'
sys.path.insert(0, str(REPO / 'tools'))
from cook_models import image_bytes
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
from texture_quality import accessor

# Each parallelogram lies on a single material in the approved art. The chitin is the inside of a diamond plate,
# the keratin the striated middle of a horn. Omit the panel frame, neighbouring horns, holes and broad lighting.
SURFACES = [
    ('Chitin', 'hh_chitin_panel', (512, 256), (118, 118), (-118, 118), 124, 0.48),
    ('Horn', 'hh_horn', (257, 714), (74, 0), (0, 192), 140, 0.37),
    ('Basalt', 'hh_basalt_rough', (497, 513), (248, 0), (0, 248), 156, 0.29),
]
BONE = ('Bone', 'skull_cortex', (1164, 523), (86, 44), (-45, 62), 76, 0.41)


def seamless_axis(image, axis, size=512):
    """Cross the two photographed ends in their overlap. Pixels across the final boundary are adjacent in the donor."""
    moved = np.swapaxes(image, axis, 0)
    overlap = len(moved) - size
    weight = np.linspace(0, 1, overlap).reshape((-1,) + (1,) * (moved.ndim - 1))
    weight = weight * weight * (3 - 2 * weight)
    result = moved[:size].copy()
    result[:overlap] = moved[size:] * (1 - weight) + moved[:overlap] * weight
    return np.swapaxes(result, axis, 0)


def detail_tile(tile, centre, across, down, contrast):
    if tile == 'skull_cortex':
        # The original full-size skull master resolves the cortical pores and fractures along its cheek.
        # Use those same visible depressions when deriving the local relief.
        master = KIT / 'meshy/hh_beast_skull/references_hd/03_left.png'
        color = np.asarray(Image.open(master).convert('L'), dtype=np.float32) / 255
        native = color
    else:
        color = np.asarray(Image.open(ART / 'textures_x4' / (tile + '.png')).convert('L'), dtype=np.float32) / 255
        native = np.asarray(Image.open(ART / 'surface_materials' / (tile + '_h.png')), dtype=np.float32) / 65535
    axis = np.linspace(-1, 1, 568)
    v, u = np.meshgrid(axis, axis, indexing='ij')
    coords = [centre[k] + u * across[k] + v * down[k] for k in (1, 0)]

    def patch(source):
        sample = ndimage.map_coordinates(source, coords, order=1, mode='wrap')
        return seamless_axis(seamless_axis(sample, 0), 1)

    def band(image, sigma):
        high = image - ndimage.gaussian_filter(image, sigma, mode='wrap')
        return high / max(1e-5, np.quantile(np.abs(high), .94))

    # The original height describes the engraved relief. The colour retains the smaller chips and keratin fibres.
    relief = .58 * band(patch(native), 15) + .42 * band(patch(color), 10)
    dx = (np.roll(relief, -1, 1) - np.roll(relief, 1, 1)) * .5
    dy = (np.roll(relief, -1, 0) - np.roll(relief, 1, 0)) * .5
    slope = .32 / max(.01, np.quantile(np.hypot(dx, dy), .94))
    luma = band(patch(color), 15)
    channels = np.stack((-dx * slope, dy * slope, luma * contrast, -.10 * relief), -1)
    result = np.rint(128 + 127 * np.clip(channels, -.85, .85)).astype(np.uint8)
    encoded = io.BytesIO()
    Image.fromarray(result).save(encoded, format='PNG')
    return encoded.getvalue()


def substrate(color, uv, mode):
    # Sample within the face. Gutter colours and a solitary highlight must not change a plate into an ivory horn.
    centre = uv.mean(axis=1)
    colors = []
    for at in [centre, *(.6 * q + .4 * centre for q in uv.transpose(1, 0, 2))]:
        indices = np.minimum((at % 1 * color.shape[1::-1]).astype(int), np.array(color.shape[1::-1]) - 1)
        colors.append(color[indices[:, 1], indices[:, 0]])
    red, green, blue = np.mean(colors, axis=0).T
    if mode == 'bone':
        # Give the dry ivory the pitted cortex. Wet red sinew and the dark foot keep their painted surface.
        return ((green > red * .60) & (green > blue * .95) & (red > .32)).astype(int)
    horn = (green > red * .54) & (green > blue * 1.13) & (red > .47)
    rock = (green > red * .62) & (red < .49)
    return np.select([horn, rock], [1, 2], default=0)


def add_detail(doc, binary, name, mode):
    if mode not in ('landmark', 'bone'):
        raise ValueError(f'{name}: unknown detail surface {mode!r}')
    original = next(i for i, m in enumerate(doc['materials']) if m['name'] == name)
    material = doc['materials'][original]
    colour_tex = material['pbrMetallicRoughness']['baseColorTexture']['index']
    picture = doc['textures'][colour_tex]['source']
    color = np.asarray(Image.open(io.BytesIO(image_bytes(doc, binary, picture))).convert('RGB'), dtype=np.float32) / 255
    data = bytearray(binary)

    def add_view(blob, vertex_indices=False):
        data.extend(b'\0' * (-len(data) % 4))
        view = {'buffer': 0, 'byteOffset': len(data), 'byteLength': len(blob)}
        if vertex_indices:
            view['target'] = 34963
        doc['bufferViews'].append(view)
        data.extend(blob)
        return len(doc['bufferViews']) - 1

    sampler = {'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}
    if sampler not in doc['samplers']:
        doc['samplers'].append(sampler)
    materials = [original] if mode == 'bone' else []
    for label, tile, centre, across, down, period, contrast in ([BONE] if mode == 'bone' else SURFACES):
        picture = {'name': 'hh_detail_' + label.lower(), 'mimeType': 'image/png',
                   'bufferView': add_view(detail_tile(tile, centre, across, down, contrast))}
        doc['images'].append(picture)
        doc['textures'].append({'source': len(doc['images']) - 1, 'sampler': doc['samplers'].index(sampler)})
        child = copy.deepcopy(material)
        child['name'] = name + ' ' + label
        child.setdefault('extras', {})['openyamm_surface_detail'] = {
            'index': len(doc['textures']) - 1, 'tile_world_units': period, 'strength': 1.0}
        materials.append(len(doc['materials']))
        doc['materials'].append(child)

    # The emission, smoke, UVs, normals, vertices and triangle winding are shared with the original. Only split
    # the near solid's index list at material boundaries. Every distant level keeps its original material.
    near_surfaces = 0
    for mesh in doc['meshes']:
        if not mesh.get('extras', {}).get('openyamm_lods'):
            continue
        parts = []
        for primitive in mesh['primitives']:
            if primitive['material'] != original:
                parts.append(primitive)
                continue
            near_surfaces += 1
            previous = doc['accessors'][primitive['indices']]
            indices = accessor(doc, binary, primitive['indices']).astype(int).reshape(-1, 3)
            uvs = accessor(doc, binary, primitive['attributes']['TEXCOORD_0'])
            roles = substrate(color, uvs[indices], mode)
            assert np.all(np.bincount(roles, minlength=len(materials)) > 0)
            for role, new_material in enumerate(materials):
                selected = indices[roles == role].reshape(-1)
                dtype = {5121: 'u1', 5123: '<u2', 5125: '<u4'}[previous['componentType']]
                view = add_view(selected.astype(dtype).tobytes(), vertex_indices=True)
                doc['accessors'].append({'bufferView': view, 'componentType': previous['componentType'], 'type': 'SCALAR',
                                         'count': len(selected), 'min': [int(selected.min())], 'max': [int(selected.max())]})
                parts.append({**primitive, 'indices': len(doc['accessors']) - 1, 'material': new_material})
        mesh['primitives'] = parts
    if not near_surfaces:
        raise ValueError(f'{name}: near mesh has no {name} material')
    doc['buffers'][0]['byteLength'] = len(data)
    return bytes(data)
