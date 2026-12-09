#!/usr/bin/env python3
"""Widen an existing region-mask channel of a copied body (lane C): texels classified from the shared base colour
join channel `channel` on every LOD's mask (union, feathered), its ramps unchanged. For a source whose four channels
are all used and whose mask misses a surface (the Xeen mantis's red abdomen), where add_region.py cannot add a fifth.

    kr_shared/extend_region.py <in.glb> <out.glb> <spec.json>

spec: {"channel": 2, "classify": [{"hue": [lo, hi], "sat": [lo, hi], "val": [lo, hi]}, ...],
       "exclude_channels": [0, 1], "feather": 1}
Classification, exclusion and feathering as add_region.py's (its functions are used).
"""
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'xeen_tiers_claude'))
from add_region import classify, image_bytes, replace_image, rv, xt  # noqa: E402


def main(src, dst, spec_path):
    doc, binary = xt.read(src)
    spec = json.loads(Path(spec_path).read_text())
    ch = spec['channel']
    groups = {}
    for mat in doc['materials']:
        ex = mat.get('extras', {})
        if 'openyamm_region_mask' in ex:
            groups.setdefault((mat['pbrMetallicRoughness']['baseColorTexture']['index'],
                               ex['openyamm_region_mask']['index']), None)
    for base_tex, mask_tex in sorted(groups):
        base = np.asarray(Image.open(io.BytesIO(image_bytes(doc, binary, doc['textures'][base_tex]['source'])))
                          .convert('RGB'), np.float64) / 255
        mask_index = doc['textures'][mask_tex]['source']
        mask_img = Image.open(io.BytesIO(image_bytes(doc, binary, mask_index))).convert('RGBA')
        H, W = base.shape[:2]
        mask_full = np.stack([np.asarray(band.resize((W, H), Image.BILINEAR), np.float64)
                              for band in mask_img.split()], axis=-1) / 255
        sel = classify(base, spec['classify'])
        for c in spec.get('exclude_channels', []):
            sel &= mask_full[..., c] < 0.3
        weight = Image.fromarray((sel * 255).astype(np.uint8), 'L')
        if spec.get('feather', 1):
            weight = weight.filter(ImageFilter.BoxBlur(spec.get('feather', 1)))
        wfull = np.asarray(weight, np.float64) / 255
        for c in spec.get('exclude_channels', []):
            wfull = np.minimum(wfull, 1 - mask_full[..., c])
        mw, mh = mask_img.size
        wmask = np.asarray(Image.fromarray((wfull * 255 + 0.5).astype(np.uint8), 'L').resize((mw, mh), Image.BOX))
        arr = np.asarray(mask_img).copy()
        arr[..., ch] = np.maximum(arr[..., ch], wmask)
        out = io.BytesIO()
        Image.fromarray(arr, 'RGBA').save(out, 'PNG', optimize=True)
        binary = replace_image(doc, binary, mask_index, out.getvalue())
        print(f'mask tex {mask_tex}: channel {ch} widened by {wfull.mean() * 100:.1f} % of the atlas')
    doc, binary = rv._compact(doc, bytes(binary))
    xt.write(dst, doc, binary)
    print('WROTE', dst)


if __name__ == '__main__':
    main(*sys.argv[1:4])
