"""Bake tier ramps on the body base colour with the engine rule (tier_textures.apply) and save a preview, plus the
molten ramp's colours. Args: <tier> <out png>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
import tier_textures as TT
R = json.load(open(HERE / 'textures/hd_ramps.json'))
e = R['materials'][0]
base = np.asarray(Image.open(HERE / 'textures/hd_basecolor.png').convert('RGB').resize((1024, 1024)), np.float64) / 255
mask = np.stack([np.asarray(ch, np.float64) / 255 for ch in Image.open(HERE / 'textures' / e['mask']).convert('RGBA').split()], -1)
print('MASKMEAN', mask.reshape(-1, 4).mean(0).round(3))
r = e['ramps'][sys.argv[1]]
for k, reg in enumerate(r):
    c = np.array(reg['colors']); print('RAMP', k, reg['range'], (np.clip(c, 0, 1) ** (1 / 2.2) * 255).round().astype(int)[::3].tolist())
out = TT.apply(base, mask, r)
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
print('BAKED', sys.argv[2])
