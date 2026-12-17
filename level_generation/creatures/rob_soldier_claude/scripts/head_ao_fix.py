"""The baked head AO (bake_ao.py on the head layout) darkens the visible coif: the coif's culled outer sheet sits over
it and occludes it, except where that sheet has openings, which baked as bright ghost blobs on the back of the coif
after the grade (review/head/diag_a_v2.png). On the coif (carried head mask G > 0.3, feathered) the AO becomes a flat
COIF_AO; the helmet, face and eyes keep the bake.
Keeps the bake once as textures/tp_head_ao_1k_baked.png and rewrites textures/tp_head_ao_1k.png.
Usage: head_ao_fix.py"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'
COIF_AO = 0.92
baked = T / 'tp_head_ao_1k_baked.png'
if not baked.exists():
    shutil.copyfile(T / 'tp_head_ao_1k.png', baked)
ao = np.asarray(Image.open(baked).convert('L'), np.float64) / 255
mask = np.asarray(Image.open(HERE / 'work' / 'head_mask_on_uv_head1.png').convert('RGB'), np.float64) / 255
coif = ndimage.gaussian_filter(np.clip((mask[..., 1] - 0.3) / 0.4, 0, 1), 1.0)
out = ao * (1 - coif) + COIF_AO * coif
Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)).save(T / 'tp_head_ao_1k.png')
print('coif texels', int((coif > 0.5).sum()), 'baked AO there p10/p50', np.percentile(ao[coif > 0.5], [10, 50]).round(2))
