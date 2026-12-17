"""The channels of an RGBA region mask side by side as grey images. Usage: mask_view.py <mask png> <out png>"""
import sys
import numpy as np
from PIL import Image

m = np.asarray(Image.open(sys.argv[1]).convert('RGBA'))
Image.fromarray(np.concatenate([m[..., c] for c in range(4)], 1)).resize((2048, 512)).save(sys.argv[2])
