#!/usr/bin/env python3
"""After grading: put the two eyeballs' texels (work/keep_2k.npy from compose.py: parts 1 and 3) back from the
ungraded base colour. The big eye turns inside the cap, so the AO rim shadow and local contrast of the grade must not
be baked onto it; the iris, highlight and veins stay exactly as painted."""
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
keep = np.load(ROOT / 'work/keep_2k.npy')
src = np.asarray(Image.open(ROOT / 'textures/beholderbat_basecolor.png').convert('RGB'))
dst = np.array(Image.open(ROOT / 'textures/beholderbat_basecolor_graded.png').convert('RGB'))
dst[keep] = src[keep]
Image.fromarray(dst).save(ROOT / 'textures/beholderbat_basecolor_graded.png', optimize=True)
print('KEPT procedural texels', int(keep.sum()))
