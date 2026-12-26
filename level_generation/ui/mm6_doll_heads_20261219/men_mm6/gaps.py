"""Qwen's backdrop that a cut along MMerge's outline keeps: in the gaps between fingers and on the floor.
Shared by men_mm6/own_outline.py, pose_c.py and quality_pose.py."""
import numpy as np
from scipy import ndimage


def finger_gaps(rgb, zone):
    """Qwen's backdrop in the narrow gaps between fingers, grey or in shadow dark blue-grey (the free silhouette keeps
    it, also tinged pink by the skin beside it): colourless pixels in a hand's ellipse with skin all around. Warm skin
    shadows stay. Callers pass only the lower part of the ellipse, below the wrist: the fingers of a hanging hand lie
    there, the dark straps and studs of a bracer above it."""
    lum, spread = rgb.mean(2), rgb.max(2) - rgb.min(2)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = (r > g) & (g > b) & (r - b > 30) & (lum > 25)  # the finger edges beside a gap lie in deep shadow
    # dark blue-grey, or a lighter grey that the skin beside it tinges pink (darker warm greys read as creases)
    grey = (spread < 28) & (lum < 200) & (((lum > 35) & (b >= r - 6)) | ((lum > 55) & (r - b < 0.35 * lum)))
    return grey & zone & (ndimage.uniform_filter(skin * 1.0, 9) > 0.25)


def floor_like(rgb, chroma=40):
    """Qwen's floor and its shadow beside legs and shoes: grey to blue-grey with little colour, below lum 38 only
    clearly blue (black shoe edges and coloured cloth are no floor)."""
    lum, spread = rgb.mean(2), rgb.max(2) - rgb.min(2)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    floor = (lum >= 38) & (lum <= 165) & (spread < chroma) & (b >= r - 2) & (b >= g - 6)
    dark_blue = ((lum >= 18) & (b - r >= 10) & (b >= g)) | ((lum >= 10) & (b - r >= 15) & (b - g >= 8))
    return floor | ((lum < 38) & dark_blue & (spread < chroma))  # the shadow's dark core
