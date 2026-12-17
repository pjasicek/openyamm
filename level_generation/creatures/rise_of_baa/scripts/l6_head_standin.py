#!/usr/bin/env python3
"""Lane L6: a no-credit stand-in for a head retexture, for dry runs of the head route: the tier's 4K Meshy BODY paint
(meshy/retexture_body_<t>_v1, on the body layout work/uv_rob1.npz) carried onto the head layout work/uv_head1.npz
through the same 3D triangles (l6_headlib.Head.carry), written like a Meshy job folder at 4096:
texture_urls_0_base_color.png, _roughness.png, _metallic.png (carried) and _normal.png (flat: a tangent-space normal
cannot be carried between layouts whose charts turn differently). Never a paint to install.
Usage: l6_head_standin.py <family> <tier> [out dir, default work/head_standin_<t>]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l6_headlib as HL  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
family, tier = sys.argv[1:3]
H = HL.Head(family)
out = Path(sys.argv[3]) if len(sys.argv) > 3 else H.P / 'work' / f'head_standin_{tier}'
out.mkdir(parents=True, exist_ok=True)
job = H.P / 'meshy' / f'retexture_body_{tier}_v1'
S = 4096
for kind, mode in (('base_color', 'RGB'), ('roughness', 'L'), ('metallic', 'L')):
    img = np.asarray(Image.open(job / f'texture_urls_0_{kind}.png').convert(mode), np.float32)
    if img.ndim == 2:
        img = img[..., None]
    res = H.carry(img, S)
    res = np.clip(res + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(res[..., 0] if mode == 'L' else res, mode).save(out / f'texture_urls_0_{kind}.png')
flat = np.zeros((S, S, 3), np.uint8)
flat[...] = (128, 128, 255)
Image.fromarray(flat).save(out / 'texture_urls_0_normal.png')
(out / 'STANDIN.txt').write_text(f'Stand-in head paint for dry runs: {job.name} carried onto work/uv_head1.npz; '
                                 'flat normal. Not a Meshy result; never install.\n')
print('STANDIN', out)
