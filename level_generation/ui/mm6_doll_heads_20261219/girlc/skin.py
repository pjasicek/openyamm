"""Takes the yellow cast out of the skin of girlc's portrait painting: python girlc/skin.py <painting> <out png>
(hair, eyes, gold and backdrop keep their colours)."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

GAIN = np.array((1.022, 0.988, 1.037))  # towards the skin of her doll in the game

pixels = np.asarray(Image.open(sys.argv[1]).convert('RGB').resize((708, 948), Image.LANCZOS)).astype(float)
colour = 1 - pixels.min(2) / pixels.max(2).clip(1)
skin = (pixels.mean(2) > 85) & (colour > 0.17) & (colour < 0.52) & (pixels[..., 0] > pixels[..., 1] * 1.12)
parts, _ = ndimage.label(ndimage.binary_opening(skin, iterations=2))
sizes = np.bincount(parts.ravel())
sizes[0] = 0
skin = ndimage.binary_closing(np.isin(parts, np.flatnonzero(sizes > 1500)), iterations=2)
share = ndimage.gaussian_filter(skin.astype(float), 3)[..., None]
result = pixels * (1 + (GAIN - 1) * share)
Image.fromarray(result.clip(0, 255).astype(np.uint8)).save(sys.argv[2])
