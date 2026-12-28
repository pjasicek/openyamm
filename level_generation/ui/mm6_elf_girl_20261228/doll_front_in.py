"""Input for the doll's frontal head: the portrait master, looking straight ahead, set on the neck and shoulders of the
first doll painting (whose head was turned a little): python doll_front_in.py <out.png>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SCALE = 0.84                                # master (708x948) -> doll painting (960x1320): same height crown to chin
FROM, ONTO = (350, 435), (486, 469)         # middle between the eyes in the master, in the doll painting
JOIN = (770, 850)                           # below the chin the first painting's neck and hair take over


def backdrop(picture):
    """The grey around the figure, reached from the upper edges."""
    grey = np.median(picture[:40, :60].reshape(-1, 3), 0)
    plain = ndimage.binary_opening((np.abs(picture - grey).max(2) < 26) & (np.ptp(picture, 2) < 20), iterations=2)
    border = np.zeros(plain.shape, bool)
    border[0], border[:, 0], border[:, -1] = True, True, True
    return ndimage.binary_propagation(border & plain, mask=plain), grey


def main():
    master = np.asarray(Image.open(HERE / 'work/master.png').convert('RGB')).astype(float)
    doll = np.asarray(Image.open(HERE / 'source/doll_s8.png').convert('RGB')).astype(float)
    outside, _ = backdrop(master)
    _, grey = backdrop(doll)
    height, width = doll.shape[:2]
    yy, xx = np.mgrid[:height, :width].astype(float)
    at = [FROM[1] + (yy - ONTO[1]) / SCALE, FROM[0] + (xx - ONTO[0]) / SCALE]
    head = np.dstack([ndimage.map_coordinates(master[..., c], at, order=1, mode='nearest') for c in range(3)])
    solid = ndimage.gaussian_filter(ndimage.binary_erosion(~outside, iterations=2, border_value=1).astype(float), 1)
    share = ndimage.map_coordinates(solid, at, order=1, mode='constant')
    fade = np.clip((JOIN[1] - yy) / (JOIN[1] - JOIN[0]), 0, 1)
    # the first head goes: grey behind the new one, down to where the hair of both runs together
    bare = np.clip((640 - yy) / 80, 0, 1)[..., None]
    ground = doll * (1 - bare) + grey * bare
    share = (share * fade)[..., None]
    out = ground * (1 - share) + head * share
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(sys.argv[1])


main()
