#!/usr/bin/env python3
"""What the engine shows per skin, for the texture guard and the review renders: every KHR_materials_variants skin of the
LOD0 primitives of a node, baked from the material's base colour, region mask and ramps with claude_shared/tier_textures.apply
(the fs_model.sc region-ramp maths). Writes <outdir>/tex_<primitive default material>_<skin>.png (full base-colour size);
a primitive without variants or without a mask writes its plain base colour as _base.
Usage: skin_textures.py <glb> <node> <outdir>"""
import io
import sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))
import bglbio as gb  # noqa: E402
import tier_textures as tt  # noqa: E402
glb, node, outdir = sys.argv[1:4]
out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
doc, b = gb.read(glb)
nd = next(n for n in doc['nodes'] if n.get('name') == node and 'mesh' in n)
skins = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
cache = {}


def image(tex_index):
    src = doc['textures'][tex_index]['source']
    if src not in cache:
        im = doc['images'][src]; v = doc['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0)
        cache[src] = Image.open(io.BytesIO(b[o:o + v['byteLength']]))
    return cache[src]


def bake(mi):
    m = doc['materials'][mi]
    base = image(m['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB')
    ex = m.get('extras', {})
    if 'openyamm_region_mask' not in ex or not ex.get('openyamm_region_ramps'):
        return base
    bands = image(ex['openyamm_region_mask']['index']).convert('RGBA').split()
    mask = np.stack([np.asarray(x if x.size == base.size else x.resize(base.size, Image.BILINEAR), np.float64) / 255
                     for x in bands], -1)
    rgb = tt.apply(np.asarray(base, np.float64) / 255, mask, ex['openyamm_region_ramps'])
    return Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8))


for p in doc['meshes'][nd['mesh']]['primitives']:
    name = doc['materials'][p['material']]['name']
    maps = p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
    if not maps:
        bake(p['material']).save(out / f'tex_{name}_base.png'); print('BASE', name); continue
    for mp in maps:
        for v in mp['variants']:
            bake(mp['material']).save(out / f'tex_{name}_{skins[v]}.png')
            print('SKIN', name, skins[v], doc['materials'][mp['material']]['name'])
