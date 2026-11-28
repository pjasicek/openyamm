"""Carry the old torn-cloth alpha (ragged edges, holes) onto the new gear atlas: every texel of the given combined-set
primitive codes finds its old UV (raster barycentrics x the old corner UVs kept in the merged lod0 npz) and samples
the alpha of that primitive's old base colour; other texels stay opaque. Writes <prefix>_basecolor.png as RGBA.
Usage: carry_alpha.py <layout npz> <merged lod0 npz> <old glb> <maps prefix> code=material [...]"""
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import texlib  # noqa: E402
from glb import Glb  # noqa: E402

lay, lod0, old_glb, prefix = sys.argv[1:5]
pairs = [a.split('=') for a in sys.argv[5:]]
L, D = np.load(lay), np.load(lod0)
base = Image.open(f'{prefix}_basecolor.png').convert('RGB')
S = base.size[0]
tri_id, bary = texlib.raster(L['uv'], S)
cov = tri_id >= 0
t = np.maximum(tri_id, 0)
alpha = np.ones((S, S), np.float32)
g = Glb(old_glb)
doc = g.doc
for code, material in pairs:
    mat = next(m for m in doc['materials'] if m['name'] == material)
    img = np.asarray(g.image(doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                     .convert('RGBA'), np.float32)[..., 3] / 255
    sel = cov & (D['prim'][t] == int(code))
    uv = (D['uv'][D['tri'][t[sel]]] * bary[sel][..., None]).sum(-2)
    alpha[sel] = texlib.bilinear(img[..., None], uv)[..., 0] if img.ndim == 2 else texlib.bilinear(img, uv)
    print(f'code {code} {material}: {sel.sum()} texels, {float((alpha[sel] < 0.5).mean()):.1%} cut away')
alpha = texlib.pad(alpha[..., None], cov)[..., 0]
rgba = np.dstack([np.asarray(base), np.clip(alpha * 255 + 0.5, 0, 255).astype(np.uint8)])
Image.fromarray(rgba, 'RGBA').save(f'{prefix}_basecolor.png')
print('ALPHA', f'{prefix}_basecolor.png')
