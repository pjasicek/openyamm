#!/usr/bin/env python3
"""Lane L6: carry an image painted on the body layout work/uv_rob1.npz onto the head layout work/uv_head1.npz,
texel by texel through the same triangles (comparisons, masks; rob_soldier_claude/scripts/head_carry.py for the L6
split heads). --nearest for masks and ids.
Usage: l6_head_carry.py <family> <image on uv_rob1> <out png> [size 1024] [--nearest]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l6_headlib as HL  # noqa: E402

args = [x for x in sys.argv[1:] if x != '--nearest']
family, src, dst = args[:3]
size = int(args[3]) if len(args) > 3 else 1024
img = Image.open(src)
mode = 'RGBA' if img.mode in ('RGBA', 'LA') else 'RGB'
arr = np.asarray(img.convert(mode), np.float64)
res = HL.Head(family).carry(arr, size, nearest='--nearest' in sys.argv)
Image.fromarray(np.clip(res + 0.5, 0, 255).astype(np.uint8), mode).save(dst)
print('WROTE', dst)
