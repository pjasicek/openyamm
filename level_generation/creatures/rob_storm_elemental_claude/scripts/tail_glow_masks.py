#!/usr/bin/env python3
"""rob_storm_elemental: emission masks for the whirl tail, one per LOD atlas (LOD0/1, LOD2, LOD3 have their own base
colour and region mask). Glow = tail channel (2) x a smoothstep of the base colour's luminance (the swirl's light
strands, --lo none, --hi full), lightly blurred, at half the base colour's size. Written as grey PNGs for
claude_shared/emission.py --mask. Read only on the GLB.

    tail_glow_masks.py <model.glb> <out dir> [--lo 0.35] [--hi 0.75]"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('out')
ap.add_argument('--lo', type=float, default=0.35)
ap.add_argument('--hi', type=float, default=0.75)
a = ap.parse_args()
doc, binary = xt.read(a.glb)
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
seen = set()
for mat in doc['materials']:
    ex = mat.get('extras', {})
    key = (mat['pbrMetallicRoughness']['baseColorTexture']['index'], ex['openyamm_region_mask']['index'])
    if key in seen:
        continue
    seen.add(key)
    img = lambda t: Image.open(io.BytesIO(ar.image_bytes(doc, binary, doc['textures'][t]['source'])))  # noqa: E731
    base = img(key[0]).convert('RGB')
    W, H = base.width // 2, base.height // 2
    base = np.asarray(base.resize((W, H), Image.BOX), np.float64) / 255
    tail = np.asarray(img(key[1]).convert('RGBA').split()[2].resize((W, H), Image.BILINEAR), np.float64) / 255
    lum = base @ np.array([0.2126, 0.7152, 0.0722])
    t = np.clip((lum - a.lo) / (a.hi - a.lo), 0, 1)
    glow = tail * t * t * (3 - 2 * t)
    g = Image.fromarray(np.round(glow * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(1.0))
    name = out / f'tail_glow_tex{key[0]}.png'
    g.save(name)
    print(f'{name}: {mat["name"]}, {W}x{H}, mean {np.asarray(g).mean() / 255:.3f}, '
          f'above half {(np.asarray(g) > 127).mean() * 100:.1f} % of the atlas, tail {(tail > 0.5).mean() * 100:.1f} %')
