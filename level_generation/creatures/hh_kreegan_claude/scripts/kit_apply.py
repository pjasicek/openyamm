"""Paint the shared plate or carbine atlas onto the Trooper's skinned shell and its original rigid socket parts."""
import io
import copy
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image

from glb import Glb
import tp_common as C
from tp_apply import drop_unused_textures, lod1_uvs, split_vertices
import gutter_fill
import texture_quality

family = sys.argv[1]
if family not in ('armour', 'carbine'):
    raise SystemExit('choose armour or carbine')
old = C.PROJECT.parent / 'hes_kreegan_claude/export'
source = np.load(C.PROJECT / f'work/lod0_before_{family}.npz')
layout = np.load(C.PROJECT / f'work/kit_{family}.npz')
paint = C.PROJECT / 'meshy' / f'{family}_retexture_v1'
output = C.PROJECT / 'export'
part_mask = layout['prim']
atlas_uv = layout['uv']

def encode(arr):
    stream = io.BytesIO()
    Image.fromarray(arr).save(stream, format='PNG')
    return stream.getvalue()

def texture_maps(size):
    def load(file, mode):
        with Image.open(paint / f'texture_urls_0_{file}.png') as image:
            return np.asarray(image.convert(mode).resize((size, size), Image.Resampling.LANCZOS)).copy()
    coverage = gutter_fill.coverage(atlas_uv, size, size)
    color = load('base_color', 'RGB')
    normal = load('normal', 'RGB')
    normal[:, :, 1] = 255 - normal[:, :, 1]
    mr = np.zeros_like(normal)
    mr[:, :, 0] = 255
    mr[:, :, 1] = np.clip(load('roughness', 'L'), 50, 236)
    mr[:, :, 2] = np.minimum(load('metallic', 'L'), 72 if family == 'armour' else 198)
    return {kind: encode(gutter_fill.pad(array, coverage)) for kind, array in
            [('base', color), ('normal', normal), ('mr', mr)]}

maps = {level: texture_maps(size) for level, size in [(0, 2048), (2, 512), (3, 256)]}
for part, name in enumerate(source['parts']):
    name = str(name)
    shell = name == 'hh_kreegan_trooper'
    g = Glb(C.PROJECT / 'work/trooper_body.glb' if shell else old / (name.replace('hh_', 'hes_', 1) + '.glb'))
    doc = g.doc
    painted_prim = 4 if shell else 0
    base = doc['meshes'][0]['primitives'][painted_prim]
    pos = g.accessor(base['attributes']['POSITION']).copy()
    faces = g.accessor(base['indices']).reshape(-1, 3).astype(int).copy()
    uv = atlas_uv[part_mask == part]
    if len(uv) != len(faces):
        raise ValueError(f'{name} changed after its paint was prepared')
    charts = texture_quality.islands(uv, pos[faces])
    assigned_materials = set()
    for level, mesh_index in enumerate([0] + doc['meshes'][0]['extras']['openyamm_lods']):
        primitive = doc['meshes'][mesh_index]['primitives'][painted_prim]
        indices = g.accessor(primitive['indices']).reshape(-1, 3).astype(int)
        positions = g.accessor(primitive['attributes']['POSITION'])
        corner_uv = uv if level == 0 else lod1_uvs(pos, faces, uv, charts, positions, indices)[0]
        vertex, texcoord, triangles = split_vertices(indices, corner_uv)
        for semantic, acc in primitive['attributes'].items():
            g.set_accessor(acc, texcoord if semantic == 'TEXCOORD_0' else g.accessor(acc)[vertex])
        g.set_accessor(primitive['indices'], triangles.reshape(-1))
        if level == 1:
            continue  # Shares LOD0 materials.
        textures = {}
        for kind, image in maps[level].items():
            image_index = len(doc['images'])
            doc['images'].append({})
            g.set_image(image_index, image, f'hh_{family}_{kind}_lod{level}')
            textures[kind] = {'index': len(doc['textures'])}
            doc['textures'].append({'source': image_index})
        # Most rigid pieces use one material at all four LODs. Keep the near paint at 2K and give
        # each distant LOD its own material before assigning its smaller texture set.
        holders = [primitive, *primitive.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])]
        replacements = {}
        for old_material in {h['material'] for h in holders} & assigned_materials:
            replacements[old_material] = len(doc['materials'])
            distant = copy.deepcopy(doc['materials'][old_material])
            distant['name'] += f'_LOD{level}'
            doc['materials'].append(distant)
        for holder in holders:
            holder['material'] = replacements.get(holder['material'], holder['material'])
        indices = {holder['material'] for holder in holders}
        assigned_materials.update(indices)
        for item in indices:
            material = doc['materials'][item]
            pbr = material.setdefault('pbrMetallicRoughness', {})
            pbr.update(baseColorTexture=dict(textures['base']), metallicRoughnessTexture=dict(textures['mr']),
                       baseColorFactor=[1, 1, 1, 1], metallicFactor=1, roughnessFactor=1)
            material['normalTexture'] = dict(textures['normal'])
            extra = material.setdefault('extras', {})
            extra.pop('openyamm_region_mask', None)
            extra.pop('openyamm_region_ramps', None)
            extra['openyamm_specular'] = 0.22 if family == 'armour' else 0.36
            material.pop('occlusionTexture', None)
    for material in doc['materials']:
        if re.match(r'(HKR|Rifle)_Glow_', material.get('name', '')):
            material['emissiveFactor'] = [0.8, 0.16, 0.025]
    drop_unused_textures(doc)
    g.save(output / (name + '.glb'))
    print(f'PAINTED {name} {len(faces)} source triangles')
