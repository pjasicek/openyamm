"""Give a painting's green skin the hue and strength of the master's: Qwen's green wanders from picture to picture.

usage: python skin_tone.py <master> <painting> ...   (prints red/green and blue/green of the skin)

Only the colour moves, light and shade stay the painting's; irises that glow are darkened to the master's. Lips, teeth,
sores and hair are left alone.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


WEIGHTS = np.array([0.299, 0.587, 0.114])


def green_skin(pixels):
    """How far each pixel is green skin (0-1)."""
    red, green, blue = (ndimage.gaussian_filter(pixels[..., c], 2) for c in range(3))
    share = np.clip((green - blue - 8) / 14, 0, 1) * np.clip((green - red + 6) / 8, 0, 1)
    share *= np.clip((green - 26) / 20, 0, 1)
    return ndimage.gaussian_filter(share, 2)


def ratios(pixels):
    """Red/green and blue/green of the lit skin."""
    lit = (green_skin(pixels) > 0.7) & (pixels[..., 1] > 70)
    red, green, blue = (pixels[..., c][lit].mean() for c in range(3))
    return np.array([red / green, blue / green])


def amber(pixels):
    """How far each pixel is iris (0-1): the only saturated amber in the picture."""
    red, green, blue = (ndimage.gaussian_filter(pixels[..., c], 0.8) for c in range(3))
    red = np.maximum(red, 1)
    iris = (red > 75) & (green / red > 0.42) & (green / red < 0.82) & (blue / red < 0.42)
    iris = ndimage.binary_opening(iris, iterations=2)
    return ndimage.gaussian_filter(ndimage.binary_dilation(iris, iterations=2).astype(float), 1)


def calm_eyes(pixels, own, light):
    """Irises brighter than the master's glow like lamps: their light is taken back to this share of hers."""
    here, there = amber(pixels), amber(own)
    if (here > 0.9).sum() < 40:  # closed eyes
        return pixels
    bright = [np.percentile((picture @ WEIGHTS)[share > 0.9], 90) for picture, share in ((pixels, here), (own, there))]
    gain = min(1, light * bright[1] / bright[0])
    # the white glint stays
    glint = np.clip((pixels[..., 2] - 90) / 50, 0, 1)
    return pixels * (1 - (1 - gain) * here * (1 - glint))[..., None]


def same_place(pixels, own):
    """Red and blue of the skin as in the master at the same place (her chin or a cheek turned a colder green)."""
    def local(picture):
        skin = green_skin(picture) + 1e-5
        red, green, blue = (ndimage.gaussian_filter(picture[..., c] * skin, 30) for c in range(3))
        return red / green, blue / green, ndimage.gaussian_filter(skin, 30)

    here, there = local(pixels), local(own)
    sure = np.clip(np.minimum(here[2], there[2]) / 0.12, 0, 1)
    result = pixels.copy()
    for c, k in ((0, 0), (2, 1)):
        result[..., c] *= 1 + (np.clip(there[k] / here[k], 0.7, 1.5) - 1) * sure
    return result


def like(picture, master, tint=(1, 1), light=1, straight=False):
    """tint: red/green and blue/green of the skin as a share of the master's; light: that of the irises at most;
    straight: the head stands where the master's does."""
    pixels, own = (np.asarray(image.convert('RGB')).astype(float) for image in (picture, master))
    gain = ratios(own) / ratios(pixels)
    changed = pixels * [gain[0], 1, gain[1]]
    # a poison green shimmer at the edge of the face (18, 19): there the skin gets back its red and blue
    skin = green_skin(changed) + 1e-4
    local = [ndimage.gaussian_filter(changed[..., c] * skin, 14) for c in range(3)]
    for c, whole in zip((0, 2), ratios(own)):
        changed[..., c] *= np.clip(0.97 * whole * local[1] / np.maximum(local[c], 1e-3), 1, 1.6)
    if straight:
        changed = same_place(changed, own)
    changed *= [tint[0], 1, tint[1]]
    changed *= ((pixels @ WEIGHTS) / np.maximum(changed @ WEIGHTS, 1))[..., None]
    share = green_skin(pixels)[..., None]
    mixed = calm_eyes(pixels + (changed - pixels) * share, own, light)
    return Image.fromarray(mixed.round().clip(0, 255).astype(np.uint8))


if __name__ == '__main__':
    for path in sys.argv[1:]:
        print(path, ratios(np.asarray(Image.open(path).convert('RGB').resize((708, 948), Image.LANCZOS)).astype(float))
              .round(3))
