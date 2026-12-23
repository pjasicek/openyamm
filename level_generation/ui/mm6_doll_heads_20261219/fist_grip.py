"""The front fist for a sword grip from Qwen's fist with a thumb: usage: python fist_grip.py <qwen.png> <out.png>

Around a grip the thumb lies on the far side (the user, 2026-12-21), and Qwen would not leave it out. The hand ends on
the left in one curve from the wrist to the index finger, its rim turning into shade; the back's veins are blurred.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

# picture of 450 px width: row -> left edge
EDGE = PchipInterpolator([190, 205, 225, 250, 280, 310, 335, 360, 390, 420, 445],
                         [150, 151, 146, 139, 134, 134.5, 139, 146, 150, 150, 157])

picture = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
height, width = picture.shape[:2]
unit = width / 450
rows, columns = np.mgrid[0:height, 0:width] / unit

back = ((rows > 180) & (rows < 322) & (columns > 160) & (columns < 296)).astype(float)
back = ndimage.gaussian_filter(back, 5 * unit)[..., None]
soft = np.stack([ndimage.gaussian_filter(picture[..., c], 10 * unit) for c in range(3)], -1)
picture = picture * (1 - back) + soft * back

backdrop = np.median(picture[:8].reshape(-1, 3), 0)
part = (rows > 190) & (rows < 446)
depth = columns - EDGE(np.clip(rows, 190, 445))
# skin at the thumb's crease is dark: near the rim take the colour further inside, then shade it evenly
inside = ndimage.map_coordinates
shift = np.where(part & (rows > 270), np.clip(16 - depth, 0, 16), 0) * unit
grid = np.mgrid[0:height, 0:width]
moved = np.stack([inside(picture[..., c], [grid[0], grid[1] + shift], order=1, mode='nearest') for c in range(3)], -1)
ease = np.clip((rows - 195) / 40, 0, 1)
rim = 1 - 0.42 * ease * np.exp(-np.clip(depth, 0, None) / 7)
picture = np.where(part[..., None], moved * rim[..., None], picture)
picture[part & (depth < 0)] = backdrop
Image.fromarray(np.clip(picture, 0, 255).astype(np.uint8)).save(sys.argv[2])
