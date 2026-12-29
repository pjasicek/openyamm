"""The master's eyes looking elsewhere, and an even white in the eyes of every painting.

usage: python eyes.py <out.png> <across> <down> [lift]     # a try-out: the master looks that many pixels aside

Qwen turned the outer eye further than the inner one (she squinted) and tore the eyes open to look up. gaze() moves
both irises of the master by the same distance: the eyeball is built from her own white and the lower half of her own
iris, the lids stay where they are (lift: pixels by which the upper lids rise).
"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import skin_tone

SIZE = (708, 948)
WHITE = 158  # brightness of the white in the master's inner corners
# middle and radius of the iris, box of the glint, rim of the open eye: upper lid, then lower lid
EYES = (
    ((244.3, 439.4), 20.6, (236, 428, 252, 439),
     [(208, 448), (213, 441), (220, 434), (226, 430), (235, 427.5), (244, 427), (254, 428), (262, 430.5), (267, 434.5),
      (273, 440), (279, 446), (284, 451)],
     [(272, 454.5), (262, 457), (255, 459.5), (247, 460), (238, 460), (230, 457.5), (222, 454.5), (214, 451)]),
    ((459.3, 437.0), 20.6, (450, 426, 464, 437),
     [(422, 444), (430, 437.5), (438, 431.5), (444, 427.5), (452, 425.5), (460, 425), (470, 425.5), (478, 428.5),
      (484, 433), (490, 439), (494, 444)],
     [(490, 449), (484, 452), (476, 454.5), (468, 457), (459, 457.5), (451, 456.5), (445, 454), (438, 451),
      (430, 447.5)]),
)


def take(layer, rows, columns):
    return np.dstack([ndimage.map_coordinates(layer[..., c], [rows, columns], order=1, mode='nearest')
                      for c in range(3)])


def lifted(master, middle, upper, lift):
    """The upper lid drawn up: its rim by the whole distance, the brow not at all."""
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]].astype(float)
    x, y = middle
    rim = np.interp(columns, *zip(*upper))
    aside = np.clip(1 - ((columns - x) / 46) ** 2, 0, 1)
    rise = lift * aside * np.where(rows < rim, np.clip((rows - y + 44) / 30, 0, 1), np.clip((y + 12 - rows) / 22, 0, 1))
    return take(master, rows + rise, columns), [(a, b - lift * max(0, 1 - ((a - x) / 46) ** 2)) for a, b in upper]


def gaze(master, across, down, lift=0):
    own = np.asarray(master).astype(float)
    result = own.copy()
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]].astype(float)
    for (x, y), radius, glint, upper, lower in EYES:
        here, upper = lifted(result, (x, y), upper, lift) if lift else (result, upper)
        mask = Image.new('L', (SIZE[0] * 4, SIZE[1] * 4))
        ImageDraw.Draw(mask).polygon([(4 * a + 2, 4 * b + 2) for a, b in upper + lower], fill=255)
        opening = np.asarray(mask.resize(SIZE, Image.LANCZOS)).astype(float) / 255
        # the white, a little darker towards the corners
        far = np.hypot(columns - x, rows - y)
        white = (opening > 0.98) & (far > radius + 4) & (own.min(2) > 120)
        ball = np.median(own[white], 0) * WHITE / np.median(own[white] @ skin_tone.WEIGHTS)
        ball = ball * (1 - 0.25 * np.clip((np.abs(columns - x) - 22) / 22, 0, 1) ** 2)[..., None]
        # her iris: the lower half, mirrored upwards; seen from the side it is a little narrower
        u, v = (columns - x - across) / (1 - 0.004 * abs(across)), rows - y - down
        iris = take(own, y + np.abs(v), x + u)
        share = np.clip(radius + 0.8 - np.hypot(u, v), 0, 1.6)[..., None] / 1.6
        ball = ball + (iris - ball) * share
        # the shadow of the upper lid with its lashes
        below = rows - np.interp(columns, *zip(*upper))
        ball *= np.clip(0.1 + below / 13, 0, 1)[..., None]
        # the glint lies on the cornea and wanders half as far
        x0, y0, x1, y1 = glint
        light = np.zeros(SIZE[::-1])
        light[y0:y1, x0:x1] = np.clip((own[y0:y1, x0:x1, 2] - 60) / 60, 0, 1)
        at = rows - 0.4 * down, columns - 0.55 * across
        spark = ndimage.map_coordinates(light, at, order=1)[..., None]
        ball = ball + (take(own, *at) - ball) * spark
        result = here + (ball - here) * ndimage.gaussian_filter(opening, 0.9)[..., None]
    return Image.fromarray(result.round().clip(0, 255).astype(np.uint8))


def clear_white(picture):
    """The outer corner of the white lay in the shadow of the lashes: in the game a dark spot beside the iris."""
    pixels = np.asarray(picture).astype(float)
    iris = skin_tone.amber(pixels) > 0.5
    if iris.sum() < 60:
        return picture
    rows, columns = np.mgrid[-14:15, -40:41]
    near = ndimage.maximum_filter(iris, footprint=(np.abs(rows) <= 12) & (np.abs(columns) <= 34))
    smooth = np.dstack([ndimage.gaussian_filter(pixels[..., c], 1.2) for c in range(3)])
    light = smooth @ skin_tone.WEIGHTS
    white = near & (np.ptp(smooth, 2) < 0.2 * light) & (light > 62) & (light < 185)
    white = ndimage.binary_opening(white, iterations=1)
    share = ndimage.gaussian_filter(ndimage.binary_dilation(white).astype(float), 1.2)
    gain = np.clip(0.95 * WHITE / np.maximum(light, 1), 1, 1.7)
    result = pixels * (1 + (gain - 1) * share)[..., None]
    return Image.fromarray(result.round().clip(0, 255).astype(np.uint8))


if __name__ == '__main__':
    own = Image.open('source/portrait_master.png').convert('RGB').resize(SIZE, Image.LANCZOS)
    gaze(own, *(float(v) for v in sys.argv[2:])).save(sys.argv[1])
