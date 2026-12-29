"""The master's head tilted back or forward by numbers: painted from below she became another woman.

usage: python tilt.py <out.png> <degrees>     # a try-out; more than 0: chin up

A coarse depth map (DEEP along the middle of the face, round towards the sides, a bump for the nose) is turned about the
axis through the ears. What lies in front (nose, mouth, chin) rises, ears and neck stay, the forehead gets shorter.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import eyes

SIZE = eyes.SIZE
MIDDLE, AXIS = 351, 470  # column of the nose, row of the axis
# row: how far the middle of the head stands in front of the ears, half its width there
DEEP = ((0, 0, 200), (40, 20, 210), (110, 130, 245), (230, 235, 265), (400, 262, 265), (560, 280, 262), (680, 296, 245),
        (765, 280, 215), (805, 225, 190), (850, 105, 180), (948, 80, 190))
NOSE = (351, 556, 30, 44, 40)  # column, row, spread sideways and downwards, height


def depth(jaw):
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]].astype(float)
    row, front, half = (np.array(values, float) for values in zip(*DEEP))
    row = row + jaw * np.interp(row, [600, 760, 850, 948], [0, 1, 1, 0])
    front, half = (ndimage.gaussian_filter1d(np.interp(np.arange(SIZE[1]), row, values), 14)[:, None]
                   for values in (front, half))
    round_ = np.clip(1 - ((columns - MIDDLE) / half) ** 2, 0, 1) ** 0.6
    x, y, wide, high, out = NOSE
    bump = out * np.exp(-((columns - x) / wide) ** 2 / 2 - ((rows - y) / high) ** 2 / 2)
    return ndimage.gaussian_filter(front * round_ + bump, 5)


def tilted(picture, degrees, jaw=0):
    """jaw: pixels by which the chin of an open mouth stands lower than the master's."""
    pixels, angle = np.asarray(picture).astype(float), np.radians(degrees)
    pixels = np.concatenate([pixels, pixels[:-201:-1]])  # neck and braids go on below as in a mirror
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]].astype(float)
    # where every pixel goes, and per column the way back
    goes = AXIS + (rows - AXIS) * np.cos(angle) - depth(jaw) * np.sin(angle)
    goes = np.maximum.accumulate(goes + rows * 1e-4, 0)
    source = np.stack([np.interp(np.arange(SIZE[1]), goes[:, x], rows[:, x]) for x in range(SIZE[0])], 1)
    source += np.maximum(rows - goes[-1], 0)
    return Image.fromarray(eyes.take(pixels, source, columns).round().clip(0, 255).astype(np.uint8))


if __name__ == '__main__':
    own = Image.open('source/portrait_master.png').convert('RGB').resize(SIZE, Image.LANCZOS)
    tilted(own, float(sys.argv[2])).save(sys.argv[1])
