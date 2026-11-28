"""Transfer the original two Meshy 4K paints through the fitted surfaces onto each part's final PartUV atlas."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
sys.path.insert(0, str(REPO / 'level_generation/props/items_claude/view_model_weapons_20261114/scripts'))
sys.path.insert(0, str(REPO / 'tools'))
from gutter_fill import pad
from post import rasterize
from link_static_model_lods import link, read_glb
from merge_head_material import write_glb
from split_attachment import add_view
from glb_pose import Glb

BODY = 'hh_breach_cache'


def image(path):
    with Image.open(path) as file:
        return np.asarray(file.convert('RGB'))


def lookup(paint, uv):
    h, w = paint.shape[:2]
    coordinates = (uv[:, 1] * h - .5, uv[:, 0] * w - .5)
    return np.column_stack([map_coordinates(paint[:, :, c], coordinates, order=1, mode='nearest',
                                            output=np.float32, prefilter=False) for c in range(3)])


def normalized(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.e-8)


def basis_at(samples, weight):
    """Interpolate MikkTSpace on the triangle as in its shader, keeping the T/N frame orthonormal."""
    basis = np.einsum('ij,ijkh->ikh', weight, samples)
    n = normalized(basis[:, 2])
    t = normalized(basis[:, 0] - np.sum(basis[:, 0] * n, axis=-1, keepdims=True) * n)
    b = np.cross(n, t)
    b *= np.where(np.sum(b * basis[:, 1], axis=1) < 0, -1, 1)[:, None]
    return np.stack([t, b, n], axis=1)


def byte(values):
    return np.clip(np.rint(values), 0, 255).astype(np.uint8)


def baked_maps(work, name):
    geom = np.load(work / 'transfer.npz')
    frames = np.load(work / 'tangents.npz')
    uv, old, material = geom['uv'], geom['old'], geom['material']
    sender, receiver = frames['donor'], frames['receiver']
    assert len(sender) == len(receiver) == len(uv) and set(material) == set(range(4 if name == BODY else 3))
    for size, keys in [(2048, ('basecolor',)), (1024, ('normal', 'mr', 'emissive'))]:
        if name != BODY:
            keys = tuple(k for k in keys if k != 'emissive')
        faces, weights = rasterize(uv, size)
        inside = faces >= 0
        by_material = np.where(inside, material[np.maximum(0, faces)], -1)
        maps = {key: np.zeros((size, size, 3), dtype=np.uint8) for key in keys}
        for m, suffix in enumerate(('shell', 'liner')):
            donor = BODY + '_' + suffix
            raw = KIT / 'meshy/meshy' / (donor + '_retex_v1')
            installed = KIT / 'work' / donor / 'maps'
            if size == 2048:
                rgba = image(raw / 'texture_urls_0_base_color.png')
                ungraded = image(installed / 'base_raw.png')
                graded = image(installed / 'basecolor.png')
            else:
                normals = image(raw / 'texture_urls_0_normal.png')
                orm = image(installed / 'mr.png')
            for start in range(0, size, 64):
                y, x = np.nonzero(by_material[start:start+64] == m)
                if not y.size:
                    continue
                y += start
                f = faces[y, x]
                w = weights[y, x]
                coordinates = np.einsum('ij,ijk->ik', w, old[f])
                if size == 2048:
                    # Preserve the donor's original 4K detail and the shipped grade, local contrast and ray-traced AO.
                    colour = lookup(rgba, coordinates) + lookup(graded, coordinates) - lookup(ungraded, coordinates)
                    maps['basecolor'][y, x] = byte(colour)
                else:
                    local = lookup(normals, coordinates) / 127.5 - 1
                    local[:, 1] *= -1  # Meshy DirectX -> glTF
                    before, after = basis_at(sender[f], w), basis_at(receiver[f], w)
                    world = np.einsum('ij,ijk->ik', local, before)
                    converted = normalized(np.einsum('ij,ikj->ik', world, after))
                    maps['normal'][y, x] = byte((converted + 1) * 127.5)
                    mr = lookup(orm, coordinates)
                    mr[:, 2] = np.where(mr[:, 2] >= 127.5, 255, 0)
                    maps['mr'][y, x] = byte(mr)
        # Pressure gasket and the single recessed native light have constant physical surface properties.
        for m, values in [(2, {'basecolor': [57,61,64], 'normal': [128,128,255], 'mr': [255,143,0],
                               'emissive': [0,0,0]}),
                          (3, {'basecolor': [60,196,239], 'normal': [128,128,255], 'mr': [255,61,0],
                               'emissive': [69,206,255]})]:
            for key, pixels in maps.items():
                pixels[by_material == m] = values[key]
        for key, pixels in maps.items():
            if key == 'emissive':
                covered_glass = int(np.count_nonzero(pixels[:, :, 2]))
                assert covered_glass > 120 and np.all(pixels[by_material != 3] == 0)
                print('Single rail', covered_glass, 'interior emission texels at', size)
            Image.fromarray(pad(pixels, inside)).save(work / (key + '.png'))
        print(name, size, 'covered', round(100 * inside.mean(), 2), 'percent', flush=True)


def finish(work, name):
    doc, binary = read_glb(work / 'geometry.glb')
    print('LODs', link(doc), flush=True)
    node, = doc['nodes']
    assert node['mesh'] == 0
    doc['images'] = []
    doc['textures'] = []
    doc['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]

    def texture(key):
        index = len(doc['textures'])
        view = add_view(doc, binary, (work / (key + '.png')).read_bytes())
        doc['images'].append({'name': name + '_' + key, 'mimeType': 'image/png', 'bufferView': view})
        doc['textures'].append({'source': index, 'sampler': 0})
        return {'index': index}

    surface = {'name': name, 'doubleSided': False, 'pbrMetallicRoughness': {
                   'baseColorTexture': texture('basecolor'), 'metallicRoughnessTexture': texture('mr'),
                   'metallicFactor': 1., 'roughnessFactor': 1.},
               'normalTexture': texture('normal'), 'extras': {'openyamm_specular_occlusion': 'orm'}}
    if name == BODY:
        surface['emissiveTexture'] = texture('emissive')
        surface['emissiveFactor'] = [1., 1., 1.]
        surface['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': 2.7}}
        doc.setdefault('extensionsUsed', []).append('KHR_materials_emissive_strength')
    doc['materials'] = [surface]
    for lod in doc['meshes']:
        primitive, = lod['primitives']
        assert 'TEXCOORD_0' in primitive['attributes'] and 'NORMAL' in primitive['attributes']
        primitive['material'] = 0
    final = KIT / 'export' / (name + '.glb')
    write_glb(final, doc, binary)
    if name != BODY:
        # Keep the fitted master's exact 30 Hz open and close transforms and shared timeline.
        original = Glb(work / 'assembled.glb')
        reparsed = Glb(final)
        indices = {}
        for track in original.json['animations']:
            for sampler in track['samplers']:
                for key in ('input', 'output'):
                    acc = sampler[key]
                    if acc not in indices:
                        typ = original.json['accessors'][acc]['type']
                        indices[acc] = reparsed.append_accessor(original.accessor(acc), typ)
                    sampler[key] = indices[acc]
        reparsed.json['animations'] = original.json['animations']
        reparsed.write(final)
    print('Final', final, flush=True)


if __name__ == '__main__':
    part, = sys.argv[1:]
    assert part in (BODY, BODY + '_lid')
    work = KIT / 'work' / BODY / part
    baked_maps(work, part)
    finish(work, part)
