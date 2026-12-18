"""The quick reference's surface for a party of six: the lines between five columns moved to the edges of six.

python3 -I quickref_six.py <source png> <output png>
"""
import sys
import numpy as np
from PIL import Image

LEFT, RIGHT = 114.133333, 624.0     # quick_reference.yml: the first column's left edge and the last one's right edge
TOP, BOTTOM = 24, 646               # the lines' rows, in pixels
image = Image.open(sys.argv[1]).convert('RGBA')
pixels = np.asarray(image).astype(float)
scale = image.size[0] / 640
rows = slice(TOP, BOTTOM)
old = [int(round((LEFT + i * (RIGHT - LEFT) / 5) * scale)) for i in range(1, 5)]
new = [int(round((LEFT + i * (RIGHT - LEFT) / 6) * scale)) for i in range(1, 6)]
# One line's own light, without the stone under it.
at = old[1]
ground = (pixels[rows, at - 13:at - 5, :3].mean(axis=1) + pixels[rows, at + 6:at + 14, :3].mean(axis=1)) / 2
line = pixels[rows, at - 4:at + 4, :3] - ground[:, None, :]
line[np.abs(line) < 5] = 0
for x in old:                       # the stone beside each old line covers it
    pixels[rows, x - 5:x + 5, :3] = pixels[rows, x + 8:x + 18, :3]
for x in new:
    pixels[rows, x - 4:x + 4, :3] += line
Image.fromarray(np.clip(pixels, 0, 255).round().astype(np.uint8), 'RGBA').save(sys.argv[2])
