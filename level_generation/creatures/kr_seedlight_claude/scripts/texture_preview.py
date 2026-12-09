#!/usr/bin/env python3
"""Texture-level preview of the seedlight's skins (C-23): each skin's ramps (claude_shared/tier_textures.py, the
shader's maths) on each material's base texture, alpha-composited over a mid grey; columns WispLight atlas, WispSmoke.
xeen_tiers_claude/preview_tiers.py draws the blended cards opaque, so this is the sheet to judge the tiers on.

    texture_preview.py <out.png> <model.glb> [<model.glb> ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = str(Path(__file__).resolve().parents[4])
sys.path.insert(0, REPO + '/level_generation/creatures/xeen_tiers_claude')
sys.path.insert(0, REPO + '/level_generation/creatures/claude_shared')
from xeen_tiers import read, texture_image
import tier_textures as tt

def tiles(path, label):
    doc, b = read(path)
    names = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
    rows = []
    for vi, skin in enumerate(names):
        mats = {}
        for me in doc['meshes']:
            for pr in me['primitives']:
                for m in pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                    if vi in m['variants']:
                        mats[doc['materials'][m['material']]['name'].split('_')[0]] = doc['materials'][m['material']]
        cells = []
        for key in sorted(mats):
            mat = mats[key]
            rgba = np.asarray(texture_image(doc, b, mat['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGBA'), np.float64) / 255
            mask = np.asarray(texture_image(doc, b, mat['extras']['openyamm_region_mask']['index']).convert('RGBA').resize(rgba.shape[1::-1]), np.float64) / 255
            out = tt.apply(rgba[..., :3], mask, mat['extras']['openyamm_region_ramps'])
            alpha = rgba[..., 3:] * mat['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1])[3]
            comp = out * alpha + 0.32 * (1 - alpha)
            im = Image.fromarray(np.rint(np.clip(comp, 0, 1) * 255).astype(np.uint8)).resize((256, 256 if rgba.shape[0] == rgba.shape[1] else 128))
            cells.append(im)
        row = Image.new('RGB', (sum(c.width for c in cells) + 120, 256), (30, 30, 30))
        ImageDraw.Draw(row).text((4, 4), f'{label}\n{skin}', fill=(255, 255, 255))
        x = 120
        for c in cells:
            row.paste(c, (x, 0)); x += c.width
        rows.append(row)
    sheet = Image.new('RGB', (rows[0].width, 256 * len(rows)), (30, 30, 30))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, 256 * i))
    return sheet

sheets = [tiles(p, p.split('/')[-1]) for p in sys.argv[2:]]
out = Image.new('RGB', (sum(s.width for s in sheets) + 10 * len(sheets), max(s.height for s in sheets)), (60, 60, 60))
x = 0
for s in sheets:
    out.paste(s, (x, 0)); x += s.width + 10
out.save(sys.argv[1])
print('WROTE', sys.argv[1])
