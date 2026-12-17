"""Emission mask for the titan's sword (ORCHESTRATOR §5: an emissive lightning blade): the blade's texels, i.e. the
texels of LOD0 triangles whose centroid lies above the cross-guard (mesh y > --above), kept where the base colour is
the blade's low-saturation steel (the gold guard stays dark). The steel's own luminance sets the strength between
--floor and 1, so the fuller and edges keep a little structure; the result is box-blurred by 2 texels. Written at the
base colour's size.

    sword_blade_mask.py <sword.glb> <out mask.png> [--above 0.02] [--vmax 0.71] [--floor 0.65] [--preview out.png]"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('out')
ap.add_argument('--above', type=float, default=0.02)
ap.add_argument('--floor', type=float, default=0.65)
ap.add_argument('--vmax', type=float, default=0.71, help='texture rows below this v only (the blade above the guard)')
ap.add_argument('--preview')
a = ap.parse_args()
doc, binary = xt.read(a.glb)
mat = doc['materials'][0]
tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
base = Image.open(io.BytesIO(ar.image_bytes(doc, binary, doc['textures'][tex]['source']))).convert('RGB')
W, H = base.size
blade = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(blade)
for mesh in doc['meshes']:                       # every LOD: their UVs share the one atlas
    for prim in mesh['primitives']:
        pos = ar.accessor(doc, binary, prim['attributes']['POSITION'])
        uv = ar.accessor(doc, binary, prim['attributes']['TEXCOORD_0'])
        idx = ar.accessor(doc, binary, prim['indices']).reshape(-1, 3)
        for t in idx:
            if pos[t, 1].mean() > a.above:
                d.polygon([(uv[k, 0] * W, uv[k, 1] * H) for k in t], fill=255)
blade = blade.filter(ImageFilter.MaxFilter(5))   # cover the gutters around the charts
hsv = np.asarray(base.convert('HSV'), np.float64) / 255
steel = (hsv[..., 1] < 0.45) & (hsv[..., 2] > 0.2)
steel[int(a.vmax * H):] = False
lum = np.asarray(base.convert('L'), np.float64) / 255
strength = a.floor + (1 - a.floor) * np.clip((lum - 0.25) / 0.5, 0, 1)
m = (np.asarray(blade) > 0) & steel
out = Image.fromarray((m * strength * 255).astype(np.uint8), 'L').filter(ImageFilter.BoxBlur(2))
out.save(a.out)
print('WROTE', a.out, out.size, f'{m.mean() * 100:.1f} % of the texture')
if a.preview:
    side = Image.new('RGB', (W * 2 + 8, H), (60, 60, 60))
    side.paste(base, (0, 0))
    side.paste(out.convert('RGB'), (W + 8, 0))
    side.save(a.preview)
