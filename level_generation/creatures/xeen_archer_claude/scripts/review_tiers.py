#!/usr/bin/env python3
"""Review atlases per skin for scripts/review_render.py (offline only, not runtime assets): the body set's graded colour
through textures/archer_ramps.json (claude_shared/tier_textures.py, the shader's maths) as textures/review_<skin>_hood.png
(1K, the hood attachment's own copy of the body set) and pasted into a copy of the merged runtime atlas
(merge_head_material.py: body set at x 0..1023) as textures/review_<skin>.png. Args: none"""
import io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import tier_textures as TT
R = json.load(open(ROOT / 'textures/archer_ramps.json'))['materials'][0]
base = np.asarray(Image.open(ROOT / 'textures/archer_basecolor_graded.png').convert('RGB'), np.float64) / 255
mask = np.asarray(Image.open(ROOT / 'textures' / R['mask']).convert('RGBA'), np.float64) / 255
b = open(ROOT / 'export/xeen_archer.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
doc = json.loads(b[20:20 + n]); binoff = 20 + n + 8
mat = next(m for m in doc['materials'] if m['name'].startswith('Archer'))
tex = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]
img = doc['images'][tex['source']]; bv = doc['bufferViews'][img['bufferView']]
merged = Image.open(io.BytesIO(b[binoff + bv.get('byteOffset', 0): binoff + bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGB')
print('REVIEW merged atlas', merged.size, 'from material', mat['name'])
def glb_images(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); o = 20 + n + 8
    out = {}
    for im in d['images']:
        v = d['bufferViews'][im['bufferView']]
        out[im.get('name', '')] = Image.open(io.BytesIO(b[o + v.get('byteOffset', 0): o + v.get('byteOffset', 0) + v['byteLength']]))
    return out


# the hood attachment carries its own crop of the body set (split_attachment.py): tier it from its own images
H = glb_images(ROOT / 'export/xeen_archer_hood.glb')
hb = np.asarray(next(v for k, v in H.items() if 'basecolor' in k).convert('RGB'), np.float64) / 255
hm = np.asarray(next(v for k, v in H.items() if 'region_mask' in k).convert('RGBA'), np.float64) / 255
C = {}
for piece in ('capetop', 'capelow'):
    I = glb_images(ROOT / f'export/xeen_archer_{piece}.glb')
    C[piece] = (np.asarray(next(v for k, v in I.items() if 'basecolor' in k).convert('RGB'), np.float64) / 255,
                np.asarray(next(v for k, v in I.items() if 'region_mask' in k).convert('RGBA').resize(
                    next(v for k, v in I.items() if 'basecolor' in k).size, Image.NEAREST), np.float64) / 255)   # no alpha premultiply
for skin, ramps in R['ramps'].items():
    for piece, (cb, cm) in C.items():
        co_ = TT.apply(cb, cm, ramps)
        Image.fromarray((np.clip(co_, 0, 1) * 255 + 0.5).astype(np.uint8)).save(ROOT / f'textures/review_{skin}_{piece}.png')
    out = TT.apply(base, mask, ramps)
    im = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
    m = merged.copy(); m.paste(im, (0, 0)); m.save(ROOT / f'textures/review_{skin}.png')
    ho = TT.apply(hb, hm, ramps)
    Image.fromarray((np.clip(ho, 0, 1) * 255 + 0.5).astype(np.uint8)).save(ROOT / f'textures/review_{skin}_hood.png')
print('REVIEW tiers', list(R['ramps']))
