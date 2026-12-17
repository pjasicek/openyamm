"""Fills the holes Codex's background cut left inside the Thunder Bolt vignette's haze.

The selected take (raw/ru_04_thunder_bolt_3.png) had a round patch of the haze between the Jarl and the ogre cut to
transparent, so the parchment showed through as a pale spot. Codex's master is kept as
masters/ru_04_thunder_bolt_codex.png; this script writes masters/ru_04_thunder_bolt.png from it: every enclosed
low-alpha hole (inside the picture's silhouette, smaller than MAX_HOLE pixels) takes the colour and alpha of the haze
around it (normalised convolution, so only the surrounding pixels count), with a soft edge. Only gaps rimmed by
grey haze are filled: the green caption glyph's two counters stay open.

python3 -I fill_bolt_holes.py [--check]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

STUDY = Path(__file__).resolve().parents[1]
SOURCE = STUDY / "masters/ru_04_thunder_bolt_codex.png"
TARGET = STUDY / "masters/ru_04_thunder_bolt.png"
SOLID = 100  # alpha that counts as painted
MAX_HOLE = 4000  # pixels; a larger enclosed gap would be part of the drawing


def holes(image):
    """Enclosed gaps whose rim is grey haze; the counters of the caption's green glyph (a green rim) stay open."""
    alpha = image[..., 3]
    solid = alpha > SOLID
    enclosed = ndimage.binary_fill_holes(solid) & ~solid
    labels, count = ndimage.label(enclosed)
    saturation = image[..., :3].max(axis=2) - image[..., :3].min(axis=2)
    keep, found = [], []
    for label in range(1, count + 1):
        hole = labels == label
        rim = ndimage.binary_dilation(hole, iterations=3) & ~hole & solid
        rim_saturation = float(saturation[rim].mean())
        found.append((label, int(hole.sum()), round(rim_saturation, 1)))
        if hole.sum() <= MAX_HOLE and rim_saturation < 25:
            keep.append(label)
    return np.isin(labels, keep), found


def main():
    image = np.asarray(Image.open(SOURCE).convert("RGBA")).astype(np.float64)
    alpha = image[..., 3]
    mask, found = holes(image)
    print(f"enclosed gaps (label, pixels, rim saturation): {found}; filled {int(mask.sum())} px")
    if "--check" in sys.argv:
        return
    grown = ndimage.binary_dilation(mask, iterations=4)
    source = ~grown & (alpha > SOLID)
    weight = ndimage.gaussian_filter(source.astype(np.float64), 6)
    filled = image.copy()
    for channel in range(4):
        smooth = ndimage.gaussian_filter(image[..., channel] * source, 6) / np.maximum(weight, 1e-6)
        filled[..., channel] = smooth
    blend = ndimage.gaussian_filter(grown.astype(np.float64), 1.5)[..., None]
    result = image * (1 - blend) + filled * blend
    result[..., 3] = np.maximum(result[..., 3], image[..., 3])
    Image.fromarray(np.clip(result, 0, 255).astype(np.uint8)).save(TARGET)
    print(TARGET)


if __name__ == "__main__":
    main()
