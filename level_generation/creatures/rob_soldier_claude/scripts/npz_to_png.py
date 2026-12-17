"""Writes one array of an npz as a grey PNG (0..1 -> 0..255). Usage: npz_to_png.py <npz> <key> <out png>"""
import sys

import numpy as np
from PIL import Image

a = np.load(sys.argv[1])[sys.argv[2]]
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(sys.argv[3])
print('WROTE', sys.argv[3])
