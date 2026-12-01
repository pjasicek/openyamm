#!/usr/bin/env python3
"""What the engine shows per skin, for the review renders: each KHR_materials_variants material's region ramps applied
to the shared base colour and region mask (claude_shared/tier_textures.apply, the shader's maths) -> work/tiers/<variant>.png.
Usage: tier_bake.py <glb> <node>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared')); sys.path.insert(0, str(HERE / 'scripts'))
import tier_textures as TT  # noqa: E402
import bglbio  # noqa: E402
doc, b = bglbio.read(sys.argv[1])
node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)
prim = doc['meshes'][node['mesh']]['primitives'][0]
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
mat_of = {vi: m['material'] for m in prim['extensions']['KHR_materials_variants']['mappings'] for vi in m['variants']}
name = doc['materials'][prim['material']]['name']
base = np.asarray(Image.open(HERE / 'work' / f'tex_{name}_A.png').convert('RGB'), np.float64) / 255
mask = np.concatenate([np.asarray(Image.open(HERE / 'work' / f'tex_{name}_B.png'), np.float64)[..., :3],
                       np.asarray(Image.open(HERE / 'work' / f'tex_{name}_M.png'), np.float64)[..., :1]], -1) / 255
out = HERE / 'work' / 'tiers'; out.mkdir(exist_ok=True)
for vi, v in enumerate(variants):
    ramps = doc['materials'][mat_of[vi]]['extras']['openyamm_region_ramps']
    img = TT.apply(base, mask, ramps)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / f'{v}.png'); print('TIER', v)
