"""Mean colour and spread of greenish (or all opaque) pixels. Usage: hue.py <img> [all]"""
import sys
import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(float)
rgb, a = im[..., :3], im[..., 3]
mask = a > 200
if len(sys.argv) < 3:
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mask &= (g > r + 15) & (g > b + 15)
px = rgb[mask]
lum = px @ np.array([0.299, 0.587, 0.114])
print(sys.argv[1].split("/")[-2:], "n", len(px), "mean", px.mean(0).round(1), "lum mean", lum.mean().round(1),
      "lum std", lum.std().round(1), "p10/p90", np.percentile(lum, [10, 90]).round(1))
