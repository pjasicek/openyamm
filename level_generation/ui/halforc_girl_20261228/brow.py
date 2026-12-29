"""Her own eyebrows raised: Qwen painted raised ones twice as thick and black, and would not raise one alone (52).

usage: python brow.py <paintings dir>     # q53.png with the master's right eye, a little wider, and her brow raised
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import eyes
import skin_tone

SIZE = eyes.SIZE
# along the right brow of the master: x, its row, by how much it rises, the row below it that stays
DOUBT = ((360, 412, 0, 410), (392, 402, 9, 410), (430, 388, 19, 410), (470, 376, 25, 410), (505, 372, 20, 410),
         (545, 380, 6, 410), (570, 390, 0, 410))
# surprised: the inner end, which points down to the nose, rises most
RIGHT = ((352, 418, 0, 455), (374, 412, 16, 455), (393, 404, 30, 448), (430, 388, 30, 418), (470, 372, 26, 406),
         (505, 364, 17, 406), (545, 372, 5, 412), (570, 385, 0, 415))
LEFT = tuple((698 - x, *rest) for x, *rest in reversed(RIGHT))
TOP = 270  # the forehead above stays


def raised(picture, brow, share=1):
    pixels = np.asarray(picture).astype(float)
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]].astype(float)
    x, row, rise, lid = zip(*brow)
    row, rise, lid = (ndimage.gaussian_filter1d(np.interp(np.arange(SIZE[0]), x, values), 8)
                      for values in (row, rise, lid))
    rise *= share
    source = rows.copy()
    for column in range(x[0] - 20, x[-1] + 20):
        ends = [TOP, row[column], lid[column]]
        line = np.interp(rows[:, column], [TOP, row[column] - rise[column], lid[column]], ends)
        source[:, column] = np.where((rows[:, column] > TOP) & (rows[:, column] < lid[column]), line, rows[:, column])
    return eyes.take(pixels, source, columns)


def surprised(master, lift, share, alone=False):
    """Both brows up and the lids wide open; alone: only the brow on the right side."""
    wide = eyes.gaze(master, 0, 0, lift) if lift else eyes.clear_white(master)
    both = raised(wide, DOUBT, share) if alone else raised(raised(wide, LEFT, share), RIGHT, share)
    return Image.fromarray(both.round().clip(0, 255).astype(np.uint8))


def main():
    folder = Path(sys.argv[1])
    master = Image.open('source/portrait_master.png').convert('RGB').resize(SIZE, Image.LANCZOS)
    stern = Image.open(folder / 'q53.png').convert('RGB').resize(SIZE, Image.LANCZOS)
    stern = np.asarray(skin_tone.like(stern, master)).astype(float)
    doubt = raised(eyes.gaze(master, 0, 0, 5), DOUBT)
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]]
    share = np.clip((columns - 362) / 34, 0, 1) * np.clip((560 - rows) / 90, 0, 1) * np.clip((rows - 250) / 40, 0, 1)
    share = (share * np.clip((600 - columns) / 40, 0, 1))[..., None]
    # the skin of both has the same brightness where they meet
    low = [ndimage.gaussian_filter(pixels @ skin_tone.WEIGHTS, 45) for pixels in (stern, doubt)]
    doubt *= (1 + (low[0] / low[1] - 1) * (1 - share[..., 0]) * 0.8)[..., None]
    result = stern + (doubt - stern) * share
    Image.fromarray(result.round().clip(0, 255).astype(np.uint8)).save(folder / 'q52.png')


if __name__ == '__main__':
    main()
