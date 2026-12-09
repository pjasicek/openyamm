#!/usr/bin/env python3
"""The seedlight's emission mask (C-23): the WispLight atlas's own brightness, luminance times alpha, so the sparks,
cores and flash glows bloom and the dim smoke puffs in the same atlas do not (claude_shared/emission.py --mask).

    glow_mask.py <glb> <material name> <out.png>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/xeen_tiers_claude'))
from xeen_tiers import read, srgb_to_linear, texture_image  # noqa: E402


def main(glb, name, out):
    doc, binary = read(glb)
    material = next(m for m in doc['materials'] if m['name'] == name)
    rgba = np.asarray(texture_image(doc, binary, material['pbrMetallicRoughness']['baseColorTexture']['index'])
                      .convert('RGBA'), np.float64) / 255
    luminance = srgb_to_linear(rgba[..., :3]) @ np.array([0.2126, 0.7152, 0.0722])
    grey = np.clip(luminance * rgba[..., 3], 0, 1)
    Image.fromarray(np.rint(grey * 255).astype(np.uint8), 'L').save(out)
    print(f'WROTE {out}: {grey.shape[1]}x{grey.shape[0]}, mean {grey.mean():.3f}, above 0.5 {(grey > 0.5).mean() * 100:.1f} %')


if __name__ == '__main__':
    main(*sys.argv[1:])
