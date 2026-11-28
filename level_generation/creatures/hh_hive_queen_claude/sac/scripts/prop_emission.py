"""Extract a Hesper prop's glowing veins from its original colour paint."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def emission_from_paint(paint, glow, size):
    rgb = np.asarray(paint.resize((size, size), Image.LANCZOS), dtype=np.float32) / 255
    intensity = rgb.max(-1)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if glow['hue'] == 'red_membrane':
        # Only the red skin transmits the ember behind it. Ochre ribs and their bright tips stay opaque.
        skin = np.clip((r - 1.8*g - .05) / .24, 0, 1) * np.clip((r - 1.5*b - .07) / .32, 0, 1)
        light = gaussian_filter(skin * np.clip((r - .34) / .47, 0, 1) ** 1.75, .75)
        # glTF decodes emission as sRGB. Encode the linear transmission so the membrane reads outdoors at night.
        encoded = np.where(light < .0031308, 12.92 * light, 1.055 * light ** (1 / 2.4) - .055)
        return encoded[..., None] * np.asarray(glow['color'])
    if glow['hue'] == 'green':
        # Sickly yellow-green veins: green above red and well above blue, bright enough.
        heat = np.maximum(g - r + 0.04, 0) * np.maximum(g - b, 0) * np.clip(intensity - 0.2, 0, 1)
    elif glow['hue'] == 'blue':
        heat = np.maximum(b - r, 0) * np.clip(intensity - 0.25, 0, 1)
    else:
        heat = np.maximum(r - b, 0) * np.maximum(g - b + 0.03, 0) * np.clip(intensity - 0.22, 0, 1)
    if glow.get('min_saturation'):
        # V-C1: keep pale bone spikes out (the queen's sac: a wide band over saturated cells only)
        sat = (rgb.max(-1) - rgb.min(-1)) / np.maximum(rgb.max(-1), 1e-3)
        heat = heat * np.clip((sat - glow['min_saturation']) / 0.15, 0, 1)
    low, high = np.percentile(heat, glow.get('percentiles', [95.5, 99.5]))
    band = np.clip((heat - max(low, 0.002)) / max(high - low, 0.008), 0, 1)
    band = gaussian_filter(band, 0.75)
    print('EMISSIVE share of texels', round(float((band > 0.25).mean()) * 100, 2), '%')
    return band[..., None] * np.asarray(glow['color'])
