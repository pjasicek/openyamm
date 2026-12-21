"""girla's bodice: the upper edge right of the strap had two teeth with a pale rim (the user, 2026-12-21). Draws it as
one curve on the body layer: velvet below, skin above, a narrow gold trim on it; the Qwen redraw refines it.

usage: python neckline_girla.py <grlabod.png>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

OX, OY = 120, 94
FINE = 8
EDGE = ((186, 220.3), (191, 222.2), (196, 225.8), (201, 229.8), (207, 233.6), (213, 236.2), (219, 238.6), (224, 242.4),
        (228, 247.5), (231, 253))


def main():
    path = sys.argv[1]
    image = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    canvas = np.zeros((760, 400, 4))
    canvas[OY:OY + image.shape[0], OX:OX + image.shape[1]] = image
    old = canvas.copy()
    curve = PchipInterpolator(*np.array(EDGE).T)
    red = (old[..., 0] > 2.2 * old[..., 1]) & (old[..., 2] < 0.7 * old[..., 0]) & (old[..., 1] < 60)
    light = old[..., 1] > 105
    y0, y1, x0, x1 = 212, 262, 191, 231
    for x in range(x0, x1):
        at = float(curve(x))
        velvet = [y for y in range(int(at) + 2, int(at) + 16) if red[y, x] and red[y + 1, x]]
        flesh = [y for y in range(int(at) - 3, int(at) - 18, -1) if light[y, x] and light[y - 2, x]
                 and old[y, x, 2] < 0.78 * old[y, x, 0]]
        for y in range(int(at) - 9, int(at) + 12):
            if y >= at and velvet and y < velvet[0] + 1:
                canvas[y, x, :3] = old[velvet[0] + 1, x, :3]
            elif y < at and flesh and y > flesh[0] - 1 and x < 214:
                canvas[y, x, :3] = old[flesh[0] - 1, x, :3]
    ys, xs = np.mgrid[y0 * FINE:y1 * FINE, x0 * FINE:x1 * FINE]
    xs, ys = (xs + 0.5) / FINE - 0.5, (ys + 0.5) / FINE - 0.5
    away = (ys - curve(xs)) / np.sqrt(1 + curve.derivative()(xs) ** 2)
    fine = np.repeat(np.repeat(canvas[y0:y1, x0:x1, :3], FINE, 0), FINE, 1)
    shade = np.interp(xs, [189, 200, 215, 226, 231], [1.1, 1.0, 0.75, 0.45, 0.3])[..., None]
    fine = np.where((np.abs(away) <= 0.8)[..., None], np.array([205, 160, 80.]) * shade, fine)
    fine = np.where(((away > 0.8) & (away <= 1.6))[..., None], np.array([48, 14, 8.]) * shade, fine)
    canvas[y0:y1, x0:x1, :3] = fine.reshape(y1 - y0, FINE, x1 - x0, FINE, 3).mean((1, 3))
    Image.fromarray(np.clip(np.round(canvas[OY:OY + image.shape[0], OX:OX + image.shape[1]]), 0, 255)
                    .astype(np.uint8), 'RGBA').save(path)


if __name__ == '__main__':
    main()
