#!/usr/bin/env python3
"""rob_serpentfly: free the body mask's last channel (MM9's mouth region, alpha) so add_region.py can put a new region
there. The channel is cleared in the mask texture(s) the named materials use, and that ramp is removed from every
material using the mask; the mouth then shows the shared base colour as it is (pink gums, pale teeth). Mesh, clips,
images other than the mask stay.

    drop_channel.py <in.glb> <out.glb> --channel 3 --material-prefix Dfly_"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import add_region as ar  # noqa: E402
import region_variants as rv  # noqa: E402
import xeen_tiers as xt  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('--channel', type=int, required=True)
ap.add_argument('--material-prefix', required=True)
a = ap.parse_args()
doc, binary = xt.read(a.src)
masks = set()
for mat in doc['materials']:
    ex = mat.get('extras', {})
    if mat['name'].startswith(a.material_prefix) and 'openyamm_region_mask' in ex:
        masks.add(ex['openyamm_region_mask']['index'])
for mi, mat in enumerate(doc['materials']):
    ex = mat.get('extras', {})
    if ex.get('openyamm_region_mask', {}).get('index') in masks:
        ramps = ex['openyamm_region_ramps']
        if len(ramps) != a.channel + 1:
            raise SystemExit(f'{mat["name"]}: {len(ramps)} ramps; only the last channel can be dropped')
        ramps.pop()
        print('ramp dropped:', mat['name'])
for tex in sorted(masks):
    src = doc['textures'][tex]['source']
    arr = np.asarray(Image.open(io.BytesIO(ar.image_bytes(doc, binary, src))).convert('RGBA')).copy()
    print(f'mask texture {tex}: channel {a.channel} cleared ({(arr[..., a.channel] > 0).mean() * 100:.1f} % of texels)')
    arr[..., a.channel] = 0
    out = io.BytesIO()
    Image.fromarray(arr, 'RGBA').save(out, 'PNG', optimize=True)
    binary = ar.replace_image(doc, binary, src, out.getvalue())
doc, binary = rv._compact(doc, bytes(binary))
xt.write(a.dst, doc, binary)
print('WROTE', a.dst)
