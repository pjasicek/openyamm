"""Review-viewer copy of a GLB for one tier: KHR_materials_variants resolved to that variant (the shared review viewer
does not select variants), and every used material with openyamm_region_mask/_ramps gets its base colour baked with
the shader's ramp maths (claude_shared/tier_textures.apply), since the viewer does not apply ramps either. The runtime
file is not changed. Usage: viewer_bake.py <in glb> <variant name> <out glb>"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from glb import Glb, png  # noqa: E402
from tier_textures import apply  # noqa: E402

src, variant, dst = sys.argv[1:4]
G = Glb(src)
doc = G.doc
names = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
vi = names.index(variant)
used = set()
for mesh in doc['meshes']:
    for p in mesh['primitives']:
        ext = p.get('extensions', {}).pop('KHR_materials_variants', None)
        if ext:
            for m in ext['mappings']:
                if vi in m['variants']:
                    p['material'] = m['material']
        if 'extensions' in p and not p['extensions']:
            del p['extensions']
        used.add(p.get('material'))
doc['extensions'].pop('KHR_materials_variants')
if not doc['extensions']:
    del doc['extensions']
doc['extensionsUsed'] = [e for e in doc.get('extensionsUsed', []) if e != 'KHR_materials_variants']
if not doc['extensionsUsed']:
    del doc['extensionsUsed']
baked = []
for mi in sorted(u for u in used if u is not None):
    mat = doc['materials'][mi]
    ex = mat.get('extras', {})
    if 'openyamm_region_ramps' not in ex:
        continue
    bt = mat['pbrMetallicRoughness']['baseColorTexture']['index']
    img = G.image(doc['textures'][bt]['source'])   # this project's Glb.image returns a PIL image
    base = np.asarray(img.convert('RGB'), np.float64) / 255
    mimg = G.image(doc['textures'][ex['openyamm_region_mask']['index']]['source'])
    size = (base.shape[1], base.shape[0])
    mask = np.stack([np.asarray(b if b.size == size else b.resize(size, Image.BILINEAR), np.float64) / 255
                     for b in mimg.convert('RGBA').split()], -1)
    out = apply(base, mask, ex['openyamm_region_ramps'])
    doc['images'].append({'name': f'{mat["name"]}_baked', 'mimeType': 'image/png'})
    G.set_image(len(doc['images']) - 1, png((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)))
    doc['textures'].append({'source': len(doc['images']) - 1, 'sampler': doc['textures'][bt].get('sampler', 0)})
    mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': len(doc['textures']) - 1}
    baked.append(mat['name'])
G.save(dst)
print('VIEWER TIER', variant, 'baked', baked, '->', dst)
