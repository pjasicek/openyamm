"""Apply the shared collar and plate paint to their original joint-space meshes at every installed LOD."""
import io
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'hh_kreegan_claude/scripts'))
from glb import Glb
from tp_apply import drop_unused_textures, lod1_uvs, split_vertices
import gutter_fill
import texture_quality

layout = np.load(project / 'work/addons_final.npz')
paint = project / 'meshy/retexture_addons_v1'
textures = {}
for level, size in ((0, 1024), (2, 512), (3, 256)):
    coverage = gutter_fill.coverage(layout['uv'], size, size)

    def source(stem, mode):
        with Image.open(paint / f'texture_urls_0_{stem}.png') as tex:
            return np.array(tex.convert(mode).resize((size, size), Image.Resampling.LANCZOS))

    normal = source('normal', 'RGB')
    normal[:, :, 1] = 255 - normal[:, :, 1]
    mr = np.full_like(normal, 255)
    mr[:, :, 1] = np.clip(source('roughness', 'L'), 72, 229)
    mr[:, :, 2] = np.minimum(source('metallic', 'L'), 134)
    textures[level] = {}
    for key, data in [('base', source('base_color', 'RGB')), ('normal', normal), ('mr', mr)]:
        buffer = io.BytesIO()
        Image.fromarray(gutter_fill.pad(data, coverage)).save(buffer, format='PNG')
        textures[level][key] = buffer.getvalue()


def install_material(model, level):
    doc = model.doc
    images = doc.setdefault('images', [])
    refs = doc.setdefault('textures', [])
    slots = {}
    for key, png in textures[level].items():
        index = len(images)
        images.append({})
        model.set_image(index, png, f'hh_hound_armour_lod{level}_{key}')
        slots[key] = {'index': len(refs)}
        refs.append({'source': index})
    mats = doc.setdefault('materials', [])
    mats.append({'name': f'Hound_carapace_LOD{level}', 'pbrMetallicRoughness': {
        'baseColorTexture': slots['base'], 'metallicRoughnessTexture': slots['mr']},
        'normalTexture': slots['normal'], 'extras': {'openyamm_specular': 0.35}})
    return len(mats) - 1



for k, part in enumerate(layout['names'].astype(str)):
    model = Glb(project / f'source/hes_hound_{part}.glb')
    doc = model.doc
    selected = layout['part'] == k
    xyz, uv = layout['xyz'][selected], layout['uv'][selected]
    reference = xyz.reshape(-1, 3)
    ref_faces = np.arange(len(reference)).reshape(-1, 3)
    charts = texture_quality.islands(uv, xyz)
    tree = cKDTree(xyz.mean(axis=1))
    name = {'collar_ab': 'collar', 'collar_c': 'collar_heavy'}.get(part, part)
    lods = [0] + doc['meshes'][0].get('extras', {}).get('openyamm_lods', [])
    materials = {}
    for level, index in enumerate(lods):
        mat_level = 0 if level < 2 else level
        if mat_level not in materials:
            materials[mat_level] = install_material(model, mat_level)
        for primitive in doc['meshes'][index]['primitives']:
            attr = primitive['attributes']
            pos = model.accessor(attr['POSITION'])
            indices = model.accessor(primitive['indices']).astype(int).reshape(-1, 3)
            if level == 0:
                corners = []
                for tri in pos[indices]:
                    error, match = tree.query(tri.mean(axis=0))
                    distances = np.linalg.norm(tri[:, None, :] - xyz[match], axis=2)
                    if error > 1e-6 or distances.min(1).max() > 1e-6:
                        raise ValueError(f'{part} accessory no longer matches the accepted joint-space geometry')
                    corners.append(uv[match, distances.argmin(1)])
                uv_tri = np.array(corners)
            else:
                uv_tri = lod1_uvs(reference, ref_faces, uv, charts, pos, indices)[0]
            vertices, tc, triangles = split_vertices(indices, uv_tri)
            if 'TEXCOORD_0' not in attr:
                attr['TEXCOORD_0'] = len(doc['accessors'])
                doc['accessors'].append({'bufferView': doc['accessors'][attr['POSITION']]['bufferView'],
                                         'componentType': 5126, 'type': 'VEC2', 'count': len(tc)})
            for semantic, acc in attr.items():
                model.set_accessor(acc, tc if semantic == 'TEXCOORD_0' else model.accessor(acc)[vertices])
            model.set_accessor(primitive['indices'], triangles.ravel())
            primitive['material'] = materials[mat_level]
    drop_unused_textures(doc)
    model.save(project / f'export/hh_hound_{name}.glb')
    if part == 'collar_c':
        seen = set()
        for mesh in doc['meshes']:
            for primitive in mesh['primitives']:
                acc = primitive['attributes']['POSITION']
                if acc not in seen:
                    model.set_accessor(acc, model.accessor(acc) * 0.9)
                    seen.add(acc)
        model.save(project / 'export/hh_hound_collar_heavy_s.glb')
    print(name, len(xyz), 'triangles at LOD0')
