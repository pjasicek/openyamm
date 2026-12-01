#!/usr/bin/env python3
"""After grading: put the lit bores and the teal chest lights back from the ungraded base colour (work/keep_map_2k.npy
from compose.py), so the AO and contrast of the grade do not dim the lights."""
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
keep = np.load(ROOT / 'work/keep_map_2k.npy').astype(bool)
src = np.asarray(Image.open(ROOT / 'textures/annihilator_basecolor.png').convert('RGB'))
dst = np.array(Image.open(ROOT / 'textures/annihilator_basecolor_graded.png').convert('RGB'))
dst[keep] = src[keep]
Image.fromarray(dst).save(ROOT / 'textures/annihilator_basecolor_graded.png', optimize=True)
print('KEPT procedural texels', int(keep.sum()))
